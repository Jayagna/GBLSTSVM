"""Figures for the compre report (PDF) and the A0 poster (PNG, large fonts).
Run: python3 reports/compre_report/make_figs.py   (needs results/ of the repo)."""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from gen_ball import gen_balls  # noqa: E402
from fuzzy_membership import membership_gapvote  # noqa: E402

RF, POSTER = HERE / "figures", HERE / "poster_figs"
RF.mkdir(exist_ok=True)
POSTER.mkdir(exist_ok=True)

# palette shared with the poster (pptx) theme
DARK, TEAL, ROSE, BLUE, AMBER = "#0E3B43", "#00897B", "#C8435A", "#3A6EA5", "#E08E2B"
INK, MUTED, GRID = "#1F2A30", "#5B6770", "#D9DEE1"
PURPLE = "#7B4FA0"
OURS = "LS-keep+gapvote"          # RF-GBLSTSVM (paper 1)
NAF = "T7-agree"                  # NAF-GBLSTSVM = keep + neighbour count T7 (paper 2)
MODELS = ["SVM", "TSVM", "GBSVM", "LSTSVM", "GBLSTSVM", "LS-GBLSTSVM", OURS]
MODELS8 = MODELS[:-1] + [NAF, OURS]   # poster: both proposed models
PROPOSED = (OURS, NAF)
LABEL = {m: m for m in MODELS} | {OURS: "RF-GBLSTSVM (ours)", NAF: "NAF-GBLSTSVM (ours)"}
MCOL = {"SVM": "#7A7A7A", "TSVM": "#A47551", "GBSVM": "#B9B23A", "LSTSVM": BLUE, "GBLSTSVM": ROSE,
        "LS-GBLSTSVM": AMBER, OURS: TEAL, NAF: PURPLE}


def style(base):
    plt.rcParams.update({
        "font.family": "Carlito", "font.size": base, "text.color": INK, "axes.labelcolor": INK,
        "xtick.color": INK, "ytick.color": INK, "axes.edgecolor": "#9AA5AB", "axes.linewidth": 0.8,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.dpi": 220,
        "axes.titlesize": base * 1.1, "axes.titleweight": "bold", "legend.fontsize": base * 0.85,
    })


