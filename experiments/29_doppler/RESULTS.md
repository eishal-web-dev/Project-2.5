# Experiment 29 — Adaptive Phase and Doppler Recovery

## Methods
- Adaptive phase tracking
- Multi-scale phase estimation
- Local frequency correction
- Soft-decision signal fusion
- Automated grid-search optimization
- Transmission amplitude optimization

## Independent validation

50 paired simulation seeds per amplitude setting.

| Blackout | Baseline | Candidate |
|---|---:|---:|
| 0% | 98% | 98% |
| 25% | 86% | 86% |
| 50% | 80% | 80% |
| 60% | 78% | 78% |
| 75% | 14% | 18% |
| 80% | 0% | 0% |

## Statistical evaluation
Baseline amplitude: 0.25
Candidate amplitude: 0.15
Additional successful recoveries: 2
Lost successful recoveries: 0
Exact paired p-value: 0.5
Candidate recovery 95% CI: 8.58%-31.44%

## Transmission characteristics
Duration: 46.32 seconds
Relative total energy: 1.0
Candidate peak power increase: 3.91%

## Limitations
No statistically significant improvement established.
All results use CAMRAS-derived simulated channels.
No live Earth-Moon-Earth transmission demonstrated.
The candidate requires further independent validation.
