# Parser-free checks on MECI gold pairs

CLAIM: C1 (proxy only), the C2 baseline, and one unregistered question about direction (A3).
RESULT: A dedicated causal word sits between the two events in 10.7% of English causal pairs and 13.2% of Turkish ones. A classifier that sees only position reaches F1 56.6 on English. The cause comes first in 90% of Turkish pairs and 55% of English pairs.
DECISION: C1 stays open, because the proxy is not the UD measure. C2 needs a metric that does not depend on the base rate before task 3.3. Direction is a candidate new claim.
ANOMALIES: The Turkish and Urdu marker lists were not checked by a speaker. The English syntax numbers use spaCy labels, not UD. The published evaluation protocol is not fully specified, so published numbers are context only.

Date: 2026-11-10. Data: MECI v0.1 public, all splits unless stated.
Scripts: `scripts/meci_loader.py`, `scripts/markers.py`, `scripts/e1_lite.py`, `scripts/en_syntax.py`.
`scripts/meci_stats.py` reproduces the pair counts.

## 1. Order of cause and effect

Each gold causal pair has a direction. We count the pairs whose cause comes first in the text.

| Lang | Intra-sentence pairs | Cause first | 95% CI | Cross-sentence pairs | Cause first |
| --- | --- | --- | --- | --- | --- |
| en | 1,889 | 54.6% | [51.6, 58.0] | 161 | 88.8% |
| da | 936 | 55.2% | [51.3, 59.1] | 441 | 70.5% |
| es | 963 | 63.6% | [59.9, 67.2] | 349 | 80.2% |
| tr | 3,539 | 89.9% | [88.6, 91.2] | 1,798 | 81.1% |
| ur | 748 | 84.8% | [81.8, 87.8] | 231 | 71.0% |

Intervals come from a bootstrap over documents with 1,000 resamples.

Inside a sentence, the two verb-final languages put the cause first in 85% to 90% of pairs. English and Danish are near 55%. Across sentences, all five languages put the cause first in 70% to 89% of pairs.
The rule "the first event is the cause" is therefore a strong direction baseline in Turkish and Urdu and a weak one in English and Danish. This pattern matches assumption A3 of the proposal.

## 2. Free causal markers

A free causal marker is a separate word or phrase that names causation, such as *because*, *due to*, *nedeniyle* or *کی وجہ سے*. `scripts/markers.py` holds one hand-written list per language. We test whether a listed marker occurs between the two events of an intra-sentence pair.

| Lang | Causal pairs with marker | 95% CI | NoRel pairs with marker | Causal share of pairs with marker | Causal share of all pairs |
| --- | --- | --- | --- | --- | --- |
| en | 10.7% | [9.1, 12.7] | 9.3% | 41.0% | 37.5% |
| da | 14.0% | [11.3, 16.6] | 7.6% | 24.1% | 14.7% |
| es | 18.8% | [15.9, 21.7] | 10.5% | 13.6% | 8.0% |
| tr | 13.2% | [11.7, 14.9] | 9.0% | 43.4% | 34.3% |
| ur | 14.7% | [11.3, 18.1] | 6.7% | 35.7% | 20.1% |

Adding four tokens before the first event raises the English share to 13.9% and the Turkish share to 14.6%.

Three readings follow.

- **Most causal pairs carry no dedicated causal word.** The share is below 20% in every language, English included.
- **English is not higher than Turkish on this measure.** The C1 rule asks for a Turkish share at least 10 points below the English share. On this proxy the Turkish share is 2.5 points above.
- **A marker between two events says little about that pair.** In English the causal share rises only from 37.5% to 41.0%. A marker often links one of the two events to a third event.

The proxy differs from the C1 measure. C1 counts any free marker on the dependency link (`mark`, `case`, `cc`). The proxy counts only words that name causation. C1 therefore stays open until task 2.3 runs on UD parses.

Causal share of single markers, intra-sentence pairs (share / pairs with the marker between the events):

| Lang | Base | Markers |
| --- | --- | --- |
| en | 37.5% | because 54% / 50; due to 56% / 71; result in 55% / 40; cause 38% / 151; after 42% / 197; when 33% / 169 |
| da | 14.7% | fordi 28% / 69; som følge af 43% / 46; på grund af 19% / 67; efter 15% / 253 |
| es | 8.0% | debido a 16% / 259; causar 18% / 309; provocar 19% / 186; porque 3% / 70; tras 12% / 144 |
| tr | 34.3% | nedeniyle 45% / 297; sonucunda 55% / 97; sonucu 44% / 194; yüzünden 75% / 20; için 40% / 595; sonra 30% / 558 |
| ur | 20.1% | وجہ سے 38% / 112; نتیجے میں 38% / 92; کیونکہ 44% / 16; کے بعد 24% / 180 |

Every list finds real tokens in its language. The lists are still unchecked by a speaker of Turkish or Urdu.

## 3. Position-only classifier

The classifier is a logistic regression with three features: same sentence or not, log token distance, and sentence distance. It sees no words. We tune the threshold on the dev split and report the test split.

