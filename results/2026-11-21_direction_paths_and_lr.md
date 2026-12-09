# Direction without a direct link, and logistic regression

CLAIM: C6 (direction without a direct link) and C7 (logistic regression against the tables).
RESULT: On pairs without a direct link, the path rule is above the order rule in Danish (+10.4 points), and the interval includes 0 in English (+3.8) and Spanish (−1.4). The path rule is 15.7 points below the order rule in Turkish and 30.2 points below in Urdu. The logistic regression is within 2 points of the tables in English, Danish and Spanish, 11.1 points below in Turkish and 8.7 points above in Urdu.
DECISION: C6 rule, row 3: no general claim, report per-language differences. C7 rule, row 4: no general claim, report per-language differences. C5 is unchanged: the result of 2026-11-10 holds for pairs with a direct link only.
ANOMALIES: In Turkish and Urdu, MECI often marks one word of a two-word predicate as the event. The parser attaches this word to the other word with the relation `compound`. These pairs count as forks, and the fork rule is wrong on most of them. The logistic regression gives the wrong direction for 96% of the Turkish pairs with a direct adverbial-clause link, because these clauses have no marker word. The Stanza models could not be downloaded again. No team member has checked the 100 sampled pairs.

Date: 2026-11-21. Data: MECI v0.1 public, intra-sentence causal pairs. Parser: UDPipe 1 with UD 2.5 models, as on 2026-11-10.
The claims and both decision rules were committed and pushed (`c9fa220`) before any script below ran.
Scripts: `scripts/direction_paths.py`, `scripts/direction_lr.py`, `scripts/check_sheet.py`, `scripts/test_ud_features.py`.
Libraries: scikit-learn 1.9.1, numpy 2.5.3.

## 1. Repeat of E6

We parsed the five languages again and ran `scripts/direction.py`. The output is identical to the table of 2026-11-10, in every digit.

`scripts/ud_features.py` has two additions: the shape of the path and the branch node. The E6 output is the same before and after these additions. `scripts/test_ud_features.py` checks the shapes, the branch node and the rules on four parses written by hand.

## 2. Shapes of the pairs

The terms are defined in CLAIMS.md → C6. In a chain, one event is above the other in the tree, two or more steps apart. In a fork, the two events hang below a third word.

| Lang | Causal pairs | Direct | Chain | Fork |
| --- | --- | --- | --- | --- |
| en | 1,889 | 30.8% | 34.7% | 34.5% |
| da | 936 | 27.8% | 34.1% | 38.1% |
| es | 963 | 31.6% | 26.2% | 42.3% |
| tr | 3,539 | 23.9% | 45.0% | 31.1% |
| ur | 748 | 19.4% | 16.0% | 64.6% |

All splits. Every pair has one of the three shapes.

## 3. E7 on pairs without a direct link (decides C6)

The chain rule looks up the branch node in the E6 table. The fork rule is a table fitted on 334 English train forks. The order rule decides a fork when the tree gives no answer.

| Lang | Scored on | Pairs | Order rule | Path rule | Difference | 95% CI |
| --- | --- | --- | --- | --- | --- | --- |
| en | dev + test | 523 | 59.8% | 63.7% | +3.8 | [−3.4, +11.0] |
| da | all splits | 676 | 55.6% | 66.0% | +10.4 | [+5.1, +15.8] |
| es | all splits | 659 | 65.9% | 64.5% | −1.4 | [−6.1, +4.1] |
| tr | all splits | 2,694 | 88.6% | 72.9% | −15.7 | [−17.6, −13.8] |
| ur | all splits | 603 | 82.6% | 52.4% | −30.2 | [−35.5, −25.1] |

**C6 verdict.** Row 1 asks for an interval above 0 in English, Danish and Spanish. The English and Spanish intervals include 0, so row 1 is not met. Row 2 asks for an interval that includes 0 in both Danish and Spanish. The Danish interval excludes 0, so row 2 is not met. Row 3 applies: we report the per-language differences and make no general claim.

The path rule adds direction information in Danish. It adds none that we can measure in English and Spanish. In Turkish and Urdu the order rule is far better.

## 4. Chains

