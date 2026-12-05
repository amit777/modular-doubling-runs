"""Plot the published scout and validation histograms; requires matplotlib."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "results/scout-histogram-summary.json").read_text())
bands = [data[str(b)] for b in (12, 16, 20, 24)]
schedules = sum(b["all"]["schedules"] for b in bands)
fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw={"width_ratios": (1.48, 1)},
                         layout="constrained")
for ax in axes:
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#d9dfde", linewidth=.7)
    ax.set_axisbelow(True)
    ax.set_xlabel("Exact run length (terms)")

ax = axes[0]
for name, exposure, offset, color in (("pilot", 2048, -.19, "#136963"),
                                      ("test", 4096, .19, "#bd6638")):
    histograms = [band[name + "_histogram"] for band in bands]
    values = [sum(h[j] for h in histograms if j < len(h)) for j in range(1, 25)]
    xs = [j + offset for j, value in enumerate(values, 1) if value]
    ys = [value * 1_000_000 / (exposure * schedules) for value in values if value]
    ax.bar(xs, ys, width=.37, label="Scout sample" if name == "pilot" else "Unvisited test windows",
           color=color)
ax.set_yscale("log")
ax.set_ylim(.09, 650000)
ax.set_yticks([.1, 1, 10, 100, 1000, 10000, 100000])
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}" if x < 1 else f"{x:,.0f}"))
ax.set_xticks([1, 4, 8, 12, 16, 20, 24])
ax.set_ylabel("Starts per million positions (log scale)")
ax.set_title("Sampled runs across 128 moduli", loc="left", fontweight="bold")
ax.legend(frameon=False)

ax = axes[1]
example = data["example"]
lengths = list(range(7, 17))
heights = [example["cycle_histogram"][j] for j in lengths]
bars = ax.bar(lengths, heights, color="#136963", width=.65)
ax.bar_label(bars, padding=3, fontsize=9)
ax.set_xticks(lengths)
ax.set_ylim(0, 5.1)
ax.set_yticks(range(6))
ax.set_ylabel("Starts in one complete cycle")
ax.set_title("Tail of the cycle for 33,499", loc="left", fontweight="bold")
ax.annotate("Bucket 10 is empty", xy=(10, .20), xytext=(10.9, 2),
            arrowprops={"arrowstyle": "->", "color": "#79401f"}, color="#79401f")
fig.savefig(ROOT / "diagrams/scout-histograms.png", dpi=150, facecolor="white")
