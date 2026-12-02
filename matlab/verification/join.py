import json, glob, math
name = {'LS-keep+gapvote': 'RF-GBLSTSVM', 'T7-agree': 'NAF-GBLSTSVM'}
def key(m, k, imb, a, b, kn, g):
    f = lambda x: None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), 9)
    return (m, int(k), int(imb), f(a), f(b), f(kn), f(g))
tot = {}
for d in sorted(glob.glob('ex/*')):
    py = {}
    for m, k, imb, a, b, kn, g, cv, acc, ba in json.load(open(d + '/py_configs.json')):
        py[key(name.get(m, m), k, imb, a, b, kn, g)] = (cv, acc, ba)
    mat = {}
    for l in open(d + '/mat_configs.txt'):
        p = l.split('\t'); m = p[0]; v = list(map(float, p[1:]))
        b = v[4] if m in ('RF-GBLSTSVM', 'LS-GBLSTSVM') else v[3]
        mat[key(m, v[0], v[1], v[2], b, v[5], v[6])] = tuple(v[7:10])
    res = {}
    for k, (cv, acc, ba) in py.items():
        m = k[0]; r = res.setdefault(m, [0, 0, 0, 0.0, [], []])
        if k not in mat: r[2] += 1; continue
        mc, macc, mba = mat[k]
        if math.isnan(mc) and cv == 0: mc = 0
        r[0] += 1
        diff = max(abs(cv - mc), abs(acc - macc), abs(ba - mba))
        r[3] = max(r[3], diff); r[1] += diff < 1e-6
    # selected config under both: best cv; compare chosen test acc & oracle
    for m in res:
        pk = [k for k in py if k[0] == m]; mk = [k for k in mat if k[0] == m]
        bp = max(py[k][0] for k in pk); bm = max((0 if math.isnan(mat[k][0]) else mat[k][0]) for k in mk)
        tied_p = sorted({round(py[k][1], 4) for k in pk if py[k][0] > bp - 1e-9})
        mat_best = next(k for k in sorted(mk, key=lambda k: 0) if (0 if math.isnan(mat[k][0]) else mat[k][0]) > bm - 1e-9)
        res[m][4] = (round(bp, 3), round(bm, 3)); res[m][5] = (round(max(py[k][1] for k in pk), 3), round(max(mat[k][1] for k in mk if not math.isnan(mat[k][1])), 3))
    print(d)
    for m, r in res.items():
        print(f"  {m:13} configs compared {r[0]:5}, identical {r[1]:5}, python-only {r[2]:3}, max diff {r[3]:.2g} | best CV py/mat {r[4]} | oracle acc py/mat {r[5]}")
