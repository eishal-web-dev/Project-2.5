# Experiment 31 — Blackout Position Analysis

## Objective
Investigate message recovery under 80% contiguous
blackouts at different temporal positions.

## Experimental configuration
- Transmission duration: 46.32 seconds
- Blackout duration: 37.056 seconds
- Surviving duration: 9.264 seconds
- Blackout positions: 13
- CAMRAS-derived channel models: 5
- Random seeds: 40 across two datasets

## Consensus verification results

| Dataset | Conditions | Correct | Incorrect |
|---|---:|---:|---:|
| Development | 1300 | 16 | 0 |
| Independent seeds | 1300 | 22 | 0 |
| Combined | 2600 | 38 | 0 |

## Findings
Recovery depends strongly on blackout placement.
The original receiver accepted one incorrect
CRC-valid candidate during development.

Consensus verification rejected that candidate
while sacrificing three correct recoveries.

## Limitations
Simulation-based results only.
Repeated conditions share seeds and channel models.
Recovery remains rare under 80% blackout.
Real lunar signal validation remains necessary.