| Lang | In-language F1 | Trained on English F1 | Rule "same sentence" F1 | NoRel : causal |
| --- | --- | --- | --- | --- |
| en | 56.6 | 56.6 | 52.9 | 7.9 : 1 |
| da | 23.3 | 23.3 | 21.7 | 20 : 1 |
| es | 17.1 | 16.8 | 15.3 | 41 : 1 |
| tr | 46.2 | 46.0 | 46.2 | 7.5 : 1 |
| ur | 32.1 | 32.3 | 34.4 | 16 : 1 |

Published numbers for context. The papers do not fully specify how they build test pairs, so the comparison is indicative.

| Lang | In-language, XLM-R baseline (Lai et al. 2022) | In-language, RichGCN (Lai et al. 2022) | From English, mBERT baseline (He et al. 2024) | From English, RichGCN (Lai et al. 2022) |
| --- | --- | --- | --- | --- |
| en | 53.7 | 58.1 | n/a | n/a |
| da | 36.0 | 38.9 | 18.4 | 34.5 |
| es | 49.9 | 52.8 | 19.3 | 33.3 |
| tr | 50.5 | 56.7 | 29.6 | 50.3 |
| ur | 41.8 | 45.1 | 24.6 | 45.5 |

Two readings follow.

- **Position alone gives a high F1 where the base rate is high.** On English the position-only classifier scores 56.6.
- **The order of languages in zero-shot F1 follows the base rate.** Position alone gives tr > ur > da > es. The published zero-shot results give the same order. Turkish transfers "best" in every row, although Turkish is the language least like English.

Consequence for C2. The C2 contrast compares F1 gains across languages. F1 depends on the base rate, and the base rate differs by a factor of five across languages. The contrast needs a metric that does not depend on the base rate, such as ROC AUC on intra-sentence pairs. The position-only classifier should also be a baseline row in E3. Both changes belong in PLAN.md → Decisions before task 3.3.

## 4. English syntax profile (spaCy)

These numbers cover English intra-sentence pairs: 1,889 causal and 3,153 NoRel. spaCy labels differ from UD labels. Task 2.3 repeats this profile with Stanza.

**Part of speech.** 58.3% of causal pairs contain at least one noun event, such as *crash*, *bombing* or *accident*. The part-of-speech pattern does not separate causal pairs from NoRel pairs.

**Dependency link between the two events.**

| Link | Share of causal pairs | Share of NoRel pairs | Causal share of pairs with this link |
| --- | --- | --- | --- |
| Direct `advcl`, later event depends on earlier | 8.6% | 2.1% | 71.5% |
| Direct `advcl`, earlier event depends on later | 1.8% | 0.8% | 56.7% |
| Direct `conj` | 3.4% | 4.1% | 33.3% |
| Other direct link | 7.9% | 10.0% | 32.0% |
| Two steps apart | 28.9% | 19.6% | 46.9% |
| Three or more steps apart | 49.0% | 62.4% | 32.0% |

A direct adverbial-clause link is the strongest single signal we found: 71.5% of such pairs are causal, against a base of 37.5%. This signal uses no word list.
Only 21.8% of causal pairs have a direct link of any kind. The integration parameter L is defined on a direct link, so L describes about one fifth of English causal pairs.

**Markers attached by syntax.** We also required the marker to attach to one of the two events, with the two events linked within two steps. The causal share of matched pairs rises to 66%. Coverage falls to 2.9% of causal pairs.

**Direction in direct `advcl` links** (197 causal pairs). The dependent event is the cause in 54.8% of pairs. The value depends on the clause type.

| Clause type | Pairs | Dependent event is the cause |
| --- | --- | --- |
| *when* | 22 | 100% |
| *after* | 12 | 92% |
| *as* | 12 | 83% |
| *if* | 9 | 100% |
| *because* | 8 | 75% |
| *to* + infinitive | 61 | 39% |
| Bare *-ing* or *-ed* clause | 57 | 32% |

Subordinators of time, condition and reason put the cause in the dependent clause. Purpose infinitives and result participles (*..., killing 269 people*) put the effect there. The counts are small and the parser is not gold.

**Contexts that Prof. Meyers raised.**

| Context on at least one event | Causal pairs | Share of causal pairs | Share of NoRel pairs |
| --- | --- | --- | --- |
| Negation | 33 | 1.7% | 2.7% |
| Modal (*may, might, could, would, should, can, must*) | 92 | 4.9% | 3.3% |
| Conditional (*if, unless*) | 32 | 1.7% | 2.1% |
| Attribution (complement of *say, report, conclude*, or *according to*) | 198 | 10.5% | 16.3% |
| Any of the four | 318 | 16.8% | 22.1% |

MECI labels these pairs as causal. Examples: *the aircraft may have been **struck** by **lightning***; *if the rolling stock **derails**, it will result in a train **wreck***. The gold label records that the text expresses a causal link. The gold label does not record whether the link holds in fact.
The detectors for these contexts are rules on spaCy output. One of six sampled attribution hits was a parse error.

## 5. Limits

- The marker lists for Turkish and Urdu come from reference grammars. No speaker has checked them.
- The window "between the two events" misses markers placed before the first event. The wider window changes the shares by 1 to 6 points.
- 107 of 164,680 events are part of a token, such as *coup* inside *coups*. The loader maps them to the full token.
- A few Turkish documents contain English reference lines.
