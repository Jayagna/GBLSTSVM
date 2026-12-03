"""Black-and-white (print) versions of every figure in the compre report.

Bars are told apart by fill and hatch pattern, curves by line style and marker, ball classes by
fill and edge style, so the report reads the same on a greyscale printer.
Writes PDFs into report/figures/ (the BITS logo there is left untouched).
Run: python3 reports/compre_report/make_bw_figs.py   (needs results/ of the repo)."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
import make_figs as mf  # noqa: E402  (data helpers: toy(), diag_data(), avg_ranks(), read())
from gen_ball import gen_balls  # noqa: E402
from GBLSTSVM import solve_gb_planes  # noqa: E402

import os  # noqa: E402
OUT = Path(os.environ.get("BW_OUT", HERE / "report" / "figures"))
K = "black"
OURS = mf.OURS

# one style per model: grey level, line style, marker, filled marker?
STYLE = {
    "SVM":         dict(color="0.45", ls=(0, (5, 2)), marker="s", mfc="white"),
    "TSVM":        dict(color="0.45", ls=(0, (1, 1.5)), marker="^", mfc="white"),
    "GBSVM":       dict(color="0.6", ls=(0, (6, 2, 1, 2)), marker="v", mfc="white"),
    "LSTSVM":      dict(color="0.25", ls=(0, (3, 1.5)), marker="D", mfc="white"),
    "GBLSTSVM":    dict(color="0.25", ls="-", marker="x", mfc="0.25"),
    "LS-GBLSTSVM": dict(color="0.1", ls=(0, (1, 1)), marker="P", mfc="white"),
    OURS:          dict(color=K, ls="-", marker="o", mfc=K),
    "RF-GBLSTSVM": dict(color=K, ls="-", marker="o", mfc=K),
}
LABEL = {m: m for m in STYLE} | {OURS: "RF-GBLSTSVM (ours)", "RF-GBLSTSVM": "RF-GBLSTSVM (ours)"}


def style(base=9.5):
    plt.rcParams.update({
        "font.family": "Carlito", "font.size": base, "text.color": K, "axes.labelcolor": K,
        "xtick.color": K, "ytick.color": K, "axes.edgecolor": "0.3", "axes.linewidth": 0.8,
        "figure.facecolor": "white", "axes.facecolor": "white", "legend.fontsize": base * 0.85,
        "hatch.color": K, "hatch.linewidth": 0.6, "savefig.dpi": 300,
    })


def clean(ax, grid="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid:
        ax.grid(axis=grid, color="0.85", linewidth=0.6)
    ax.set_axisbelow(True)


def save(fig, name):
    fig.savefig(OUT / name, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def line(ax, x, y, m, ours=False):
    st = STYLE[m]
    ax.plot(x, y, color=st["color"], ls=st["ls"], marker=st["marker"], mfc=st["mfc"], mec=st["color"],
            ms=5.5 if ours else 4.5, lw=2.2 if ours else 1.1, mew=1.0, label=LABEL[m], zorder=3 if ours else 2)


# ---------------------------------------------------------------- bars with patterns
BAR = {  # fill, hatch
    "wrong": ("black", ""), "correct": ("white", "////"), "minority": ("0.8", "...."),
    "entropy": ("white", "\\\\\\\\"), "centre": ("0.75", ""), "ours": ("black", ""), "naf": ("white", "xxxx"),
}


def bars(ax, x, vals, w, kind, label, fmt):
    fc, h = BAR[kind]
    b = ax.bar(x, vals, w * 0.9, color=fc, edgecolor=K, hatch=h, linewidth=0.8, label=label)
    for r, v in zip(b, vals):
        ax.text(r.get_x() + r.get_width() / 2, v + (1.5 if fmt == "{:.0f}" else 0.015), fmt.format(v),
                ha="center", va="bottom", fontsize=8)


def fig_deletion():
    style()
    d, _ = mf.diag_data()
    x = np.arange(3); w = 0.27
    fig, ax = plt.subplots(figsize=(5.6, 3.3))
    for i, (k, kind, lab) in enumerate((("deleted_flipped", "wrong", "wrong labels"),
                                        ("deleted_clean", "correct", "correct labels"),
                                        ("deleted_clean_minority", "minority", "correct, minority class"))):
        bars(ax, x + (i - 1) * w, [100 * t for t in d[k]], w, kind, lab, "{:.0f}")
    ax.set_xticks(x, ["10% noise", "20% noise", "30% noise"])
    ax.set_ylabel("% of training points deleted")
    ax.set_ylim(0, 105)
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.13), handlelength=1.6, handleheight=1.1)
    clean(ax)
    fig.tight_layout()
    save(fig, "deletion.pdf")


def fig_detection():
    style()
    d, probe = mf.diag_data()
    x = np.arange(3); w = 0.27
    fig, ax = plt.subplots(figsize=(5.6, 3.3))
    for i, (k, kind, lab, src) in enumerate((("auc_T2", "entropy", "entropy", d),
                                             ("auc_T1", "centre", "centre distance (GBFTSVM)", d),
                                             ("auc_gapvote", "ours", "radius-aware vote (ours)", probe))):
        bars(ax, x + (i - 1) * w, src[k], w, kind, lab, "{:.2f}")
    ax.axhline(0.5, color=K, lw=0.9, ls="--")
    ax.set_xticks(x, ["10% noise", "20% noise", "30% noise"])
    ax.set_ylabel("AUC for spotting wrong labels")
    ax.set_ylim(0, 1.08)
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.13), handlelength=1.6, handleheight=1.1)
    clean(ax)
    fig.tight_layout()
    save(fig, "detection.pdf")


# ---------------------------------------------------------------- ball pictures
# class +1: grey filled, solid edge, filled circle markers; class -1: white with hatch, dashed edge, open triangles
def ball(ax, c, r, label, alpha=1.0, lw=0.9):
    if label == 1:
        ax.add_patch(Circle(c, r, facecolor=(0, 0, 0, 0.18 * alpha), edgecolor=(0, 0, 0, max(alpha, 0.25)), lw=lw))
    else:
        ax.add_patch(Circle(c, r, facecolor="none", edgecolor=(0, 0, 0, max(alpha, 0.25)), lw=lw, ls=(0, (3, 1.5)),
                            hatch="////" if alpha > 0.5 else None))


def points(ax, X, y, s=14):
    ax.scatter(X[y == 1, 0], X[y == 1, 1], s=s, color="0.15", edgecolor="white", linewidth=0.3, zorder=2)
    ax.scatter(X[y == -1, 0], X[y == -1, 1], s=s * 1.1, marker="^", facecolor="white", edgecolor=K, linewidth=0.7, zorder=2)


def frame(ax, lim):
    ax.set_aspect("equal"); ax.set_xlim(*lim[0]); ax.set_ylim(*lim[1])
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def fig_balls_toy():
    style(9.5)
    rng = np.random.default_rng(3)
    n = 70
    A = rng.normal([-1.0, 0.6], 0.75, (n, 2))
    B = rng.normal([1.0, -0.6], 0.75, (n + 30, 2))
    data = np.vstack([np.column_stack([A, np.ones(n)]), np.column_stack([B, -np.ones(n + 30)])])
    balls = gen_balls(data, pur=0.985, delbals=1, k_clusters=2, return_details=True)
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 4.4))
    lim = (-3.6, 3.6), (-3.2, 3.2)
    for ax in axes:
        frame(ax, lim)
    ax = axes[0]
    points(ax, data[:, :2], data[:, 2])
    ax.set_title("1. Training points", loc="left", fontweight="bold")
    ax.legend(handles=[Line2D([], [], marker="o", ls="", color="0.15", label="class +1"),
                       Line2D([], [], marker="^", ls="", mfc="white", mec=K, label="class −1")],
              frameon=False, loc="upper left", bbox_to_anchor=(0, 0.0))
    ax = axes[1]
    kept = [b for b in balls if b["num"] >= 2]
    single = [b for b in balls if b["num"] < 2]
    for b in kept:
        ball(ax, b["center"], b["r"], b["label"])
        ax.plot(*b["center"], "o" if b["label"] == 1 else "^", ms=2.5, color=K, mfc=K if b["label"] == 1 else "white")
    sc = np.array([b["center"] for b in single])
    ax.scatter(sc[:, 0], sc[:, 1], marker="x", s=22, color=K, linewidth=1.1, zorder=3)
    C = np.array([b["center"] for b in kept]); R = np.array([b["r"] for b in kept]); L = np.array([b["label"] for b in kept])
    pos, neg = L == 1, L == -1
    w1, b1, w2, b2 = solve_gb_planes(C[pos], R[pos], C[neg], R[neg], 1.0, 1.0,
                                     np.ones(pos.sum()), np.ones(pos.sum()), np.ones(neg.sum()), np.ones(neg.sum()))
    xs = np.linspace(-3.6, 3.6, 50)
    for w, b, ls in ((w1, b1, "-"), (w2, b2, (0, (5, 2)))):
        w = np.ravel(w)
        ax.plot(xs, -(w[0] * xs + b) / w[1], color=K, lw=1.8, ls=ls)
    ax.set_title(f"2. GBLSTSVM: {len(kept)} balls replace the points", loc="left", fontweight="bold")
    ax.legend(handles=[Patch(facecolor=(0, 0, 0, 0.18), edgecolor=K, label="ball of class +1"),
                       Patch(facecolor="white", edgecolor=K, hatch="////", ls="--", label="ball of class −1"),
                       Line2D([], [], marker="x", ls="", color=K, label=f"single-point ball, deleted ({len(single)})"),
                       Line2D([], [], color=K, lw=1.8, label="plane 1 (near class +1)"),
                       Line2D([], [], color=K, lw=1.8, ls=(0, (5, 2)), label="plane 2 (near class −1)")],
              frameon=False, loc="upper left", bbox_to_anchor=(0, 0.0), ncol=2, handlelength=1.6)
    fig.tight_layout()
    save(fig, "balls_toy.pdf")


def fig_concept():
    style(9)
    X, y, flip, balls, m = mf.toy()
    single = [i for i, b in enumerate(balls) if b["num"] == 1]
    s_flip = sum(flip[balls[i]["indices"][0]] for i in single)
    s_clean = len(single) - s_flip
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.3))
    lim = (-3.4, 3.4), (-3.0, 3.0)
    for ax in axes:
        frame(ax, lim)
    ax = axes[0]
    points(ax, X, y, s=12)
    ax.scatter(X[flip, 0], X[flip, 1], s=70, facecolor="none", edgecolor=K, linewidth=0.9, zorder=3)
    ax.set_title("(a) Training data, 15% of labels flipped", loc="left")
    ax = axes[1]
    for b in balls:
        if b["num"] > 1:
            ball(ax, b["center"], b["r"], b["label"], lw=0.7)
        else:
            f = flip[b["indices"][0]]
            if f:
                ax.scatter(*b["center"], marker="x", s=30, color=K, linewidth=1.3, zorder=3)
            else:
                ax.scatter(*b["center"], marker="D", s=16, facecolor="white", edgecolor=K, linewidth=0.9, zorder=3)
    ax.set_title("(b) GBLSTSVM: single-point balls deleted", loc="left")
    ax = axes[2]
    for i, b in enumerate(balls):
        if b["num"] > 1:
            ax.add_patch(Circle(b["center"], b["r"], facecolor=(0, 0, 0, 0.04 + 0.35 * m[i]),
                                edgecolor=(0, 0, 0, 0.25 + 0.75 * m[i]), lw=0.4 + 1.2 * m[i],
                                ls="-" if b["label"] == 1 else (0, (3, 1.5))))
        else:
            ax.scatter(*b["center"], s=22, marker="o" if b["label"] == 1 else "^",
                       facecolor=(0, 0, 0, max(0.08, m[i])), edgecolor=(0, 0, 0, max(0.3, m[i])), linewidth=0.7, zorder=3)
    ax.set_title("(c) RF-GBLSTSVM: every ball kept and weighted", loc="left")
    handles = (
        [Line2D([], [], marker="o", ls="", color="0.15", label="class +1"),
         Line2D([], [], marker="^", ls="", mfc="white", mec=K, label="class −1"),
         Line2D([], [], marker="o", ls="", mfc="none", mec=K, ms=9, label="flipped label")],
        [Patch(facecolor=(0, 0, 0, 0.18), edgecolor=K, label="kept ball, class +1"),
         Patch(facecolor="white", edgecolor=K, hatch="////", ls="--", label="kept ball, class −1"),
         Line2D([], [], marker="x", ls="", color=K, mew=1.3, label=f"deleted, wrong label ({s_flip})"),
         Line2D([], [], marker="D", ls="", mfc="white", mec=K, label=f"deleted, correct label ({s_clean})")],
        [Line2D([], [], marker="o", ls="", color=K, label="dark = weight near 1"),
         Line2D([], [], marker="o", ls="", color="0.85", mec="0.6", label="light = weight near 0"),
         Line2D([], [], color=K, label="solid edge / circle = class +1"),
         Line2D([], [], color=K, ls=(0, (3, 1.5)), label="dashed edge / triangle = class −1")],
    )
    for ax, h in zip(axes, handles):
        ax.legend(handles=h, frameon=False, loc="upper left", bbox_to_anchor=(0, 0.02), handletextpad=0.4, handlelength=1.6)
    fig.tight_layout(w_pad=0.6)
    save(fig, "concept.pdf")


def fig_gap():
    style(9.5)
    fig, ax = plt.subplots(figsize=(4.6, 3.3))
    # same class as GB_i: grey fill; other class: hatched
    balls = [(0.0, 0.0, 0.55, 1, "$GB_i$"), (-1.75, 0.9, 1.05, 1, "$GB_1$"), (1.7, 1.0, 0.45, -1, "$GB_2$"),
             (1.55, -1.25, 0.7, -1, "$GB_3$"), (-1.3, -1.45, 0.3, 1, "$GB_4$")]
    for x, yy, r, lab, name in balls:
        ball(ax, (x, yy), r, lab)
        ax.plot(x, yy, ".", color=K, ms=3)
        ax.text(x, yy + 0.12, name, ha="center", fontsize=9, bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    for x, yy, r, _, _ in balls[1:]:
        dd = np.hypot(x, yy)
        ux, uy = x / dd, yy / dd
        ax.plot([ux * 0.55, x - ux * r], [uy * 0.55, yy - uy * r], color=K, lw=2.2)
        ax.plot([0, x], [0, yy], color=K, lw=0.6, ls=":")
    ax.text(-0.95, 0.15, "$g_{i1}$", fontsize=9)
    ax.text(0.75, 0.75, "$g_{i2}$", fontsize=9)
    ax.legend(handles=[Patch(facecolor=(0, 0, 0, 0.18), edgecolor=K, label="same class as $GB_i$"),
                       Patch(facecolor="white", edgecolor=K, hatch="////", ls="--", label="other class"),
                       Line2D([], [], color=K, lw=2.2, label="surface gap"),
                       Line2D([], [], color=K, lw=0.6, ls=":", label="centre distance")],
              frameon=False, loc="lower left", bbox_to_anchor=(-0.02, -0.12), fontsize=7.5, ncol=2, handlelength=1.6)
    ax.set_xlim(-3.0, 2.5); ax.set_ylim(-2.3, 2.2)
    ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    save(fig, "gap.pdf")


# ---------------------------------------------------------------- curves
MAIN = ["SVM", "TSVM", "GBSVM", "LSTSVM", "GBLSTSVM", "LS-GBLSTSVM", OURS]


def fig_noise_curves(rows, fname, panels):
    style(9)
    fig, axes = plt.subplots(1, len(panels), figsize=(4.3 * len(panels), 3.5))
    for ax, (prot, metric, title) in zip(np.atleast_1d(axes), panels):
        noises = sorted({float(r["noise"]) for r in rows if r["protocol"] == prot})
        for mdl in MAIN:
            yv = [float(next(r for r in rows if r["protocol"] == prot and r["metric"] == metric and float(r["noise"]) == n
                             and r["model"] == mdl)["mean"]) for n in noises]
            line(ax, [100 * n for n in noises], yv, mdl, ours=mdl == OURS)
        ax.set_title(title, fontsize=9.5, loc="left")
        ax.set_xlabel("Label noise (%)")
        ax.set_ylabel("Average ACC (%)" if metric == "accuracy" else "Average BACC (%)")
        ax.set_xticks([100 * n for n in noises])
        clean(ax, "both")
    handles, labels = np.atleast_1d(axes)[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.12),
               handlelength=3.0, fontsize=8)
    fig.tight_layout()
    save(fig, fname)


def fig_ndc_time():
    style(9)
    data = {}
    for f in (ROOT / "results" / "ndc").glob("*.json"):
        r = json.loads(f.read_text())
        data[(r["dataset"].split("-")[1], float(r["noise"]))] = r
    sizes = ["10k", "50k", "100k", "300k", "500k", "1m"]
    n = {"10k": 1e4, "50k": 5e4, "100k": 1e5, "300k": 3e5, "500k": 5e5, "1m": 1e6}
    models = ["SVM", "TSVM", "GBSVM", "LSTSVM", "GBLSTSVM", "LS-GBLSTSVM", "RF-GBLSTSVM"]
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.5), sharey=True)
    for ax, nz in zip(axes, (0.0, 0.2)):
        for mdl in models:
            pts = [(n[s], data[(s, nz)]["cv"][mdl]["train_sec"]) for s in sizes
                   if (s, nz) in data and data[(s, nz)].get("cv", {}).get(mdl, {}).get("status") == "ok"]
            if pts:
                line(ax, *zip(*pts), mdl, ours=mdl == "RF-GBLSTSVM")
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xlabel("dataset size (samples)")
        ax.set_title(f"{round(nz * 100)}% label noise", fontsize=9.5, loc="left")
        clean(ax, "both")
        ax.grid(which="minor", color="0.93", linewidth=0.4)
    axes[0].set_ylabel("training time (s)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.12),
               handlelength=3.0, fontsize=8)
    fig.tight_layout()
    save(fig, "ndc_time.pdf")


def fig_sensitivity():
    style(9)
    rows = mf.read(ROOT / "results" / "sensitivity" / "summary.csv")
    ks = sorted({int(r["k"]) for r in rows})
    gs = sorted({float(r["gamma"]) for r in rows})
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.2))
    for ax, nz in zip(axes, (0.0, 0.2)):
        M = np.array([[float(next(r for r in rows if float(r["noise"]) == nz and int(r["k"]) == k and float(r["gamma"]) == g)["balanced_accuracy"])
                       for g in gs] for k in ks])
        # light grey (low) to mid grey (high), so the black numbers stay readable
        im = ax.imshow(M, cmap="Greys", vmin=M.min() - 0.4 * (M.max() - M.min()), vmax=M.max() + 0.9 * (M.max() - M.min()), aspect="auto")
        best = np.unravel_index(M.argmax(), M.shape)
        for i in range(len(ks)):
            for j in range(len(gs)):
                ax.text(j, i, f"{M[i, j]:.1f}", ha="center", va="center", fontsize=8,
                        fontweight="bold" if (i, j) == best else "normal")
        ax.set_xticks(range(len(gs)), [f"{g:g}" for g in gs])
        ax.set_yticks(range(len(ks)), ks)
        ax.set_xlabel(r"sharpness $\gamma$")
        ax.set_ylabel("neighbours $k$")
        ax.set_title(f"{round(nz * 100)}% label noise (BACC, %; best in bold)", fontsize=9.5)
        fig.colorbar(im, ax=ax, fraction=0.046)
    fig.tight_layout()
    save(fig, "sensitivity.pdf")


def fig_rankflip():
    style(9)
    ar = mf.avg_ranks(MAIN)
    rk = {(p, mdl): float(np.mean([v for (p_, _, m_), v in ar.items() if p_ == p and m_ == mdl])) for p in ("oracle", "cv") for mdl in MAIN}

    def dodge(vals, gap):
        order = sorted(vals, key=lambda k_: vals[k_])
        pos, last = {}, -1e9
        for k_ in order:
            pos[k_] = max(vals[k_], last + gap)
            last = pos[k_]
        return pos
    la = dodge({m_: rk["oracle", m_] for m_ in MAIN}, 0.3)
    lb = dodge({m_: rk["cv", m_] for m_ in MAIN}, 0.3)
    fig, ax = plt.subplots(figsize=(5.8, 3.9))
    for mdl in MAIN:
        a, b = rk["oracle", mdl], rk["cv", mdl]
        st = STYLE[mdl]
        ours = mdl == OURS
        ax.plot([0, 1], [a, b], color=st["color"], ls=st["ls"], lw=2.4 if ours else 1.2, marker=st["marker"],
                mfc=st["mfc"], mec=st["color"], ms=6 if ours else 5, mew=1.0)
        name = "RF-GBLSTSVM" if ours else mdl
        fw = "bold" if ours else "normal"
        ax.text(-0.06, la[mdl], f"{name}  {a:.1f}", ha="right", va="center", fontsize=8.5, fontweight=fw)
        ax.text(1.06, lb[mdl], f"{b:.1f}  {name}", ha="left", va="center", fontsize=8.5, fontweight=fw)
    ax.set_xlim(-0.95, 1.95)
    lo = min(min(la.values()), min(lb.values())) - 0.25
    hi = max(max(la.values()), max(lb.values())) + 0.3
    ax.set_ylim(hi, lo)
    ax.set_xticks([0, 1], ["tuned on test set\n(as in GB papers)", "tuned by 5-fold CV\n(honest)"])
    ax.set_yticks([])
    ax.set_ylabel("average rank (1 = best)")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    fig.tight_layout()
    save(fig, "rankflip.pdf")


def main():
    OUT.mkdir(exist_ok=True)
    fig_balls_toy()
    fig_concept()
    fig_deletion()
    fig_detection()
    fig_gap()
    lin = mf.read(ROOT / "results" / "paper_tables" / "summary.csv")
    ker = mf.read(ROOT / "results" / "paper_tables_kernel" / "summary.csv")
    fig_noise_curves(lin, "noise_linear.pdf", (("oracle", "accuracy", "(a) Test-set tuning"), ("cv", "accuracy", "(b) Cross-validated tuning")))
    fig_noise_curves(ker, "noise_kernel.pdf", (("oracle", "accuracy", "(a) Test-set tuning"), ("cv", "balanced_accuracy", "(b) Cross-validated tuning")))
    fig_ndc_time()
    fig_sensitivity()
    fig_rankflip()
    print("wrote", sorted(p.name for p in OUT.glob("*.pdf")))


if __name__ == "__main__":
    main()
