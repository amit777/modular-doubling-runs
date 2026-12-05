"""Draw the held-out run histograms and the matched-schedule forecast errors."""

import json
from pathlib import Path

import matplotlib.pyplot as plt


root = Path(__file__).resolve().parents[1]
data = json.loads((root / "results/top-bucket.json").read_text())
fig, (left, right) = plt.subplots(1, 2, figsize=(11.8, 4.6), layout="constrained")
for ax in (left, right):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#dce2e3", linewidth=.7)
    ax.set_axisbelow(True)

cycles = sorted(data["16"]["test_census"], key=lambda s: s["period"])
for row, marker, color in ((cycles[0], "o", "#076c67"), (cycles[-1], "x", "#a44923")):
    points = sorted((int(length), count/row["period"]) for length, count in row["histogram"].items())
    xs, ys = zip(*points)
    left.scatter(xs, ys, marker=marker, s=40, color=color,
                 label=f'N = {row["modulus"]:,}   ·   period {row["period"]:,}')
left.set_yscale("log")
left.set_xticks([1, 4, 8, 12, 16])
left.set_xlabel("Length of a maximal increasing run")
left.set_ylabel("Probability per exponent (log scale)")
left.set_title("Complete cycles of two 16-bit numbers", loc="left", weight="bold")
left.legend(frameon=False, fontsize=9)

budgets = list(data["24"]["budgets"])
for name, label, color, marker in (
    ("smooth", "Geometric extrapolation", "#a44923", "s"),
    ("trained_shape", "Learned histogram shape", "#076c67", "o"),
    ("prior", "Training family alone", "#615589", "D"),
):
    errors = [data["24"]["budgets"][s]["common"]["metrics"][name]["median_fold"] for s in budgets]
    right.plot(range(len(budgets)), errors, color=color, marker=marker, label=label)
right.set_xticks(range(len(budgets)), [format(int(s), ",") for s in budgets])
right.set_ylim(1, 11.5)
right.set_yticks([1, 3, 5, 7, 9, 11])
right.set_xlabel("Scout samples per search")
right.set_ylabel("Median fold error (1 = exact)")
right.set_title("Same 484 searches at every budget · 24 bits", loc="left", weight="bold")
right.legend(frameon=False, fontsize=9, loc="center right")
fig.savefig(root / "diagrams/top-bucket-forecasts.png", dpi=160, facecolor="white")
