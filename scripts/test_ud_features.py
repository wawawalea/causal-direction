"""Checks for the path shape and the branch node on hand-written parses.

Usage:
    python scripts/test_ud_features.py

The parses below are written by hand, so the checks need no parser model.
"""

import os
import tempfile

from direction_paths import decide, fit_fork, predict_fork
from meci_loader import Event, Pair
from ud_features import Link, node_type, read_doc

# Columns: id, form, upos, feats, head, deprel.
SENTENCES = {
    0: """
1 57 NUM _ 3 nsubj
2 were AUX VerbForm=Fin 3 aux
3 killed VERB VerbForm=Part 0 root
4 in ADP _ 6 case
5 the DET _ 6 det
6 crash NOUN _ 3 obl
""",
    1: """
1 He PRON _ 2 nsubj
2 died VERB VerbForm=Fin 0 root
3 after SCONJ _ 6 mark
4 the DET _ 5 det
5 car NOUN _ 6 nsubj
6 hit VERB VerbForm=Fin 2 advcl
7 a DET _ 8 det
8 tree NOUN _ 6 obj
""",
    2: """
1 The DET _ 2 det
2 storm NOUN _ 3 nsubj
3 caused VERB VerbForm=Fin 0 root
4 the DET _ 5 det
5 flooding NOUN _ 3 obj
""",
    3: """
1 The DET _ 2 det
2 fire NOUN _ 7 nsubj
3 that PRON _ 4 nsubj
4 started VERB VerbForm=Fin 2 acl:relcl
5 at ADP _ 6 case
6 night NOUN _ 4 obl
7 destroyed VERB VerbForm=Fin 0 root
8 the DET _ 9 det
9 house NOUN _ 7 obj
""",
}


def to_conllu(index, rows):
    lines = [f"# meci_sent = {index}"]
    for row in rows.strip().split("\n"):
        i, form, upos, feats, head, rel = row.split()
        lines.append("\t".join(
            [i, form, form, upos, "_", feats, head, rel, "_", "_"]))
    return "\n".join(lines) + "\n\n"


def load_sentences():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "doc.conllu")
        with open(path, "w", encoding="utf-8") as f:
            for index, rows in SENTENCES.items():
                f.write(to_conllu(index, rows))
        return read_doc(path, "en")


def make_link(doc, sent, first, second, cause_first=True):
    """first and second are 0-based token indexes."""
    tokens = [t.form for t in doc[sent]]
    pair = Pair("en", "train", "doc",
                Event("a", tokens[first], sent, first, first + 1),
                Event("b", tokens[second], sent, second, second + 1),
                causal=True, cause_first=cause_first,
                sentences={sent: tokens})
    return Link(pair, doc[sent])


def main():
    doc = load_sentences()

    # Direct link: "killed in the crash".
    link = make_link(doc, 0, 2, 5)
    assert link.shape == "direct"
    assert link.dep.form == "crash" and link.low.form == "crash"
    assert link.low_branch is link.dep
    assert node_type(link.low_branch) == ("obl", "NOUN", "-", False, True)
    assert link.link_type() == node_type(link.dep)
    assert link.low_is_first is False

    # Chain: "died after the car hit a tree", events died and tree.
    link = make_link(doc, 1, 1, 7)
    assert link.shape == "chain" and link.length == 2
    assert link.top.form == "died"
    assert link.low.form == "tree"
    assert link.low_branch.form == "hit"
    assert node_type(link.low_branch) == ("advcl", "VERB", "Fin", True, False)
    assert link.low_is_first is False

    # The same sentence, events died and hit: a direct link.
    link = make_link(doc, 1, 1, 5)
    assert link.shape == "direct" and link.dep.form == "hit"

    # Fork: "The storm caused the flooding", events storm and flooding.
    link = make_link(doc, 2, 1, 4)
    assert link.shape == "fork"
    assert link.top.form == "caused"
    assert link.branch_a.form == "storm" and link.branch_a.rel == "nsubj"
    assert link.branch_b.form == "flooding" and link.branch_b.rel == "obj"

    # Fork with a deeper event: events started and house.
    # The branch node of "started" is "fire", not "started".
    link = make_link(doc, 3, 3, 8)
    assert link.shape == "fork" and link.length == 3
    assert link.top.form == "destroyed"
    assert link.branch_a.form == "fire" and link.branch_a.rel == "nsubj"
    assert link.branch_b.form == "house" and link.branch_b.rel == "obj"

    # Chain where the lower event comes first: events started and
    # destroyed. The subtype "acl:relcl" is read as "acl".
    link = make_link(doc, 3, 3, 6)
    assert link.shape == "chain"
    assert link.top.form == "destroyed" and link.low.form == "started"
    assert link.low_branch.form == "fire"
    assert link.low.rel == "acl"
    assert link.low_is_first is True

    # Two events on the same token.
    link = make_link(doc, 2, 2, 2)
    assert link.shape == "same"

    # Rules. The E6 model is (type table, relation table, default).
    model = ({("advcl", "VERB", "Fin", True, False): True},
             {"obl": True, "conj": False}, True)

    # Chain "died after the car hit a tree": the branch node "hit" is a
    # marked finite advcl, so the lower event "tree" is the cause. "tree"
    # is the second event, so the first event is not the cause.
    link = make_link(doc, 1, 1, 7)
    assert decide(link, model, ({}, {})) == (False, "type")

    # Direct "killed in the crash": obl is found at the relation level.
    link = make_link(doc, 0, 2, 5)
    assert decide(link, model, ({}, {})) == (False, "relation")

    # Fork table fitted on six copies of "storm caused flooding" with
    # the nsubj branch as the cause, and one copy with the obj branch.
    train = [make_link(doc, 2, 1, 4, cause_first=True) for _ in range(6)]
    train.append(make_link(doc, 2, 1, 4, cause_first=False))
    fork_model = fit_fork(train)
    assert fork_model[0] == {frozenset(("nsubj", "obj")): "nsubj"}
    assert abs(fork_model[1]["nsubj"] - 6 / 7) < 1e-9
    assert abs(fork_model[1]["obj"] - 1 / 7) < 1e-9
    link = make_link(doc, 2, 1, 4)
    assert predict_fork(link, fork_model) == (True, "pair")
    assert decide(link, model, fork_model) == (True, "pair")
    # The deeper fork has the same two branch relations.
    link = make_link(doc, 3, 3, 8)
    assert predict_fork(link, fork_model) == (True, "pair")
    # With the score table only, the higher score holds the cause.
    assert predict_fork(link, ({}, {"nsubj": 0.2, "obj": 0.7})) \
        == (False, "score")
    # Without a table or a score, the order rule decides.
    assert predict_fork(link, ({}, {})) == (None, "no score")
    assert decide(link, model, ({}, {})) == (True, "order: no score")
    # Two events on the same token: the order rule decides.
    link = make_link(doc, 2, 2, 2)
    assert decide(link, model, fork_model) == (True, "order: same")

    print("all checks passed")


if __name__ == "__main__":
    main()
