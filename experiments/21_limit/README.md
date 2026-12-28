# Experiment 21 — Where does single-gap recovery decline?

The unchanged Experiment 20 receiver recovered 13 of 20 random messages at 67% time loss and 7 at 68%. This is a sample transition, not a universal limit. The separate greeting decoded through a 31.498 s gap at 68% and returned blank at 69% with the standard receiver.

| Frame time erased | Standard exact / 20 | With 40 Hz filter / 20 | Greeting, standard |
|---|---:|---:|---|
| 60% | 20 | 17 | Exact |
| 65% | 18 | 6 | Exact |
| 66% | 15 | — | Exact |
| 67% | 13 | — | Exact |
| 68% | 7 | — | Exact |
| 69% | 4 | — | Blank |
| 70% | 2 | 0 | Blank |
| 75% | 0 | 0 | Blank |
| 80% | 0 | 0 | Blank |

The initial sweep used 60%, 65%, 70%, 75%, 80% and noise alone. The 66–69% follow-up was exploratory, using the same seeds and standard receiver only. The filtered greeting succeeded at 60% and 65%. Every unsuccessful trial returned blank. On pure noise the initial carrier search triggered on all 21 filtered inputs and none of the 21 standard inputs. Neither setting returned text from noise.

## Design

Each seed 52000–52019 generates four groups of four random letters. Seed 52020 carries the greeting. Each 46.32 s simulated frame has a single uniformly placed gap at each loss level. The same relative position within the range of possible starts makes longer gaps contain shorter ones. Noise continues during erasure. Only samples go to the receiver. Positions are relative to frame start at 48 kHz. Filter 0 means no additional filtering. Filter 40 applies an offline forward and reverse Butterworth bandpass with design edges 680 and 720 Hz to both signal and noise.

The 252 main and 84 follow-up rows share channel realizations within each seed. Results describe these simulations and do not establish real lunar performance. The intact count covers complete 60 ms payload slots outside the gap before filtering. It ignores partially visible slots and does not measure information recovered.

## Reproduction

With sibling experiments intact, NumPy 2.3.5 and SciPy 1.17.0, run from this directory

    OPENBLAS_NUM_THREADS=1 python sweep.py
    python report.py
    OPENBLAS_NUM_THREADS=1 python refine.py
    python check_fine.py

The sweep writes trials.csv. The report checks nested gaps and pairings and generates summary.csv. The follow-up reads trials.csv, writes fine.csv and the final check prints the additional four results.
