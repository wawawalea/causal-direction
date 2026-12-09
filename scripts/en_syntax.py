"""English-only syntactic profile of MECI gold pairs, using spaCy.

Usage:
    python scripts/en_syntax.py data/raw/meci/meci-v0.1-public

spaCy labels are not UD labels. This script is a quick check on English.
The main pipeline uses Stanza and UD.

Prints:
  E  part of speech of the two event words
  F  dependency link between the two events
  G  causal markers: found between the events vs attached to the dependency path
  H  events under negation, modality, conditionals and attribution
"""

import sys
from collections import Counter, defaultdict

import spacy
from spacy.tokens import Doc

import markers
from meci_loader import load

REPORT_LEMMAS = {
    "say", "state", "report", "claim", "believe", "think", "tell", "announce",
    "suggest", "argue", "conclude", "find", "determine", "allege", "suspect",
    "speculate", "estimate", "confirm", "deny", "note", "indicate", "reveal",
    "show", "explain", "declare", "warn", "fear", "expect", "assume", "know",
    "consider", "accuse", "blame", "attribute", "testify", "admit", "rule",
}
MODALS = {"may", "might", "could", "would", "should", "can", "must"}


def pct(a, b):
    return 100.0 * a / b if b else float("nan")


def head_of(span_tokens):
    inside = {t.i for t in span_tokens}
    for t in span_tokens:
        if t.head.i not in inside or t.head.i == t.i:
            return t
    return span_tokens[-1]


def chain(tok):
    out = [tok]
    while tok.head.i != tok.i:
        tok = tok.head
        out.append(tok)
    return out


def path_between(a, b):
    up_a, up_b = chain(a), chain(b)
    ids_b = {t.i: k for k, t in enumerate(up_b)}
    for k, t in enumerate(up_a):
        if t.i in ids_b:
            return up_a[:k + 1], up_b[:ids_b[t.i] + 1]
    return None, None


def link_type(a, b):
    if b.head.i == a.i:
        return f"second <-{b.dep_}- first"
    if a.head.i == b.i:
        return f"first <-{a.dep_}- second"
    up_a, up_b = path_between(a, b)
    if up_a is None:
        return "no path"
    length = len(up_a) + len(up_b) - 2
    return "path length 2" if length == 2 else "path length 3+"


def pos_class(tok):
    if tok.pos_ in ("NOUN", "PROPN"):
        return "N"
    if tok.pos_ in ("VERB", "AUX"):
        return "V"
    return "other"


def scope_flags(tok):
    flags = set()
    kids = list(tok.children)
    if any(k.dep_ == "neg" for k in kids) or any(
            k.dep_ == "det" and k.lower_ == "no" for k in kids):
        flags.add("negation")
    if any(k.tag_ == "MD" and k.lower_ in MODALS for k in kids):
        flags.add("modal")
    for node in chain(tok):
        if any(k.dep_ == "mark" and k.lower_ in ("if", "unless")
               for k in node.children):
            flags.add("conditional")
        if node.dep_ == "ccomp" and node.head.lemma_ in REPORT_LEMMAS:
            flags.add("attribution")
    sent = tok.sent
    for t in sent:
        if t.lower_ == "according" and t.i + 1 < len(tok.doc) \
                and tok.doc[t.i + 1].lower_ == "to":
            flags.add("attribution")
    return flags


