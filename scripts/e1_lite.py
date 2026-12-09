"""Parser-free measurements on MECI gold pairs.

Usage:
    python scripts/e1_lite.py data/raw/meci/meci-v0.1-public

Prints four tables:
  A  share of causal pairs whose cause comes first in the text
  B  share of intra-sentence causal pairs with a free causal marker
     (hand-written list, and a list learned from the training split)
  C  top learned markers per language
  D  a position-only classifier, in-language and trained on English
"""

import math
import random
import sys
from collections import Counter, defaultdict

import numpy as np
from sklearn.linear_model import LogisticRegression

import markers
from meci_loader import LANGS, load

MIN_COUNT = 15
MIN_ODDS_RATIO = 3.0
random.seed(0)


def pct(a, b):
    return 100.0 * a / b if b else float("nan")


def doc_bootstrap(pairs, stat, n=1000):
    by_doc = defaultdict(list)
    for p in pairs:
        by_doc[p.doc].append(p)
    docs = list(by_doc)
    values = []
    for _ in range(n):
        sample = []
        for d in random.choices(docs, k=len(docs)):
            sample.extend(by_doc[d])
        values.append(stat(sample))
    values.sort()
    return values[int(0.025 * n)], values[int(0.975 * n)]


def table_a(pairs):
    print("\nA. Cause comes first in the text (gold causal pairs, all splits)")
    print("lang\tintra_n\tintra_cause_first%\t95%CI\tcross_n\tcross_cause_first%")

    def share(ps):
        return pct(sum(p.cause_first for p in ps), len(ps))

    for lang in LANGS:
        causal = [p for p in pairs if p.lang == lang and p.causal]
        intra = [p for p in causal if p.intra]
        cross = [p for p in causal if not p.intra]
        lo, hi = doc_bootstrap(intra, share)
        print(f"{lang}\t{len(intra)}\t{share(intra):.1f}\t"
              f"[{lo:.1f}, {hi:.1f}]\t{len(cross)}\t{share(cross):.1f}")


def norm(tok, lang):
    if lang == "tr":
        tok = tok.replace("İ", "i").replace("I", "ı")
    return tok.lower()


def learn_markers(train, lang):
    n, n_causal = Counter(), Counter()
    for p in train:
        types = {norm(t, lang) for t in p.between()}
        for t in types:
            n[t] += 1
            if p.causal:
                n_causal[t] += 1
    total, total_causal = len(train), sum(p.causal for p in train)
    base = total_causal / total
    learned = {}
    for t, c in n.items():
        if c < MIN_COUNT:
            continue
        a, b = n_causal[t] + 0.5, c - n_causal[t] + 0.5
        rest_a = total_causal - n_causal[t] + 0.5
        rest_b = (total - total_causal) - (c - n_causal[t]) + 0.5
        if (a / b) / (rest_a / rest_b) >= MIN_ODDS_RATIO:
            learned[t] = (n_causal[t] / c, c)
    return learned, base


