"""Sample causal pairs for the hand check of the direction rules.

Usage:
    python scripts/check_sheet.py data/raw/meci/meci-v0.1-public \
        data/processed/meci_ud results/check_sheet.csv

For each language the sheet has 10 pairs with a direct link, 5 chains and
5 forks, drawn at random from the scored pairs with a fixed seed. The last
three columns are empty: the checker fills them in.
"""

import csv
import random
import sys

from direction_paths import decide, fit_models, scored_pool
from meci_loader import LANGS
from ud_features import load_links

QUOTA = (("direct", 10), ("chain", 5), ("fork", 5))


def name(t):
    """Word and its position in the sentence, counted from 1."""
    return f"{t.form}#{t.i + 1}"


def describe(link):
    """The path between the two events, written from the top node down."""
    if link.shape in ("direct", "chain"):
        steps = []
        t = link.low
        while t is not link.top:
            steps.append(f"{name(t)} --{t.rel}-->")
            t = link.sent[t.head]
        return " ".join(steps) + f" {name(link.top)}"
    sides = []
    for event in (link.a, link.b):
        steps = []
        t = event
        while t is not link.top:
            steps.append(f"{name(t)} --{t.rel}-->")
            t = link.sent[t.head]
        sides.append(" ".join(steps))
    return f"[{sides[0]}] [{sides[1]}] {name(link.top)}"


def main(meci_root, parse_root, out_path):
    rng = random.Random(0)
    links, _ = load_links(meci_root, parse_root)
    causal, model, fork_model = fit_models(links)
    rows = []
    for lang in LANGS:
        pool = scored_pool(causal, lang)
        for shape, n in QUOTA:
            group = [l for l in pool if l.shape == shape]
            for l in rng.sample(group, n):
                first, level = decide(l, model, fork_model)
                gold = l.a if l.pair.cause_first else l.b
                rule = l.a if first else l.b
                rows.append({
                    "id": f"{lang}-{len(rows) + 1:03d}",
                    "lang": lang,
                    "split": l.pair.split,
                    "doc": l.pair.doc,
                    "sentence": " ".join(t.form for t in l.sent),
                    "event_1": name(l.a),
                    "event_2": name(l.b),
                    "shape": shape,
                    "path": describe(l),
                    "gold_cause": name(gold),
                    "rule_cause": name(rule),
                    "rule_level": level,
                    "rule_correct": int(first == l.pair.cause_first),
                    "check_parse_ok": "",
                    "check_gold_ok": "",
                    "check_notes": "",
                })
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} pairs written to {out_path}")
    for lang in LANGS:
        sub = [r for r in rows if r["lang"] == lang]
        print(lang, sum(r["rule_correct"] for r in sub), "of", len(sub),
              "rule decisions match gold")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
