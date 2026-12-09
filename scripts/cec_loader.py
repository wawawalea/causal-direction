"""Causal pairs from CEC, the Chinese Emergency Corpus (claim C8).

CEC: https://github.com/shijiebei2009/CEC-Corpus

The data handling follows CLAIMS.md -> C8:
- the text of a sentence is the text of its <Sentence> element in
  document order, with whitespace runs that contain a line break or a
  tab removed;
- an event is the <Denoter> of an <Event>;
- a causal pair is an <eRelation relType="Causal"> with cause_eid and
  effect_eid;
- each CEC sentence is parsed as one sentence (scripts/parse_cec.py for
  UDPipe, scripts/parse_cec_stanza.py for Stanza);
- an event covers the tokens that overlap the character span of its
  Denoter; a pair whose event covers no token is dropped and counted.

Usage (prints the counts of pairs):
    python scripts/cec_loader.py data/raw/cec/CEC data/processed/cec_ud
"""

import glob
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter

import conllu

from meci_loader import Event, Pair
from ud_features import Link, Tok

LINE_BREAK_RUN = re.compile(r"\s*[\n\t]\s*")


def clean(piece):
    return LINE_BREAK_RUN.sub("", piece or "")


def read_sentence(sentence):
    """Return (text, {eid: (start, end)}) for one <Sentence> element."""
    parts, spans = [], {}
    length = [0]

    def add(piece):
        piece = clean(piece)
        parts.append(piece)
        length[0] += len(piece)

    def walk(el, eid):
        if el.tag == "Event":
            eid = el.get("eid")
        start = length[0]
        add(el.text)
        for child in el:
            walk(child, eid)
            add(child.tail)
        if el.tag == "Denoter" and eid is not None and eid not in spans:
            spans[eid] = (start, length[0])

    add(sentence.text)
    for child in sentence:
        walk(child, None)
        add(child.tail)
    return "".join(parts), spans


def read_doc(path):
    """Return (sentences, relations) for one CEC file.

    sentences: list of (text, {eid: span}); relations: (cause, effect).
    """
    tree = ET.parse(path)
    sentences = [read_sentence(s) for s in tree.iter("Sentence")]
    relations = [(r.get("cause_eid"), r.get("effect_eid"))
                 for r in tree.iter("eRelation")
                 if r.get("relType") == "Causal"]
    return sentences, relations


def documents(cec_root):
    for path in sorted(glob.glob(os.path.join(cec_root, "**", "*.xml"),
                                 recursive=True)):
        yield os.path.relpath(path, cec_root), path


def sentences_to_parse(cec_root):
    """For each document, the sentences that hold an intra-sentence
    causal pair: {doc: [(index, text), ...]}."""
    out = {}
    for doc, path in documents(cec_root):
        sentences, relations = read_doc(path)
        sent_of = {eid: k for k, (_, spans) in enumerate(sentences)
                   for eid in spans}
        wanted = sorted({sent_of[c] for c, e in relations
                         if c in sent_of and e in sent_of
                         and sent_of[c] == sent_of[e]})
        if wanted:
            out[doc] = [(k, sentences[k][0].replace("\n", " "))
                        for k in wanted]
    return out


def conllu_path(parse_dir, doc):
    return os.path.join(parse_dir, doc.replace(".xml", ".conllu"))


def token_offsets(text, forms):
    """Character span of each token form, or None if a form is not found."""
    out, pos = [], 0
    for form in forms:
        k = text.find(form, pos)
        if k < 0 or text[pos:k].strip():
            return None
        out.append((k, k + len(form)))
        pos = k + len(form)
    return out


def covered(offsets, span):
    s, e = span
    return [i for i, (a, b) in enumerate(offsets) if a < e and b > s]


def read_parse(path):
    out = {}
    with open(path, encoding="utf-8") as f:
        for sent in conllu.parse(f.read()):
            toks = [Tok(i, t) for i, t in
                    enumerate(t for t in sent if isinstance(t["id"], int))]
            for t in toks:
                if t.head >= 0:
                    toks[t.head].kids.append(t)
            out[int(sent.metadata["meci_sent"])] = toks
    return out


def load_cec(cec_root, parse_dir):
    """Return (links, stats). Links hold intra-sentence causal pairs."""
    stats = Counter()
    links = []
    for doc, path in documents(cec_root):
        sentences, relations = read_doc(path)
        sent_of = {eid: k for k, (_, spans) in enumerate(sentences)
                   for eid in spans}
        parse = None
        for cause, effect in relations:
            stats["causal relations"] += 1
            if cause not in sent_of or effect not in sent_of:
                stats["dropped: event without a Denoter"] += 1
                continue
            k = sent_of[cause]
            if sent_of[effect] != k:
                stats["cross-sentence pairs"] += 1
                continue
            stats["intra-sentence pairs"] += 1
            if cause == effect:
                stats["dropped: cause and effect are one event"] += 1
                continue
            if parse is None:
                parse = read_parse(conllu_path(parse_dir, doc))
            toks = parse.get(k)
            if toks is None:
                stats["dropped: sentence not parsed"] += 1
                continue
            text, spans = sentences[k]
            offsets = token_offsets(text, [t.form for t in toks])
            if offsets is None:
                stats["dropped: tokens not found in the text"] += 1
                continue
            cov = {eid: covered(offsets, spans[eid]) for eid in (cause, effect)}
            if not cov[cause] or not cov[effect]:
                stats["dropped: event covers no token"] += 1
                continue
            events = {}
            for eid in (cause, effect):
                s, e = spans[eid]
                events[eid] = Event(eid, text[s:e], k, cov[eid][0],
                                    cov[eid][-1] + 1)
            first, second = sorted(events.values(),
                                   key=lambda ev: (ev.tok_start, ev.tok_end))
            pair = Pair("zh", "all", doc, first, second, causal=True,
                        cause_first=first.eid == cause,
                        sentences={k: [t.form for t in toks]})
            links.append(Link(pair, toks))
            stats["aligned pairs"] += 1
    return links, stats


def main(cec_root, parse_dir):
    links, stats = load_cec(cec_root, parse_dir)
    for key in sorted(stats):
        print(f"{key}\t{stats[key]}")
    print(f"documents with an aligned pair\t"
          f"{len({l.pair.doc for l in links})}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
