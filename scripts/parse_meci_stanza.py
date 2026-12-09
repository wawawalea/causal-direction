"""Parse MECI with Stanza and write one CoNLL-U file per document.

Usage:
    python scripts/parse_meci_stanza.py data/raw/meci/meci-v0.1-public \
        data/processed/meci_stanza

Stanza downloads its models from huggingface.co on the first run.

The output has the format of scripts/parse_meci.py: MECI tokens go to the
tagger and parser unchanged, and each parsed sentence carries a
"# meci_sent" comment with its index in the document.
"""

import glob
import os
import sys

import stanza

LANGS = ("en", "da", "es", "tr", "ur")
PROCESSORS = "tokenize,pos,lemma,depparse"


def read_sentences(path):
    """Sentences of one MECI document, as in scripts/parse_meci.py.

    The function is repeated here so that this script does not need the
    UDPipe library.
    """
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if parts[0] == "Text":
                return parts[1:]
    return []


def to_conllu(index, sentence):
    lines = [f"# meci_sent = {index}"]
    for w in sentence.words:
        lines.append("\t".join([
            str(w.id), w.text, w.lemma or "_", w.upos or "_", w.xpos or "_",
            w.feats or "_", str(w.head), w.deprel or "_", "_", "_"]))
    return "\n".join(lines) + "\n\n"


def main(meci_root, out_root):
    for lang in LANGS:
        stanza.download(lang, processors=PROCESSORS)
        nlp = stanza.Pipeline(lang, processors=PROCESSORS,
                              tokenize_pretokenized=True)
        n_docs = n_sents = 0
        for split in ("train", "dev", "test"):
            out_dir = os.path.join(out_root, lang, split)
            os.makedirs(out_dir, exist_ok=True)
            pattern = os.path.join(meci_root, f"causal-{lang}", split, "*.tsvx")
            for path in sorted(glob.glob(pattern)):
                sentences = read_sentences(path)
                kept = [(i, s.split(" ")) for i, s in enumerate(sentences)
                        if s.strip()]
                for index, tokens in kept:
                    if any(not t.strip() for t in tokens):
                        raise SystemExit(f"{path}: empty token in sentence "
                                         f"{index}")
                doc = nlp([tokens for _, tokens in kept])
                if len(doc.sentences) != len(kept):
                    raise SystemExit(f"{path}: sentence count mismatch")
                name = os.path.basename(path).replace(".ann.tsvx", ".conllu")
                with open(os.path.join(out_dir, name), "w",
                          encoding="utf-8") as out:
                    for (index, tokens), sentence in zip(kept, doc.sentences):
                        if len(sentence.words) != len(tokens):
                            raise SystemExit(f"{path}: token count mismatch "
                                             f"in sentence {index}")
                        out.write(to_conllu(index, sentence))
                n_docs += 1
                n_sents += len(kept)
        print(f"{lang}\t{n_docs} docs\t{n_sents} sentences")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