def main(root):
    nlp = spacy.load("en_core_web_sm")
    pairs = [p for p in load(root, langs=("en",)) if p.intra]
    cache = {}

    def parse(p):
        key = (p.doc, p.first.sent)
        if key not in cache:
            doc = Doc(nlp.vocab, words=p.sentences[p.first.sent])
            for _, pipe in nlp.pipeline:
                doc = pipe(doc)
            cache[key] = doc
        return cache[key]

    pos_counts = defaultdict(Counter)
    link_counts = defaultdict(Counter)
    marker_stats = {"between": Counter(), "on_path": Counter()}
    scope_counts = defaultdict(Counter)
    examples = defaultdict(list)
    n = Counter()

    for p in pairs:
        doc = parse(p)
        a = head_of(list(doc[p.first.tok_start:p.first.tok_end]))
        b = head_of(list(doc[p.second.tok_start:p.second.tok_end]))
        label = "causal" if p.causal else "norel"
        n[label] += 1
        pos_counts[label][pos_class(a) + "-" + pos_class(b)] += 1
        link_counts[label][link_type(a, b)] += 1

        between = [t.text for t in doc[p.first.tok_end:p.second.tok_start]]
        has_between = bool(markers.find(between, "en"))
        up_a, up_b = path_between(a, b)
        on_path = False
        if up_a is not None:
            nodes = {t.i for t in up_a + up_b}
            attached = [t for t in doc
                        if t.i in nodes or t.head.i in nodes
                        or t.head.head.i in nodes and t.head.dep_ in
                        ("prep", "pcomp", "advmod", "amod")]
            attached = sorted(attached, key=lambda t: t.i)
            on_path = bool(markers.find(
                [t.text for t in attached
                 if t.i not in (a.i, b.i)], "en"))
        for name, flag in (("between", has_between), ("on_path", on_path)):
            if flag:
                marker_stats[name][label] += 1
        if has_between and not on_path and p.causal is False:
            examples["between_only_norel"].append((p, a, b))
        if on_path and p.causal:
            examples["on_path_causal"].append((p, a, b))

        flags = scope_flags(a) | scope_flags(b)
        for f in flags:
            scope_counts[label][f] += 1
        if flags:
            scope_counts[label]["any"] += 1
        if p.causal:
            for f in flags:
                examples[f].append((p, a, b))
            if not has_between:
                examples["no_marker_causal"].append((p, a, b))

    print("\nE. Part of speech of (first event, second event), intra-sentence English")
    print("pattern\tcausal%\tnorel%\tS% (causal share of pattern)")
    keys = sorted(set(pos_counts["causal"]) | set(pos_counts["norel"]),
                  key=lambda k: -pos_counts["causal"][k])
    for k in keys:
        c, r = pos_counts["causal"][k], pos_counts["norel"][k]
        print(f"{k}\t{pct(c, n['causal']):.1f}\t{pct(r, n['norel']):.1f}"
              f"\t{pct(c, c + r):.1f}")
    noun_any = sum(v for k, v in pos_counts["causal"].items() if "N" in k)
    print(f"causal pairs with at least one noun event: "
          f"{pct(noun_any, n['causal']):.1f}%")

    print("\nF. Dependency link between the two event heads")
    print("link\tcausal_n\tcausal%\tnorel%\tS%")
    keys = sorted(set(link_counts["causal"]) | set(link_counts["norel"]),
                  key=lambda k: -link_counts["causal"][k])
    shown = 0
    for k in keys:
        c, r = link_counts["causal"][k], link_counts["norel"][k]
        if c + r < 15:
            continue
        print(f"{k}\t{c}\t{pct(c, n['causal']):.1f}\t{pct(r, n['norel']):.1f}"
              f"\t{pct(c, c + r):.1f}")
        shown += 1

    print("\nG. Causal marker between the events vs attached to the dependency path")
    print("where\tcausal_covered%\tnorel_covered%\tS%")
    for name in ("between", "on_path"):
        c, r = marker_stats[name]["causal"], marker_stats[name]["norel"]
        print(f"{name}\t{pct(c, n['causal']):.1f}\t{pct(r, n['norel']):.1f}"
              f"\t{pct(c, c + r):.1f}")
    print(f"base rate\t\t\t{pct(n['causal'], n['causal'] + n['norel']):.1f}")

    print("\nH. Pairs with at least one event under each scope")
    print("scope\tcausal_n\tcausal%\tnorel%")
    for f in ("negation", "modal", "conditional", "attribution", "any"):
        c, r = scope_counts["causal"][f], scope_counts["norel"][f]
        print(f"{f}\t{c}\t{pct(c, n['causal']):.1f}\t{pct(r, n['norel']):.1f}")

    print(f"\nn causal = {n['causal']}, n norel = {n['norel']}")

    import random
    random.seed(1)
    for name in ("attribution", "negation", "modal", "conditional",
                 "no_marker_causal", "on_path_causal", "between_only_norel"):
        items = examples[name]
        print(f"\n--- examples: {name} ({len(items)}) ---")
        for p, a, b in random.sample(items, min(6, len(items))):
            sent = " ".join(p.sentences[p.first.sent])
            direction = ("first=cause" if p.cause_first else "second=cause") \
                if p.causal else "norel"
            print(f"[{a.text} | {b.text} | {direction}] {sent[:260]}")


if __name__ == "__main__":
    sys.path.insert(0, "scripts")
    main(sys.argv[1])
