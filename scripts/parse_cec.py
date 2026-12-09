"""Parse the CEC sentences that hold an intra-sentence causal pair, with UDPipe.

Usage:
    python scripts/parse_cec.py data/raw/cec/CEC \
        data/raw/udpipe/chinese-gsdsimp.udpipe data/processed/cec_ud

Each CEC sentence is parsed as one sentence with the model's own
tokenizer. Each parsed sentence carries a "# meci_sent" comment with its
index in the document, as in scripts/parse_meci.py.
"""

import os
import sys

import conllu
from ufal.udpipe import Model, Pipeline, ProcessingError

from cec_loader import conllu_path, sentences_to_parse


def main(cec_root, model_path, out_dir):
    model = Model.load(model_path)
    if model is None:
        raise SystemExit(f"cannot load {model_path}")
    pipe = Pipeline(model, "tokenizer=presegmented", Pipeline.DEFAULT,
                    Pipeline.DEFAULT, "conllu")
    n_docs = n_sents = 0
    for doc, items in sentences_to_parse(cec_root).items():
        err = ProcessingError()
        text = "\n".join(t for _, t in items) + "\n"
        parsed = conllu.parse(pipe.process(text, err))
        if err.occurred() or len(parsed) != len(items):
            raise SystemExit(f"{doc}: parser error or sentence count mismatch")
        target = conllu_path(out_dir, doc)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            for (k, _), sent in zip(items, parsed):
                sent.metadata = {"meci_sent": str(k)}
                f.write(sent.serialize())
        n_docs += 1
        n_sents += len(items)
    print(f"zh\t{n_docs} docs\t{n_sents} sentences")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
