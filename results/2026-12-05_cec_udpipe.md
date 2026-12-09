# Chinese test set (CEC), UDPipe parses

CLAIM: C8 (the English table also finds the cause of directly linked causal pairs in Chinese).
RESULT: On 83 directly linked causal pairs of CEC, the English table is right in 69.9% and the order rule in 98.8% (difference −28.9 points, 95% CI [−39.5, −19.1]). On all 715 intra-sentence pairs, the order rule is right in 97.3%.
DECISION: C8 rule, row 2: C8 rejected with UDPipe. In CEC the order rule is the better rule for direct links. The Stanza repeat and the hand check by native speakers are still open.
ANOMALIES: Only 11.6% of CEC pairs are directly linked, against 19% to 38% in MECI, and 80.8% are forks. The cause comes first in 97.3% of CEC pairs. The UDPipe Chinese parse is visibly weak (it splits common words such as 蔓延). Every observation below the results table was made after the run; the explanation of the errors in section 4 was corrected after the Stanza run.

Date: 2026-12-05. Data: CEC from https://github.com/shijiebei2009/CEC-Corpus (332 documents).
The claim, the data handling and the decision rule were committed (`1f930ca`, Stanza repeat added in `d6a1368`) before any direction rule ran on CEC.
Scripts: `scripts/parse_cec.py`, `scripts/cec_loader.py`, `scripts/direction_zh.py`. Raw output: the run log in this report.
Parser: UDPipe 1, UD 2.5 model `chinese-gsdsimp`. English tables and models: fitted on English MECI train with UDPipe parses, unchanged from E6 to E8.

## 1. Pairs

CEC has 948 causal relations. 8 have an event without a `Denoter` and 223 cross sentences. Of the 717 intra-sentence pairs, 2 link an event to itself, and the other 715 align to UDPipe tokens. They come from 245 documents.

| Shape | Pairs | Share |
| --- | --- | --- |
| Direct | 83 | 11.6% |
| Chain | 53 | 7.4% |
| Fork | 578 | 80.8% |
| Same token | 1 | 0.1% |

## 2. E9 (decides C8)

| Pairs | n | Order rule | English table | Difference | 95% CI |
| --- | --- | --- | --- | --- | --- |
| Direct | 83 | 98.8% | 69.9% | −28.9 | [−39.5, −19.1] |

The English table found 20 of the 83 link types in its rows, used the relation alone for 62 and the default for 1.

**C8 verdict.** The difference is below 0 and its interval excludes 0, so row 2 applies: C8 is rejected with UDPipe.

## 3. Secondary numbers

| Pairs | n | Order rule | Method 1 | Difference | 95% CI |
| --- | --- | --- | --- | --- | --- |
| Without a direct link | 632 | 97.2% | 66.8% | −30.4 | [−35.3, −25.7] |
| Chains | 53 | 94.3% | 69.8% | −24.5 | [−35.8, −13.5] |
| Forks | 578 | 97.6% | 66.6% | −31.0 | [−36.0, −26.0] |
| All intra-sentence | 715 | 97.3% | 67.1% | −30.2 | [−34.8, −25.8] |

Method 2 against Method 1 on all 715 pairs: 65.0% against 67.1%, a difference of −2.1 points with 95% CI [−4.4, +0.3]; the two give the same answer for 91.5% of pairs.

On direct pairs, the dependent comes first in 55.4% of pairs. The dependent is the cause, by relation:

| Relation | Pairs | Dependent is the cause |
| --- | --- | --- |
| `parataxis` | 18 | 0% |
| `advcl` | 16 | 100% |
| `xcomp` | 11 | 91% |
| `ccomp` | 11 | 45% |
| `obj` | 9 | 11% |
| `obl` | 7 | 100% |
| `nsubj` | 4 | 100% |
| `nmod` | 4 | 100% |

## 4. Observations after the run

These checks were not registered.

- The nominal and adverbial patterns of MECI hold in CEC: an `obl`, `nmod` or `nsubj` dependent and an `advcl` dependent are the cause in every direct pair, though the counts are small.
- Corrected on 2026-12-05, after the Stanza run: an earlier version of this bullet blamed `parataxis` links. That was wrong. English train has 5 direct `parataxis` pairs, and the table backs off to their majority, "the dependent is the effect", which is right for all 18 Chinese `parataxis` pairs. The 16 `advcl` pairs are also all right. The 25 errors come from three relations. `xcomp` (11 pairs, 1 right): UDPipe labels many preposed reason clauses `xcomp`, as in 为躲避迎面开来的轿车，撞上山体 "to avoid an oncoming car, (the bus) hit the hillside", where the dependent is the cause; the English table reads `xcomp` as the effect (English train: 10 effect, 7 cause). `obj` (9 pairs, 1 right): an event noun attached as an object is mostly the effect in CEC (造成苯泄漏 "caused a benzene leak"), but the English table says cause; several of these attachments are parse errors. `ccomp` (11 pairs, 5 right). One `mark` pair falls to the default.
- The most frequent fork has two `parataxis` branches (154 of 578 forks); there the fork rule falls back to the order rule. 165 forks have a noun event attached directly to the top node, as in 发生火灾 "a fire broke out".
- The cause comes first in 97.3% of CEC pairs. CEC reports narrate events in the order they happened, with the cause in an earlier clause. The CEC README describes annotation by graduate students with a consistency check and gives no agreement figures; the hand check tests the gold direction.

## 5. Open items

- The Stanza repeat, run on a machine that can reach the Stanza models (`scripts/parse_cec_stanza.py`).
- The hand check: `results/2026-12-05_cec_check_sheet_udpipe.csv` holds 100 pairs (50 direct, 25 chains, 25 forks, seed 0). Team members who read Chinese fill in `check_gold_ok`, `check_parse_ok` and `check_notes`.