def clean(ax, grid="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid:
        ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def read(p):
    with open(p) as fh:
        return list(csv.DictReader(fh))


# ----------------------------------------------------------------- concept figure (toy data)
def toy():
    rng = np.random.default_rng(7)
    n1, n2 = 90, 110
    A = rng.normal([-1.0, 0.5], 0.8, (n1, 2))
    B = rng.normal([1.0, -0.5], 0.8, (n2, 2))
    X = np.vstack([A, B])
    y_true = np.r_[np.ones(n1), -np.ones(n2)]
    y = y_true.copy()
    flip = np.zeros(len(y), bool)
    for c in (1, -1):  # 15% of each class flipped
        idx = np.flatnonzero(y_true == c)
        pick = rng.choice(idx, int(round(0.15 * len(idx))), replace=False)
        flip[pick] = True
    y[flip] *= -1
    balls = gen_balls(np.column_stack([X, y]), pur=0.985, delbals=1, k_clusters=2, return_details=True)
    C = np.array([b["center"] for b in balls]); R = np.array([b["r"] for b in balls])
    L = np.array([b["label"] for b in balls]); N = np.array([b["num"] for b in balls])
    m = membership_gapvote(C, R, L, N, (5, 1.0))
    return X, y, flip, balls, m


def fig_concept(base, size, out, ncols=3, titles=("(a) Training data, 15% labels flipped", "(b) GBLSTSVM: single-point balls deleted", "(c) RF-GBLSTSVM: every ball kept and weighted")):
    style(base)
    X, y, flip, balls, m = toy()
    single = [i for i, b in enumerate(balls) if b["num"] == 1]
    s_flip = sum(flip[balls[i]["indices"][0]] for i in single)
    s_clean = len(single) - s_flip
    fig, axes = plt.subplots(1, ncols, figsize=size)
    lim = (-3.4, 3.4), (-3.0, 3.0)
    for ax in axes:
        ax.set_aspect("equal"); ax.set_xlim(*lim[0]); ax.set_ylim(*lim[1])
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
    ms = base * 2.2
    # (a) data
    ax = axes[0]
    for c, col in ((1, BLUE), (-1, AMBER)):
        k = y == c
        ax.scatter(X[k, 0], X[k, 1], s=ms, color=col, edgecolor="white", linewidth=0.4, zorder=2)
    ax.scatter(X[flip, 0], X[flip, 1], s=ms * 3.2, facecolor="none", edgecolor=INK, linewidth=1.1, zorder=3)
    ax.set_title(titles[0], loc="left")
    # (b) GBLSTSVM
    ax = axes[1]
    for i, b in enumerate(balls):
        col = BLUE if b["label"] == 1 else AMBER
        if b["num"] > 1:
            ax.add_patch(Circle(b["center"], b["r"], facecolor=col, alpha=0.22, edgecolor=col, linewidth=1.0))
        else:
            f = flip[b["indices"][0]]
            ax.scatter(*b["center"], marker="x", s=ms * 1.6, color=ROSE if not f else INK, linewidth=1.6, zorder=3)
    ax.set_title(titles[1], loc="left")
    # (c) ours
    ax = axes[2]
    for i, b in enumerate(balls):
        col = BLUE if b["label"] == 1 else AMBER
        if b["num"] > 1:
            ax.add_patch(Circle(b["center"], b["r"], facecolor=col, alpha=0.05 + 0.3 * m[i], edgecolor=col,
                                linewidth=0.4 + 1.4 * m[i]))
        else:
            ax.scatter(*b["center"], s=ms * 1.3, color=col, alpha=max(0.12, m[i]), edgecolor=col, linewidth=0.6, zorder=3)
    ax.set_title(titles[2], loc="left")
    handles_b = [Line2D([], [], marker="x", ls="", color=INK, ms=base * 0.7, mew=1.6, label=f"deleted, wrong label ({s_flip})"),
                 Line2D([], [], marker="x", ls="", color=ROSE, ms=base * 0.7, mew=1.6, label=f"deleted, correct label ({s_clean})")]
    handles_a = [Line2D([], [], marker="o", ls="", color=BLUE, ms=base * 0.5, label="class +1"),
                 Line2D([], [], marker="o", ls="", color=AMBER, ms=base * 0.5, label="class −1"),
                 Line2D([], [], marker="o", ls="", mfc="none", mec=INK, ms=base * 0.8, label="flipped label")]
    handles_c = [Line2D([], [], marker="o", ls="", color=MUTED, alpha=1.0, ms=base * 0.55, label="solid = weight near 1"),
                 Line2D([], [], marker="o", ls="", color=MUTED, alpha=0.2, ms=base * 0.55, label="faint = weight near 0")]
    for ax, h in zip(axes, (handles_a, handles_b, handles_c)):
        ax.legend(handles=h, frameon=False, loc="upper left", bbox_to_anchor=(0, 0.02), ncol=1, handletextpad=0.3)
    fig.tight_layout(w_pad=0.6)
    fig.savefig(out, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    flipped_single = [m[i] for i in single if flip[balls[i]["indices"][0]]]
    clean_single = [m[i] for i in single if not flip[balls[i]["indices"][0]]]
    return dict(balls=len(balls), single=len(single), s_flip=s_flip, s_clean=s_clean,
                m_flip=float(np.mean(flipped_single)), m_clean=float(np.mean(clean_single)), flipped=int(flip.sum()))


# ----------------------------------------------------------------- deletion + detection
def diag_data():
    d = {}
    for line in (ROOT / "results" / "noise_diagnostics" / "summary.md").read_text().splitlines():
        c = [x.strip() for x in line.strip("|").split("|")]
        if len(c) == 4 and c[0] not in ("measure", "---"):
            try:
                d[c[0]] = [float(x) for x in c[1:]]
            except ValueError:
                pass
    probe = {r["measure"]: [float(r["auc10"]), float(r["auc20"]), float(r["auc30"])]
             for r in read(ROOT / "reports" / "post_midsem" / "data" / "new_probe.csv")}
    return d, probe


def fig_deletion(base, size, out):
    style(base)
    d, _ = diag_data()
    x = np.arange(3); w = 0.27
    fig, ax = plt.subplots(figsize=size)
    for i, (k, lab, c) in enumerate((("deleted_flipped", "wrong labels", INK),
                                     ("deleted_clean", "correct labels", ROSE),
                                     ("deleted_clean_minority", "correct, minority class", AMBER))):
        v = [100 * t for t in d[k]]
        bars = ax.bar(x + (i - 1) * w, v, w * 0.92, label=lab, color=c)
        for b_, t in zip(bars, v):
            ax.text(b_.get_x() + b_.get_width() / 2, t + 1.5, f"{t:.0f}", ha="center", va="bottom", fontsize=base * 0.85)
    ax.set_xticks(x, ["10% noise", "20% noise", "30% noise"])
    ax.set_ylabel("% of training points deleted" if base < 20 else "% of points deleted")
    ax.set_ylim(0, 105)
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.13), handlelength=1)
    clean(ax)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


