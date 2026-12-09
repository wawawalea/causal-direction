"""E6: direction of causal pairs from the dependency link (decides C5).

Usage:
    python scripts/direction.py data/raw/meci/meci-v0.1-public \
        data/processed/meci_ud

The rule and the metric are fixed in CLAIMS.md -> C5.
"""

import random
import sys
from collections import Counter, defaultdict

from meci_loader import LANGS
from ud_features import load_links

random.seed(0)
N_BOOT = 1000
MIN_TYPE = 5


def pct(a, b):
    return 100.0 * a / b if b else float("nan")


def dep_is_cause(link):
    return link.pair.cause_first == link.dep_is_first


def fit(train):
    by_type, by_rel, overall = defaultdict(Counter), defaultdict(Counter), Counter()
    for l in train:
        y = dep_is_cause(l)
        by_type[l.link_type()][y] += 1
        by_rel[l.dep.rel][y] += 1
        overall[y] += 1

    def majority(counter):
        return counter[True] >= counter[False]

    table = {k: majority(c) for k, c in by_type.items()
             if sum(c.values()) >= MIN_TYPE}
    rel_table = {k: majority(c) for k, c in by_rel.items()}
    return table, rel_table, majority(overall), by_type, by_rel


def predict(link, model):
    table, rel_table, default = model[:3]
    key = link.link_type()
    if key in table:
        return table[key], "type"
    if link.dep.rel in rel_table:
        return rel_table[link.dep.rel], "relation"
    return default, "default"


def boot_ci(docs, stat):
    values = []
    for _ in range(N_BOOT):
        sample = [l for d in random.choices(docs, k=len(docs)) for l in d]
        values.append(stat(sample))
    values.sort()
    return values[int(0.025 * N_BOOT)], values[int(0.975 * N_BOOT)]


def main(meci_root, parse_root):
    links, _ = load_links(meci_root, parse_root)
    causal = [l for l in links if l.pair.causal]
    direct = [l for l in causal if l.direct]
    train = [l for l in direct
             if l.pair.lang == "en" and l.pair.split == "train"]
    model = fit(train)
    table, rel_table, default, by_type, by_rel = model
    print(f"English train: {len(train)} direct causal pairs, "
          f"{len(table)} link types with >= {MIN_TYPE} pairs, "
          f"overall majority: dependent is "
          f"{'cause' if default else 'effect'}")
    print("relation\tn\tdependent_is_cause%")
    for rel, c in sorted(by_rel.items(), key=lambda kv: -sum(kv[1].values())):
        n = sum(c.values())
        if n >= 8:
            print(f"{rel}\t{n}\t{pct(c[True], n):.0f}")

    for l in direct:
        l.syn_ok = predict(l, model)[0] == dep_is_cause(l)
        l.level = predict(l, model)[1]
        l.order_ok = l.pair.cause_first

    def acc(ls, attr):
        return pct(sum(getattr(l, attr) for l in ls), len(ls))

    print("\nE6. Direction accuracy on causal pairs with a direct link")
    print("lang\tscored_on\tn\tdirect_share%\torder%\tsyntactic%\t"
          "difference\t95%CI\tbackoff: type/relation/default")
    for lang in LANGS:
        pool = [l for l in direct if l.pair.lang == lang]
        if lang == "en":
            pool = [l for l in pool if l.pair.split != "train"]
            all_causal = [l for l in causal
                          if l.pair.lang == lang and l.pair.split != "train"]
            scored = "dev+test"
        else:
            all_causal = [l for l in causal if l.pair.lang == lang]
            scored = "all splits"
        docs = defaultdict(list)
        for l in pool:
            docs[(l.pair.split, l.pair.doc)].append(l)
        docs = list(docs.values())
        diff = lambda ls: acc(ls, "syn_ok") - acc(ls, "order_ok")
        lo, hi = boot_ci(docs, diff)
        levels = Counter(l.level for l in pool)
        print(f"{lang}\t{scored}\t{len(pool)}\t"
              f"{pct(len(pool), len(all_causal)):.1f}\t"
              f"{acc(pool, 'order_ok'):.1f}\t{acc(pool, 'syn_ok'):.1f}\t"
              f"{diff(pool):+.1f}\t[{lo:+.1f}, {hi:+.1f}]\t"
              f"{levels['type']}/{levels['relation']}/{levels['default']}")

    print("\nDependent event is the cause, by relation (all splits)")
    rels = ["advcl", "conj", "nsubj", "obj", "obl", "nmod", "xcomp",
            "ccomp", "acl"]
    print("lang\t" + "\t".join(rels))
    for lang in LANGS:
        pool = [l for l in direct if l.pair.lang == lang]
        cells = []
        for r in rels:
            m = [l for l in pool if l.dep.rel == r]
            cells.append(f"{pct(sum(dep_is_cause(l) for l in m), len(m)):.0f}"
                         f" ({len(m)})" if m else "-")
        print(f"{lang}\t" + "\t".join(cells))

    print("\nDependent event comes first in the text (direct causal pairs)")
    for lang in LANGS:
        pool = [l for l in direct if l.pair.lang == lang]
        print(f"{lang}\t{pct(sum(l.dep_is_first for l in pool), len(pool)):.1f}%"
              f"\tn={len(pool)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
