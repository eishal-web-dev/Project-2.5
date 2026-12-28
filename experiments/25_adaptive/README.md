# Experiment 25 — Decoding overlapping echoes by symbol energy

The new receiver recovered 18 of 20 fresh random messages under simulated complex multipath. The previous decoder recovered one on the identical samples. Both used the same Experiment 22 transmitter. Each set also tested the greeting once per radar map.

| Complex channel | Previous | New | Previous greeting | New greeting |
|---|---:|---:|---:|---:|
| Experiment 24 seeds | 0/20 | 19/20 | 0/5 | 5/5 |
| Fresh seeds | 1/20 | 18/20 | 0/5 | 4/5 |

Across both sets each receiver decoded all flat and amplitude-only cases and returned blank for all 50 noise controls. All unsuccessful decodes returned blank. The four missed complex cases for the new decoder had timing errors under 1 ms.

## Receiver

The new receiver downconverts at 700 Hz and retains complex samples at 400 Hz. It locates the outer markers using sliding energy, then adjusts timing within 15 ms by maximizing average energy contrast. For each 30 ms payload symbol, it integrates each 15 ms half to obtain complex values A and B. The real part of (B − A) times the conjugate of (B + A) equals |B|² − |A|². This cancels a common phase rotation and adapts the score to local strength. Scores from both payload copies feed the existing Viterbi decoder and checksum. The receiver has no channel labels, map, known arrival time or message list. It does not estimate individual paths or undo all interference. Timing and decision rules changed together.

The inherited acquired field records whether a timing candidate exists. The new search always selects one, even on noise. Only decoded text counts as a message.

## Scope and reproduction

Experiment 24 used five CAMRAS-derived radar power plots with simulated phases and delays. These runs reuse its simulation without added blackouts. The fresh set changes random text, noise, phase and channel draws while retaining the same five maps. No message was transmitted over radio. Performance on independent recordings remains untested.

Use the sibling experiment directories, NumPy 2.3.5 and SciPy 1.17.0. Generate the weights with Experiment 24 model.py first, following its README. From this directory run

    OPENBLAS_NUM_THREADS=1 python compare.py
    OPENBLAS_NUM_THREADS=1 python compare.py --fresh
    python report.py

The first command recreates seeds 56000–56024. The second uses 57000–57024. The last five seeds in each are greetings. Each receiver sees the same array in each paired trial. The report checks all previous outputs against Experiment 24, verifies 40 distinct random texts and summarizes 200 paired inputs. In summary.csv original denotes the previous receiver and decoded denotes the new one.
