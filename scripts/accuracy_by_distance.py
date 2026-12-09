"""Accuracy of the three rules against two kinds of distance.

Usage: python scripts/accuracy_by_distance.py MECI_ROOT MECI_PARSE CEC_ROOT CEC_PARSE OUT_CSV

Language distance: the share of verb dependents (obj, iobj, obl, advcl,
ccomp, xcomp attached to a VERB) that precede their verb, over every parsed
sentence of the language, minus the same share for English. This is a
measure of head direction in the verb phrase. Pair distance: the number of
arcs on the dependency path between the two events.

Accuracy is computed on intra-sentence causal pairs, English on dev and
test, the other languages on all pairs, with the tables and models fitted on
English train. Descriptive; not a registered experiment.
"""

import csv
import glob
import os
import sys
from collections import defaultdict

import conllu

from cec_loader import load_cec
from direction_lr import decide_lr, fit_a, fit_b
from direction_paths import decide, fit_models
from ud_features import load_links

LANGS = ["en", "da", "es", "tr", "ur"]
BUCKETS = ["1", "2", "3", "4+"]


VERB_DEPS = {"obj", "iobj", "obl", "advcl", "ccomp", "xcomp"}


def dep_first_share(paths):
    before = total = 0
    for path in paths:
        with open(path, encoding="utf-8") as f:
            for sent in conllu.parse(f.read()):
                toks = {t["id"]: t for t in sent if isinstance(t["id"], int)}
                for t in toks.values():
                    head = toks.get(t["head"])
                    if (head is None or head["upos"] != "VERB"
                            or t["deprel"].split(":")[0] not in VERB_DEPS):
                        continue
                    total += 1
                    before += t["id"] < t["head"]
    return 100 * before / total


def bucket(n):
    return str(n) if n < 4 else "4+"


def main(meci_root, meci_parse, cec_root, cec_parse, out_csv):
    links, _ = load_links(meci_root, meci_parse, langs=LANGS)
    causal, model, fork_model = fit_models(links)
    en_train = [l for l in causal
                if l.pair.lang == "en" and l.pair.split == "train"]
    model_a = fit_a([l for l in en_train if l.direct])
    model_b = fit_b([l for l in en_train if l.shape == "fork"])
    zh, _ = load_cec(cec_root, cec_parse)

    pools = {lang: [l for l in causal if l.pair.lang == lang
                    and not (lang == "en" and l.pair.split == "train")]
             for lang in LANGS}
    pools["zh"] = zh
    shares = {lang: dep_first_share(glob.glob(
        os.path.join(meci_parse, lang, "**", "*.conllu"), recursive=True))
        for lang in LANGS}
    shares["zh"] = dep_first_share(glob.glob(
        os.path.join(cec_parse, "**", "*.conllu"), recursive=True))

    rows = []
    for lang, pool in pools.items():
        groups = defaultdict(lambda: [0, 0, 0, 0])
        for l in pool:
            if l.top is None or l.length == 0:
                continue
            g = groups[bucket(l.length)]
            m1, _ = decide(l, model, fork_model)
            m2, _ = decide_lr(l, model_a, model_b)
            gold = l.pair.cause_first
            g[0] += 1
            g[1] += gold
            g[2] += m1 == gold
            g[3] += m2 == gold
        for b in BUCKETS:
            n, o, a1, a2 = groups[b]
            rows.append({"lang": lang,
                         "dep_first": round(shares[lang], 1),
                         "distance": round(shares[lang] - shares["en"], 1),
                         "path_length": b, "n": n,
                         "order": round(100 * o / n, 1) if n else "",
                         "method1": round(100 * a1 / n, 1) if n else "",
                         "method2": round(100 * a2 / n, 1) if n else ""})
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main(*sys.argv[1:6])
