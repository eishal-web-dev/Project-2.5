# Experiment 38 — Combined Lunar Channel Validation

## Experimental configuration
- Westerbork recorded telescope backgrounds
- Five CAMRAS-derived lunar channel models
- Simulated overlapping echoes and Doppler
- Three nominal signal strength levels
- Four blackout conditions
- Twenty random transmission seeds
- 480 total experimental conditions

## Lunar-mode results

| Receiver | Exact recovery |
|---|---:|
| Traditional | 128/240 |
| Neural network | 111/240 |
| Hybrid AI | 143/240 |

Absolute improvement: 6.25 percentage points
Relative improvement: 11.72 percent

At nominal -15 dB and 80 percent blackout:
Traditional recovery: 3/20
Hybrid recovery: 10/20

## Exploratory statistics
Hybrid wins: 9
Traditional wins: 0
Ties: 11

Seed-bootstrap interval:
2.917 to 10.417 percentage points.

## Limitations
Traditional decoding is retained by the hybrid
fallback architecture. A matched control is
required to isolate neural contribution.

Recorded backgrounds were reused.
Lunar propagation was simulated.
No physical lunar message transmission occurred.
