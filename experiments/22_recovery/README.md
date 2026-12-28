# Experiment 22 — One 34.74 second blackout

The edge-weighted design recovered 20 of 20 random messages and the separate greeting in a simulation with 75% of the 46.32 s frame erased. The paired Experiment 20 baseline recovered none. With the added 40 Hz receiver filter both failed every time. This small test does not establish reliability over a real lunar link.

| Seed set | Format | Standard, 75% loss | Added 40 Hz, 75% loss | Standard greeting |
|---|---|---:|---:|---|
| 53000 | Experiment 20 | 0/20 | 0/20 | Blank |
| 53000 | Two copies | 15/20 | 0/20 | Exact |
| 54000 | Experiment 20 | 0/20 | 0/20 | Blank |
| 54000 | Two copies with edge weighting and phase reversal | 20/20 | 0/20 | Exact |

All standard no-gap cases decoded exactly. All standard noise-only controls returned blank. Every failed decode was blank. The separate greeting also failed through the 40 Hz filter with the blackout. No live transmission took place.

## How the signal changed

Both new formats retain the 28-character capacity, CRC, rate 1/4 convolutional code, stride-seven ordering, timing markers and carrier. Halving Manchester half pulses to 15 ms fits the complete 648-bit coded payload on each side of the central marker. The receiver adds corresponding soft decisions. A single gap of this length leaves a prefix and suffix, often from different copies.

The second design was developed after the first trials. It reverses phase in each formerly silent payload half, normalizes the two amplitudes and reduces the middle half of the frame to one quarter amplitude before restoring total energy. A single in-frame 75% gap always covers that middle half. This favors the tested geometry and puts extra energy where it can survive. The receiver estimates reliability from smoothed squared contrast with a nominal noise subtraction. It gets no gap or timing labels. Changes were evaluated together on a fresh set, so their individual contributions remain unknown.

## Cost for the greeting

| Format | Relative energy | Relative peak power | Width containing 95% of energy |
|---|---:|---:|---:|
| Experiment 20 | 1 | 1 | 97.3 Hz |
| Two copies | 1 | 1 | 190.9 Hz |
| Edge weighted | 1 | 1.882 | 318.2 Hz |

Widths use symmetric bands around 700 Hz in the full-frame positive-frequency spectrum before propagation. They describe one waveform. The receiver filter uses offline forward and reverse Butterworth filtering at 680 and 720 Hz. A narrower passband and a strict peak power cap deserve separate tests.

## Reproduce

With sibling folders intact, NumPy 2.3.5 and SciPy 1.17.0, run here

    OPENBLAS_NUM_THREADS=1 python test75.py
    OPENBLAS_NUM_THREADS=1 python edge.py
    OPENBLAS_NUM_THREADS=1 python report.py

The two runs write trials.csv and edge.csv. Each set has 20 random four-group messages and one greeting at the last seed. Seeds pair the old and new methods within a set using identical noise, start, gap position and propagation parameters. The reported 75% is missing frame time. Noise continues during the gap. Position is in 48 kHz samples relative to frame start. The report checks pairs, energy, duration and outcomes, prints spectral measures and writes summary.csv. The two new designs used different seeds and should only be compared directly to their paired baseline.