def fig_detection(base, size, out, with_naf=False):
    style(base)
    d, probe = diag_data()
    series = [("auc_T2", "entropy", "#B9B23A", d), ("auc_T1", "centre distance (GBFTSVM)", "#8C979D", d),
              ("auc_gapvote", "radius-aware vote (ours)", TEAL, probe)]
    if with_naf:
        series = series[:2] + [("auc_T7", "neighbour count (NAF, ours)", PURPLE, probe),
                               ("auc_gapvote", "radius-aware vote (RF, ours)", TEAL, probe)]
    x = np.arange(3); w = 0.8 / len(series)
    fig, ax = plt.subplots(figsize=size)
    for i, (k, lab, c, src) in enumerate(series):
        bars = ax.bar(x + (i - (len(series) - 1) / 2) * w, src[k], w * 0.92, label=lab, color=c)
        for b_, t in zip(bars, src[k]):
            ax.text(b_.get_x() + b_.get_width() / 2, t + 0.015, f"{t:.2f}", ha="center", va="bottom",
                    fontsize=base * (0.75 if len(series) == 3 else 0.64))
    ax.axhline(0.5, color=INK, lw=1, ls="--")
    ax.set_xticks(x, ["10% noise", "20% noise", "30% noise"])
    ax.set_ylabel("AUC for spotting wrong labels" if base < 20 else "AUC")
    ax.set_ylim(0, 1.08)
    if with_naf:
        ax.legend(frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0), handlelength=1, columnspacing=1)
    else:
        ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.14), handlelength=1, columnspacing=1)
    clean(ax)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


# ----------------------------------------------------------------- accuracy vs noise
def fig_noise(base, size, out, panels, models=MODELS, legend_out=False):
    style(base)
    rows = read(ROOT / "results" / "paper_tables" / "summary.csv")
    fig, axes = plt.subplots(1, len(panels), figsize=size, squeeze=False)
    for ax, (prot, metric, title) in zip(axes[0], panels):
        noises = sorted({float(r["noise"]) for r in rows if r["protocol"] == prot})
        for mdl in models:
            if mdl == "GBSVM":
                continue
            yv = [float(next(r for r in rows if r["protocol"] == prot and r["metric"] == metric
                             and float(r["noise"]) == n and r["model"] == mdl)["mean"]) for n in noises]
            ours = mdl in PROPOSED
            ax.plot([100 * n for n in noises], yv, marker="o", ms=base * 0.35 if not ours else base * 0.5,
                    lw=base * 0.09 if not ours else base * 0.22, color=MCOL[mdl], label=LABEL[mdl],
                    zorder=3 if ours else 2)
        ax.set_title(title, loc="left")
        ax.set_xlabel("label noise (%)")
        ax.set_ylabel("average accuracy (%)" if metric == "accuracy" else "average balanced accuracy (%)")
        ax.set_xticks([0, 5, 10, 15, 20, 30])
        clean(ax, "both")
    if legend_out:
        axes[0][0].legend(frameon=False, ncol=2, loc="lower left", handlelength=1.2, columnspacing=0.8,
                          fontsize=base * 0.72, borderaxespad=0.2)
    else:
        axes[0][0].legend(frameon=False, ncol=1, loc="lower left")
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


