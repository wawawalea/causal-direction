"""One panel per method: language distance on x, pair distance on y,
accuracy as the colour of each cell, and an arrow for the fitted direction
in which accuracy rises.

Usage: python scripts/plot_two_distances.py results/accuracy_by_distance_udpipe.csv OUT.pdf

The arrow comes from a least-squares plane over the 20 MECI cells (five
languages by four path lengths, unweighted):
accuracy = a + b * (language distance / largest distance)
             + c * ((path length - 1) / 3).
b is the change from English to the language furthest from English, and c
the change from a direct link to a path of four or more arcs, both in
points. Chinese is left out because it comes from another corpus.
Descriptive; not a registered experiment.
"""

import csv
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib import patheffects
from matplotlib.colors import LinearSegmentedColormap

FONT = "/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyretermes-regular.otf"
LANGS = ["en", "da", "es", "ur", "tr"]
NAMES = {"en": "English", "da": "Danish", "es": "Spanish", "ur": "Urdu",
         "tr": "Turkish"}
BUCKETS = ["1", "2", "3", "4+"]
METHODS = [("order", "Order rule"), ("method1", "Method 1 (table)"),
           ("method2", "Method 2 (log. regression)")]
RAMP = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac",
        "#0e3d7e"]
LO, HI = 45, 95
INK, MUTED = "#191919", "#666666"


def fit(cells, dist):
    top = max(dist.values())
    x = [[1, dist[l] / top, k / 3] for l in LANGS for k in range(4)]
    y = [cells[(l, b)] for l in LANGS for b in BUCKETS]
    coef = np.linalg.lstsq(np.array(x), np.array(y), rcond=None)[0]
    return coef[1], coef[2]


def main(csv_path, out_path):
    try:
        font_manager.fontManager.addfont(FONT)
        plt.rcParams["font.family"] = "TeX Gyre Termes"
    except OSError:
        pass
    plt.rcParams.update({"font.size": 9})
    cmap = LinearSegmentedColormap.from_list("blue", RAMP)
    rows = [r for r in csv.DictReader(open(csv_path, encoding="utf-8"))
            if r["lang"] in LANGS]
    dist = {r["lang"]: float(r["distance"]) for r in rows}

    fig, axes = plt.subplots(1, 3, figsize=(6.6, 3.4), sharey=True)
    for ax, (key, title) in zip(axes, METHODS):
        cells = {(r["lang"], r["path_length"]): float(r[key]) for r in rows}
        for i, l in enumerate(LANGS):
            for k, b in enumerate(BUCKETS):
                v = cells[(l, b)]
                ax.scatter(i, k, s=520, marker="s", color=cmap((v - LO) / (HI - LO)),
                           edgecolor="white", linewidth=1.5, zorder=2)
                dark = (v - LO) / (HI - LO) > 0.55
                ax.text(i, k, f"{v:.0f}", ha="center", va="center",
                        fontsize=7, color="white" if dark else INK, zorder=3)
        b_lang, c_pair = fit(cells, dist)
        scale = 0.42 / max(abs(b_lang), abs(c_pair))
        cx, cy = 0.5, 0.5
        ax.annotate("", xy=(cx + b_lang * scale * 0.9, cy + c_pair * scale),
                    xytext=(cx - b_lang * scale * 0.9, cy - c_pair * scale),
                    xycoords="axes fraction", textcoords="axes fraction",
                    arrowprops=dict(arrowstyle="-|>", color="#f47230", lw=2.2,
                                    alpha=0.75, mutation_scale=15,
                                    path_effects=[patheffects.withStroke(
                                        linewidth=4, foreground="white",
                                        alpha=0.6)]), zorder=5)
        ax.set_xlim(-0.6, 4.6)
        ax.set_ylim(-0.6, 3.6)
        ax.set_xticks(range(5))
        ax.set_xticklabels([f"{NAMES[l]}\n+{dist[l]:.0f}" for l in LANGS],
                           fontsize=7, color=MUTED)
        ax.set_yticks(range(4))
        ax.set_yticklabels(["1 (direct)", "2", "3", "4+"], fontsize=7.5,
                           color=MUTED)
        ax.tick_params(length=0)
        for side in ax.spines.values():
            side.set_visible(False)
        ax.set_title(title, fontsize=9, color=INK, pad=6)
        ax.text(0.5, -0.33,
                f"English → Turkish: {b_lang:+.0f} points\n"
                f"direct → 4+ arcs: {c_pair:+.0f} points",
                transform=ax.transAxes, ha="center", va="top", fontsize=8,
                color=INK)
    axes[0].set_ylabel("how far apart the two events are\n(arcs between them)",
                       fontsize=8, color=MUTED)
    fig.subplots_adjust(left=0.13, right=0.995, top=0.9, bottom=0.36,
                        wspace=0.08)
    fig.text(0.56, 0.02, "x: how far the language is from English "
             "(verb dependents placed before the verb, % above English)",
             ha="center", fontsize=8, color=MUTED)
    fig.savefig(out_path, bbox_inches="tight")
    if out_path.endswith(".pdf"):
        fig.savefig(out_path[:-4] + ".png", dpi=200, bbox_inches="tight")


if __name__ == "__main__":
    main(*sys.argv[1:3])
