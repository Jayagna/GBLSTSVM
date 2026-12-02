# Python side of the exact check: given split, folds, deterministic k-means; dump every config's CV and test score
import sys, json, numpy as np
code, out, ds, noise = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
sys.path.insert(0, code); sys.path.insert(0, code + "/experiments")
import gen_ball as GB
sys.path.insert(0, out + "/..")
from py_dump_lib import FirstKMeans
GB.KMeans = FirstKMeans
import run_fuzzy_cv as rfc
rfc.gen_balls = GB.gen_balls
import run_baselines as rb
from dataset_utils import load_binary_dataset, stratified_train_test_split, standardize_train_test
from noise_models import make_noisy
from sklearn.model_selection import StratifiedKFold
data, _ = load_binary_dataset(f"{code}/Data/LSTSVM_benchmarks/{ds}.txt")
tr, te = stratified_train_test_split(data, 0.3, 0)
tr, te = standardize_train_test(tr, te)
tr = make_noisy(tr, noise, 0)
fold = np.zeros(len(tr), int)
for f, (_, va) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(tr[:, :-1], tr[:, -1])):
    fold[va] = f + 1
np.savetxt(f"{out}/train.txt", tr, fmt="%.17g"); np.savetxt(f"{out}/test.txt", te, fmt="%.17g"); np.savetxt(f"{out}/fold.txt", fold, fmt="%d")
methods = ["LS-keep+gapvote", "T7-agree", "LS-GBLSTSVM", "GBLSTSVM", "LSTSVM"]
kv = [2, 3, 4, 5, 6]
cv = {m: {} for m in methods}
for f in range(1, 6):
    trf, va = tr[fold != f], tr[fold == f]
    for m, scores in rb.all_scores(trf, kv, [va[:, :-1]], methods).items():
        for cfg, (s,) in scores.items():
            cv[m].setdefault(cfg, []).append(rb.ba_acc(va[:, -1], s)[0])
rows = []
for m, scores in rb.all_scores(tr, kv, [te[:, :-1]], methods).items():
    for cfg, (s,) in scores.items():
        ba, acc = rb.ba_acc(te[:, -1], s)
        p = cfg[4] if len(cfg) > 4 else (None, None)
        p = p if p is not None else (None, None)
        rows.append([m, cfg[0], int(cfg[1]), cfg[2], cfg[3], p[0], p[1], 100 * np.sum(cv[m].get(cfg, [])) / 5, 100 * acc, 100 * ba])
json.dump(rows, open(f"{out}/py_configs.json", "w"))
print(ds, noise, len(rows), "configs")
