"""Count events and causal pairs per language and split in MECI.

Usage:
    python scripts/meci_stats.py data/raw/meci/meci-v0.1-public

The script also checks that every event offset points at the event word
in the document text. MECI joins the sentences of a document with a single
space when it computes offsets.
"""

import glob
import os
import sys

CAUSAL_LABELS = ("CauseEffect", "EffectCause")


def parse(path):
    sentences, events, relations = [], {}, []
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if parts[0] == "Text":
                sentences = parts[1:]
            elif parts[0] == "Event":
                events[parts[1]] = (parts[2], int(parts[4]))
            elif parts[0] == "Relation":
                relations.append((parts[1], parts[2], parts[3]))
    return sentences, events, relations


def sentence_index(sentences, offset):
    start = 0
    for i, sentence in enumerate(sentences):
        end = start + len(sentence)
        if offset <= end:
            return i
        start = end + 1
    return len(sentences) - 1


def main(root):
    header = [
        "lang", "split", "docs", "events", "bad_offsets", "multiword_events",
        "causal_pairs", "norel_pairs", "intra_causal", "inter_causal",
    ]
    print("\t".join(header))
    for lang_dir in sorted(glob.glob(os.path.join(root, "causal-*"))):
        lang = os.path.basename(lang_dir).split("-")[1]
        for split in ("train", "dev", "test"):
            files = sorted(glob.glob(os.path.join(lang_dir, split, "*.tsvx")))
            n_events = bad = multi = intra = inter = 0
            causal, norel = set(), set()
            for path in files:
                sentences, events, relations = parse(path)
                text = " ".join(sentences)
                n_events += len(events)
                for word, offset in events.values():
                    if text[offset:offset + len(word)] != word:
                        bad += 1
                    if " " in word:
                        multi += 1
                for a, b, label in relations:
                    key = (path,) + tuple(sorted((a, b)))
                    if label in CAUSAL_LABELS:
                        if key in causal:
                            continue
                        causal.add(key)
                        same = (
                            sentence_index(sentences, events[a][1])
                            == sentence_index(sentences, events[b][1])
                        )
                        if same:
                            intra += 1
                        else:
                            inter += 1
                    elif label == "NoRel":
                        norel.add(key)
            row = [
                lang, split, len(files), n_events, bad, multi,
                len(causal), len(norel), intra, inter,
            ]
            print("\t".join(str(x) for x in row))


if __name__ == "__main__":
    main(sys.argv[1])
