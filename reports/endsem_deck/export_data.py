"""Numbers for the end-semester deck's native charts, from the same result files as the report and poster."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "compre_report"))
import make_figs as mf  # noqa: E402

d, probe = mf.diag_data()
out = {
    "deletion": {k: [round(100 * t, 1) for t in d[k]] for k in ("deleted_flipped", "deleted_clean", "deleted_clean_minority")},
    "detection": {"entropy": d["auc_T2"], "centre": d["auc_T1"], "naf": probe["auc_T7"], "rf": probe["auc_gapvote"]},
}
rows = mf.read(mf.ROOT / "results" / "paper_tables" / "summary.csv")
acc = {}
for prot in ("oracle", "cv"):
    for metric in ("accuracy", "balanced_accuracy"):
        t = {}
        for r in rows:
            if r["protocol"] == prot and r["metric"] == metric:
                t.setdefault(r["model"], {})[float(r["noise"])] = round(float(r["mean"]), 2)
        acc[f"{prot}_{metric}"] = {m: [v[n] for n in sorted(v)] for m, v in t.items()}
out["acc"] = acc
out["noise"] = [0, 5, 10, 15, 20, 30]
ar = mf.avg_ranks(mf.MODELS8)
out["rank8"] = {f"{p}|{m}": round(sum(v for (p_, _, m_), v in ar.items() if p_ == p and m_ == m)
                                  / sum(1 for (p_, _, m_) in ar if p_ == p and m_ == m), 2)
                for p in ("oracle", "cv") for m in mf.MODELS8}
json.dump(out, open(HERE / "deck_data.json", "w"), indent=1)
print(json.dumps(out["deletion"]), json.dumps(out["detection"]))
print(out["rank8"])