def avg_ranks(models, metric="accuracy"):
    """Average rank (1 = best, ties share the mean rank) among `models`, per protocol and noise level,
    from the per-dataset scores; same rule as experiments/summarize_paper.py."""
    from scipy import stats
    sc = {}
    for r in read(ROOT / "results" / "paper_tables" / "per_dataset.csv"):
        if r["metric"] == metric and r["model"] in models:
            sc[r["protocol"], r["noise"], r["dataset"], r["model"]] = float(r["score"])
    out = {}
    for prot in ("oracle", "cv"):
        for nz in sorted({k[1] for k in sc if k[0] == prot}, key=float):
            ds = sorted({k[2] for k in sc if k[0] == prot and k[1] == nz})
            mat = np.array([[sc[prot, nz, d_, m] for m in models] for d_ in ds])
            rk = np.vstack([stats.rankdata(-np.round(row, 6)) for row in mat]).mean(0)
            for m, v in zip(models, rk):
                out[prot, float(nz), m] = float(v)
    return out


def fig_rankflip(base, size, out, models=MODELS):
    """Average rank (accuracy, mean over the six noise levels) under test-set tuning vs CV tuning."""
    style(base)
    ar = avg_ranks(models)
    rk = {(p, m): float(np.mean([v for (p_, _, m_), v in ar.items() if p_ == p and m_ == m]))
          for p in ("oracle", "cv") for m in models}
    def dodge(vals, gap):
        order = sorted(vals, key=lambda k: vals[k])
        pos, last = {}, -1e9
        for k in order:
            pos[k] = max(vals[k], last + gap)
            last = pos[k]
        return pos
    gap = 0.28 if len(models) <= 7 else 0.33
    la = dodge({m_: rk["oracle", m_] for m_ in models}, gap)
    lb = dodge({m_: rk["cv", m_] for m_ in models}, gap)
    fig, ax = plt.subplots(figsize=size)
    for mdl in models:
        a, b = rk["oracle", mdl], rk["cv", mdl]
        lw = base * 0.22 if mdl in (*PROPOSED, "GBLSTSVM", "SVM", "LSTSVM") else base * 0.08
        ax.plot([0, 1], [a, b], color=MCOL[mdl], lw=lw, marker="o", ms=base * 0.45)
        ax.text(-0.05, la[mdl], f"{LABEL[mdl].replace(' (ours)', '')}  {a:.1f}", ha="right", va="center", fontsize=base * 0.88, color=MCOL[mdl] if mdl != "SVM" else INK)
        ax.text(1.05, lb[mdl], f"{b:.1f}  {LABEL[mdl].replace(' (ours)', '')}", ha="left", va="center", fontsize=base * 0.88, color=MCOL[mdl] if mdl != "SVM" else INK)
    ax.set_xlim(-0.9, 1.9)
    lo = min(min(la.values()), min(lb.values())) - 0.25
    hi = max(max(la.values()), max(lb.values())) + 0.3
    ax.set_ylim(hi, lo)   # inverted: rank 1 at the top, room for the lowest label
    ax.set_xticks([0, 1], ["tuned on test set\n(as in GB papers)", "tuned by 5-fold CV\n(honest)"])
    ax.set_yticks([])
    ax.set_ylabel("average rank (1 = best)")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    return rk


