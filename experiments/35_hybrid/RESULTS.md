# Experiment 35 — Hybrid AI Lunar Signal Recovery

## Objective
Evaluate neural and mathematical signal fusion
under simulated 80% central transmission blackout.

## Method
- Neural network bit probability estimation
- Mathematical signal confidence estimation
- Weighted soft-decision fusion
- List Viterbi decoding
- Candidate consensus verification
- Traditional and neural fallback decoding

## Results

| Method | Exact recovery |
|---|---:|
| Traditional | 256/600 |
| Neural network | 99/600 |
| Previous fallback | 260/600 |
| Fusion alone | 294/600 |
| Complete hybrid | 304/600 |

## Additional recoveries
44 conditions rescued beyond both standalone receivers.
39 distinct messages recovered.
Zero observed incorrect hybrid outputs.

## Limitations
No full-noise central blackout recovery.
Additional decoding attempts may contribute
to measured improvement.
Testing used simulated lunar channels.
Physical lunar validation remains pending.
