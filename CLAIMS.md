# Claims

Each claim names the experiment that tests it and the rule that decides it.
C5 is the main claim since 2026-11-21, when the team narrowed the project to direction: given two events with a causal link, find the cause.
C6 and C7 extend C5.
C2 was the main claim before that date.

Every decision rule below was committed to the repository before the experiment that it decides was run.

| ID | Claim | Experiment | Status |
| --- | --- | --- | --- |
| C1 | Languages differ in where they put the causal signal | E1 | Rule met on UDPipe parses (2026-11-10) and on Stanza parses (2026-12-05): keep Turkish for A1 |
| C2 | Typological features transfer better than lexical features, and the gain is larger where the signal is a suffix or a general linker | E3 | Set aside on 2026-11-21 (scope narrowed to direction). Not run |
| C3 | Some Mandarin causal chains sit inside resultative compounds, where a connective detector cannot see them | E5 | Set aside on 2026-11-21 (scope narrowed to direction). Not run |
| C4 | S can be estimated from a few target-language labels | E4 | Set aside on 2026-11-21 (scope narrowed to direction). Not run |
| C5 ★ | Where the order of two events does not show which one is the cause, the dependency link shows it | E6 | Supported on UDPipe parses (2026-11-10) and on Stanza parses (2026-12-04) |
| C6 | The dependency path shows the cause for pairs whose events have no direct link | E7 | Rule row 3 on UDPipe parses (2026-11-21): no general claim. Danish +10.4 points; the English and Spanish intervals include 0; Turkish −15.7 and Urdu −30.2. Same verdict on Stanza parses (2026-12-04) |
| C7 | A logistic regression on the same features is as accurate as the tables | E8 | Rule row 4 on UDPipe parses (2026-11-21): no general claim. Within 2 points of the tables in English, Danish and Spanish; −11.1 in Turkish; +8.7 in Urdu. Same verdict on Stanza parses (2026-12-04); the Urdu gain disappears (−1.3) |
| C8 | The English table also finds the cause of directly linked causal pairs in Chinese | E9 | Not supported on either parser (2026-12-05). UDPipe: rejected, order rule 98.8% against table 69.9% on direct pairs. Stanza: no measurable difference, 97.6% against 92.8%. Hand check done (2026-12-08, `results/2026-12-05_cec_check_sheet_udpipe.csv`) |

## C1: where the causal signal sits

**Claim.** In MECI, the share of causal pairs marked by a free marker is lower in Turkish than in English.

**Reading fixed on 2026-11-10.** "Free marker" means any free marker, as in the definition of E. It does not mean a word that names causation. The earlier wording "free causal connective" allowed both readings.

**Measure.** The E1 table over all splits, on intra-sentence pairs. For each language, the share of gold causal pairs whose E value is "free marker".

- A pair has E = "free marker" when a node on the dependency path between the two events has a `mark`, `case` or `cc` dependent. The top node of the path does not count, unless the top node is one of the two events and the marker stands between the two events.
- Otherwise a pair has E = "bound marker" when a node on the path, other than the top node, is a converb (`VerbForm=Conv`), carries `Voice=Cau`, or is a non-finite `advcl`.
- Otherwise E = "none".
- A second column reports the share of causal pairs with a word that names causation between the two events (`scripts/markers.py`). This column does not enter the decision rule.

**Decision rule** (proposed threshold):

| Result | Decision |
| --- | --- |
| Turkish share is at least 10 percentage points below English | Keep Turkish as the test language for A1 |
| Otherwise | MECI Turkish does not show A1. Treat Turkish as a test of A4, as we do for Urdu, and say so in the paper |

## C2: typological features transfer better

C2 was the main claim until 2026-11-21. It is set aside and has not been run.

**Claim.** Features built from L, E and the dependency path transfer from English better than lexical features. The gain is larger on Turkish and Urdu than on Danish and Spanish.

**Measure.** E3. Train on MECI English train. Test on the test split of each target language.

