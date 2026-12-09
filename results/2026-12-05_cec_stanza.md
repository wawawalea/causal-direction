# Chinese test set (CEC), Stanza parses

CLAIM: C8 (the English table also finds the cause of directly linked causal pairs in Chinese).
RESULT: On the 83 directly linked causal pairs, the English table fitted on Stanza parses is right in 92.8% and the order rule in 97.6% (difference −4.8 points, 95% CI [−11.1, +1.2]). With UDPipe the table was right in 69.9%.
DECISION: C8 rule, row 3: no measurable difference with Stanza. With UDPipe the verdict was row 2 (rejected). Neither parser supports C8, but the verdict depends on the parser. The hand check by native speakers is still open.
ANOMALIES: The gap between the parsers comes from three relations. With UDPipe, `xcomp`, `obj` and `ccomp` account for 24 of the 25 errors on direct pairs; Stanza labels more Chinese clause links `advcl` (34 pairs against 16) and fewer `obj` (3 against 9). On Stanza parses the logistic regression is 14.0 points below the tables. Every observation below the results tables was made after the run.

Date: 2026-12-05. Data: CEC, as in `results/2026-12-05_cec_udpipe.md`.
Parser: Stanza 1.15.0, default `zh-hans` packages, sentence splitting off, run on a team member's machine with `scripts/parse_cec_stanza.py`. English tables and models: fitted on Stanza parses of English MECI train, as in the Stanza repeat of E6 to E8.
The scripts and rules are the ones registered in `1f930ca` and `d6a1368`. Raw output: `results/stanza/e9.txt`.

## 1. Pairs

The pairs are the same 715 intra-sentence pairs as with UDPipe; Stanza tokens align with all of them.

- Direct: 83 pairs (11.6%).
- Chain: 67 pairs (9.4%).
- Fork: 565 pairs (79.0%).

## 2. E9 (decides C8)

On direct pairs, the order rule is right in 97.6% and the English table in 92.8%. The difference is −4.8 points with 95% CI [−11.1, +1.2]. The table found 11 of the 83 link types in its rows, used the relation alone for 71 and the default for 1.

**C8 verdict with Stanza.** The interval includes 0, so row 3 applies: no measurable difference in Chinese.

**C8 verdict over both parsers.** The rule is applied to each parser (CLAIMS.md, C8). UDPipe gives row 2, Stanza gives row 3. C8 is supported on neither parser.

## 3. Secondary numbers

Path rules against the order rule:

- Pairs without a direct link (632): the order rule is right in 97.3%, the path rules in 90.7% (−6.6 points, 95% CI [−9.5, −4.0]).
- Chains (67): 97.0% against 79.1% (−17.9, [−30.8, −7.0]).
- Forks (565): 97.3% against 92.0% (−5.3, [−8.3, −2.8]).
- All 715 intra-sentence pairs: 97.3% against 90.9% (−6.4, [−9.3, −3.9]).

Method 2 against Method 1 on all 715 pairs: 76.9% against 90.9%, a difference of −14.0 points with 95% CI [−17.8, −10.3]; the two give the same answer for 83.5% of pairs. On direct pairs: 77.1% against 92.8% (−15.7, [−24.4, −8.1]).

On direct pairs the dependent comes first in 73.5% of pairs (UDPipe: 55.4%). The dependent is the cause in 100% of `advcl` pairs (34), 94% of `xcomp` pairs (16), 0% of `parataxis` pairs (13), 67% of `ccomp` pairs (6), 100% of `obl` pairs (5) and 100% of `nsubj` pairs (4).

## 4. Observations after the run

These checks were not registered.

- Under both parsers an `advcl` dependent is always the cause and a `parataxis` dependent never is, and the English table gets both relations right: `advcl` backs off to "cause" and `parataxis` to "effect".
- With UDPipe, 24 of the 25 errors on direct pairs are `xcomp` (10 errors), `obj` (8) and `ccomp` (6). UDPipe labels many preposed reason clauses, introduced by 为, 由于 or 因, `xcomp`, and the English UDPipe table reads `xcomp` as the effect (English train: 10 effect, 7 cause, a near tie). It also attaches event nouns as objects, often wrongly, and the English table reads an object as the cause. These counts come from the UDPipe parses; the same breakdown for Stanza needs the Stanza parses of CEC.
- With Stanza, 15 of the 16 `xcomp` dependents are the cause and only 6 of the 83 direct pairs are wrong, so the English Stanza table must answer "cause" for most Chinese `xcomp` pairs (精确: if it answered "effect", at least 15 pairs would be wrong). The verdict therefore depends both on the label the Chinese parser gives a reason clause and on a near-tie cell of the English table.
- An earlier version of the UDPipe report blamed `parataxis`; that report now carries the correction.
- The order rule stays above both syntactic rules on every subset: CEC narrates causes before effects in 97.3% of pairs.
- The logistic regression is close to the tables with UDPipe (−2.1) and far below them with Stanza (−14.0). As in the MECI repeat for Urdu, a difference between the two methods can change with the parser.

## 5. Open items

- The hand check of `results/2026-12-05_cec_check_sheet_udpipe.csv` by native speakers.
- Optional, not registered: a Stanza path column on the same 100 pairs, so that the checkers can compare the two parses. It needs the Stanza parses of CEC (`data/processed/cec_stanza`), which are on the team member's machine.
