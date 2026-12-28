# Experiment 28 — Phase-Aware Lunar Message Recovery

## Objective
Recover messages despite 75% contiguous signal
blackout without increasing transmission duration
or energy.

## Method
- Rate-1/8 convolutional coding
- Structured bit interleaving
- Multi-strategy soft-decision decoding
- Phase-aware signal estimation
- CAMRAS-derived simulated channel models

## Results

| Blackout | Exact recovery | Rate |
|---|---:|---:|
| 0% | 50/50 | 100% |
| 25% | 40/50 | 80% |
| 50% | 37/50 | 74% |
| 60% | 30/50 | 60% |
| 75% | 5/50 | 10% |
| 80% | 0/50 | 0% |
| 100% | 0/50 | 0% |

False decodes: 0 across 350 trials.
Transmission duration: 46.32 seconds.
Relative transmission energy: 1.0.

## Limitations
These results are based on simulated lunar channels.
No physical lunar transmission has been demonstrated.
Recovery at 75% blackout remains unreliable.
Further independent testing is required.
