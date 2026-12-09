"""Parse the CEC sentences that hold an intra-sentence causal pair, with Stanza.

Usage:
    python scripts/parse_cec_stanza.py data/raw/cec/CEC data/processed/cec_stanza

Each CEC sentence is parsed as one sentence: sentence splitting is off,
and Stanza's own tokenizer segments the words. Each parsed sentence
carries a "# meci_sent" comment with its index in the document, in the
format of scripts/parse_meci_stanza.py.
"""

import os
import sys

import stanza

from cec_loader import conllu_path, sentences_to_parse

PROCESSORS = "tokenize,pos,lemma,depparse"


def to_conllu(index, sentence):
    lines = [f"# meci_sent = {index}"]
    for w in sentence.words:
        lines.append("\t".join([
            str(w.id), w.text, w.lemma or "_", w.upos or "_", w.xpos or "_",
            w.feats or "_", str(w.head), w.deprel or "_", "_", "_"]))
    return "\n".join(lines) + "\n\n"


def main(cec_root, out_dir):
    stanza.download("zh-hans", processors=PROCESSORS)
    nlp = stanza.Pipeline("zh-hans", processors=PROCESSORS,
                          tokenize_no_ssplit=True)
    n_docs = n_sents = 0
    for doc, items in sentences_to_parse(cec_root).items():
        parsed = nlp("\n\n".join(t for _, t in items))
        if len(parsed.sentences) != len(items):
            raise SystemExit(f"{doc}: sentence count mismatch")
        target = conllu_path(out_dir, doc)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            for (k, _), sentence in zip(items, parsed.sentences):
                f.write(to_conllu(k, sentence))
        n_docs += 1
        n_sents += len(items)
    print(f"zh\t{n_docs} docs\t{n_sents} sentences")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
