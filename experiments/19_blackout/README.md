# Experiment 19 — One continuous blackout

The Experiment 18 weighted decoder recovered the greeting through one 23.16 s gap in all three receiver settings. Increasing the gap to 27.792 s defeated every decode, even though all 63 timing estimates were within 3.063 ms of the injected start. The next test should examine how the interleaver spreads missing payload bits.

## Exact recoveries among 20 fresh messages

| Gap in a 46.32 s frame | Baseline | 80 Hz | 40 Hz |
|---|---:|---:|---:|
| None | 20 | 20 | 20 |
| 50% | 18 | 18 | 14 |
| 60% | 0 | 0 | 0 |

At 50% the same decoder without reliability weighting recovered 1, 1 and 0 respectively. The separate greeting uses seed 50020. Neither decoder returned any wrong nonempty text. Noise-only inputs passed the initial carrier search in 0/21 baseline and 21/21 for each filtered setting, yet all final outputs were blank. The acquisition threshold needs recalibration for filtered noise. These repeated conditions share inputs and cannot establish a general false-alarm rate.

## Method and limits

Seeds 50000–50019 each generate four groups of four random letters. Experiment 16 supplies simulated fading, drift, multipath, unknown arrival and noise. Experiment 18 supplies the rate 1/4 waveform and blind decoder. One uniform draw per seed sets the relative position within the available gap-start range. Noise continues throughout. Loss measures time before filtering. The receiver never receives the gap location.

Baseline keeps the existing receiver. Additional fixed 700 Hz bandpass filters act on signal and noise before acquisition. Widths denote the separation of the design edges (660–740 or 680–720 Hz). SciPy Butterworth order parameter 4, forward and reverse offline filtering, approximately −6 dB at the edges combined. This can smear gap edges and attenuate drifting signals. These are simulations without live Moon transmission. Experiment 18 used different seeds and dispersed gaps, so a direct causal comparison would require paired reruns.

## Reproduce

From this directory with sibling experiments intact, NumPy 2.3.5 and SciPy 1.17.0, run

    OPENBLAS_NUM_THREADS=1 python run.py
    python report.py

The first command generates trials.csv. The second audits the 252 rows, prints noise acquisition counts and rebuilds summary.csv. Gap indices are relative to frame start at 48 kHz.
