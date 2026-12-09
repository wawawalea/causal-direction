# Signal profile and direction rules on UD parses

CLAIM: C1 (where the causal signal sits) and C5 (direction from the dependency link). One descriptive check on adverbial clauses serves C2.
RESULT: A free marker sits on the dependency path in 84.2% of English causal pairs and 27.7% of Turkish ones. A direction rule fitted on English syntax is right in 81% to 89% of pairs in all five languages. The order rule ranges from 50% to 94%.
DECISION: C1 rule met: keep Turkish as the test language for A1. C5 rule, row 1, met: C5 supported. Both verdicts hold on UDPipe parses and need a repeat with Stanza.
ANOMALIES: The free-marker share is the same in causal and NoRel pairs, so E by itself carries no causal signal. The Turkish parser model follows UD 2.5 and labels converb clauses `nmod`; we map these to `advcl`. Direct links cover only 19% to 32% of causal pairs.

Date: 2026-11-10. Data: MECI v0.1 public, intra-sentence pairs.
The decisions and the C5 rule were committed (`cd4fb9b`) before any script below ran.
Scripts: `scripts/parse_meci.py`, `scripts/parser_check.py`, `scripts/ud_features.py`, `scripts/e1_profile.py`, `scripts/direction.py`.

## 1. Parser

We parsed all five languages with UDPipe 1 and its UD 2.5 models. The Stanza models could not be downloaded in this environment. MECI tokens go to the tagger and parser unchanged, so every event aligns to a token (37,466 of 37,466 intra-sentence pairs).

Accuracy against UD gold test sets, with gold tokens:

| Treebank | UPOS | UAS | LAS | `advcl` precision / recall | Recall of `mark` / `case` / `cc` attachment |
| --- | --- | --- | --- | --- | --- |
| English EWT | 93.7 | 81.9 | 78.1 | 60.3 / 58.2 | 90.8 / 90.9 / 87.8 |
| Urdu UDTB | 91.8 | 83.3 | 75.9 | 66.4 / 66.1 | 86.6 / 93.7 / 72.6 |
| Turkish IMST | 94.3 | 76.8 | 66.5 | 68.8 / 41.3 (after the rule below) | 50.0 / 77.6 / 49.7 |

The gold files come from the current UD release and the models from UD 2.5. Later annotation changes lower these scores. Danish and Spanish were not checked.

**Turkish adverbial clauses.** UD 2.5 Turkish labels a converb clause `nmod` or `obl`. The model never predicts `advcl`. We relabel a token as `advcl` when it has `VerbForm=Conv` and the label `nmod` or `obl`. On UD gold this rule has label precision 86.4% and label recall 51.9%. We chose the rule on UD gold before running any MECI experiment. Converb recognition itself is reliable: recall 98.7%.

## 2. E1 signal profile (decides C1)

E is the explicitness of the link, as fixed in CLAIMS.md. "Free" means that a `mark`, `case` or `cc` word hangs on the dependency path between the two events. "Bound" means a converb, a causative, or a non-finite adverbial clause on the path, with no free marker.

| Lang | Causal pairs | Free | 95% CI | Bound | None | Word that names causation | Free, in NoRel pairs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| en | 1,889 | 84.2% | [82.3, 86.1] | 2.6% | 13.1% | 10.7% | 83.2% |
| da | 936 | 83.4% | [80.7, 86.3] | 0.2% | 16.3% | 14.0% | 82.5% |
| es | 963 | 82.5% | [80.0, 84.9] | 5.5% | 12.0% | 18.8% | 83.1% |
| tr | 3,539 | 27.7% | [25.9, 29.5] | 11.4% | 60.8% | 13.2% | 33.9% |
| ur | 748 | 79.9% | [76.7, 83.2] | 7.2% | 12.8% | 14.7% | 79.2% |

