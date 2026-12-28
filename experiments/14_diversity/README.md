# Experiment 14 — Recovering Morse through fading

Exact messages recovered out of 20 per condition at −23 dB equivalent total received energy. Noise rows count blank responses.

| Channel | Experiment 13 | Adaptive single | Adaptive triple |
|---|---:|---:|---:|
| Fading | 2 | 9 | 18 |
| Fading, drift and delayed reflections | 0 | 3 | 15 |
| Noise alone | 20 | 20 | 20 |

Run from this directory with the Experiment 12 and 13 folders present, NumPy 2.3.5 and SciPy 1.17.0. The first two commands regenerate the CSVs.

    OPENBLAS_NUM_THREADS=1 python run.py
    OPENBLAS_NUM_THREADS=1 python check.py
    python report.py

## Design

Each seed from 44000 to 44019 creates four groups of four random letters. The receiver uses Experiment 13's frequency tracker and known 120 ms dots. It estimates a common clock, fits a sinusoidal gain separately to each copy using tentative marks, then combines weighted evidence and searches over valid Morse letters and spaces. This uses Morse timing constraints without extra error-correcting bits or a phrase dictionary.

All copies have identical frame alignment and independent noise. One full-power observation shares the first channel and noise with the three-copy condition. Each signal is normalized after channel effects to −23 dB relative to expected white noise power at 48 kHz before padding. Three copies each use one third of that received energy (−27.77 dB per copy) and take three times the airtime. This is an equal received-energy test, with no guarantee of equal transmitted energy in a real link.

The receiver knows the simulated 0.25 Hz fade rate. The gain varies from 0.4 to 1.6. The combined condition adds linear drift and two echoes delayed by 3 and 9 ms, as in Experiment 13. Repetitions independently draw carrier offsets, phases and drift. The first study uses 20 distinct messages. The second uses fresh seeds 45000–45019 and tests the greeting separately at 45020. These are simulations with ideal frame alignment. Live receiver synchronization, irregular fading and measured lunar propagation remain untested.

## Follow-up

For the combined condition, 15/20 fresh messages decoded exactly with changing channels versus 4/20 with a repeated channel and independent noise. Single-copy scores were 1/20 for Experiment 13 and 4/20 for the adaptive method. The separate greeting decoded exactly only with three changing channels. The follow-up holds the first copy fixed and changes whether subsequent channel parameters repeat. It does not isolate individual effects of phase, frequency or fading. The benefit depends on diversity.
