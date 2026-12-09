# Which Event Is the Cause?

Code and results for the term project *Which Event Is the Cause? Dependency Links Carry Causal Direction Across Five Languages* (NYU CSCI-UA.0469 Natural Language Processing, Fall 2026).

Authors: Lea Li, Lucy Su, Simon Ni, Xinyan Yu.

## The question

A text can present two events as causally related without saying which one is the cause.
Given a pair of events that a corpus already marks as causal, we try to find the cause.
The baseline is the order rule, which takes the first-mentioned event as the cause.
We compare it with two methods that read the dependency parse of the sentence:

- Method 1, a counting table over five grammatical values of the lower event (relation, part of speech, verb form, whether it has a `mark` dependent, whether it has a `case` dependent);
- Method 2, a logistic regression on the same values.

Both methods are fitted on English MECI pairs only and applied unchanged to Danish, Spanish, Turkish and Urdu, and to a Chinese news corpus (CEC).
The order rule depends on the language, while the two methods depend on whether the two events are directly linked in the tree.

## Layout

| Path | Contents |
| --- | --- |
| `CLAIMS.md` | Each claim, the experiment that tests it, and the decision rule, committed before the experiment ran. The paper uses C5 to C8 (experiments E6 to E9). C1 to C4 belong to an earlier version of the project. |
| `scripts/` | Loaders, parsers, experiments, figures and a test on hand-written parses |
| `results/` | One report per run, with the claim, the result, the decision and the anomalies at the top; raw Stanza outputs; the hand-check sheets |
| `figures/` | The figures of the paper |
| `data/` | Empty in git. See `data/README.md` |

The hand-check sheets list pair IDs, events, parses and judgments.
They leave out the corpus sentences, which you can recover from the corpora with the IDs.

## Setup

Python 3.11 or later.

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Data

```
git clone --depth 1 https://github.com/nlp-uoregon/meci-dataset.git data/raw/meci
git clone --depth 1 https://github.com/shijiebei2009/CEC-Corpus.git data/raw/cec
mkdir -p data/raw/udpipe
for m in english-ewt danish-ddt spanish-ancora turkish-imst urdu-udtb chinese-gsdsimp; do
  curl -L -o data/raw/udpipe/$m.udpipe https://raw.githubusercontent.com/jwijffels/udpipe.models.ud.2.5/master/inst/udpipe-ud-2.5-191206/$m-ud-2.5-191206.udpipe
done
```

Stanza downloads its own models from huggingface.co on the first run.

## Reproducing the results

Parse MECI and CEC with UDPipe:

```
python scripts/parse_meci.py data/raw/meci/meci-v0.1-public data/raw/udpipe data/processed/meci_ud
python scripts/parse_cec.py data/raw/cec/CEC data/raw/udpipe/chinese-gsdsimp.udpipe data/processed/cec_ud
```

Run the experiments of the paper:

```
python scripts/direction.py data/raw/meci/meci-v0.1-public data/processed/meci_ud
python scripts/direction_paths.py data/raw/meci/meci-v0.1-public data/processed/meci_ud
python scripts/direction_lr.py data/raw/meci/meci-v0.1-public data/processed/meci_ud
python scripts/direction_zh.py data/raw/meci/meci-v0.1-public data/processed/meci_ud data/raw/cec/CEC data/processed/cec_ud results/cec_check_sheet_udpipe.csv
```

The four scripts run E6 (direct pairs), E7 (indirect pairs), E8 (Method 2 against Method 1) and E9 (Chinese).

For the Stanza repeat, parse with `scripts/parse_meci_stanza.py` and `scripts/parse_cec_stanza.py`, and pass `data/processed/meci_stanza` and `data/processed/cec_stanza` in place of the UDPipe folders.

Figures:

```
python scripts/accuracy_by_distance.py data/raw/meci/meci-v0.1-public data/processed/meci_ud data/raw/cec/CEC data/processed/cec_ud results/accuracy_by_distance_udpipe.csv
python scripts/plot_accuracy.py results/accuracy_by_method.csv figures/accuracy.pdf
python scripts/plot_distance.py results/accuracy_by_distance_udpipe.csv figures/distance.pdf
python scripts/plot_two_distances.py results/accuracy_by_distance_udpipe.csv figures/two_distances.pdf
```

Test on hand-written parses, which needs no parser model:

```
python scripts/test_ud_features.py
```

## Data sources

- MECI v0.1 (Lai et al., 2022): https://github.com/nlp-uoregon/meci-dataset. The release has no license file, so we use it for research only.
- CEC, the Chinese Emergency Corpus of Shanghai University: https://github.com/shijiebei2009/CEC-Corpus
- UDPipe 1 models for UD 2.5: https://lindat.mff.cuni.cz/repository/xmlui/handle/11234/1-3131 (mirrored at https://github.com/jwijffels/udpipe.models.ud.2.5)
- Stanza 1.15.0: https://stanfordnlp.github.io/stanza/
- Universal Dependencies treebanks, used to check the parsers against gold data: https://universaldependencies.org
