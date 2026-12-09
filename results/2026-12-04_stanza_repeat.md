# Repeat of E6, E7 and E8 with Stanza parses

CLAIM: C5 (direction from a direct link), C6 (direction without a direct link) and C7 (logistic regression against the tables).
RESULT: With Stanza parses, the syntactic rule beats the order rule on direct links in English (+26.8 points), Danish (+33.2) and Spanish (+14.5). On pairs without a direct link, only Danish shows a gain (+13.8). The logistic regression is within 1 point of the tables in English, Danish and Spanish, and below the tables in Turkish (−8.0) and Urdu (−1.3).
DECISION: C5 rule, row 1: supported, as with UDPipe. C6 rule, row 3: no general claim, as with UDPipe. C7 rule, row 4: no general claim, as with UDPipe. No verdict depends on the parser.
ANOMALIES: Spanish accuracy on direct links falls from 84.2% (UDPipe) to 75.6% (Stanza). The Urdu gain of the logistic regression with UDPipe (+8.7) disappears with Stanza (−1.3), so that gain came from the UDPipe parse. E1 (C1) has not been repeated with Stanza.

Date: 2026-12-04. Data: MECI v0.1 public, intra-sentence causal pairs.
Parser: Stanza 1.15.0 default packages, run on a team member's machine with `scripts/parse_meci_stanza.py`.
The scripts, rules and tables are unchanged since `279e5dd`. The raw outputs are `results/stanza/e6.txt`, `e7.txt` and `e8.txt`.
Libraries: scikit-learn 1.9.1, numpy 2.5.5.

## 1. Checks on the Stanza run

Every intra-sentence causal pair aligns to tokens: the pair counts per language are the same as with UDPipe (1,889, 936, 963, 3,539 and 748). `scripts/direction_paths.py` stops if a pair fails to align.
The E6 rows that `direction_paths.py` repeats match `e6.txt`. The table accuracies in `e8.txt` match the all-pairs rows in `e7.txt`.

Stanza links more pairs directly than UDPipe. The direct share of English causal pairs rises from 30.8% to 37.7%, and of Turkish pairs from 23.9% to 28.7%.

## 2. E6 on direct links (decides C5)

| Lang | Pairs | Order rule | Syntactic rule | Difference | 95% CI | UDPipe syntactic rule |
| --- | --- | --- | --- | --- | --- | --- |
| en | 284 | 52.5% | 79.2% | +26.8 | [+18.8, +34.2] | 81.2% |
| da | 271 | 53.1% | 86.3% | +33.2 | [+25.6, +41.4] | 83.1% |
| es | 311 | 61.1% | 75.6% | +14.5 | [+5.9, +22.6] | 84.2% |
| tr | 1,014 | 94.1% | 91.7% | −2.4 | [−4.0, −0.9] | 89.3% |
| ur | 152 | 88.8% | 80.3% | −8.6 | [−14.4, −3.2] | 88.3% |

English is scored on dev and test, the other languages on all splits. The English table is fitted on 429 train pairs (353 with UDPipe).

**C5 verdict.** The difference is above 0 and its interval excludes 0 in English, Danish and Spanish. Row 1 is met: C5 supported.

The syntactic rule is right in 76% to 92% of pairs in all five languages. The order rule ranges from 53% to 94%.

## 3. E7 on pairs without a direct link (decides C6)

| Lang | Pairs | Order rule | Path rule | Difference | 95% CI | UDPipe difference |
| --- | --- | --- | --- | --- | --- | --- |
| en | 468 | 59.4% | 64.3% | +4.9 | [−3.0, +12.4] | +3.8 |
| da | 665 | 56.1% | 69.9% | +13.8 | [+7.7, +19.8] | +10.4 |
| es | 652 | 64.7% | 60.9% | −3.8 | [−9.7, +2.5] | −1.4 |
| tr | 2,525 | 88.3% | 65.1% | −23.1 | [−25.2, −21.1] | −15.7 |
| ur | 596 | 83.7% | 71.0% | −12.8 | [−16.5, −8.7] | −30.2 |

**C6 verdict.** The English interval includes 0, so row 1 is not met. The Danish interval excludes 0, so row 2 is not met. Row 3 applies: no general claim.

The Urdu fork rule improves from 48.0% to 71.2%. The Turkish fork rule falls from 57.9% to 49.6%.

## 4. E8 logistic regression (decides C7)

| Lang | Pairs | Tables | Logistic regression | Difference | 95% CI | UDPipe difference |
| --- | --- | --- | --- | --- | --- | --- |
| en | 752 | 69.9% | 69.3% | −0.7 | [−2.0, +0.5] | −0.8 |
| da | 936 | 74.7% | 75.2% | +0.5 | [−0.7, +1.8] | +0.5 |
| es | 963 | 65.6% | 66.1% | +0.5 | [−0.9, +1.9] | +1.8 |
| tr | 3,539 | 72.8% | 64.7% | −8.0 | [−9.2, −6.8] | −11.1 |
| ur | 748 | 72.9% | 71.5% | −1.3 | [−2.4, −0.3] | +8.7 |

**C7 verdict.** Three intervals include 0, so row 1 (four needed) is not met. No interval is above 0, so row 2 is not met. Two intervals are below 0, so row 3 (three needed) is not met. Row 4 applies: no general claim.

The two methods give the same decision for 96% to 98% of pairs in English, Danish, Spanish and Urdu, and for 89% in Turkish. The Turkish loss sits on direct links (−17.5 points). Model A again gives its largest weight to a `mark` word (+1.28), which Turkish converb clauses lack.

## 5. What depends on the parser

- All three verdicts are the same with both parsers.
- Spanish direct links: 84.2% with UDPipe, 75.6% with Stanza. With Stanza, a Spanish `advcl` dependent is the cause in 29% of direct pairs, against 59% in English. We have not checked the cause.
- The Urdu results for forks and for the logistic regression change by more than 20 points between parsers. Section 8 of `results/2026-11-21_direction_paths_and_lr.md` traced the UDPipe numbers to two-word predicates labeled `compound`. The Stanza numbers suggest that the newer Urdu model labels these predicates differently. We have not checked this.

## 6. Open items

- E1 (C1) with Stanza: `python scripts/e1_profile.py data/raw/meci/meci-v0.1-public data/processed/meci_stanza`.
- The hand check of 100 pairs. The sheet uses UDPipe parses.

## Addendum, 2026-12-05: E1 with Stanza

E1 was repeated with Stanza parses (`results/stanza/e1.txt`). The Turkish share of causal pairs with a free marker is 51.0 points below the English share, with 95% CI [−53.6, −48.3]. With UDPipe the gap was 56.5 points. The C1 rule asks for at least 10 points, so the rule is met on both parsers and Turkish stays the test language for A1.
