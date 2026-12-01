"""Deck-sized figures for the end-semester presentation.

Run from the repo root: python3 reports/endsem_deck/make_deck_figs.py
Writes reports/endsem_deck/figs/sensitivity_deck.png (larger fonts than the paper figure).
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    rows = list(csv.DictReader(open(ROOT / "results" / "sensitivity" / "summary.csv")))
    ks = sorted({int(r["k"]) for r in rows})
    gs = sorted({float(r["gamma"]) for r in rows})
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.6))
    for ax, nz in zip(axes, (0.0, 0.2)):
        M = np.array([[float(next(r for r in rows if float(r["noise"]) == nz and int(r["k"]) == k
                                  and float(r["gamma"]) == g)["balanced_accuracy"]) for g in gs] for k in ks])
        lo, hi = M.min() - 1.0, M.max() + 1.5
        ax.imshow(M, cmap="YlGn", vmin=lo, vmax=hi, aspect="auto")
        for i in range(len(ks)):
            for j in range(len(gs)):
                best = M[i, j] == M.max()
                ax.text(j, i, f"{M[i, j]:.1f}", ha="center", va="center", fontsize=11,
                        fontweight="bold" if best else "normal",
                        color="white" if (M[i, j] - lo) / (hi - lo) > 0.62 else "#0E3B43")
        ax.set_xticks(range(len(gs)), [f"{g:g}" for g in gs])
        ax.set_yticks(range(len(ks)), ks)
        ax.set_xlabel("sharpness γ")
        ax.set_ylabel("neighbours k")
        ax.set_title(f"{round(nz * 100)}% label noise (BACC, %)", fontsize=12)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(length=0)
    fig.tight_layout()
    out = HERE / "figs" / "sensitivity_deck.png"
    fig.savefig(out, dpi=220)
    print("wrote", out)


if __name__ == "__main__":
    main()