| Lang | Pairs | Order rule | Chain rule | Difference | 95% CI | Chain rule with the lower event |
| --- | --- | --- | --- | --- | --- | --- |
| en | 261 | 54.4% | 64.8% | +10.3 | [−0.4, +21.4] | 52.5% |
| da | 319 | 46.1% | 66.8% | +20.7 | [+11.3, +29.5] | 55.5% |
| es | 252 | 57.9% | 58.3% | +0.4 | [−9.0, +11.0] | 58.3% |
| tr | 1,594 | 92.7% | 83.2% | −9.5 | [−11.2, −7.7] | 72.8% |
| ur | 120 | 82.5% | 70.0% | −12.5 | [−21.8, −3.1] | 58.3% |

The last column uses the link type of the lower event in place of the branch node. The branch node is the better choice in four languages and equal in Spanish. We fixed the branch node before the run.

The E6 table is less accurate on chains than on direct links. The table below gives the share of chains in which the lower event is the cause, by the relation of the branch node. Counts are in parentheses.

| Lang | `obl` | `nmod` | `nsubj` | `obj` | `advcl` | `conj` | `acl` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| en | 63% (142) | 58% (31) | 74% (66) | 50% (104) | 66% (110) | 35% (52) | 37% (62) |
| da | 75% (88) | 73% (22) | 64% (14) | 56% (41) | 65% (20) | 37% (43) | 34% (32) |
| es | 51% (53) | 59% (22) | 67% (24) | 50% (34) | 36% (44) | 32% (31) | 12% (17) |
| tr | 96% (487) | 88% (242) | 96% (169) | 94% (333) | 97% (60) | 39% (69) | 86% (110) |
| ur | 83% (23) | 62% (21) | 62% (13) | 55% (11) | 87% (23) | 0% (9) | 33% (9) |

For a direct link, an English `obl` dependent is the cause in 87% of pairs and an English `nsubj` dependent in 95%. For a chain, the shares are 63% and 74%. The relation of the branch node still points in the same direction, and it is less reliable at a distance.
In Turkish the shares stay near 90%, and they agree with word order: the lower event comes first in 97% of Turkish chains.

## 5. Forks

| Lang | Pairs | Order rule | Fork rule | Difference | 95% CI | Decided by the order rule | Decided by the tree | Order rule there | Fork rule there |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| en | 262 | 65.3% | 62.6% | −2.7 | [−10.1, +6.4] | 13.4% | 227 | 65.6% | 62.6% |
| da | 357 | 64.1% | 65.3% | +1.1 | [−4.1, +6.4] | 25.5% | 266 | 70.7% | 72.2% |
| es | 407 | 70.8% | 68.3% | −2.5 | [−8.0, +2.6] | 11.5% | 360 | 73.3% | 70.6% |
| tr | 1,100 | 82.5% | 57.9% | −24.6 | [−28.0, −21.2] | 28.4% | 788 | 84.4% | 50.0% |
| ur | 483 | 82.6% | 48.0% | −34.6 | [−40.0, −28.9] | 14.5% | 413 | 85.0% | 44.6% |

The fork rule is not better than the order rule in any language. The two branch relations carry little direction information, also in English.

The fitted English fork table, largest rows first:

| Branch relations | Pairs | Branch that holds the cause |
| --- | --- | --- |
| `nsubj` + `obl` | 32 | `obl` (22 of 32) |
| `nsubj` + `xcomp` | 23 | `nsubj` (20 of 23) |
| `advcl` + `obj` | 22 | `advcl` (17 of 22) |
| `conj` + `obj` | 22 | `obj` (16 of 22) |
| `conj` + `nsubj` | 20 | `nsubj` (16 of 20) |
| `advcl` + `conj` | 19 | `advcl` (11 of 19) |
| `conj` + `obl` | 17 | `obl` (15 of 17) |
| `nsubj` + `obj` | 13 | `nsubj` (12 of 13) |

The table has 20 keys. Two more keys have 5 pairs or more and a tie; these keys use the relation scores.

## 6. All intra-sentence causal pairs

