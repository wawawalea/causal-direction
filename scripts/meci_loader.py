"""Load MECI .tsvx files into one record per event pair.

Each causal pair appears twice in the release (CauseEffect and EffectCause).
The loader keeps one record per unordered pair and stores the direction.
"""

import glob
import os
from dataclasses import dataclass

LANGS = ("en", "da", "es", "tr", "ur")
SPLITS = ("train", "dev", "test")


@dataclass
class Event:
    eid: str
    word: str
    sent: int
    tok_start: int
    tok_end: int


@dataclass
class Pair:
    lang: str
    split: str
    doc: str
    first: Event
    second: Event
    causal: bool
    cause_first: bool
    sentences: list

    @property
    def intra(self):
        return self.first.sent == self.second.sent

    def between(self):
        """Tokens strictly between the two events (same sentence only)."""
        toks = self.sentences[self.first.sent]
        return toks[self.first.tok_end:self.second.tok_start]

    def before(self, k):
        toks = self.sentences[self.first.sent]
        return toks[max(0, self.first.tok_start - k):self.first.tok_start]

    def token_distance(self):
        if self.intra:
            return self.second.tok_start - self.first.tok_end
        gap = len(self.sentences[self.first.sent]) - self.first.tok_end
        for s in range(self.first.sent + 1, self.second.sent):
            gap += len(self.sentences[s])
        return gap + self.second.tok_start


def _locate(raw_sentences, offset, word):
    start = 0
    for i, sentence in enumerate(raw_sentences):
        end = start + len(sentence)
        if offset < end or (offset == end and i == len(raw_sentences) - 1):
            local = offset - start
            tok_start = sentence[:local].count(" ")
            return i, tok_start, tok_start + len(word.split(" "))
        start = end + 1
    raise ValueError("offset outside text")


def load_doc(path, lang, split):
    raw_sentences, events, rows = [], {}, []
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if parts[0] == "Text":
                raw_sentences = parts[1:]
            elif parts[0] == "Event":
                events[parts[1]] = (parts[2], int(parts[4]))
            elif parts[0] == "Relation":
                rows.append((parts[1], parts[2], parts[3]))
    sentences = [s.split(" ") if s else [] for s in raw_sentences]
    located = {}
    for eid, (word, offset) in events.items():
        sent, a, b = _locate(raw_sentences, offset, word)
        located[eid] = Event(eid, word, sent, a, b)

    doc = os.path.basename(path)
    seen, pairs = {}, []
    for a, b, label in rows:
        key = tuple(sorted((a, b)))
        if key in seen:
            continue
        ea, eb = located[a], located[b]
        first, second = sorted((ea, eb), key=lambda e: (e.sent, e.tok_start))
        if label == "CauseEffect":
            cause = ea
        elif label == "EffectCause":
            cause = eb
        else:
            cause = None
        seen[key] = True
        pairs.append(Pair(
            lang, split, doc, first, second,
            causal=cause is not None,
            cause_first=cause is first if cause is not None else False,
            sentences=sentences,
        ))
    return pairs


def load(root, langs=LANGS, splits=SPLITS):
    pairs = []
    for lang in langs:
        for split in splits:
            pattern = os.path.join(root, f"causal-{lang}", split, "*.tsvx")
            for path in sorted(glob.glob(pattern)):
                pairs.extend(load_doc(path, lang, split))
    return pairs
