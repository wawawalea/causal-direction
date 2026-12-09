"""Heatmaps of accuracy by language and pair type, one per method and parser.

Usage: python scripts/plot_stability.py results/accuracy_by_shape.csv OUT.pdf

The numbers are copied from the run reports (UDPipe:
results/2026-11-21_direction_paths_and_lr.md, sections 2 to 7; Stanza:
results/stanza/e8.txt). Method 2 on UDPipe parses is Method 1 plus the
reported difference by shape. The spread across languages is the standard
deviation over the five languages, averaged over the three pair types; the
spread across pair types is the standard deviation over the three pair types,
averaged over the five languages. Both are descriptive; neither was
registered.
"""

import csv
import statistics as st
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap

FONT = "/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyretermes-regular.otf"
LANGS = ["en", "da", "es", "tr", "ur"]
LABELS = ["English", "Danish", "Spanish", "Turkish", "Urdu"]
SHAPES = ["direct", "chain", "fork"]
METHODS = [("order", "Order rule"), ("method1", "Method 1 (table)"),
           ("method2", "Method 2 (log. regression)")]
RAMP = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac",
        "#0e3d7e"]
LO, HI = 45, 95
INK, MUTED = "#191919", "#666666"


def spreads(cells):
    across_langs = st.mean(st.pstdev([cells[l][s] for l in LANGS])
                           for s in SHAPES)
    across_shapes = st.mean(st.pstdev([cells[l][s] for s in SHAPES])
                            for l in LANGS)
    return across_langs, across_shapes


def main(csv_path, out_path):
    try:
        font_manager.fontManager.addfont(FONT)
        plt.rcParams["font.family"] = "TeX Gyre Termes"
    except OSError:
        pass
    plt.rcParams.update({"font.size": 9})
    cmap = LinearSegmentedColormap.from_list("blue", RAMP)
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))

    fig, axes = plt.subplots(2, 3, figsize=(6.5, 4.6))
    for i, (parser, pname) in enumerate([("udpipe", "UDPipe"),
                                         ("stanza", "Stanza")]):
        for j, (method, mname) in enumerate(METHODS):
            ax = axes[i][j]
            cells = {l: {} for l in LANGS}
            for r in rows:
                if r["parser"] == parser:
                    cells[r["lang"]][r["shape"]] = float(r[method])
            grid = [[cells[l][s] for s in SHAPES] for l in LANGS]
            im = ax.imshow(grid, cmap=cmap, vmin=LO, vmax=HI, aspect="auto")
            for a in range(len(LANGS)):
                for b in range(len(SHAPES)):
                    v = grid[a][b]
                    dark = (v - LO) / (HI - LO) > 0.55
                    ax.text(b, a, f"{v:.0f}", ha="center", va="center",
                            fontsize=7.5, color="white" if dark else INK)
            ax.set_xticks(range(3))
            ax.set_xticklabels(SHAPES, fontsize=8)
            ax.set_yticks(range(5))
            ax.set_yticklabels(LABELS if j == 0 else [], fontsize=8)
            ax.tick_params(length=0)
            for side in ax.spines.values():
                side.set_visible(False)
            ax.set_xticks([x + 0.5 for x in range(2)], minor=True)
            ax.set_yticks([y + 0.5 for y in range(4)], minor=True)
            ax.grid(which="minor", color="white", linewidth=2)
            ax.tick_params(which="minor", length=0)
            ax.xaxis.tick_top()
            sl, ss = spreads(cells)
            ax.set_xlabel(f"SD across languages {sl:.1f}\n"
                          f"SD across pair types {ss:.1f}",
                          fontsize=7.5, color=MUTED, labelpad=4)
            if i == 0:
                ax.set_title(mname, fontsize=9, color=INK, pad=16)
            if j == 0:
                ax.annotate(pname, xy=(-0.62, 0.5), xycoords="axes fraction",
                            rotation=90, ha="center", va="center",
                            fontsize=9, color=INK)
    fig.tight_layout(rect=(0.02, 0, 0.9, 1), h_pad=1.0, w_pad=0.8)
    cax = fig.add_axes([0.92, 0.25, 0.015, 0.5])
    cb = fig.colorbar(im, cax=cax)
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=7, length=2, colors=MUTED)
    cb.set_label("accuracy (%)", fontsize=7.5, color=MUTED)
    fig.savefig(out_path, bbox_inches="tight")
    if out_path.endswith(".pdf"):
        fig.savefig(out_path[:-4] + ".png", dpi=200, bbox_inches="tight")


if __name__ == "__main__":
    main(*sys.argv[1:3])
