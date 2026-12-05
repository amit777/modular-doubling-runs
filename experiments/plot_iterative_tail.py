"""Plot an exact histogram pair and the sequential counts-only forecast errors."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from iterative_tail import probabilities
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter

root = Path(__file__).resolve().parents[1]
data = json.loads((root / "results/iterative-tail.json").read_text())
fig, (left, right) = plt.subplots(1, 2, figsize=(12.3, 4.6), layout="constrained")
for ax in (left, right):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#dae1e4", linewidth=0.7)
    ax.set_axisbelow(True)

left.axvspan(0.5, 9.5, color="#f2f4f5", zorder=0)
for n, marker, color in ((951877, "o", "#00796c"), (642989, "x", "#a24722")):
    rates = probabilities(n)
    xs = [j for j in range(1, len(rates)) if rates[j]]
    left.scatter(
        xs, [rates[j] for j in xs], marker=marker, color=color, s=42, label=f"N = {n:,}", zorder=3
    )
left.set_yscale("log")
left.set_ylim(1e-6, 0.5)
left.set_xticks([1, 5, 9, 12, 15, 18, 20])
left.set_xlabel("Exact run length")
left.set_ylabel("Start probability per exponent (log scale)")
left.set_title("Two nearly identical lower histograms", loc="left", fontweight="bold")
left.legend(frameon=False, loc="upper right")

colors = {"16": "#774980", "20": "#00796c", "24": "#a24722"}
for bits, color in colors.items():
    probes = data[bits]["summary"]["probes"]
    xs = [int(s) for s in probes]
    ys = [v["scores"]["learned"]["shape"] for v in probes.values()]
    ref = probes[str(xs[0])]["scores"]["family"]["shape"]
    right.axhline(ref, color=color, linestyle="--", linewidth=1.3)
    right.plot(xs, ys, marker="o", color=color, label=f"{bits} bits")
right.set_xscale("log", base=2)
right.set_xticks(xs, [f"{s:,}" for s in xs])
right.set_ylim(0.10, 0.245)
right.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
right.set_xlabel("Cumulative independent scout probes")
right.set_ylabel("Mean tail-shape error (lower is better)")
right.set_title("Updating from shorter-run counts", loc="left", fontweight="bold")
handles, labels = right.get_legend_handles_labels()
right.legend(
    handles + [Line2D([], [], ls="--", color="#444444")],
    labels + ["Fixed family forecast"],
    loc="upper right",
    frameon=False,
    ncol=2,
    fontsize=9,
)
fig.savefig(root / "diagrams/iterative-tail.png", dpi=160, facecolor="white")