**C1 verdict.** The Turkish free share is 56.5 points below the English share, with a 95% interval of [−59.0, −53.9]. The rule asks for at least 10 points. The rule is met: Turkish stays the test language for A1.

**Check against parser errors.** The Turkish parser attaches markers less reliably than the English one, which could lower the Turkish share. A count that needs no attachment gives the same direction. A function word (tagged ADP, CCONJ or SCONJ) stands between the two events in 82.1% of English causal pairs and 50.0% of Turkish ones. Function words are 16.2% of English tokens and 7.1% of Turkish tokens.

**Location of the Turkish signal.** 36.4% of Turkish causal pairs have E = "none" and a case suffix (ablative, dative, locative, instrumental, genitive or equative) on a path node. The definition of E in CLAIMS.md does not count case suffixes as bound markers. This number is an extension, outside the registered definition.

**Limit of this result.** The free share is nearly the same in causal pairs and NoRel pairs in every language. The free share therefore describes the grammar of the language, and E alone does not separate causal pairs from the rest. The causal share of pairs with E = "free" equals the base rate (English 37.8% against 37.5%). Pairs with E = "bound" are causal more often than the base rate in every language (English 49.5% against 37.5%, Spanish 16.8% against 8.0%, Urdu 30.3% against 20.1%, Turkish 36.8% against 34.3%).

The Urdu bound and none shares are unreliable. Most Urdu main verbs are tagged as participles, so the test for a non-finite clause does not work as in the other languages.

## 3. Direct adverbial-clause link (descriptive, serves C2)

The criterion was stated before the run: the odds ratio is above 1 and its interval excludes 1.

| Lang | Pairs with a direct `advcl` link | Causal share | Base rate | Odds ratio | 95% CI | Share of causal pairs covered |
| --- | --- | --- | --- | --- | --- | --- |
| en | 282 | 65.2% | 37.5% | 3.36 | [2.56, 4.50] | 9.7% |
| da | 117 | 20.5% | 14.7% | 1.54 | [0.95, 2.32] | 2.6% |
| es | 472 | 18.9% | 8.0% | 2.84 | [2.22, 3.58] | 9.2% |
| tr | 194 | 69.1% | 34.3% | 4.39 | [3.15, 6.18] | 3.8% |
| ur | 39 | 43.6% | 20.1% | 3.14 | [1.54, 5.91] | 2.3% |

The criterion holds in four languages. The Danish interval includes 1. A direct adverbial-clause link raises the odds of a causal label by a factor of about 3 to 4 in English, Spanish, Turkish and Urdu. In Turkish these links are converb clauses.
The link covers under 10% of causal pairs in every language.

Link class of all causal pairs (share of causal pairs):

| Lang | Direct link | 2 steps apart | 3 or more steps apart |
| --- | --- | --- | --- |
| en | 30.8% | 33.6% | 35.6% |
| da | 27.8% | 35.5% | 36.8% |
| es | 31.6% | 30.1% | 38.3% |
| tr | 23.9% | 29.0% | 47.1% |
| ur | 19.4% | 33.6% | 47.1% |

The English direct share is 30.8% here and 21.8% in the spaCy profile of `results/2026-11-10_parser_free_checks.md`. The two parsers use different schemes: UD links a noun to its governing verb directly, and spaCy places the preposition between them.

## 4. E6 direction rules (decides C5)

The pairs are gold causal pairs whose two events have a direct dependency link. The order rule says the first event is the cause. The syntactic rule is a table fitted on English train (353 pairs). A table row is a link type: the relation plus the part of speech, the `VerbForm`, and the presence of a `mark` or `case` word on the dependent event. The table contains no word and no word order.