- Main metric, changed on 2026-11-10: ROC AUC on intra-sentence pairs. AUC does not depend on the share of causal pairs, which differs by a factor of five across the languages. F1 on the causal class is a secondary result. Cross-sentence pairs are a secondary result.
- For each language, gain = AUC(typological) − AUC(lexical).
- Contrast = mean(gain on Turkish, gain on Urdu) − mean(gain on Danish, gain on Spanish).
- Baseline added on 2026-11-10: a position-only classifier (same sentence, log token distance, sentence distance). Both feature sets are also compared with this baseline.
- 95% confidence intervals come from a paired bootstrap over documents with 1,000 resamples.

**Decision rule** (proposed; fix before task 3.3). Check the rows in order and stop at the first match.

| Order | Result | Decision |
| --- | --- | --- |
| 1 | In all four languages, neither feature set has an AUC above the position-only baseline, with intervals that include 0 | Inconclusive. UD categories may be too coarse, or most pairs may be implicit. Split recall by E before drawing any conclusion |
| 2 | Gain is above 0 on Turkish and on Urdu, and the contrast interval excludes 0 | C2 supported |
| 3 | The contrast interval includes 0 | C2 rejected: the position of the signal does not explain transfer difficulty |
| 4 | Anything else | Report per-language gains without a general claim |

## C3: causation inside Mandarin compounds

**Claim.** In a sample of CTB sentences, some causal chains sit inside `VRD` compounds. A connective-based detector cannot see these chains.

**Measure.** E5. Sample CTB sentences. Mark every causal chain as connective-marked, compound-internal or unmarked. Share = compound-internal chains / all chains.

**Decision rule.** Not set yet. Set the threshold after task 1.5 gives the `VRD` frequency, and before task 2.6 starts labeling. Record it here.

## C4 (exploratory): labels needed for S

**Claim.** A small number of target-language labels is enough to estimate S.

**Measure.** E4 learning curve with k = 0, 50, 200, 500.

No decision rule. We report the curve and describe its shape.

## C5: direction from the dependency link

Added on 2026-11-10. This claim tests assumption A3 of the proposal: the position of the connective tells which side is the cause.

**Background.** The order rule says "the first event is the cause". On intra-sentence causal pairs, the order rule is right in 55% of English pairs, 55% of Danish pairs, 64% of Spanish pairs, 90% of Turkish pairs and 85% of Urdu pairs (`results/2026-11-10_parser_free_checks.md`). We saw these numbers before writing this claim. We had not run any syntactic rule on Danish, Spanish, Turkish or Urdu.

**Claim.** In English, Danish and Spanish, a rule on the dependency link finds the cause more often than the order rule. The rule is fitted on English only.

**Measure.** E6. Gold causal pairs inside one sentence whose two events have a direct dependency link.

- A link type is the dependency relation, plus four properties of the dependent event: its part of speech, its `VerbForm`, whether it has a `mark` dependent, and whether it has a `case` dependent. A link type contains no word and no word order.
- The syntactic rule is a table fitted on English train. For each link type with at least 5 pairs, the table stores the more frequent direction: the dependent event is the cause, or the head event is the cause. A link type with fewer pairs uses the direction of its dependency relation. A relation not seen in English uses the overall English majority.
- Metric: accuracy. English is scored on dev and test. The other four languages are scored on all splits, because they are not used for fitting.
- Difference = accuracy(syntactic rule) − accuracy(order rule), on the same pairs.
- 95% confidence intervals come from a paired bootstrap over documents with 1,000 resamples.

**Decision rule.** Check the rows in order and stop at the first match.

| Order | Result | Decision |
| --- | --- | --- |
| 1 | The difference is above 0 and its interval excludes 0 in English, in Danish and in Spanish | C5 supported |
| 2 | The interval includes 0 in Danish and in Spanish | C5 rejected: a rule fitted on English syntax does not add direction information in the two closest languages |
| 3 | Anything else | Report per-language differences without a general claim |

Turkish and Urdu are reported with both rules and have no decision rule. The order rule is already near 85% to 90% there.

## C6: direction without a direct link

