# Experiment 13 — Can a weak Morse decoder follow changing frequency?

At −23 dB, the fixed Experiment 12 coherent decoder lost every message with linear drift. The final version estimates drift from the received samples and uses dynamic programming to choose legal Morse marks and gaps. It recovered 20 of 20 drift-only messages in the fresh paired test. Fading remains unresolved.

## Exact matches out of 20

Each column pair shares identical received samples. Each stage uses fresh messages, so compare methods within a stage. Noise success means returning blank.

| Condition | Initial frozen | Paired frozen | Tracking | Final frozen | Tracking + timing |
|---|---:|---:|---:|---:|---:|
| Steady |20|20|16|20|20|
| Linear drift |0|0|17|0|20|
| Fading |0|0|0|0|0|
| Delayed copies |2|2|3|4|12|
| Combined |0|0|0|0|0|
| Noise |20|20|20|20|20|

## Reproduce from this directory

Use NumPy 2.3.5, SciPy 1.17.0 and the sibling Experiment 12 source. Run report.py alone to check the supplied CSV results. The first three commands overwrite the corresponding CSVs.

    python stress.py
    python stress.py --track
    python stress.py --timing
    python report.py

Seeds 43000–43019, 43100–43119 and 43200–43219 produce frozen.csv, paired.csv and timing.csv. The tracking field in timing.csv includes the timing parser. The stages are exploratory. The third stage was developed after observing the second.

## Assumptions

Each seed reuses its message and noise across six conditions. There are 60 distinct four-group messages and 360 condition rows. Each decoder gets samples only. Both assume exact 120 ms dot timing and a carrier near 700 Hz. The new decoder searches ±0.22 Hz/s and estimates phase before integrating dot intervals. It uses a Morse alphabet without a phrase list.

At 48 kHz the simulated signal is scaled after channel effects to −23 dB average power relative to unit-variance white Gaussian noise over the clip before external padding. Initial offset is uniform over ±15 Hz. Drift is uniform from −0.165 to −0.092 Hz/s, inspired by Experiment 09 predictions. Fading multiplies amplitude by 1 + 0.6 cos(2π 0.25t + phase). Two copies arrive 3 and 9 ms later at relative amplitudes 0.30 and 0.18 with offsets +1.2 and −3.1 Hz. These illustrative choices do not model measured lunar scattering. The combined test applies all three effects. The added 2.4–2.7 s delay is silent padding, with no direct signal present.

The final median absolute drift error was 0.000253 Hz/s for drift alone and 0.000232 Hz/s for the combined test. Accurate frequency tracking alone did not recover messages during deep fades. Future tests should compare error correction or repeated transmissions at equal total energy. No live transmission, external decoder comparison or claim of scientific novelty.
