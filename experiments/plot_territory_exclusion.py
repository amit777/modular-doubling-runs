"""Show which of 100 live territories the two screens excluded."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

root = Path(__file__).resolve().parents[1]
compact, exact = [
    json.loads((root / f"results/territory-exclusion-{name}.json").read_text())
    for name in ("live", "exact")
]
bench = json.loads((root / "results/territory-exclusion.json").read_text())
colors = ["#dae5e2", "#adc2d4", "#9a4c25"]
skip, empty = set(compact["excluded_territories"]), set(exact["excluded_territories"])
cells = [0 if s in skip else 1 if s in empty else 2 for s in range(100)]
fig, (left, right) = plt.subplots(
    1, 2, figsize=(11, 4.8), layout="constrained", gridspec_kw={"width_ratios": (1, 1.65)}
)
left.imshow(
    [cells[i : i + 10] for i in range(0, 100, 10)],
    cmap=ListedColormap(colors),
    vmin=0,
    vmax=2,
    interpolation="nearest",
)
left.set_xticks(range(10), range(10))
left.set_yticks(range(10), [f"{i}–{i + 9}" for i in range(0, 100, 10)])
left.set_xlabel("Final digit of territory number")
left.set_title("100 territories, N = 13,567,259", loc="left", weight="bold")
labels = [
    "Certified empty by compact screen",
    "Additional empties certified by exact lookup",
    "Contains a qualifying start",
]
for j, name in enumerate(("half", "rare", "rare_other")):
    a, b = [v["totals"][name] for v in bench.values()]
    total = a["territories"] + b["territories"]
    excluded = a["excluded"] + b["excluded"]
    truly_empty = a["empty"] + b["empty"]
    offset = 0
    for amount, color in zip((excluded, truly_empty - excluded, total - truly_empty), colors):
        percent = amount * 100 / total
        right.barh(j, percent, left=offset, color=color, height=0.58)
        if percent > 6:
            right.text(
                offset + percent / 2,
                j,
                f"{percent:.2f}%" if 99.5 < percent < 100 else f"{percent:.0f}%",
                ha="center",
                va="center",
                color="white" if color == colors[2] else "#26343a",
            )
        offset += percent
right.set_title("6,400 territories per run threshold", loc="left", weight="bold")
right.set_yticks(range(3), ["Half length or longer", "Within 3 of maximum", "Same, excluding 1"])
right.set_xlim(0, 100)
right.set_ylim(3.0, -0.6)
right.set_xlabel("Percent of territories")
right.spines[["top", "left", "right"]].set_visible(False)
right.tick_params(axis="y", length=0)
right.legend(
    handles=[Patch(color=c, label=l) for c, l in zip(colors, labels)],
    loc="lower left",
    frameon=False,
    fontsize=9,
)
fig.savefig(root / "diagrams/territory-exclusion.png", dpi=160, facecolor="white")
