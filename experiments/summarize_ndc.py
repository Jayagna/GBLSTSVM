"""
NDC table and figure for the paper from results/ndc (written by run_ndc.py).
Writes results/ndc/summary.csv, reports/paper/tables/ndc.tex and reports/paper/figures/ndc_time.pdf.
With --kernel: results/ndc_kernel -> tables/ndc_kernel.tex and figures/ndc_kernel_time.pdf.
"""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results" / "ndc"
KERNEL = False
MODELS = ["SVM", "TSVM", "GBSVM", "LSTSVM", "GBLSTSVM", "LS-GBLSTSVM", "RF-GBLSTSVM"]
SIZES = ["10k", "50k", "100k", "300k", "500k", "1m"]


def load():
    out = {}
    for f in RES.glob("*.json"):
        r = json.loads(f.read_text())
        out[(r["dataset"].split("-")[1], float(r["noise"]))] = r
    return out


def cell(v):
    if v is None:
        return "--", "--"
    st = v.get("status", "")
    if st == "ok":
        t = v["train_sec"]
        return f"{v['accuracy']:.2f}", (f"{t:.1f}" if t < 100 else f"{t:,.0f}")
    if st.startswith("not run"):
        return "a", ""
    if st == "timeout":
        return "b", ""
    if st.startswith("not tuned"):
        return "d", ""
    return "c", ""


CAP_LIN = r"NDC datasets (32 features, 70\% of the samples for training), linear kernel: test ACC (\%, upper line) and training time in seconds (lower line, one CPU thread; for granular-ball models it includes ball generation and, for RF-GBLSTSVM, the membership). Settings chosen by five-fold CV on a random subsample of 10{,}000 training samples. a: not run, the solver needs the $n\times n$ kernel or dual matrix. b: did not finish within one hour."
CAP_KER = r"NDC datasets, Gaussian kernel: test ACC (\%, upper line) and training time in seconds (lower line, one CPU thread; it includes the kernel features, ball generation and, for RF-GBLSTSVM, the membership). Every model uses the same reduced kernel: 500 anchor points drawn at random from the training samples, the same anchors and kernel features for every model; SVM is a linear SVM on these features. Settings, including the kernel width, chosen by five-fold CV on a random subsample of 10{,}000 training samples. a: not run, the solver needs the $n\times n$ kernel or dual matrix. d: not tuned, the cone program of GBSVM with 500 kernel features did not finish its grid search in two hours."


def main():
    global RES, KERNEL
    ap = argparse.ArgumentParser()
    ap.add_argument("--kernel", action="store_true")
    ap.add_argument("--csv-only", action="store_true", help="write summary.csv only, leave the paper's table and figure")
    args = ap.parse_args()
    KERNEL = args.kernel
    if KERNEL:
        RES = ROOT / "results" / "ndc_kernel"
    data = load()
    rows = []
    for (size, nz), r in sorted(data.items(), key=lambda x: (SIZES.index(x[0][0]), x[0][1])):
        for proto in ("fixed", "cv"):
            for m in MODELS + (["SVM-RK"] if KERNEL else []):  # SVM-RK: linear SVM on the reduced-kernel features
                v = r.get(proto, {}).get(m, {})
                rows.append({"size": size, "noise": nz, "protocol": proto, "model": m, "status": v.get("status"),
                             "accuracy": v.get("accuracy"), "balanced_accuracy": v.get("balanced_accuracy"),
                             "train_sec": v.get("train_sec"), "balls": v.get("balls"),
                             "membership_sec": v.get("membership_sec"), "tuning_sec": v.get("tuning_sec")})
    with open(RES / "summary.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    if args.csv_only:
        print("wrote", RES / "summary.csv")
        return
    # with the kernel, the table's SVM is SVM-RK (same reduced-kernel features as every other model)
    TAB = [("SVM-RK" if KERNEL and m == "SVM" else m) for m in MODELS]
    # LaTeX: one block per (protocol); rows = size x noise, two lines (ACC, time)
    name = {m: (r"\textbf{RF-GBLSTSVM}" if m == "RF-GBLSTSVM" else "SVM" if m == "SVM-RK" else m) for m in TAB}
    L = [r"\begin{table}[!t]", r"\centering",
         r"\caption{" + (CAP_KER if KERNEL else CAP_LIN) + "}",
         r"\label{tab:ndc" + ("kernel" if KERNEL else "") + "}", r"\resizebox{\textwidth}{!}{%", r"\begin{tabular}{ll" + "c" * len(MODELS) + "}", r"\toprule",
         "Dataset & Noise & " + " & ".join(name[m] for m in TAB) + r" \\", r"\midrule"]
    for size in SIZES:
        for nz in (0.0, 0.2):
            r = data.get((size, nz))
            if r is None:
                continue
            cells = [cell(r.get("cv", {}).get(m)) for m in TAB]
            ok = [float(c[0]) for c in cells if c[0][0].isdigit()]
            best = max(ok) if ok else None
            accs = [(rf"\textbf{{{a}}}" if a[0].isdigit() and float(a) == best else a) for a, _ in cells]
            L.append(f"NDC-{size} & {round(nz * 100)}\\% & " + " & ".join(accs) + r" \\")
            L.append(" & & " + " & ".join(t for _, t in cells) + r" \\[2pt]")
    L += [r"\bottomrule", r"\end{tabular}}", r"\end{table}"]
    (ROOT / "reports" / "paper" / "tables" / ("ndc_kernel.tex" if KERNEL else "ndc.tex")).write_text("\n".join(L) + "\n")
    # figure: training time vs size, both noise levels, cv protocol
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.3), sharey=True)
    colours = {"SVM": "#7f7f7f", "SVM-RK": "#7f7f7f", "GBSVM": "#bcbd22", "LSTSVM": "#1f77b4", "GBLSTSVM": "#ff7f0e",
               "LS-GBLSTSVM": "#d62728", "RF-GBLSTSVM": "#00897b", "TSVM": "#9467bd"}
    n = {"10k": 1e4, "50k": 5e4, "100k": 1e5, "300k": 3e5, "500k": 5e5, "1m": 1e6}
    for ax, nz in zip(axes, (0.0, 0.2)):
        for m in TAB:
            pts = [(n[s], data[(s, nz)]["cv"][m]["train_sec"]) for s in SIZES
                   if (s, nz) in data and data[(s, nz)].get("cv", {}).get(m, {}).get("status") == "ok"]
            if pts:
                ax.plot(*zip(*pts), "o-", ms=3, lw=1.3, label=name[m], color=colours[m])
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("dataset size (samples)")
        ax.set_title(f"{round(nz * 100)}% label noise", fontsize=10)
        ax.grid(alpha=0.3, which="both")
    axes[0].set_ylabel("training time (s)")
    axes[0].legend(fontsize=7, ncol=2)
    fig.tight_layout()
    fig.savefig(ROOT / "reports" / "paper" / "figures" / ("ndc_kernel_time.pdf" if KERNEL else "ndc_time.pdf"))
    print("wrote summary.csv, tables/ndc.tex, figures/ndc_time.pdf")


if __name__ == "__main__":
    main()
