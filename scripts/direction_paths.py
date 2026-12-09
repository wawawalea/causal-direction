"""E7: direction of causal pairs without a direct link (decides C6).

Usage:
    python scripts/direction_paths.py data/raw/meci/meci-v0.1-public \
        data/processed/meci_ud

The rules and the metric are fixed in CLAIMS.md -> C6.
"""

import random
import sys
from collections import Counter, defaultdict

from direction import MIN_TYPE, boot_ci, fit, pct, predict
from meci_loader import LANGS, load
from ud_features import load_links, node_type

SHAPES = ("direct", "chain", "fork", "same", "no path")


def lookup(node, model):
    """E6 table applied to any node. Returns (node side is cause, level)."""
    table, rel_table, default = model[:3]
    key = node_type(node)
    if key in table:
        return table[key], "type"
    if node.rel in rel_table:
        return rel_table[node.rel], "relation"
    return default, "default"


def low_is_cause(link):
    return link.pair.cause_first == link.low_is_first


def fit_fork(train):
    """Fork table and relation scores from English train forks."""
    by_pair = defaultdict(Counter)
    by_rel = defaultdict(Counter)
    for l in train:
        ra, rb = l.branch_a.rel, l.branch_b.rel
        if ra == rb:
            continue
        cause_rel = ra if l.pair.cause_first else rb
        by_pair[frozenset((ra, rb))][cause_rel] += 1
        by_rel[ra][ra == cause_rel] += 1
        by_rel[rb][rb == cause_rel] += 1
    table = {}
    for key, c in by_pair.items():
        ranked = c.most_common()
        if sum(c.values()) < MIN_TYPE:
            continue
        if len(ranked) == 1 or ranked[0][1] > ranked[1][1]:
            table[key] = ranked[0][0]
    score = {r: c[True] / (c[True] + c[False]) for r, c in by_rel.items()}
    return table, score, by_pair, by_rel


def predict_fork(link, fork_model):
    """Returns (first event is cause, level). The answer is None when
    the tree gives no answer; the order rule then decides."""
    table, score = fork_model[:2]
    ra, rb = link.branch_a.rel, link.branch_b.rel
    if ra == rb:
        return None, "same relation"
    key = frozenset((ra, rb))
    if key in table:
        return table[key] == ra, "pair"
    if ra in score and rb in score and score[ra] != score[rb]:
        return score[ra] > score[rb], "score"
    return None, "no score"


def decide(link, model, fork_model):
    """Table decision for one intra-sentence pair.

    Returns (first event is cause, level). Sets no attribute.
    """
    shape = link.shape
    if shape in ("direct", "chain"):
        side_is_cause, level = lookup(link.low_branch, model)
        return side_is_cause == link.low_is_first, level
    if shape == "fork":
        first, level = predict_fork(link, fork_model)
        if first is None:
            return True, "order: " + level
        return first, level
    return True, "order: " + shape


def fit_models(links):
    causal = [l for l in links if l.pair.causal]
    en_train = [l for l in causal
                if l.pair.lang == "en" and l.pair.split == "train"]
    model = fit([l for l in en_train if l.direct])
    fork_model = fit_fork([l for l in en_train if l.shape == "fork"])
    return causal, model, fork_model


def scored_pool(links, lang):
    if lang == "en":
        return [l for l in links
                if l.pair.lang == lang and l.pair.split != "train"]
    return [l for l in links if l.pair.lang == lang]


def by_doc(pool):
    docs = defaultdict(list)
    for l in pool:
        docs[(l.pair.split, l.pair.doc)].append(l)
    return list(docs.values())


def acc(ls, attr):
    return pct(sum(getattr(l, attr) for l in ls), len(ls))