The first system is the E6 table, the chain rule and the fork rule together. The second system is the state of 2026-11-10 with a fallback: the E6 table for direct links and the order rule for all other pairs. The second system was not registered. Its numbers follow from the registered runs by addition.

| Lang | Pairs | Order rule | E6 table + chain rule + fork rule | Difference | 95% CI | E6 table + order rule |
| --- | --- | --- | --- | --- | --- | --- |
| en | 752 | 56.8% | 69.0% | +12.2 | [+6.2, +18.3] | 66.4% |
| da | 936 | 55.2% | 70.7% | +15.5 | [+11.1, +20.4] | 63.2% |
| es | 963 | 63.6% | 70.7% | +7.2 | [+2.8, +11.6] | 71.7% |
| tr | 3,539 | 89.9% | 76.8% | −13.1 | [−14.6, −11.7] | 88.8% |
| ur | 748 | 84.8% | 59.4% | −25.4 | [−29.8, −21.1] | 83.7% |

In English and Spanish, nearly all of the gain over the order rule comes from the pairs with a direct link. In Danish, about half of the gain does. In Turkish and Urdu, the order rule alone is the best of the three.

Cross-sentence causal pairs have no dependency path. The order rule is right in 86.8% of English cross-sentence pairs (68 pairs), 70.5% of Danish (441), 80.2% of Spanish (349), 81.1% of Turkish (1,798) and 71.0% of Urdu (231).

## 7. E8 logistic regression (decides C7)

Model A has 28 columns and is fitted on the 353 English train pairs with a direct link. Model B has 14 columns and is fitted on 334 English train forks. Both models use C = 1 and no tuning.

| Lang | Pairs | Order rule | Tables | Logistic regression | Difference | 95% CI | Same decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| en | 752 | 56.8% | 69.0% | 68.2% | −0.8 | [−2.4, +0.7] | 94.4% |
| da | 936 | 55.2% | 70.7% | 71.3% | +0.5 | [−1.6, +2.8] | 90.9% |
| es | 963 | 63.6% | 70.7% | 72.5% | +1.8 | [+0.3, +3.3] | 95.1% |
| tr | 3,539 | 89.9% | 76.8% | 65.7% | −11.1 | [−12.5, −9.7] | 84.1% |
| ur | 748 | 84.8% | 59.4% | 68.0% | +8.7 | [+5.1, +11.9] | 79.8% |

**C7 verdict.** Row 1 asks for an interval that includes 0 in at least four languages. Two intervals include 0, so row 1 is not met. Row 2 asks for an interval above 0 in at least three languages. Two intervals are above 0, so row 2 is not met. Row 3 asks for an interval below 0 in at least three languages. One interval is below 0. Row 4 applies: we report the per-language differences and make no general claim.

The two methods give the same decision for 91% to 95% of pairs in English, Danish and Spanish. They differ in Turkish and Urdu.

By shape, difference = logistic regression − tables:

| Lang | Direct | 95% CI | Chain | 95% CI | Fork | 95% CI |
| --- | --- | --- | --- | --- | --- | --- |
| en | −1.3 | [−4.4, +1.8] | −1.1 | [−4.8, +2.1] | +0.0 | [−2.5, +2.2] |
| da | −2.3 | [−5.5, +1.1] | +0.6 | [−3.4, +4.5] | +2.5 | [−0.6, +5.6] |
| es | +2.3 | [−0.3, +5.0] | +1.6 | [−2.0, +5.6] | +1.5 | [+0.0, +3.1] |
| tr | −20.7 | [−24.2, −17.2] | −13.4 | [−15.6, −11.5] | −0.5 | [−1.7, +0.9] |
| ur | −7.6 | [−12.8, −2.7] | −12.5 | [−20.4, −4.9] | +18.8 | [+14.5, +23.0] |

On the pairs of E6, the logistic regression is right in 68.6% of Turkish pairs and 80.7% of Urdu pairs. The table is right in 89.3% and 88.3%.

The largest weights of Model A, where a positive weight says that the dependent side is the cause:

| Column | Weight |
| --- | --- |
| has a `mark` word | +2.17 |
| relation `nsubj` | +1.55 |
| has a `case` word | +1.08 |
| part of speech `NOUN` | +0.82 |
| intercept | −0.60 |
| relation `appos` | −0.98 |
| `VerbForm=Inf` | −1.48 |

