"""Join MECI pairs with their UD parses and compute link features.

The parses come from scripts/parse_meci.py. Token i of a parsed sentence is
token i of the MECI sentence.
"""

import os

import conllu

from meci_loader import LANGS, SPLITS, load

NONFINITE = {"Conv", "Part", "Inf", "Ger", "Vnoun", "Sup"}
FREE_RELS = {"mark", "case", "cc"}


class Tok:
    __slots__ = ("i", "form", "lemma", "upos", "feats", "head", "rel", "kids")

    def __init__(self, i, t):
        self.i = i
        self.form = t["form"]
        self.lemma = t["lemma"]
        self.upos = t["upos"]
        self.feats = t["feats"] or {}
        self.head = t["head"] - 1
        self.rel = t["deprel"].split(":")[0]
        self.kids = []


def normalize(sentence, lang):
    """Map the UD 2.5 Turkish label for converb clauses to advcl.

    UD 2.5 Turkish IMST labels a converb clause as nmod or obl. Later
    releases label it advcl. The model follows UD 2.5. On the UD Turkish
    IMST test set, this rule finds gold advcl tokens with label precision
    86% and label recall 52% (precision 69% and recall 41% when the head
    must also match).
    """
    if lang != "tr":
        return
    for t in sentence:
        if t.rel in ("nmod", "obl") and t.feats.get("VerbForm") == "Conv":
            t.rel = "advcl"


def read_doc(path, lang):
    out = {}
    with open(path, encoding="utf-8") as f:
        for sent in conllu.parse(f.read()):
            index = int(sent.metadata["meci_sent"])
            toks = [Tok(k, t) for k, t in
                    enumerate(t for t in sent if isinstance(t["id"], int))]
            normalize(toks, lang)
            for t in toks:
                if t.head >= 0:
                    toks[t.head].kids.append(t)
            out[index] = toks
    return out


def is_nonfinite(t):
    form = t.feats.get("VerbForm")
    if form in NONFINITE:
        return True
    if form is None and t.upos == "VERB":
        return not any(k in t.feats for k in ("Mood", "Tense", "Person"))
    return False


def chain(sentence, t):
    out, seen = [t], {t.i}
    while t.head >= 0 and t.head not in seen:
        t = sentence[t.head]
        out.append(t)
        seen.add(t.i)
    return out


def node_type(t):
    """Link type of a node: relation, POS, VerbForm, mark and case.

    A link type contains no word and no word order.
    """
    return (t.rel, t.upos, t.feats.get("VerbForm", "-"),
            any(k.rel == "mark" for k in t.kids),
            any(k.rel == "case" for k in t.kids))


class Link:
    """Dependency facts about one intra-sentence pair."""

    def __init__(self, pair, sentence):
        self.pair = pair
        self.sent = sentence
        self.a = self._head(pair.first)
        self.b = self._head(pair.second)
        up_a, up_b = chain(sentence, self.a), chain(sentence, self.b)
        pos_b = {t.i: k for k, t in enumerate(up_b)}
        self.top = None
        self.lower = []
        self.branch_a = self.branch_b = None
        for k, t in enumerate(up_a):
            if t.i in pos_b:
                self.top = t
                self.lower = up_a[:k] + up_b[:pos_b[t.i]]
                self.length = k + pos_b[t.i]
                # Branch node: the child of the top node on the path to
                # an event. None when the event is the top node.
                if k > 0:
                    self.branch_a = up_a[k - 1]
                if pos_b[t.i] > 0:
                    self.branch_b = up_b[pos_b[t.i] - 1]
                break
        self.dep = self.gov = None
        if self.b.head == self.a.i:
            self.dep, self.gov = self.b, self.a
        elif self.a.head == self.b.i:
            self.dep, self.gov = self.a, self.b

    def _head(self, event):
        span = self.sent[event.tok_start:event.tok_end]
        inside = {t.i for t in span}
        for t in span:
            if t.head not in inside:
                return t
        return span[-1]

    @property
    def direct(self):
        return self.dep is not None

    @property
    def dep_is_first(self):
        return self.dep is self.a

    def link_class(self):
        if self.top is None:
            return "no path"
        if self.direct:
            if self.dep.rel == "advcl":
                return ("advcl, non-finite" if is_nonfinite(self.dep)
                        else "advcl, finite")
            if self.dep.rel == "conj":
                return "conj"
            return "other direct"
        return "2 steps" if self.length == 2 else "3+ steps"

    def explicitness(self):
        """E value as fixed in CLAIMS.md on 2026-11-10."""
        if self.top is None:
            return "none"
        lo, hi = self.a.i, self.b.i
        for t in self.lower:
            if any(k.rel in FREE_RELS for k in t.kids):
                return "free"
        if self.top is self.a or self.top is self.b:
            if any(k.rel in FREE_RELS and lo < k.i < hi
                   for k in self.top.kids):
                return "free"
        for t in self.lower:
            if t.feats.get("VerbForm") == "Conv" \
                    or t.feats.get("Voice") == "Cau" \
                    or (t.rel == "advcl" and is_nonfinite(t)):
                return "bound"
        return "none"

    def link_type(self):
        return node_type(self.dep)

    @property
    def shape(self):
        """Shape of the path, as defined in CLAIMS.md -> C6.

        "direct": one event is the head of the other.
        "chain": one event is the top node, two or more steps apart.
        "fork": neither event is the top node.
        "same": both events map to the same token.
        "no path": the two events have no common ancestor.
        """
        if self.top is None:
            return "no path"
        if self.a is self.b:
            return "same"
        if self.direct:
            return "direct"
        if self.branch_a is None or self.branch_b is None:
            return "chain"
        return "fork"

    @property
    def low(self):
        """Lower event of a direct link or a chain."""
        return self.a if self.branch_a is not None else self.b

    @property
    def low_branch(self):
        """Branch node above the lower event. For a direct link this is
        the lower event itself."""
        return self.branch_a if self.branch_a is not None else self.branch_b

    @property
    def low_is_first(self):
        return self.low is self.a


def load_links(meci_root, parse_root, langs=LANGS, splits=SPLITS):
    """Return (links, stats). Only intra-sentence pairs get a Link."""
    pairs = load(meci_root, langs=langs, splits=splits)
    cache, links = {}, []
    stats = {lang: {"pairs": 0, "aligned": 0} for lang in langs}
    for p in pairs:
        if not p.intra:
            continue
        key = (p.lang, p.split, p.doc)
        if key not in cache:
            name = p.doc.replace(".ann.tsvx", ".conllu")
            cache[key] = read_doc(
                os.path.join(parse_root, p.lang, p.split, name), p.lang)
        sentence = cache[key].get(p.first.sent)
        stats[p.lang]["pairs"] += 1
        if sentence is None or len(sentence) != len(p.sentences[p.first.sent]):
            continue
        stats[p.lang]["aligned"] += 1
        links.append(Link(p, sentence))
    return links, stats
