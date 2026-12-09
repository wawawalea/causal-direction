"""E9: the English tables and models on Chinese CEC pairs (decides C8).

Usage:
    python scripts/direction_zh.py data/raw/meci/meci-v0.1-public \
        data/processed/meci_ud data/raw/cec/CEC data/processed/cec_ud \
        results/cec_check_sheet_udpipe.csv

The second argument is the parse of English MECI that the tables and
models are fitted on; use the parse from the same parser as the fourth
argument. The rules and the metric are fixed in CLAIMS.md -> C8. The
last argument is the check sheet for the hand check; it is written only
if the file does not exist yet.
"""

import csv
import os
import random
import sys
from collections import Counter, defaultdict

from cec_loader import load_cec
from check_sheet import describe, name
from direction import boot_ci, pct
from direction_lr import decide_lr, fit_a, fit_b
from direction_paths import decide, fit_models
from ud_features import load_links

QUOTA = (("direct", 50), ("chain", 25), ("fork", 25))


def by_doc(pool):
    docs = defaultdict(list)
    for l in pool:
        docs[l.pair.doc].append(l)
    return list(docs.values())


def acc(ls, attr):
    return pct(sum(getattr(l, attr) for l in ls), len(ls))


def row(label, pool, a, b):
    def diff(ls):
        return acc(ls, a) - acc(ls, b)
    lo, hi = boot_ci(by_doc(pool), diff)
    return (f"{label}\t{len(pool)}\t{acc(pool, b):.1f}\t{acc(pool, a):.1f}\t"
            f"{diff(pool):+.1f}\t[{lo:+.1f}, {hi:+.1f}]")


def main(meci_root, en_parse, cec_root, cec_parse, sheet_path):
    random.seed(0)
    en_links, _ = load_links(meci_root, en_parse, langs=["en"])
    _, model, fork_model = fit_models(en_links)
    en_train = [l for l in en_links if l.pair.causal
                and l.pair.split == "train"]
    model_a = fit_a([l for l in en_train if l.direct])
    model_b = fit_b([l for l in en_train if l.shape == "fork"])

    links, stats = load_cec(cec_root, cec_parse)
    print("CEC pairs:", dict(sorted(stats.items())))
    for l in links:
        l.order_ok = l.pair.cause_first
        first, l.level = decide(l, model, fork_model)
        l.table_ok = first == l.pair.cause_first
        first, l.lr_level = decide_lr(l, model_a, model_b)
        l.lr_ok = first == l.pair.cause_first

    shapes = Counter(l.shape for l in links)
    print("\nShapes of intra-sentence causal pairs")
    print("n\t" + "\t".join(f"{s}" for s in ("direct", "chain", "fork",
                                                 "same", "no path")))
    print(f"{len(links)}\t" + "\t".join(
        f"{pct(shapes[s], len(links)):.1f}% ({shapes[s]})"
        for s in ("direct", "chain", "fork", "same", "no path")))

    head = "pairs\tn\torder%\trule%\tdifference\t95%CI"
    direct = [l for l in links if l.direct]
    print("\nE9. Direct pairs: English table against the order rule "
          "(decides C8)")
    print(head)
    print(row("direct", direct, "table_ok", "order_ok"))
    levels = Counter(l.level for l in direct)
    print("lookups: type/relation/default",
          f"{levels['type']}/{levels['relation']}/{levels['default']}")

    print("\nSecondary: pairs without a direct link "
          "(chain and fork rules against the order rule)")
    print(head)
    other = [l for l in links if not l.direct]
    print(row("no direct link", other, "table_ok", "order_ok"))
    for shape in ("chain", "fork"):
        pool = [l for l in links if l.shape == shape]
        if pool:
            print(row(shape, pool, "table_ok", "order_ok"))
    print(row("all intra", links, "table_ok", "order_ok"))

    print("\nSecondary: Method 2 (logistic regression) against Method 1 "
          "(tables), all intra-sentence pairs")
    print("pairs\tn\tM1%\tM2%\tdifference\t95%CI\tsame decision%")
    for label, pool in (("all intra", links), ("direct", direct)):
        same = pct(sum(l.lr_ok == l.table_ok for l in pool), len(pool))
        print(row(label, pool, "lr_ok", "table_ok") + f"\t{same:.1f}")

    print("\nSecondary: direct pairs whose dependent comes first: "
          f"{pct(sum(l.dep_is_first for l in direct), len(direct)):.1f}% "
          f"(n={len(direct)})")
    print("Dependent event is the cause, by relation (direct pairs)")
    groups = defaultdict(list)
    for l in direct:
        groups[l.dep.rel].append(l)
    for rel, g in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        cause = sum(l.pair.cause_first == l.dep_is_first for l in g)
        print(f"{rel}\t{pct(cause, len(g)):.0f}% ({len(g)})")

    if os.path.exists(sheet_path):
        print(f"\n{sheet_path} exists; the check sheet is not rewritten")
        return
    rng = random.Random(0)
    rows = []
    for shape, n in QUOTA:
        group = [l for l in links if l.shape == shape]
        for l in rng.sample(group, min(n, len(group))):
            first, _ = decide(l, model, fork_model)
            first_ev, second_ev = l.pair.first, l.pair.second
            rows.append({
                "id": f"zh-{len(rows) + 1:03d}",
                "doc": l.pair.doc,
                "sentence": marked(l),
                "event_1": first_ev.word,
                "event_2": second_ev.word,
                "gold_cause": (first_ev if l.pair.cause_first
                               else second_ev).word,
                "rule_cause": (first_ev if first else second_ev).word,
                "shape": shape,
                "path": describe(l),
                "rule_correct": int(first == l.pair.cause_first),
                "check_gold_ok": "",
                "check_parse_ok": "",
                "check_notes": "",
            })
    with open(sheet_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\n{len(rows)} pairs written to {sheet_path}")


def marked(link):
    """The sentence with both events in 【】, as the parser split it."""
    starts = {link.pair.first.tok_start, link.pair.second.tok_start}
    ends = {link.pair.first.tok_end - 1, link.pair.second.tok_end - 1}
    out = []
    for i, t in enumerate(link.sent):
        out.append(("【" if i in starts else "") + t.form
                   + ("】" if i in ends else ""))
    return "".join(out)


if __name__ == "__main__":
    main(*sys.argv[1:6])
