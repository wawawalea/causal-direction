"""E1 signal profile on UD parses, and the causal share of direct advcl links.

Usage:
    python scripts/e1_profile.py data/raw/meci/meci-v0.1-public \
        data/processed/meci_ud

Decides C1 with the rule in CLAIMS.md.
"""

import random
import sys
from collections import Counter, defaultdict

import markers
from meci_loader import LANGS
from ud_features import load_links

random.seed(0)
N_BOOT = 1000


def pct(a, b):
    return 100.0 * a / b if b else float("nan")


def by_doc(links):
    docs = defaultdict(list)
    for l in links:
        docs[(l.pair.split, l.pair.doc)].append(l)
    return list(docs.values())


def boot(docs, stat):
    out = []
    for _ in range(N_BOOT):
        sample = [l for d in random.choices(docs, k=len(docs)) for l in d]
        out.append(stat(sample))
    return out


def ci(values):
    values = sorted(v for v in values if v == v)
    return values[int(0.025 * len(values))], values[int(0.975 * len(values))]


def free_share(links):
    causal = [l for l in links if l.pair.causal]
    return pct(sum(l.E == "free" for l in causal), len(causal))


def odds_ratio(links):
    a = sum(1 for l in links if l.advcl and l.pair.causal) + 0.5
    b = sum(1 for l in links if l.advcl and not l.pair.causal) + 0.5
    c = sum(1 for l in links if not l.advcl and l.pair.causal) + 0.5
    d = sum(1 for l in links if not l.advcl and not l.pair.causal) + 0.5
    return (a / b) / (c / d)


def main(meci_root, parse_root):
    links, stats = load_links(meci_root, parse_root)
    for l in links:
        l.E = l.explicitness()
        l.cls = l.link_class()
        l.advcl = l.direct and l.dep.rel == "advcl"
        l.word = bool(markers.find(l.pair.between(), l.pair.lang))
    per = {lang: [l for l in links if l.pair.lang == lang] for lang in LANGS}

    print("alignment:", {k: f"{v['aligned']}/{v['pairs']}"
                         for k, v in stats.items()})

    print("\nE1. Explicitness of intra-sentence pairs (share of causal pairs)")
    print("lang\tn_causal\tfree%\t95%CI\tbound%\tnone%\t"
          "causal_word%\tfree%_in_NoRel\tcausal_share_free\t"
          "causal_share_bound\tcausal_share_none\tbase%")
    boots = {}
    for lang in LANGS:
        ls = per[lang]
        causal = [l for l in ls if l.pair.causal]
        norel = [l for l in ls if not l.pair.causal]
        e = Counter(l.E for l in causal)
        boots[lang] = boot(by_doc(ls), free_share)
        lo, hi = ci(boots[lang])
        share = {v: pct(sum(l.pair.causal for l in ls if l.E == v),
                        sum(1 for l in ls if l.E == v))
                 for v in ("free", "bound", "none")}
        print(f"{lang}\t{len(causal)}\t{pct(e['free'], len(causal)):.1f}\t"
              f"[{lo:.1f}, {hi:.1f}]\t{pct(e['bound'], len(causal)):.1f}\t"
              f"{pct(e['none'], len(causal)):.1f}\t"
              f"{pct(sum(l.word for l in causal), len(causal)):.1f}\t"
              f"{pct(sum(l.E == 'free' for l in norel), len(norel)):.1f}\t"
              f"{share['free']:.1f}\t{share['bound']:.1f}\t{share['none']:.1f}\t"
              f"{pct(len(causal), len(ls)):.1f}")

    diff = [t - e for t, e in zip(boots["tr"], boots["en"])]
    lo, hi = ci(diff)
    point = free_share(per["tr"]) - free_share(per["en"])
    print(f"\nC1: Turkish free share minus English free share = {point:.1f} "
          f"points, 95% CI [{lo:.1f}, {hi:.1f}]")
    print("C1 rule: Turkish at least 10 points below English ->",
          "MET" if point <= -10 else "NOT MET")
    for lang in ("da", "es", "ur"):
        d = [t - e for t, e in zip(boots[lang], boots["en"])]
        lo, hi = ci(d)
        print(f"  {lang} minus en: "
              f"{free_share(per[lang]) - free_share(per['en']):.1f} "
              f"[{lo:.1f}, {hi:.1f}]")

    classes = ["advcl, finite", "advcl, non-finite", "conj", "other direct",
               "2 steps", "3+ steps", "no path"]
    print("\nLink class: share of causal pairs / causal share of the class")
    print("lang\t" + "\t".join(classes))
    for lang in LANGS:
        ls = per[lang]
        n_c = sum(l.pair.causal for l in ls)
        cells = []
        for c in classes:
            members = [l for l in ls if l.cls == c]
            hit = sum(l.pair.causal for l in members)
            cells.append(f"{pct(hit, n_c):.1f} / {pct(hit, len(members)):.0f}"
                         f" (n={len(members)})")
        print(f"{lang}\t" + "\t".join(cells))

    print("\nE7. Direct advcl link: causal share against the base rate")
    print("lang\tn_advcl\tcausal_share%\tbase%\todds_ratio\t95%CI\t"
          "share_of_causal_pairs%")
    for lang in LANGS:
        ls = per[lang]
        adv = [l for l in ls if l.advcl]
        lo, hi = ci(boot(by_doc(ls), odds_ratio))
        n_c = sum(l.pair.causal for l in ls)
        print(f"{lang}\t{len(adv)}\t"
              f"{pct(sum(l.pair.causal for l in adv), len(adv)):.1f}\t"
              f"{pct(n_c, len(ls)):.1f}\t{odds_ratio(ls):.2f}\t"
              f"[{lo:.2f}, {hi:.2f}]\t"
              f"{pct(sum(l.pair.causal for l in adv), n_c):.1f}")

    print("\nMost frequent free markers on the path, causal pairs "
          "(lemma: count)")
    for lang in LANGS:
        c = Counter()
        for l in per[lang]:
            if l.pair.causal and l.E == "free":
                for t in l.lower:
                    for k in t.kids:
                        if k.rel in ("mark", "case", "cc"):
                            c[(k.lemma or k.form).lower()] += 1
        print(lang, ", ".join(f"{w} {n}" for w, n in c.most_common(12)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
