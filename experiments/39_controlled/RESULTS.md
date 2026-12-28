# Experiment 39 — Controlled Hybrid AI Validation

## Configuration
- 100 independently seeded transmissions
- 2400 experimental conditions
- 1200 simulated lunar conditions
- Four recorded Westerbork background segments
- Five CAMRAS-derived propagation models
- Three nominal SNR levels
- Four blackout conditions

## Lunar-mode results

| Receiver | Exact recovery | Rate |
|---|---:|---:|
| Traditional | 663/1200 | 55.25% |
| Mathematical control | 668/1200 | 55.67% |
| Hybrid AI | 715/1200 | 59.58% |

## Statistical findings

Hybrid wins: 32
Control wins: 0
Ties: 68

Paired sign-test p-value:
4.656612873077393e-10

Absolute improvement: 3.917 percentage points
Relative improvement: 7.04%

95% seed-bootstrap confidence interval:
2.75 to 5.167 percentage points

Incorrect hybrid outputs observed: 0/2400

## Background-specific net improvements
Segment 4: +7
Segment 64: +19
Segment 124: +7
Segment 184: +14

## Limitations
Recorded backgrounds were reused.
Lunar propagation was simulated.
Messages were digitally injected.
The mathematical control represents one alternative.
Physical Earth-Moon-Earth communication remains
to be validated.