| Lang | Scored on | Pairs | Order rule | Syntactic rule | Difference | 95% CI |
| --- | --- | --- | --- | --- | --- | --- |
| en | dev + test | 229 | 49.8% | 81.2% | +31.4 | [+23.0, +39.6] |
| da | all splits | 260 | 54.2% | 83.1% | +28.8 | [+20.3, +37.1] |
| es | all splits | 304 | 58.6% | 84.2% | +25.7 | [+17.9, +33.2] |
| tr | all splits | 845 | 94.3% | 89.3% | −5.0 | [−6.9, −3.1] |
| ur | all splits | 145 | 93.8% | 88.3% | −5.5 | [−10.0, −0.7] |

**C5 verdict.** The difference is above 0 and its interval excludes 0 in English, Danish and Spanish. Row 1 of the rule is met: C5 supported.

**Transfer to Turkish and Urdu.** The table fitted on English is right in 89.3% of Turkish pairs and 88.3% of Urdu pairs. The syntactic rule has a similar accuracy in all five languages (81% to 89%). The order rule does not (50% to 94%). In Turkish and Urdu the order rule is 5 points better than the syntactic rule.

**Explanation of the order numbers.** The dependent event is usually the cause, and languages differ in where they put the dependent.

| Lang | Dependent event comes first in the text | Dependent is the cause: `obl` | `nmod` | `nsubj` | `advcl` | `conj` |
| --- | --- | --- | --- | --- | --- | --- |
| en | 16.0% | 87% (156) | 86% (22) | 95% (42) | 64% (184) | 26% (62) |
| da | 19.2% | 95% (86) | 87% (15) | 93% (15) | 58% (24) | 7% (54) |
| es | 14.8% | 100% (68) | 81% (21) | 93% (27) | 34% (89) | 9% (55) |
| tr | 81.1% | 97% (198) | 92% (118) | 88% (72) | 98% (134) | 12% (164) |
| ur | 91.0% | 98% (63) | 92% (26) | 82% (11) | 88% (17) | 12% (8) |

Counts are in parentheses. Three patterns hold in all five languages. A nominal dependent (`obl`, `nmod`, `nsubj`) is the cause in 81% to 100% of pairs, as in *killed in the **crash***. In a coordination the first conjunct is the cause. Turkish and Urdu put the dependent first, and English, Danish and Spanish put it second.
Adverbial clauses are the one relation where the languages differ. A Turkish converb clause is the cause in 98% of pairs. An English or Spanish adverbial clause is often a purpose or result clause that follows the main clause, and then it is the effect.

The fitted English table, largest rows first:

| Link type of the dependent event | Pairs | Dependent is |
| --- | --- | --- |
| `obl` noun with a preposition | 81 | cause (70 of 81) |
| `advcl` infinitive with a marker (*to* …) | 33 | effect (18 of 33) |
| `advcl` gerund with a marker (*after* …*ing*) | 22 | cause (20 of 22) |
| `advcl` gerund without a marker (*…, killing*) | 22 | effect (18 of 22) |
| `advcl` finite with a marker (*when, because*) | 21 | cause (17 of 21) |
| `conj` finite verb | 19 | effect (16 of 19) |
| `nsubj` noun | 18 | cause (18 of 18) |
| `advcl` participle with a marker | 18 | cause (17 of 18) |
| `nmod` noun with a preposition | 16 | cause (15 of 16) |

## 5. Limits

- All numbers depend on UDPipe 1 parses with LAS between 66 and 78. Parser errors add noise to every table. The final numbers should come from Stanza.
- E6 scores only pairs with a direct link: 19% to 32% of intra-sentence causal pairs. The other pairs have no direction rule yet.
- In Turkish, 635 of 845 pairs use the relation alone, because their full link type does not occur in English. The Turkish relabeling of converb clauses does not drive the result: the English table gives the same direction for `obl`, `nmod` and marked `advcl`.
- We wrote the C5 claim after seeing the order numbers for all five languages. The syntactic rule had been run only on English, with a different parser.
- The 100-pair hand check of task 2.3 is not done. We read about 20 sampled decisions in English, Danish, Spanish and Turkish and found no error in the computation of direction.
