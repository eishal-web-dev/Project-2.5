# Experiment 36 — Controlled Scientific Validation

## Objective
Evaluate the contribution of neural signal fusion
against a mathematical control with matched
additional decoding attempts.

## Experimental design
- 100 previously unseen transmission seeds
- Five CAMRAS-derived channel models
- Six noise amplitude levels
- 600 paired simulation conditions
- 80% central transmission blackout

## Results

| Receiver | Exact recovery | Rate |
|---|---:|---:|
| Traditional | 249/600 | 41.50% |
| Mathematical control | 253/600 | 42.17% |
| Hybrid AI | 297/600 | 49.50% |

## Statistical analysis
Seeds favouring AI: 39
Seeds favouring control: 0
Tied seeds: 61

Two-sided paired sign-test p-value:
3.637978807091713e-12

Absolute improvement: 7.333 percentage points
Relative improvement: 17.39%
95% seed-bootstrap confidence interval:
5.333 to 9.333 percentage points

Observed incorrect hybrid outputs: 0

## Limitations
Results are simulation-based.
The mathematical control represents one alternative.
No recovery at full noise strength was observed.
Physical lunar validation remains necessary.
