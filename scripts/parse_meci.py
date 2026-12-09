"""Parse MECI with UDPipe 1 and write one CoNLL-U file per document.

Usage:
    python scripts/parse_meci.py data/raw/meci/meci-v0.1-public \
        data/raw/udpipe data/processed/meci_ud

MECI sentences are already tokenized. The script passes the tokens to the
tagger and parser unchanged, so token i of a parsed sentence is token i of
the MECI sentence. Empty sentences are skipped; each parsed sentence carries
a "# meci_sent" comment with its index in the document.
"""

import glob
import os
import sys

from ufal.udpipe import Model, Pipeline, ProcessingError

MODELS = {
    "en": "english-ewt.udpipe",
    "da": "danish-ddt.udpipe",
    "es": "spanish-ancora.udpipe",
    "tr": "turkish-imst.udpipe",
    "ur": "urdu-udtb.udpipe",
}


def read_sentences(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if parts[0] == "Text":
                return parts[1:]
    return []


def main(meci_root, model_dir, out_root):
    for lang, model_file in MODELS.items():
        model = Model.load(os.path.join(model_dir, model_file))
        if model is None:
            raise SystemExit(f"cannot load {model_file}")
        pipeline = Pipeline(model, "horizontal", Pipeline.DEFAULT,
                            Pipeline.DEFAULT, "conllu")
        error = ProcessingError()
        n_docs = n_sents = 0
        for split in ("train", "dev", "test"):
            out_dir = os.path.join(out_root, lang, split)
            os.makedirs(out_dir, exist_ok=True)
            pattern = os.path.join(meci_root, f"causal-{lang}", split, "*.tsvx")
            for path in sorted(glob.glob(pattern)):
                sentences = read_sentences(path)
                kept = [(i, s) for i, s in enumerate(sentences) if s.strip()]
                text = "\n".join(s for _, s in kept) + "\n"
                parsed = pipeline.process(text, error)
                if error.occurred():
                    raise SystemExit(f"{path}: {error.message}")
                blocks = [b for b in parsed.strip().split("\n\n") if b.strip()]
                if len(blocks) != len(kept):
                    raise SystemExit(f"{path}: sentence count mismatch")
                name = os.path.basename(path).replace(".ann.tsvx", ".conllu")
                with open(os.path.join(out_dir, name), "w",
                          encoding="utf-8") as out:
                    for (index, _), block in zip(kept, blocks):
                        out.write(f"# meci_sent = {index}\n{block}\n\n")
                n_docs += 1
                n_sents += len(kept)
        print(f"{lang}\t{n_docs} docs\t{n_sents} sentences")


if __name__ == "__main__":
    main(*sys.argv[1:4])