def main(meci_root, parse_root):
    random.seed(0)
    links, stats = load_links(meci_root, parse_root)
    for lang in LANGS:
        assert stats[lang]["pairs"] == stats[lang]["aligned"], lang
    causal, model, fork_model = fit_models(links)
    fork_table, fork_score, by_pair, by_rel = fork_model

    # The lookup on the dependent event must repeat the E6 rule.
    for l in causal:
        if l.direct:
            assert l.low is l.dep and l.low_branch is l.dep
            assert lookup(l.dep, model) == predict(l, model)

    for l in causal:
        l.order_ok = l.pair.cause_first
        first, l.level = decide(l, model, fork_model)
        l.path_ok = first == l.pair.cause_first
        if l.shape == "chain":
            own, _ = lookup(l.low, model)
            l.own_ok = own == low_is_cause(l)

    print("Shapes of intra-sentence causal pairs (share of pairs, all splits)")
    print("lang\tn\t" + "\t".join(SHAPES))
    for lang in LANGS:
        pool = [l for l in causal if l.pair.lang == lang]
        c = Counter(l.shape for l in pool)
        print(f"{lang}\t{len(pool)}\t" + "\t".join(
            f"{pct(c[s], len(pool)):.1f}% ({c[s]})" for s in SHAPES))

    n_fork_train = sum(sum(c.values()) for c in by_pair.values())
    print(f"\nFork table. English train forks with two different branch "
          f"relations: {n_fork_train}. Keys with >= {MIN_TYPE} pairs and "
          f"a majority: {len(fork_table)}")
    print("branch relations\tn\tbranch that holds the cause")
    for key, c in sorted(by_pair.items(), key=lambda kv: -sum(kv[1].values())):
        n = sum(c.values())
        if n >= MIN_TYPE:
            winner = fork_table.get(key, "tie")
            print(f"{' + '.join(sorted(key))}\t{n}\t{winner} "
                  f"({c[winner]} of {n})")
    print("\nRelation scores (share of English train forks in which the "
          "branch with this relation holds the cause)")
    print("relation\tn\tscore")
    for rel, c in sorted(by_rel.items(),
                         key=lambda kv: -fork_score[kv[0]]):
        n = c[True] + c[False]
        if n >= MIN_TYPE:
            print(f"{rel}\t{n}\t{100 * fork_score[rel]:.0f}%")

    def diff(ls):
        return acc(ls, "path_ok") - acc(ls, "order_ok")

    def row(lang, pool):
        lo, hi = boot_ci(by_doc(pool), diff)
        return (f"{lang}\t{len(pool)}\t{acc(pool, 'order_ok'):.1f}\t"
                f"{acc(pool, 'path_ok'):.1f}\t{diff(pool):+.1f}\t"
                f"[{lo:+.1f}, {hi:+.1f}]")

    header = "lang\tn\torder%\tpath%\tdifference\t95%CI"
    print("\nE7. Direction accuracy on intra-sentence causal pairs "
          "without a direct link (decides C6)")
    print(header)
    for lang in LANGS:
        pool = [l for l in scored_pool(causal, lang) if not l.direct]
        print(row(lang, pool))

    print("\nCheck: pairs with a direct link (repeats E6)")
    print(header)
    for lang in LANGS:
        pool = [l for l in scored_pool(causal, lang) if l.direct]
        print(row(lang, pool))

    print("\nSecondary: chains")
    print(header + "\town-type rule%\tlevels: type/relation/default")
    for lang in LANGS:
        pool = [l for l in scored_pool(causal, lang) if l.shape == "chain"]
        levels = Counter(l.level for l in pool)
        print(row(lang, pool) + f"\t{acc(pool, 'own_ok'):.1f}\t"
              f"{levels['type']}/{levels['relation']}/{levels['default']}")

    print("\nSecondary: forks")
    print(header + "\tdecided by order%\ttree-decided n\t"
          "order% there\tpath% there\tlevels: pair/score")
    for lang in LANGS:
        pool = [l for l in scored_pool(causal, lang) if l.shape == "fork"]
        tree = [l for l in pool if not l.level.startswith("order")]
        levels = Counter(l.level for l in pool)
        print(row(lang, pool) +
              f"\t{pct(len(pool) - len(tree), len(pool)):.1f}\t{len(tree)}\t"
              f"{acc(tree, 'order_ok'):.1f}\t{acc(tree, 'path_ok'):.1f}\t"
              f"{levels['pair']}/{levels['score']}")

    print("\nSecondary: all intra-sentence causal pairs "
          "(E6 table + chain rule + fork rule)")
    print(header + "\tdecided by order%")
    for lang in LANGS:
        pool = scored_pool(causal, lang)
        by_order = sum(l.level.startswith("order") for l in pool)
        print(row(lang, pool) + f"\t{pct(by_order, len(pool)):.1f}")

    print("\nChains: the lower event is the cause, by relation of the "
          "branch node (all splits)")
    rels = ["advcl", "conj", "nsubj", "obj", "obl", "nmod", "xcomp",
            "ccomp", "acl"]
    print("lang\t" + "\t".join(rels))
    for lang in LANGS:
        pool = [l for l in causal
                if l.pair.lang == lang and l.shape == "chain"]
        cells = []
        for r in rels:
            m = [l for l in pool if l.low_branch.rel == r]
            cells.append(f"{pct(sum(low_is_cause(l) for l in m), len(m)):.0f}"
                         f" ({len(m)})" if m else "-")
        print(f"{lang}\t" + "\t".join(cells))

    print("\nSecondary: order rule on cross-sentence causal pairs")
    print("lang\tn\torder%")
    cross = [p for p in load(meci_root) if p.causal and not p.intra]
    for lang in LANGS:
        pool = [p for p in cross if p.lang == lang
                and (lang != "en" or p.split != "train")]
        print(f"{lang}\t{len(pool)}\t"
              f"{pct(sum(p.cause_first for p in pool), len(pool)):.1f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