def table_b_c(pairs):
    rows, tops = [], {}
    for lang in LANGS:
        intra = [p for p in pairs if p.lang == lang and p.intra]
        train = [p for p in intra if p.split == "train"]
        held = [p for p in intra if p.split != "train"]
        learned, base = learn_markers(train, lang)
        tops[lang] = (base, sorted(learned.items(),
                                   key=lambda kv: (-kv[1][0], -kv[1][1])))

        def hand_between(p):
            return bool(markers.find(p.between(), lang))

        def hand_wide(p):
            return bool(markers.find(p.before(4) + p.between(), lang))

        def learned_between(p):
            return any(norm(t, lang) in learned for t in p.between())

        row = [lang]
        for name, fn, pool in (
            ("hand", hand_between, intra),
            ("hand_wide", hand_wide, intra),
            ("learned", learned_between, held),
        ):
            causal = [p for p in pool if p.causal]
            norel = [p for p in pool if not p.causal]
            hit_c = sum(fn(p) for p in causal)
            hit_n = sum(fn(p) for p in norel)
            prec = pct(hit_c, hit_c + hit_n)
            row += [f"{pct(hit_c, len(causal)):.1f}",
                    f"{pct(hit_n, len(norel)):.1f}", f"{prec:.1f}"]
            if name == "hand":
                share = lambda ps: pct(
                    sum(hand_between(p) for p in ps if p.causal),
                    sum(p.causal for p in ps))
                lo, hi = doc_bootstrap(pool, share)
                row.append(f"[{lo:.1f}, {hi:.1f}]")
        row.append(f"{100 * base:.1f}")
        rows.append(row)

    print("\nB. Intra-sentence pairs with a free causal marker between the events")
    print("hand = hand-written list, all splits; hand_wide adds 4 tokens before "
          "the first event; learned = list from train, measured on dev+test")
    print("lang\thand_causal%\thand_norel%\thand_prec%\thand_causal_CI\t"
          "wide_causal%\twide_norel%\twide_prec%\t"
          "learned_causal%\tlearned_norel%\tlearned_prec%\tbase_rate%")
    for row in rows:
        print("\t".join(row))

    print(f"\nC. Learned markers (train, count >= {MIN_COUNT}, "
          f"odds ratio >= {MIN_ODDS_RATIO}), top 15 by S")
    for lang in LANGS:
        base, items = tops[lang]
        print(f"{lang} (base {100 * base:.1f}%, {len(items)} markers): "
              + ", ".join(f"{t} {100 * s:.0f}%/{c}" for t, (s, c) in items[:15]))


def features(p):
    return [1.0 if p.intra else 0.0,
            math.log1p(p.token_distance()),
            float(p.second.sent - p.first.sent)]


def prf(gold, pred):
    tp = int(((gold == 1) & (pred == 1)).sum())
    fp = int(((gold == 0) & (pred == 1)).sum())
    fn = int(((gold == 1) & (pred == 0)).sum())
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return 100 * p, 100 * r, 100 * f


def fit(pairs, lang):
    def xy(split):
        ps = [p for p in pairs if p.lang == lang and p.split == split]
        return (np.array([features(p) for p in ps]),
                np.array([int(p.causal) for p in ps]))

    x, y = xy("train")
    model = LogisticRegression(class_weight="balanced", max_iter=1000)
    model.fit(x, y)
    xd, yd = xy("dev")
    scores = model.predict_proba(xd)[:, 1]
    best = max(np.linspace(0.05, 0.95, 91),
               key=lambda t: prf(yd, (scores >= t).astype(int))[2])
    return model, best


def table_d(pairs):
    print("\nD. Position-only logistic regression "
          "(same sentence, log token distance, sentence distance); test split")
    print("lang\tin_lang_P\tin_lang_R\tin_lang_F1\t"
          "from_en_P\tfrom_en_R\tfrom_en_F1\t"
          "same_sent_rule_F1\tall_causal_F1\tintra_only_from_en_F1\t"
          "intra_only_all_causal_F1")
    en_model, en_thr = fit(pairs, "en")
    for lang in LANGS:
        test = [p for p in pairs if p.lang == lang and p.split == "test"]
        x = np.array([features(p) for p in test])
        y = np.array([int(p.causal) for p in test])
        intra = x[:, 0] == 1
        model, thr = fit(pairs, lang)
        own = prf(y, (model.predict_proba(x)[:, 1] >= thr).astype(int))
        en_pred = (en_model.predict_proba(x)[:, 1] >= en_thr).astype(int)
        from_en = prf(y, en_pred)
        rule = prf(y, intra.astype(int))
        trivial = prf(y, np.ones_like(y))
        intra_en = prf(y[intra], en_pred[intra])
        intra_all = prf(y[intra], np.ones(int(intra.sum()), dtype=int))
        print(f"{lang}\t" + "\t".join(f"{v:.1f}" for v in own + from_en)
              + f"\t{rule[2]:.1f}\t{trivial[2]:.1f}"
              + f"\t{intra_en[2]:.1f}\t{intra_all[2]:.1f}")
    print("en model:", dict(zip(("same_sent", "log_dist", "sent_dist"),
                                en_model.coef_[0].round(2))),
          "threshold", round(float(en_thr), 2))


def main(root):
    pairs = load(root)
    table_a(pairs)
    table_b_c(pairs)
    table_d(pairs)


if __name__ == "__main__":
    main(sys.argv[1])
