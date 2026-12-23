"""Draw Figures 1 and 2 of the paper from the aggregate results."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent

# Figure 2: composite AUROC at every event mix
c = list(csv.DictReader(open(ROOT / "results/main/rq1_standardised_curve.csv", encoding="utf-8-sig")))
g = lambda k: [float(x[k]) for x in c]
plt.rcParams.update({"font.family": "Arial", "font.size": 10})
fig, ax = plt.subplots(figsize=(6.5, 4.2))
for k, lab, col, w, y in (("MIMIC", "MIMIC-IV", "#1b6ca8", .838, .689), ("BCN", "Barcelona", "#c8553d", .120, .741)):
    ax.plot(g("icu_share"), g(f"{k}_auc"), color=col, lw=2)
    ax.fill_between(g("icu_share"), g(f"{k}_lo"), g(f"{k}_hi"), color=col, alpha=.15, lw=0)
    ax.plot(w, y, "o", color=col, ms=8)
    ax.annotate(f"{lab}, observed mix\n{y:.3f}", (w, y), xytext=((.84, .715) if k == "MIMIC" else (.17, .63)), ha="center", color=col, **({} if k == "MIMIC" else dict(arrowprops=dict(arrowstyle="-", color=col, lw=.8, shrinkB=5))))
ax.set(xlabel="Share of events that are ICU transfers", ylabel="Composite AUROC", xlim=(-.02, 1.02), ylim=(.5, .9))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(ROOT / "figures/figure2.png", dpi=300); plt.close(fig)

# Figure 1: flow of ward stays (counts from results/main/check_cohorts.csv, the run log and the dataset pages)
fig, ax = plt.subplots(figsize=(7, 6.6)); ax.set(xlim=(-5, 100), ylim=(0, 100)); ax.axis("off")


def box(x, y, w, h, t, bold=False, fc="white"):
    ax.add_patch(plt.Rectangle((x, y), w, h, fc=fc, ec="#333333", lw=1))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8, weight="bold" if bold else "normal", linespacing=1.35)


def arrow(x0, y0, x1, y1):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1, shrinkA=0, shrinkB=0))


for x, head in ((1, "Barcelona, 2022"), (52, "MIMIC-IV v3.1, 2008 to 2022")):
    box(x, 93, 47, 6, head, True, "#eeeeee")
box(1, 78, 47, 10, "22,146 ward stays\n17,457 patients"); box(52, 78, 47, 10, "546,028 hospital admissions")
box(5, 55, 43, 17, "390 stays left out:\n72 death date differed from end of stay\n318 invalid times, or ended before\nthe first landmark at 8 h")
box(56, 55, 43, 17, "Left out:\nno stay on a general ward\n41 ward stays with invalid times\nstays ending before the first landmark")
box(1, 35, 47, 14, "21,756 stays, 17,215 patients\n513,649 landmarks\n102 ICU transfers, 677 deaths", False, "#f7ebe8")
box(52, 35, 47, 14, "448,317 stays, 175,425 patients\n5,683,252 landmarks\n20,807 ICU transfers, 3,903 deaths", False, "#e8f0f6")
box(52, 13, 47, 14, "Laboratory model developed here\nand cross-validated\n(RQ1, RQ3)")
box(1, 13, 47, 14, "MIMIC-IV laboratory model\napplied unchanged\n(RQ1, RQ3)")
box(1, 0.5, 47, 8.5, "Vital sign in previous 24 h: 21,714 stays\nvital-sign and laboratory models (RQ2, RQ3)")
for x in (3, 54):
    arrow(x, 78, x, 49); ax.plot([x, x + 2], [63.5, 63.5], color="#333333", lw=1); arrow(x, 35, x, 27)
arrow(52, 20, 48, 20)
ax.plot([1, -3, -3], [42, 42, 4.75], color="#333333", lw=1); arrow(-3, 4.75, 1, 4.75)
fig.savefig(ROOT / "figures/figure1.png", dpi=300, bbox_inches="tight"); plt.close(fig)
