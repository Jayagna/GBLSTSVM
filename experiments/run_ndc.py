"""
Large-scale test on NDC data (as Table 9 of the GBLSTSVM paper): accuracy and training time of every
model on NDC sets of growing size, with fixed hyperparameters (no tuning), one 70/30 split.

Two ways of setting the hyperparameters, both recorded:
  fixed  as in the GBLSTSVM paper's NDC test (below);
  cv     5-fold cross-validation on a random subsample of 10,000 training samples (the same subsample
         for every model, best mean balanced accuracy, run_baselines' grids, clusters per split 2/4/6),
         then one fit on the whole training part with the chosen setting. Only that fit is timed;
         the tuning time is stored separately.

Fixed settings, as in the GBLSTSVM paper's NDC test: every penalty parameter = 1e-5 (c1..c4 of the twin
models, C of SVM and GBSVM), 2 clusters per split, purity 0.985, no class weighting (NDC is balanced).
The proposed model uses k = 10 voting balls and gamma = 1 (the middle of the sensitivity grid).

Training time = wall-clock seconds on one CPU thread for everything the model needs from the raw
training set: ball generation (granular-ball models), the fuzzy weight (proposed model), and the
solve. Prediction is not timed. A model that does not finish within --timeout seconds is recorded
as "timeout"; SVM and TSVM are only attempted up to --max-point-n training samples (their solvers
need the n x n kernel / dual, as in the paper where they ran out of memory from 100k on).

Label noise is a vectorised version of addNoisy.recreat_data (same number of flipped labels per
class) because the original loops over rows in pandas and does not scale to millions.

Gaussian kernel (--kernel): an exact kernel needs an n x n matrix (10^12 entries at 1m samples), so
every model except SVM uses a reduced kernel: M anchor points (--anchors, default 500) drawn at random
from the training samples (seed 0, the same anchors for every model), and every ball centre, training
sample and test point is replaced by its M kernel values exp(-gamma ||x - a||^2) against the anchors.
Radii, labels and counts stay, and the radius-aware fuzzy weight is computed from the balls in the
input space, as in run_baselines --kernel. SVM uses libsvm's exact RBF kernel and, like TSVM, is only
run up to --max-point-n samples. Fixed protocol: gamma = 1 / n_features. CV protocol: gamma chosen with
the other hyperparameters on the 10k subsample (run_baselines' grids with the same reduced kernel,
gamma = g / n_features for g in 0.25, 1, 4), then one fit on the whole training part.
Output of --kernel goes to results/ndc_kernel by default.

Data: experiments/ndc.py writes Data/NDC32/NDC32-<size>.npy (32 features, as in the paper).
Output: results/ndc/<dataset>__noise<n>.json, one record per model.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
import json
import multiprocessing as mp
import sys
import time
import warnings
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

from dataset_utils import standardize_train_test, stratified_train_test_split  # noqa: E402
from fuzzy_membership import membership_gapvote  # noqa: E402
from gbsvm import GBSVMProblem  # noqa: E402
from GBLSTSVM import gb_decision_scores, solve_gb_planes  # noqa: E402
from run_fuzzy_cv import ball_set_from_balls, ball_set_from_samples  # noqa: E402
from gen_ball import gen_balls  # noqa: E402

C = 1e-5
CLUSTERS = 2
GAP_PARAM = (10, 1.0)
KERNEL = {"anchors": None}  # set in main() for --kernel, before the model processes are forked
MODELS = ["SVM", "TSVM", "GBSVM", "LSTSVM", "GBLSTSVM", "LS-GBLSTSVM", "RF-GBLSTSVM"]
# SVM-RK (--kernel only): soft-margin SVM (hinge loss, bias) on the same 500-anchor reduced-kernel
# features as the twin models (RSVM, Lee and Mangasarian 2001), solved by liblinear; the fair kernel
# SVM baseline at every size. Run with --models SVM-RK.
RK_SVM = "SVM-RK"


def kfeat(Z, gamma, chunk=50000):
    """Reduced Gaussian-kernel features of Z against the anchors, computed in chunks."""
    A = KERNEL["anchors"]
    a2 = np.sum(A * A, axis=1)
    out = np.empty((len(Z), len(A)))
    for i in range(0, len(Z), chunk):
        z = Z[i:i + chunk]
        sq = np.sum(z * z, axis=1)[:, None] + a2[None, :] - 2.0 * (z @ A.T)
        out[i:i + chunk] = np.exp(-gamma * np.maximum(sq, 0.0))
    return out


def kball(bs, cfg):
    """Ball set with centres mapped to kernel features (no change for the linear kernel)."""
    return bs if cfg.get("gamma") is None else dict(bs, centers=kfeat(bs["centers"], cfg["gamma"]))


def kpred(f, cfg):
    """Decision function on raw inputs: maps X to kernel features first when the kernel is on."""
    if cfg.get("gamma") is None:
        return f
    return lambda X: np.concatenate([f(kfeat(X[i:i + 50000], cfg["gamma"])) for i in range(0, len(X), 50000)])


def flip_labels(train, frac, seed):
    """Flip int(n * frac * share) labels of each class, chosen at random (recreat_data, vectorised)."""
    rng = np.random.default_rng(seed)
    y = train[:, -1].copy()
    n = len(y)
    total = int(n * frac)
    for lab in (1.0, -1.0):
        idx = np.flatnonzero(train[:, -1] == lab)
        m = int(total * len(idx) / n)
        y[rng.choice(idx, m, replace=False)] = -lab
    out = train.copy()
    out[:, -1] = y
    return out


def balls(train, keep, k):
    b = gen_balls(train, pur=0.985, delbals=1 if keep else 2, k_clusters=k, return_details=True)
    return ball_set_from_balls(b)


def pos_w(bs, imb):
    if not imb:
        return 1.0
    pos = bs["labels"] == 1
    return float(np.sum(bs["counts"][~pos]) / max(np.sum(bs["counts"][pos]), 1e-12))


def gram_parts(Z, w_a, w_b, v, gamma, chunk=50000):
    """For phi(Z) = [kernel features of Z, 1], chunk by chunk: phi^T diag(w_a) phi, phi^T diag(w_b) phi
    and phi^T (w_a * v), without holding phi for all rows (it is n x 501, 2.8 GB at 700k samples)."""
    d = len(KERNEL["anchors"]) + 1
    Sa, Sb, sv = np.zeros((d, d)), np.zeros((d, d)), np.zeros(d)
    for i in range(0, len(Z), chunk):
        F = np.column_stack((kfeat(Z[i:i + chunk], gamma), np.ones(len(Z[i:i + chunk]))))
        Fa = F.T * w_a[i:i + chunk]
        Sa += Fa @ F
        Sb += (F.T * w_b[i:i + chunk]) @ F
        sv += Fa @ v[i:i + chunk]
    return Sa, Sb, sv


def solve_kernel_planes(A, R_pos, B, R_neg, c1, c2, prox_pos, slack_pos, prox_neg, slack_neg, reg, gamma):
    """solve_gb_planes on the reduced-kernel features of A and B, with the same equations, but the
    normal matrices are summed chunk by chunk (memory independent of the number of rows)."""
    GqG, GpG, Gq_r = gram_parts(B, slack_neg, prox_neg, 1.0 + R_neg, gamma)
    HqH, HpH, Hq_r = gram_parts(A, slack_pos, prox_pos, 1.0 + R_pos, gamma)
    reg_I = reg * np.identity(GqG.shape[0])
    z1 = -np.linalg.solve(GqG + (1.0 / c1) * HpH + reg_I, Gq_r)
    z2 = np.linalg.solve(HqH + (1.0 / c2) * GpG + reg_I, Hq_r)
    return z1[:-1].reshape(-1, 1), float(z1[-1]), z2[:-1].reshape(-1, 1), float(z2[-1])


def planes(bs, c1, c2, reg, imb=False, memb=None, gamma=None):
    """Twin LSTSVM-family planes; with gamma, on the reduced-kernel features of the centres
    (bs then holds the centres in the input space)."""
    pos = bs["labels"] == 1
    neg = ~pos
    m = np.ones(len(pos)) if memb is None else memb
    w1, w2 = np.full(int(pos.sum()), pos_w(bs, imb)), np.ones(int(neg.sum()))
    if gamma is not None:
        return solve_kernel_planes(bs["centers"][pos], bs["radii"][pos], bs["centers"][neg], bs["radii"][neg],
                                   c1, c2, w1, w1 * m[pos], w2, w2 * m[neg], reg, gamma)
    return solve_gb_planes(bs["centers"][pos], bs["radii"][pos], bs["centers"][neg], bs["radii"][neg],
                           c1, c2, w1, w1 * m[pos], w2, w2 * m[neg], reg_term=reg)


FIXED = {"k": CLUSTERS, "imb": False, "C": C, "c1": C, "c2": C, "c3": C, "p": GAP_PARAM}


def fit(model, train, cfg):
    """Train one model with one setting cfg (keys k, imb, C, c1, c2, c3, p as needed).
    Returns (decision function, extra info). The caller times this call."""
    k, imb = cfg["k"], cfg["imb"]
    if model == RK_SVM:
        from sklearn.svm import LinearSVC
        F = kfeat(train[:, :-1], cfg["gamma"])
        clf = LinearSVC(C=cfg["C"], loss="squared_hinge", dual=False, max_iter=5000, tol=1e-4,
                        class_weight="balanced" if imb else None, random_state=0)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            clf.fit(F, train[:, -1])
        del F
        sign = 1.0 if clf.classes_[1] == 1 else -1.0
        return kpred(lambda X: sign * clf.decision_function(X), cfg), {}
    if model == "SVM":
        from sklearn.svm import SVC
        kern = {"kernel": "linear"} if cfg.get("gamma") is None else {"kernel": "rbf", "gamma": cfg["gamma"]}
        clf = SVC(C=cfg["C"], **kern, max_iter=-1, cache_size=2000, class_weight="balanced" if imb else None)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            clf.fit(train[:, :-1], train[:, -1])
        return (lambda X: clf.decision_function(X) * (1.0 if clf.classes_[1] == 1 else -1.0)), {}
    if model == "TSVM":
        from gbftsvm import twin_planes
        s = kball(ball_set_from_samples(train), cfg)
        w1, b1, w2, b2 = twin_planes(s["centers"], s["radii"], s["labels"], np.ones(len(s["labels"])),
                                     cfg["c1"], cfg["c2"], w_pos=pos_w(s, imb))
        return kpred(lambda X: gb_decision_scores(X, w1, b1, w2, b2), cfg), {}
    if model == "LSTSVM":
        s = ball_set_from_samples(train)
        p = planes(s, cfg["c1"], cfg["c2"], 1e-4, imb, gamma=cfg.get("gamma"))
        return kpred(lambda X: gb_decision_scores(X, *p), cfg), {}
    if model == "GBSVM":
        bs = kball(balls(train, False, k), cfg)
        cost = np.where(bs["labels"] == 1, pos_w(bs, imb), 1.0)
        sol = GBSVMProblem(bs["centers"], bs["radii"], bs["labels"], cost).solve(cfg["C"])
        if sol is None:
            raise RuntimeError("solver failed")
        return kpred(lambda X: X @ sol[0] + sol[1], cfg), {"balls": len(bs["radii"])}
    if model == "GBLSTSVM":
        bs = balls(train, False, k)
        p = planes(bs, cfg["c1"], cfg["c2"], 1e-4, imb, gamma=cfg.get("gamma"))
        return kpred(lambda X: gb_decision_scores(X, *p), cfg), {"balls": len(bs["radii"])}
    if model == "LS-GBLSTSVM":
        bs = balls(train, False, k)
        p = planes(bs, cfg["c1"], cfg["c1"], cfg["c3"] / cfg["c1"], imb, gamma=cfg.get("gamma"))
        return kpred(lambda X: gb_decision_scores(X, *p), cfg), {"balls": len(bs["radii"])}
    if model == "RF-GBLSTSVM":
        bs = balls(train, True, k)
        t = time.perf_counter()
        m = membership_gapvote(bs["centers"], bs["radii"], bs["labels"], bs["counts"], tuple(cfg["p"]))
        t_m = time.perf_counter() - t
        p = planes(bs, cfg["c1"], cfg["c1"], cfg["c3"] / cfg["c1"], imb, m, gamma=cfg.get("gamma"))
        return kpred(lambda X: gb_decision_scores(X, *p), cfg), {"balls": len(bs["radii"]), "membership_sec": t_m}
    raise ValueError(model)


# run_baselines' method names and config tuples -> cfg dicts
RB_NAME = {"SVM": "SVM", "TSVM": "TSVM", "GBSVM": "GBSVM", "LSTSVM": "LSTSVM", "GBLSTSVM": "GBLSTSVM",
           "LS-GBLSTSVM": "LS-GBLSTSVM", "RF-GBLSTSVM": "LS-keep+gapvote"}


def cfg_from_key(model, key, d=None):
    cfg = _cfg_from_key(model, key[:-1] if key and isinstance(key[-1], tuple) and key[-1][:1] == ("g",) else key)
    if key and isinstance(key[-1], tuple) and key[-1][:1] == ("g",):
        cfg["gamma"] = key[-1][1] / d
    return cfg


def _cfg_from_key(model, key):
    k, imb = int(key[0]) or CLUSTERS, bool(key[1])
    if model in ("SVM", "GBSVM", RK_SVM):
        return {"k": k, "imb": imb, "C": key[2]}
    if model in ("TSVM", "LSTSVM", "GBLSTSVM"):
        return {"k": k, "imb": imb, "c1": key[2], "c2": key[3]}
    cfg = {"k": k, "imb": imb, "c1": key[2], "c3": key[3]}
    if model == "RF-GBLSTSVM":
        cfg["p"] = list(key[4])
    return cfg


def tune(train, models, size, seed, folds=5, gammas=(None,), cache=None):
    """5-fold CV on a random subsample of `size` training samples (the same for every model), best
    mean balanced accuracy over run_baselines' grids. Returns {model: (cfg, cv score, seconds)}.
    cache: path prefix; the scores of every (model, fold, kernel width) are saved there, so that a
    restarted run continues the grid search instead of starting it again. Seconds = sum over parts."""
    import pickle
    import run_baselines as rb
    from sklearn.model_selection import StratifiedKFold
    if KERNEL["anchors"] is not None:
        # tune with the same reduced kernel as the final fit (the exact kernel on 8k samples is far too slow)
        def kmap_reduced(bs, Xs, gamma):
            if gamma is None or bs is None:
                return bs, Xs
            return dict(bs, centers=kfeat(bs["centers"], gamma)), [kfeat(Z, gamma) for Z in Xs]
        rb.kmap = kmap_reduced
    from threadpoolctl import threadpool_limits
    rng = np.random.default_rng(seed)
    sub = train[rng.choice(len(train), min(size, len(train)), replace=False)]
    y = sub[:, -1]
    out = {}
    lim = threadpool_limits(TUNE_THREADS)  # tuning uses all cores; the timed final fit stays on one thread
    for m in models:
        secs = 0.0
        cv = {}
        splits = StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed).split(sub[:, :-1], y)
        for i, (tr, va) in enumerate(splits):
            for g in gammas:
                part = None if cache is None else Path(f"{cache}_{m}_fold{i}_g{g}.pkl")
                if part is not None and part.exists():
                    bas, sec = pickle.loads(part.read_bytes())
                elif m == RK_SVM:
                    from sklearn.svm import LinearSVC
                    t = time.perf_counter()
                    F_tr, F_va = kfeat(sub[tr, :-1], g / (sub.shape[1] - 1)), kfeat(sub[va, :-1], g / (sub.shape[1] - 1))
                    bas = {}
                    for imb in rb.rfc.IMB_GRID:
                        for C in rb.C_GRID:
                            clf = LinearSVC(C=C, loss="squared_hinge", dual=False, max_iter=5000, tol=1e-4,
                                            class_weight="balanced" if imb else None, random_state=0)
                            with warnings.catch_warnings():
                                warnings.simplefilter("ignore")
                                clf.fit(F_tr, sub[tr, -1])
                            sc = (1.0 if clf.classes_[1] == 1 else -1.0) * clf.decision_function(F_va)
                            bas[(0, imb, C, None, ("g", g))] = rb.ba_acc(sub[va, -1], sc)[0]
                    sec = time.perf_counter() - t
                    if part is not None:
                        part.parent.mkdir(parents=True, exist_ok=True)
                        part.write_bytes(pickle.dumps((bas, sec)))
                else:
                    t = time.perf_counter()
                    res = rb.all_scores(sub[tr], TUNE_K, [sub[va, :-1]], [RB_NAME[m]], (g,))[RB_NAME[m]]
                    bas = {key: rb.ba_acc(sub[va, -1], sc)[0] for key, (sc,) in res.items()}
                    sec = time.perf_counter() - t
                    if part is not None:
                        part.parent.mkdir(parents=True, exist_ok=True)
                        part.write_bytes(pickle.dumps((bas, sec)))
                secs += sec
                for key, ba in bas.items():
                    cv.setdefault(key, []).append(ba)
        best = max(sorted(cv, key=str), key=lambda c: np.sum(cv[c]) / folds)
        out[m] = (cfg_from_key(m, best, train.shape[1] - 1), float(np.sum(cv[best]) / folds), secs)
    lim.restore_original_limits()
    return out


TUNE_K = [2, 4, 6]
TUNE_THREADS = int(os.environ.get("NDC_TUNE_THREADS", "4"))


def worker(model, train, test, cfg, q):
    try:
        t = time.perf_counter()
        f, info = fit(model, train, cfg)
        sec = time.perf_counter() - t
        s = f(test[:, :-1])
        pred = np.where(s > 0, 1, -1)
        y = test[:, -1]
        bacc = 0.5 * (np.mean(pred[y == 1] == 1) + np.mean(pred[y == -1] == -1))
        q.put({"status": "ok", "train_sec": sec, "accuracy": 100 * float(np.mean(pred == y)),
               "balanced_accuracy": 100 * float(bacc), **info})
    except MemoryError:
        q.put({"status": "out of memory"})
    except Exception as e:  # noqa: BLE001
        q.put({"status": f"error: {type(e).__name__}: {e}"})


def run_model(model, train, test, cfg, timeout):
    ctx = mp.get_context("fork")
    q = ctx.Queue()
    p = ctx.Process(target=worker, args=(model, train, test, cfg, q))
    p.start()
    try:
        res = q.get(timeout=timeout)
    except Exception:  # noqa: BLE001
        res = {"status": "timeout", "timeout_sec": timeout}
    p.join(5)
    if p.is_alive():
        p.kill()
    if p.exitcode not in (0, None) and res.get("status") == "timeout":
        res = {"status": f"killed (exit {p.exitcode})"}
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--datasets", nargs="+", required=True, help="names under Data/NDC32 without .npy")
    ap.add_argument("--noise", nargs="+", type=float, default=[0.0, 0.2])
    ap.add_argument("--models", nargs="+", default=MODELS)
    ap.add_argument("--timeout", type=float, default=3600)
    ap.add_argument("--max-point-n", type=int, default=70000)
    ap.add_argument("--protocols", nargs="+", default=["fixed", "cv"], choices=["fixed", "cv"])
    ap.add_argument("--tune-size", type=int, default=10000)
    ap.add_argument("--out", default=None, help="default results/ndc, or results/ndc_kernel with --kernel")
    ap.add_argument("--kernel", action="store_true", help="Gaussian kernel (reduced kernel, see above)")
    ap.add_argument("--anchors", type=int, default=500)
    a = ap.parse_args()
    out = Path(a.out or ROOT / "results" / ("ndc_kernel" if a.kernel else "ndc"))
    out.mkdir(parents=True, exist_ok=True)
    for name in a.datasets:
        lock = out / f"{name}.lock"  # so that parallel runs (e.g. one per size) never work on the same set
        if lock.exists():
            try:
                os.kill(int(lock.read_text()), 0)
                print(f"{name}: another run (pid {lock.read_text()}) is on it, skipped", flush=True)
                continue
            except (ProcessLookupError, ValueError):
                pass
        lock.write_text(str(os.getpid()))
        data = np.load(ROOT / "Data" / "NDC32" / f"{name}.npy").astype(np.float64)
        train0, test = standardize_train_test(*stratified_train_test_split(data, test_size=0.30, random_state=0))
        for nz in a.noise:
            f = out / f"{name}__noise{nz:g}.json"
            rec = json.loads(f.read_text()) if f.exists() else {"dataset": name, "noise": nz, "n": len(data),
                                                                "n_train": len(train0)}
            train = flip_labels(train0, nz, 0) if nz > 0 else train0
            d = train.shape[1] - 1
            if a.kernel:
                rng = np.random.default_rng(0)
                KERNEL["anchors"] = train0[rng.choice(len(train0), min(a.anchors, len(train0)), replace=False), :-1]
                rec.update({"kernel": "gaussian", "anchors": len(KERNEL["anchors"])})
            for proto in a.protocols:
                runs = rec.setdefault(proto, {})
                # a timed-out model is retried on resume, except with the kernel (it would only time out again)
                # killed / out-of-memory runs (e.g. several sizes in parallel) are retried as well
                todo = [m for m in a.models if m not in runs or (runs[m].get("status") == "timeout" and not a.kernel)
                        or (str(runs[m].get("status")).startswith(("killed", "out of memory"))
                            and not (a.kernel and m == "GBSVM"))]  # kernel GBSVM: its cone program runs out of memory
                if not todo:
                    continue
                for m in todo:
                    if m in ("SVM", "TSVM") and len(train) > a.max_point_n:
                        runs[m] = {"status": "not run (n x n solver)"}
                    elif a.kernel and m == "GBSVM" and proto == "cv":
                        # GBSVM is a second-order cone program with one cone of the feature dimension per
                        # ball; with 500 kernel features its 5-fold x 42-setting grid did not finish in 2 h
                        runs[m] = {"status": "not tuned (cone program too slow with kernel features)"}
                    else:
                        if proto == "fixed":
                            cfg, cv, tsec = (dict(FIXED, gamma=1.0 / d) if a.kernel else FIXED), None, 0.0
                        else:  # tuned one model at a time so that a restart loses at most one model
                            import run_baselines as rb
                            cfg, cv, tsec = tune(train, [m], a.tune_size, 0,
                                                 gammas=tuple(rb.GAMMA_GRID) if a.kernel else (None,),
                                                 cache=out / "tuning_parts" / f"{name}__noise{nz:g}")[m]
                        runs[m] = run_model(m, train, test, cfg, min(a.timeout, 1800) if a.kernel and m == "GBSVM" else a.timeout)
                        runs[m].update({"config": cfg, "cv_balanced_accuracy": cv, "tuning_sec": tsec})
                    r = runs[m]
                    print(f"{name} noise {nz:g} {proto} {m}: " + (f"acc {r['accuracy']:.2f} time {r['train_sec']:.1f}s" if r["status"] == "ok" else r["status"]), flush=True)
                    f.write_text(json.dumps(rec, indent=1, default=float))

if __name__ == "__main__":
    main()
