# Experiment 32 — Noise Sensitivity Analysis

## Objective
Determine how additive noise affects recovery
during an 80% central transmission blackout.

## Configuration
- Transmission duration: 46.32 seconds
- Blackout duration: 37.056 seconds
- Blackout start: 4.632 seconds
- Five CAMRAS-derived channel models
- Twenty random message seeds
- Six noise amplitude levels

## Results

| Noise amplitude | Known gap | Blind receiver |
|---|---:|---:|
| 1.0 | 0% | 0% |
| 0.8 | 0% | 0% |
| 0.6 | 5% | 4% |
| 0.4 | 42% | 33% |
| 0.2 | 89% | 78% |
| 0.0 | 99% | 91% |

No incorrect messages observed across 1,200
matched noise-sensitivity conditions.

## Findings
Additive noise substantially limits recovery.
Autonomous decoding remains possible during
severe blackouts under favourable conditions.

## Limitations
Artificial noise reduction is diagnostic.
No receiver-side noise suppression improvement
has yet been demonstrated.
All results remain simulation-based.
