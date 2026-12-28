# Experiment 18 — Recovery with half the frame erased

Exact messages out of 20 new random messages. Each row uses the same seeds, noise, start times, propagation parameters and blackout intervals for all four methods. A separate greeting is excluded from the counts.

| Time erased | Original | Original weighted | Rate 1/4 | Rate 1/4 weighted |
|---|---:|---:|---:|---:|
| 0% | 20 | 20 | 20 | 20 |
| 40% | 3 | 8 | 20 | 20 |
| 50% | 0 | 0 | 14 | 20 |
| 60% | 0 | 0 | 0 | 15 |

At 100% loss the expected response is silence. Every method returned blank on each noise control. No wrong nonempty strings appeared in this sample. The greeting at seed 49020 decoded exactly through 60% time loss with the weighted rate 1/4 format. A single greeting trial does not establish a recovery probability.

## How it works

We retain the Experiment 16 synchronization markers, timing acquisition, text limits, checksum and 46.32 second frame. The payload uses four convolutional outputs per input bit instead of two (octal generators 171, 133, 165 and 117). A seeded interleaver distributes the extra bits. Manchester half intervals shrink from 60 to 30 ms. The weighted receiver estimates local strength from the sum of its two half intervals, smooths over nearby symbols and downweights weak observations before Viterbi decoding. It has no access to the true gap locations. The raw variants use the half-interval difference alone.

The new waveform requires a compatible sender. Transmitted energy and duration agree numerically, but the shorter pulses may need more bandwidth. This is a simulated link without a measured radio passband or actual lunar propagation. It is not a bandwidth-matched comparison. The 50% result refers to missing frame time, not a measured percentage of energy or information.

## Reproduce

Run here with sibling experiment folders intact, NumPy 2.3.5 and SciPy 1.17.0.

    OPENBLAS_NUM_THREADS=1 python verify.py
    OPENBLAS_NUM_THREADS=1 python test_link.py
    python report.py

The first command checks timing, markers, energy and noiseless round trips. The second regenerates trials.csv. The third verifies counts and rebuilds summary.csv. The simulation reuses Experiment 16 functions with different encoder and trellis tables. Experiment 17's nested gaps are applied to 100 equal time blocks using seeds 49000–49020 plus 200000. Transmit power is fixed before the channel, with no gain adjustment after outages. All scores are paired and repeated conditions are dependent. Future evaluation should test longer contiguous outages, channel bandwidth limits and fresh seeds.
