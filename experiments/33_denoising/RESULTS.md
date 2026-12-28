# Experiment 33 — Adaptive Noise Suppression

## Method
- Wiener-style pilot filtering
- Frequency-selective FIR filtering
- Automated seven-cutoff optimization
- Independent matched validation
- 55 Hz baseband cutoff

## Independent results

| Noise amplitude | Original | Filtered |
|---|---:|---:|
| 1.0 | 0% | 0% |
| 0.8 | 2% | 3% |
| 0.6 | 11% | 14% |
| 0.4 | 45% | 52% |
| 0.2 | 86% | 88% |
| 0.0 | 92% | 93% |

Original exact recoveries: 236/600
Filtered exact recoveries: 250/600
Filtered incorrect messages: 0

## Limitations
Full-noise central blackout recovery remains
unachieved. Statistical significance has not
been established. All tests are simulations.