Added on 2026-11-21. E6 scores only pairs with a direct dependency link: 19% to 32% of intra-sentence causal pairs. This claim covers the other intra-sentence causal pairs.

**Background.** We wrote this claim after seeing the E6 results and the share of pairs at each path length (`results/2026-11-10_ud_profile_and_direction.md`). We had not run any direction rule on pairs without a direct link.

**Terms.**

- The top node of a pair is the lowest node of the dependency tree that is above both events or is one of them.
- A branch node is a child of the top node that lies on the path from the top node to an event.
- A pair is a chain when one event is the top node and the path has two or more steps. The event that is the top node is the upper event. The other event is the lower event.
- A pair is a fork when neither event is the top node. A fork has two branch nodes, one for each event.

**Claim.** In English, Danish and Spanish, a rule on the dependency path finds the cause more often than the order rule, on intra-sentence causal pairs without a direct link. The rule is fitted on English only.

**Measure.** E7. Gold causal pairs inside one sentence whose two events have no direct dependency link.

- Chain rule. The branch node takes the place of the dependent event of E6. The rule looks up the link type of the branch node in the E6 table, with the same backoff. The answer "the dependent is the cause" means that the lower event is the cause. The chain rule adds no fitted number.
- Reason for the branch node: the relation of the branch node says how the whole phrase below it relates to the upper event, and the lower event is inside that phrase. We fixed this choice before the first run.
- Fork rule. A table fitted on English train forks. The key is the unordered pair of the two branch relations. For each key with at least 5 pairs, the table stores the relation whose branch holds the cause more often.
- Fork backoff. Each relation has a score: among English train forks with two different branch relations, the share of pairs in which the branch with this relation holds the cause. The branch with the higher score holds the cause.
- A fork gets no answer from the tree when the two branch relations are the same, when the two scores are equal, or when a relation does not occur in English train forks. The order rule decides these pairs.
- The rule contains no word. Word order enters only through the fallback in the line above.
- Metric: accuracy. English is scored on dev and test. The other four languages are scored on all splits.
- Difference = accuracy(path rule) − accuracy(order rule), on the same pairs.
- 95% confidence intervals come from a paired bootstrap over documents with 1,000 resamples.

**Decision rule.** Check the rows in order and stop at the first match.

| Order | Result | Decision |
| --- | --- | --- |
| 1 | The difference is above 0 and its interval excludes 0 in English, in Danish and in Spanish | C6 supported |
| 2 | The interval includes 0 in Danish and in Spanish | C6 rejected: the dependency path does not add direction information beyond a direct link in the two closest languages |
| 3 | Anything else | Report per-language differences without a general claim |

Turkish and Urdu are reported with both rules and have no decision rule, as in C5.

**Secondary numbers.** These numbers do not enter the decision rule.

- Chains and forks separately.
- The share of forks that the order rule decides, and the accuracy on the forks that the tree decides.
- The chain rule with the link type of the lower event in place of the link type of the branch node.
- Accuracy on all intra-sentence causal pairs, with the E6 table, the chain rule and the fork rule together.
- Accuracy of the order rule on cross-sentence causal pairs. These pairs have no dependency path and no rule from this project.

## C7: logistic regression against the tables

Added on 2026-11-21. The tables of E6 and E7 count the more frequent direction for each category. A logistic regression gives each feature value a weight and adds the weights. This claim tests whether the second method changes the result.

**Claim.** On intra-sentence causal pairs, a logistic regression on the same features is as accurate as the tables.

**Measure.** E8.

- Model A, for pairs with a direct link and for chains. The input is the link type of the dependent event, or of the branch node for a chain. Each value of the relation, the part of speech and the `VerbForm` is one column with the value 0 or 1. The `mark` and `case` properties are one column each. The target is 1 when the dependent event, or the lower event, is the cause. Model A is fitted on the English train pairs with a direct link, the same pairs as the E6 table.
- Model B, for forks. The input has one column per relation. The branch relation of the first event adds 1 to its column and the branch relation of the second event subtracts 1 from its column. The model has no intercept, so an exchange of the two events reverses the answer. The target is 1 when the first event is the cause. Model B is fitted on English train forks. Two equal branch relations give an input of zeros, and the order rule decides these pairs, as in E7.
- Both models use scikit-learn `LogisticRegression` with the L2 penalty and C = 1. We do not tune any setting. A value that does not occur in English train has no column.
- Metric: accuracy on all intra-sentence causal pairs. The scored sets are those of C5.
- Difference = accuracy(logistic regression) − accuracy(tables), on the same pairs.
- 95% confidence intervals come from a paired bootstrap over documents with 1,000 resamples.

