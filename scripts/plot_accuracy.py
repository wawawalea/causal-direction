"""Dot plot of direction accuracy by language, method and parser.

Usage: python scripts/plot_accuracy.py results/accuracy_by_method.csv OUT.pdf

The numbers in the CSV are copied from the run reports: E6 and E8 for
MECI (UDPipe: results/2026-11-21_direction_paths_and_lr.md; Stanza:
results/stanza/e6.txt and e8.txt) and E9 for CEC (results/2026-12-05_cec_*.md).
Method 2 on UDPipe direct pairs is Method 1 plus the reported difference.
"""

import csv
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D

FONT = "/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyretermes-regular.otf"
LANGS = ["en", "da", "es", "tr", "ur", "zh"]
LABELS = {"en": "English", "da": "Danish", "es": "Spanish", "tr": "Turkish",
          "ur": "Urdu", "zh": "Chinese"}
Y = {"en": 6.4, "da": 5.4, "es": 4.4, "tr": 3.4, "ur": 2.4, "zh": 1.0}
INK, MUTED, GRID = "#191919", "#666666", "#e3e3e3"
STYLE = {
    "order": dict(marker="o", s=46, facecolor="white", edgecolor="#7a7a7a",
                  linewidth=1.4, zorder=4),
    "method1": dict(marker="s", s=44, color="#257de0", edgecolor="white",
                    linewidth=0.8, zorder=5),
    "method2": dict(marker="^", s=58, color="#f47230", edgecolor="white",
                    linewidth=0.8, zorder=6),
}
NAMES = {"order": "Order rule", "method1": "Method 1 (table)",
         "method2": "Method 2 (logistic regression)"}


def main(csv_path, out_path):
    try:
        font_manager.fontManager.addfont(FONT)
        plt.rcParams["font.family"] = "TeX Gyre Termes"
    except OSError:
        pass
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED,
                         "xtick.color": MUTED, "ytick.color": INK})
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    data = {(r["parser"], r["pairs"], r["lang"]): r for r in rows}

    fig, axes = plt.subplots(2, 2, figsize=(6.5, 5.0), sharex=True,
                             sharey=True)
    panels = [("direct", "Directly linked pairs"),
              ("all", "All intra-sentence pairs")]
    for i, (pairs, row_title) in enumerate(panels):
        for j, parser in enumerate(["udpipe", "stanza"]):
            ax = axes[i][j]
            for x in range(50, 101, 10):
                ax.axvline(x, color=GRID, linewidth=0.6, zorder=0)
            ax.axvline(50, color="#b0b0b0", linewidth=0.8, linestyle=(0, (3, 2)),
                       zorder=1)
            ax.axhline(1.7, color="#cfcfcf", linewidth=0.6, zorder=1)
            for lang in LANGS:
                r = data[(parser, pairs, lang)]
                vals = [float(r[k]) for k in STYLE]
                ax.plot([min(vals), max(vals)], [Y[lang]] * 2, color="#d6d6d6",
                        linewidth=2.0, solid_capstyle="round", zorder=2)
                for key, style in STYLE.items():
                    ax.scatter(float(r[key]), Y[lang], **style)
            ax.set_xlim(45, 101)
            ax.set_ylim(0.4, 7.0)
            ax.set_yticks([Y[l] for l in LANGS])
            ax.set_yticklabels([LABELS[l] for l in LANGS])
            for side in ("top", "right", "left"):
                ax.spines[side].set_visible(False)
            ax.tick_params(axis="y", length=0)
            ax.tick_params(axis="x", length=2.5)
            title = ("UDPipe" if parser == "udpipe" else "Stanza")
            ax.set_title(f"{row_title}, {title}", fontsize=9, color=INK,
                         loc="left", pad=4)
            if i == 1:
                ax.set_xlabel("accuracy (%)", color=MUTED)
            ax.text(50.6, 0.55, "chance", fontsize=7, color=MUTED,
                    va="bottom", ha="left")
            ax.text(100.5, 1.7, "CEC", fontsize=7, color=MUTED, ha="right",
                    va="bottom")
            ax.text(100.5, 1.75 + 5.1, "MECI", fontsize=7, color=MUTED,
                    ha="right", va="bottom")
    handles = [Line2D([0], [0], linestyle="none", markersize=7,
                      marker=STYLE[k]["marker"],
                      markerfacecolor=STYLE[k].get("facecolor",
                                                   STYLE[k].get("color")),
                      markeredgecolor=STYLE[k].get("edgecolor"),
                      markeredgewidth=1.2 if k == "order" else 0.6,
                      label=NAMES[k]) for k in STYLE]
    fig.legend(handles=handles, loc="upper center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, 1.0), fontsize=9, handletextpad=0.3,
               columnspacing=1.6)
    fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=1.2, w_pad=1.5)
    fig.savefig(out_path, bbox_inches="tight")
    if out_path.endswith(".pdf"):
        fig.savefig(out_path[:-4] + ".png", dpi=200, bbox_inches="tight")


if __name__ == "__main__":
    main(*sys.argv[1:3])