def fig_gap(base, size, out):
    style(base)
    fig, ax = plt.subplots(figsize=size)
    ax.set_aspect("equal")
    balls = [((0, 0), 0.25, AMBER, "ball i (1 point)"), ((2.55, 0.2), 2.05, BLUE, "big ball j"), ((-0.4, -1.25), 0.45, BLUE, "small ball"),
             ((-1.3, 0.9), 0.35, AMBER, "")]
    for c, r, col, lab in balls:
        ax.add_patch(Circle(c, r, facecolor=col, alpha=0.25, edgecolor=col, lw=1.5))
        ax.plot(*c, "o", color=col, ms=base * 0.25)
    ax.annotate("", xy=(0.5, 0.04), xytext=(0.25, 0.0), arrowprops=dict(arrowstyle="<->", color=TEAL, lw=2))
    ax.text(0.38, 0.22, "gap ≈ 0", color=TEAL, ha="center", fontsize=base * 0.85, fontweight="bold")
    ax.plot([0, 2.55], [0, 0.2], ls=":", color=MUTED, lw=1.2)
    ax.text(1.5, -0.25, "centre distance is large", color=MUTED, fontsize=base * 0.75, ha="center")
    ax.text(0, -0.48, "ball i", ha="center", fontsize=base * 0.8)
    ax.text(2.55, 2.4, "large ball j", ha="center", fontsize=base * 0.8)
    ax.set_xlim(-2, 4.8); ax.set_ylim(-2, 2.6)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def qr():
    import qrcode
    img = qrcode.make("https://github.com/Jayagna/GBLSTSVM", box_size=20, border=1)
    img.save(POSTER / "qr_repo.png")


def main():
    info = fig_concept(9, (11.5, 4.3), RF / "concept.pdf")
    fig_concept(25, (21, 8.6), POSTER / "concept.png",
                titles=("(a) Data, 15% labels flipped", "(b) GBLSTSVM deletes", "(c) Ours: keep + weight"))
    qr()
    fig_deletion(10, (5.6, 3.4), RF / "deletion.pdf")
    fig_deletion(25, (10.2, 5.3), POSTER / "deletion.png")
    fig_detection(10, (5.6, 3.4), RF / "detection.pdf")
    fig_detection(25, (10.2, 5.6), POSTER / "detection.png", with_naf=True)
    poster_lines = ["SVM", "LSTSVM", "GBLSTSVM", "LS-GBLSTSVM", NAF, OURS]
    fig_noise(25, (10.2, 5.7), POSTER / "cv_acc.png", [("cv", "accuracy", "")], models=poster_lines, legend_out=True)
    fig_noise(25, (10.2, 7.4), POSTER / "oracle_acc.png", [("oracle", "accuracy", "")], models=poster_lines, legend_out=True)
    rk = fig_rankflip(10, (5.8, 3.8), RF / "rankflip.pdf")
    rk8 = fig_rankflip(25, (10.2, 6.4), POSTER / "rankflip.png", models=MODELS8)
    # 8-model table for the poster (test-set tuning): mean accuracy and mean rank over 0-30% noise
    rows = read(ROOT / "results" / "paper_tables" / "summary.csv")
    print("poster table (oracle acc 0/10/20/30, rank):")
    for m in MODELS8:
        acc = [float(next(r["mean"] for r in rows if r["protocol"] == "oracle" and r["metric"] == "accuracy"
                          and r["model"] == m and float(r["noise"]) == n)) for n in (0, 0.1, 0.2, 0.3)]
        print(f"  {m:16s}", " ".join(f"{a:.1f}" for a in acc), f"{rk8['oracle', m]:.1f}", f"cv rank {rk8['cv', m]:.2f}")
    fig_gap(24, (8.5, 5.6), POSTER / "gap.png")
    print("concept", info)
    print("ranks", {k: round(v, 2) for k, v in rk.items()})


if __name__ == "__main__":
    main()