**Decision rule.** Check the rows in order and stop at the first match.

| Order | Result | Decision |
| --- | --- | --- |
| 1 | The interval includes 0 in at least four of the five languages | No measurable difference. The tables stay the reported method, because a reader can check each row. The logistic regression is reported as a check that the result does not depend on the counting method |
| 2 | The difference is above 0 and its interval excludes 0 in at least three languages | The logistic regression becomes the reported method. The tables stay as the readable summary |
| 3 | The difference is below 0 and its interval excludes 0 in at least three languages | The tables stay the reported method. The logistic regression is reported as a negative result |
| 4 | Anything else | Report per-language differences without a general claim |

## C8: a Chinese test set that the team can check

Added on 2026-12-05. MECI has no Chinese. Every team member reads Chinese natively, so a Chinese test set is the one language in which the team can check the gold labels and the parses with confidence.

**Data.** CEC, the Chinese Emergency Corpus of Shanghai University (https://github.com/shijiebei2009/CEC-Corpus, 332 news reports on earthquakes, fires, traffic accidents, terrorist attacks and poisonings). An event is a `Denoter` element. A causal pair is an `eRelation` with `relType="Causal"`, whose `cause_eid` and `effect_eid` give the direction. Before writing this claim we counted 940 causal relations with both events present, 717 of them inside one `Sentence` element. We had run no direction rule and no parser on CEC.

**Claim.** On intra-sentence causal pairs of CEC with a direct dependency link, the table fitted on English (C5) finds the cause more often than the order rule.

**Measure.** E9.

- Text of a sentence: the text of the `Sentence` element in document order, with whitespace runs that contain a line break or a tab removed.
- Parser: UDPipe 1 with the UD 2.5 model `chinese-gsdsimp`, run on the raw sentence with its own tokenizer, one CEC sentence as one parser sentence.
- Alignment: an event covers the tokens that overlap the character span of its `Denoter`. A pair whose event covers no token is dropped and counted.
- Rules and models: the E6 table, the E7 chain and fork rules and the E8 models, all fitted on English train with UDPipe parses, unchanged.
- Second parser, added on 2026-12-05 before any direction rule ran on CEC: Stanza with its default `zh-hans` packages, sentence splitting off. With Stanza, the English tables and models are fitted on Stanza parses of English, as in the Stanza repeat of E6 to E8. The decision rule is applied to each parser and both verdicts are reported.
- Metric: accuracy on all of CEC. 95% confidence intervals from a paired bootstrap over documents with 1,000 resamples.
- Difference = accuracy(table) − accuracy(order rule), on the direct pairs.

**Decision rule.** Check the rows in order and stop at the first match.

| Order | Result | Decision |
| --- | --- | --- |
| 1 | The difference is above 0 and its interval excludes 0 | C8 supported |
| 2 | The difference is below 0 and its interval excludes 0 | C8 rejected: in Chinese the order rule is the better rule for direct links |
| 3 | The interval includes 0 | No measurable difference in Chinese |

**Secondary numbers, without a decision rule.** Pairs without a direct link (path rule against the order rule); Method 2 against Method 1 on all intra-sentence pairs; the shares of shapes; the share of direct pairs whose dependent comes first; the share of pairs, by relation, in which the dependent is the cause.

**Hand check.** A sample of 100 intra-sentence pairs with a fixed seed (50 direct pairs, 25 chains, 25 forks), checked by team members who read Chinese natively. For each pair the checker records whether the gold direction is right and whether the parsed path between the two events is right. The hand check is reported beside E9 and does not change its decision rule.