## 8. Explanations found after the run

The checks in this section were not registered. We ran them to explain the Turkish and Urdu numbers.

**Converb clauses and Model A.** Model A puts its largest weight on the `mark` word. In English train, 97 of the 121 dependent events with the relation `advcl` have a `mark` word, such as *because* or *after*. None of the 134 Turkish `advcl` dependents has one, because Turkish marks the clause with a suffix on the verb. Model A is right in 4% of the 134 Turkish pairs with a direct `advcl` link. The E6 table is right in 98% of them. For a link type that does not occur in English, the table uses the relation alone, and the relation `advcl` says "cause".
The logistic regression therefore depends on a property of English: a separate word marks the clause. Assumption A1 of the proposal names the same property.

**Two-word predicates and the fork rule.** Turkish and Urdu build many predicates from a noun or adjective and a light verb, such as Turkish *karar ver-* ("decide", literally "give decision") or Urdu *ختم ہوا* ("ended"). MECI often marks one of the two words as the event. The parser attaches one word to the other with the relation `compound`. The pair then counts as a fork below the second word, although the predicate as a whole has a direct link to the other event.

- 301 of the 1,100 Turkish forks and 211 of the 483 Urdu forks have an event that is a `compound` dependent of the top node.
- English train has 5 forks with a `compound` branch, and 4 of them come from one sentence. They are noun compounds such as *protest community*, a different construction. They give `compound` a score of 80%.
- The fork rule is right in 7% of the 152 Turkish forks with the branches `compound` + `nmod`, where the order rule is right in 93%. It is right in 5% of the 91 Urdu forks with the branches `compound` + `obl`, where the order rule is right in 91%.
- Model B is right in 95% of these 91 Urdu forks. This group explains most of the Urdu gain of the logistic regression on forks.

A possible repair treats a `compound` dependent and its head as one predicate before the shape is computed. The repair would also change the set of pairs with a direct link, and so the pairs of E6. It needs a new entry in CLAIMS.md before anyone runs it.

## 9. First reading of 100 sampled pairs

`scripts/check_sheet.py` draws 10 direct pairs, 5 chains and 5 forks per language from the scored pairs, with a fixed seed. The sheet is `results/2026-11-21_direction_check_sheet.csv`. Its three check columns are empty.

Claude read the 100 pairs once and judged the parsed path between the two events. The judgments are in `results/2026-11-21_direction_check_first_pass.csv`. This reading does not replace the hand check of task 2.3 by a team member. The Turkish and Urdu judgments are the least reliable, because they were made without a reference grammar.

| Judgment | Direct (50) | Chain or fork (50) |
| --- | --- | --- |
| Path looks right | 39 | 20 |
| Attachment right, relation label wrong | 7 | 10 |
| Attachment wrong | 3 | 15 |
| Event is one word of a two-word predicate | 0 | 4 |
| Not judged | 1 | 1 |

Wrong attachments are 3 of 50 among direct pairs and 15 of 50 among chains and forks. A wrong attachment usually makes a path longer, so part of the weaker result on chains and forks may come from the parser. Four of the wrong attachments are lists or category lines, which are not sentences.
The gold direction looks doubtful in three English pairs (en-005, en-009, en-016).
Two sampled Danish adverbial clauses carry the label `advmod`. English train has no direct pair with this relation, so these pairs use the default direction.

## 10. Limits and open items

- All numbers depend on UDPipe 1 parses, as on 2026-11-10.
- Stanza: the models are on huggingface.co, which this environment cannot reach. `scripts/parse_meci_stanza.py` is written for a machine that can. Its output format was checked against the reader. The script itself has not been run.
- The hand check by a team member is not done.
- The fork table and Model B use the relation alone. Richer fork features were not tried.
- The explanations in section 8 come from checks that we chose after seeing the results.
- `scripts/direction_paths.py` also prints the E6 rows as a check. Their accuracies are identical to E6. Their intervals differ from those of E6 by up to 0.7 points, because the bootstrap draws come in a different order.
