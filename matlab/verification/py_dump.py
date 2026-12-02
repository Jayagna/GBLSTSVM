import sys, numpy as np
code = sys.argv[1]; out = sys.argv[2]; ds = sys.argv[3]
sys.path.insert(0, code); sys.path.insert(0, code + "/experiments")
import gen_ball as GB
from dataset_utils import load_binary_dataset, stratified_train_test_split, standardize_train_test
from noise_models import make_noisy
from fuzzy_membership import compute_membership
from GBLSTSVM import solve_gb_planes, gb_decision_scores
import run_fuzzy_cv as rfc

class FirstKMeans:
    """deterministic Lloyd from the first k distinct rows (mirrors kmeans_simple(...,'first'))"""
    def __init__(self, n_clusters, **kw): self.k = n_clusters
    def fit(self, X):
        _, ia = np.unique(X, axis=0, return_index=True)
        C = X[np.sort(ia)[:self.k]].copy()
        lab = np.full(len(X), -1)
        for _ in range(300):
            d = (X**2).sum(1)[:, None] + (C**2).sum(1)[None, :] - 2 * X @ C.T
            new = np.argmin(np.maximum(d, 0), axis=1)
            if np.array_equal(new, lab): break
            lab = new
            for j in range(self.k):
                if np.any(lab == j): C[j] = X[lab == j].mean(0)
        self.labels_ = lab
        return self
GB.KMeans = FirstKMeans

data, _ = load_binary_dataset(f"{code}/Data/LSTSVM_benchmarks/{ds}.txt")
tr, te = stratified_train_test_split(data, 0.3, 0)
tr, te = standardize_train_test(tr, te)
tr = make_noisy(tr, 0.2, 0)
np.savetxt(f"{out}/train.txt", tr, fmt="%.17g"); np.savetxt(f"{out}/test.txt", te, fmt="%.17g")
for k in (2, 3, 5):
    balls = GB.gen_balls(tr, pur=0.985, delbals=1, k_clusters=k, return_details=True)
    bs = rfc.ball_set_from_balls(balls)
    M = np.column_stack([bs["centers"], bs["radii"], bs["labels"], bs["counts"]])
    np.savetxt(f"{out}/balls_k{k}.txt", M, fmt="%.17g")
# memberships on the k=3 balls
balls = GB.gen_balls(tr, pur=0.985, delbals=1, k_clusters=3, return_details=True)
bs = rfc.ball_set_from_balls(balls)
tests = [("none", None), ("centre", None), ("entropy", 5), ("overlap", 1.0), ("density", 0.5),
         ("agreement", (5, 1.0)), ("agreement", (10, 3.0)), ("boundary", (10, 1.0)), ("shrunk", (5, 4.0)),
         ("gapvote", (5, 1.0)), ("gapvote", (10, 3.0)), ("relative", (3, 1.0))]
cols = [compute_membership(n, bs["centers"], bs["radii"], bs["labels"], bs["counts"], p) for n, p in tests]
np.savetxt(f"{out}/memb.txt", np.column_stack(cols), fmt="%.17g")
# planes / scores
memb = compute_membership("gapvote", bs["centers"], bs["radii"], bs["labels"], bs["counts"], (10, 1.0))
sc = []
for solver, c1, c2, c3, imb in [("gb", 0.1, 10, None, False), ("gb", 1, 1, None, True), ("ls", 10, 10, 0.01, True), ("ls", 0.01, 0.01, 100, False)]:
    w = memb if solver == "ls" else np.ones(len(memb))
    if solver == "gb":
        planes = rfc.fit_planes(bs, w, c1, c2, imb)
    else:
        pos = bs["labels"] == 1; neg = ~pos
        wp = np.full(pos.sum(), rfc.np.sum(bs["counts"][neg]) / bs["counts"][pos].sum() if imb else 1.0); wn = np.ones(neg.sum())
        planes = solve_gb_planes(bs["centers"][pos], bs["radii"][pos], bs["centers"][neg], bs["radii"][neg], c1, c1, wp, wp*w[pos], wn, wn*w[neg], reg_term=c3/c1)
    sc.append(gb_decision_scores(te[:, :-1], *planes))
# kernel LS on kmap'd balls
import run_baselines as rb
bk, (Xk,) = rb.kmap(bs, [te[:, :-1]], 1.0 / (tr.shape[1]-1))
pos = bk["labels"] == 1; neg = ~pos
wp = np.ones(pos.sum()); wn = np.ones(neg.sum())
planes = solve_gb_planes(bk["centers"][pos], bk["radii"][pos], bk["centers"][neg], bk["radii"][neg], 1, 1, wp, wp*memb[pos], wn, wn*memb[neg], reg_term=1.0)
sc.append(gb_decision_scores(Xk, *planes))
np.savetxt(f"{out}/scores.txt", np.column_stack(sc), fmt="%.17g")
print("ok", tr.shape, te.shape, len(bs["radii"]))
