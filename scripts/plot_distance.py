"""Two panels: accuracy as languages differ more from English, and as the
two events lie further apart in the tree.

Usage: python scripts/plot_distance.py results/accuracy_by_distance_udpipe.csv OUT.pdf

Left: directly linked pairs (path length 1), one point per language, x is
the language distance from English (see scripts/accuracy_by_distance.py).
Lines join the five MECI languages; Chinese (CEC, a different corpus) is a
separate hollow point. Right: accuracy by path length, the unweighted mean
over the five MECI languages.
"""

import csv
import statistics as st
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

FONT = "/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyretermes-regular.otf"
MECI = ["en", "da", "es", "ur", "tr"]
NAMES = {"en": "English", "da": "Danish", "es": "Spanish", "tr": "Turkish",
         "ur": "Urdu", "zh": "Chinese (CEC)"}
BUCKETS = ["1", "2", "3", "4+"]
METHODS = [("order", "Order rule", "#7a7a7a", "o"),
           ("method1", "Method 1 (table)", "#257de0", "s"),
           ("method2", "Method 2 (logistic regression)", "#f47230", "^")]
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def main(csv_path, out_path):
    try:
        font_manager.fontManager.addfont(FONT)
        plt.rcParams["font.family"] = "TeX Gyre Termes"
    except OSError:
        pass
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED,
                         "xtick.color": MUTED, "ytick.color": MUTED})
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    cell = {(r["lang"], r["path_length"]): r for r in rows}
    dist = {r["lang"]: float(r["distance"]) for r in rows}

    fig, (left, right) = plt.subplots(1, 2, figsize=(6.5, 3.1), sharey=True,
                                      gridspec_kw={"width_ratios": [1.25, 1]})
    for ax in (left, right):
        for y in range(40, 101, 10):
            ax.axhline(y, color=GRID, linewidth=0.6, zorder=0)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.tick_params(length=2.5)

    order = sorted(MECI, key=lambda l: dist[l])
    for key, label, color, marker in METHODS:
        xs = [dist[l] for l in order]
        ys = [float(cell[(l, "1")][key]) for l in order]
        left.plot(xs, ys, color=color, linewidth=2, marker=marker,
                  markersize=6.5, markeredgecolor="white",
                  markeredgewidth=0.8, label=label, zorder=3)
        left.plot(dist["zh"], float(cell[("zh", "1")][key]), linestyle="none",
                  marker=marker, markersize=6.5, markerfacecolor="white",
                  markeredgecolor=color, markeredgewidth=1.4, zorder=4)
        means = [st.mean(float(cell[(l, b)][key]) for l in MECI)
                 for b in BUCKETS]
        right.plot(range(4), means, color=color, linewidth=2, marker=marker,
                   markersize=6.5, markeredgecolor="white",
                   markeredgewidth=0.8, zorder=3)
        nudge = {"order": 0, "method1": 2.6, "method2": -2.6}[key]
        right.text(3.14, means[-1] + nudge, f"{means[0]:.0f} → {means[-1]:.0f}",
                   color=INK, fontsize=7.5, va="center")

    align = {"en": ("right", -0.8), "da": ("left", 0.8), "es": ("left", 1.0),
             "zh": ("left", 2.5), "ur": ("right", -0.8), "tr": ("left", 0.8)}
    for l in order + ["zh"]:
        ha, dx = align[l]
        left.text(dist[l] + dx, 41, NAMES[l].replace(" (CEC)", "\n(CEC)"),
                  ha=ha, va="bottom", fontsize=7, color=MUTED)
    left.set_xlim(-6, 100)
    left.set_ylim(38, 101)
    left.set_xlabel("how far the language is from English\n"
                    "(verb dependents placed before the verb, % above English)",
                    color=MUTED, fontsize=8)
    left.set_ylabel("accuracy (%)", color=MUTED)
    left.set_title("Change the language (direct pairs only)", fontsize=9,
                   color=INK, loc="left")
    right.set_xticks(range(4))
    right.set_xticklabels(["1\n(direct)", "2", "3", "4+"])
    right.set_xlim(-0.3, 3.9)
    right.set_xlabel("how far apart the two events are\n"
                     "(arcs on the dependency path)", color=MUTED, fontsize=8)
    right.set_title("Change the pair (mean of five MECI languages)",
                    fontsize=9, color=INK, loc="left")
    fig.legend(*left.get_legend_handles_labels(), loc="upper center", ncol=3,
               frameon=False, bbox_to_anchor=(0.5, 1.04), fontsize=8.5,
               handletextpad=0.4, columnspacing=1.5)
    fig.tight_layout(rect=(0, 0, 1, 0.93), w_pad=1.5)
    fig.savefig(out_path, bbox_inches="tight")
    if out_path.endswith(".pdf"):
        fig.savefig(out_path[:-4] + ".png", dpi=200, bbox_inches="tight")


if __name__ == "__main__":
    main(*sys.argv[1:3])
