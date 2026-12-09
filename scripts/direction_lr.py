"""E8: logistic regression against the direction tables (decides C7).

Usage:
    python scripts/direction_lr.py data/raw/meci/meci-v0.1-public \
        data/processed/meci_ud

The models and the metric are fixed in CLAIMS.md -> C7.
"""

import random
import sys
from collections import Counter

import numpy as np
import sklearn
from sklearn.linear_model import LogisticRegression

from direction import boot_ci, pct
from direction_paths import acc, by_doc, decide, fit_models, scored_pool
from meci_loader import LANGS
from ud_features import load_links, node_type

SHAPES = ("direct", "chain", "fork")


def names_a(node):
    rel, upos, verbform, mark, case = node_type(node)
    names = [f"rel={rel}", f"upos={upos}", f"verbform={verbform}"]
    if mark:
        names.append("mark")
    if case:
        names.append("case")
    return names


def vector_a(node, columns):
    x = np.zeros(len(columns))
    for name in names_a(node):
        if name in columns:
            x[columns[name]] = 1.0
    return x


def vector_b(link, columns):
    """+1 for the branch relation of the first event, -1 for the second."""
    x = np.zeros(len(columns))
    for rel, sign in ((link.branch_a.rel, 1.0), (link.branch_b.rel, -1.0)):
        if rel in columns:
            x[columns[rel]] += sign
    return x


def fit_a(train):
    seen = {n for l in train for n in names_a(l.dep)} | {"mark", "case"}
    columns = {name: k for k, name in enumerate(sorted(seen))}
    x = np.array([vector_a(l.dep, columns) for l in train])
    y = np.array([l.pair.cause_first == l.dep_is_first for l in train])
    clf = LogisticRegression(C=1.0, max_iter=1000).fit(x, y)
    return clf, columns


def fit_b(train):
    train = [l for l in train if l.branch_a.rel != l.branch_b.rel]
    seen = {r for l in train for r in (l.branch_a.rel, l.branch_b.rel)}
    columns = {name: k for k, name in enumerate(sorted(seen))}
    x = np.array([vector_b(l, columns) for l in train])
    y = np.array([l.pair.cause_first for l in train])
    clf = LogisticRegression(C=1.0, max_iter=1000,
                             fit_intercept=False).fit(x, y)
    # Without an intercept, an exchange of the two events reverses the sign.
    assert not np.any(clf.intercept_)
    return clf, columns, len(train)


def decide_lr(link, model_a, model_b):
    """Logistic regression decision. Returns (first event is cause, level)."""
    shape = link.shape
    if shape in ("direct", "chain"):
        clf, columns = model_a
        x = vector_a(link.low_branch, columns)
        side_is_cause = bool(clf.predict(x.reshape(1, -1))[0])
        return side_is_cause == link.low_is_first, "model A"
    if shape == "fork":
        clf, columns = model_b[:2]
        x = vector_b(link, columns)
        if not x.any():
            return True, "order: zero input"
        return bool(clf.predict(x.reshape(1, -1))[0]), "model B"
    return True, "order: " + shape


def main(meci_root, parse_root):
    random.seed(0)
    links, _ = load_links(meci_root, parse_root)
    causal, model, fork_model = fit_models(links)
    en_train = [l for l in causal
                if l.pair.lang == "en" and l.pair.split == "train"]
    model_a = fit_a([l for l in en_train if l.direct])
    model_b = fit_b([l for l in en_train if l.shape == "fork"])
    print(f"scikit-learn {sklearn.__version__}, numpy {np.__version__}")
    print(f"Model A: {sum(l.direct for l in en_train)} English train pairs, "
          f"{len(model_a[1])} columns")
    print(f"Model B: {model_b[2]} English train forks, "
          f"{len(model_b[1])} columns")

    for l in causal:
        first, l.table_level = decide(l, model, fork_model)
        l.table_ok = first == l.pair.cause_first
        first, l.lr_level = decide_lr(l, model_a, model_b)
        l.lr_ok = first == l.pair.cause_first
        l.order_ok = l.pair.cause_first

    def diff(ls):
        return acc(ls, "lr_ok") - acc(ls, "table_ok")

    def row(lang, pool):
        lo, hi = boot_ci(by_doc(pool), diff)
        agree = sum(l.lr_ok == l.table_ok for l in pool)
        return (f"{lang}\t{len(pool)}\t{acc(pool, 'order_ok'):.1f}\t"
                f"{acc(pool, 'table_ok'):.1f}\t{acc(pool, 'lr_ok'):.1f}\t"
                f"{diff(pool):+.1f}\t[{lo:+.1f}, {hi:+.1f}]\t"
                f"{pct(agree, len(pool)):.1f}")

    header = ("lang\tn\torder%\ttables%\tlogreg%\tdifference\t95%CI\t"
              "same decision%")
    print("\nE8. Direction accuracy on all intra-sentence causal pairs "
          "(decides C7)")
    print(header)
    for lang in LANGS:
        print(row(lang, scored_pool(causal, lang)))

    for shape in SHAPES:
        print(f"\nSecondary: {shape} pairs")
        print(header)
        for lang in LANGS:
            pool = [l for l in scored_pool(causal, lang) if l.shape == shape]
            print(row(lang, pool))

    print("\nFork pairs decided by the order rule")
    print("lang\tforks\ttables: by order\tlogreg: by order")
    for lang in LANGS:
        pool = [l for l in scored_pool(causal, lang) if l.shape == "fork"]
        t = sum(l.table_level.startswith("order") for l in pool)
        m = sum(l.lr_level.startswith("order") for l in pool)
        print(f"{lang}\t{len(pool)}\t{t}\t{m}")

    clf, columns = model_a
    print(f"\nModel A weights (positive: this side is the cause). "
          f"Intercept {clf.intercept_[0]:+.2f}")
    for name, k in sorted(columns.items(), key=lambda kv: -clf.coef_[0][kv[1]]):
        print(f"{name}\t{clf.coef_[0][k]:+.2f}")
    clf, columns = model_b[:2]
    counts = Counter()
    for l in en_train:
        if l.shape == "fork" and l.branch_a.rel != l.branch_b.rel:
            counts[l.branch_a.rel] += 1
            counts[l.branch_b.rel] += 1
    print("\nModel B weights (positive: the branch with this relation "
          "holds the cause)")
    print("relation\tweight\tEnglish train forks")
    for name, k in sorted(columns.items(), key=lambda kv: -clf.coef_[0][kv[1]]):
        print(f"{name}\t{clf.coef_[0][k]:+.2f}\t{counts[name]}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
