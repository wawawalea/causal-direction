"""Compare UDPipe output with UD gold on a test set.

Usage:
    python scripts/parser_check.py MODEL.udpipe GOLD.conllu

The gold tokens are passed to the tagger and parser unchanged. The UDPipe
models were trained on UD 2.5. The gold files come from the current UD
release, so later annotation changes lower the scores.
"""

import sys
from collections import Counter

import conllu
from ufal.udpipe import Model, Pipeline, ProcessingError


def words(sentence):
    return [t for t in sentence if isinstance(t["id"], int)]


def feat(token, name):
    return (token["feats"] or {}).get(name)


def main(model_path, gold_path):
    with open(gold_path, encoding="utf-8") as f:
        gold = [words(s) for s in conllu.parse(f.read())]
    gold = [s for s in gold if s and all(" " not in t["form"] for t in s)]
    text = "\n".join(" ".join(t["form"] for t in s) for s in gold) + "\n"
    model = Model.load(model_path)
    pipeline = Pipeline(model, "horizontal", Pipeline.DEFAULT,
                        Pipeline.DEFAULT, "conllu")
    error = ProcessingError()
    pred = [words(s) for s in conllu.parse(pipeline.process(text, error))]
    assert len(pred) == len(gold), (len(pred), len(gold))

    c = Counter()
    for g_sent, p_sent in zip(gold, pred):
        assert len(g_sent) == len(p_sent)
        for g, p in zip(g_sent, p_sent):
            c["tokens"] += 1
            c["upos"] += g["upos"] == p["upos"]
            same_head = g["head"] == p["head"]
            g_rel = g["deprel"].split(":")[0]
            p_rel = p["deprel"].split(":")[0]
            c["uas"] += same_head
            c["las"] += same_head and g_rel == p_rel
            if g_rel == "advcl":
                c["advcl_gold"] += 1
                c["advcl_hit"] += same_head and p_rel == "advcl"
                c["advcl_label_hit"] += p_rel == "advcl"
            if p_rel == "advcl":
                c["advcl_pred"] += 1
                c["advcl_pred_right"] += same_head and g_rel == "advcl"
            if g["upos"] in ("VERB", "AUX"):
                c["verbs"] += 1
                c["verbform"] += feat(g, "VerbForm") == feat(p, "VerbForm")
            if feat(g, "VerbForm") == "Conv":
                c["conv_gold"] += 1
                c["conv_hit"] += feat(p, "VerbForm") == "Conv"
            for rel in ("mark", "case", "cc"):
                if g_rel == rel:
                    c[f"{rel}_gold"] += 1
                    c[f"{rel}_hit"] += same_head and p_rel == rel

    def pct(a, b):
        return f"{100 * c[a] / c[b]:.1f}" if c[b] else "n/a"

    print(f"sentences {len(gold)}  tokens {c['tokens']}")
    print(f"UPOS {pct('upos', 'tokens')}  UAS {pct('uas', 'tokens')}  "
          f"LAS {pct('las', 'tokens')}")
    print(f"advcl recall {pct('advcl_hit', 'advcl_gold')} "
          f"(label only {pct('advcl_label_hit', 'advcl_gold')}), "
          f"precision {pct('advcl_pred_right', 'advcl_pred')}, "
          f"gold n {c['advcl_gold']}")
    print(f"VerbForm accuracy on verbs {pct('verbform', 'verbs')}  "
          f"converb recall {pct('conv_hit', 'conv_gold')} (n {c['conv_gold']})")
    print("attachment recall: " + "  ".join(
        f"{r} {pct(r + '_hit', r + '_gold')}" for r in ("mark", "case", "cc")))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
