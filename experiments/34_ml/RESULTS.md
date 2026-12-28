# Experiment 34 — Machine Learning Signal Recovery

## Neural network
- 34 input features
- Hidden layers: 64, 32, 16
- ReLU activation
- Adam optimizer
- 40 training iterations

## Dataset
- 777600 bit-level examples
- 622080 training examples
- 155520 held-out examples
- Five simulated lunar channel models
- Held-out bit accuracy: 66.303%

## Independent message benchmark

| Receiver | Exact recovery |
|---|---:|
| Traditional | 247/600 |
| Neural network | 93/600 |
| Hybrid fallback | 255/600 |

AI recovered eight additional conditions
representing six distinct messages.

Observed hybrid incorrect decodes: 0.

## Limitations
Full-noise central blackout recovery remains
unachieved. Training reached its iteration limit.
Hybrid improvement requires further validation.
All results are simulation-based.
