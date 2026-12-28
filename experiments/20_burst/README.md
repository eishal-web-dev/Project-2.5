# Experiment 20 — Recovering a message through one long blackout

A 27.792 s gap erased 60% of each simulated 46.32 s frame. The revised layout recovered all 20 fresh random texts with the standard receiver and 15 with an added 40 Hz filter. The separate greeting "HI, I'M EISHAL FROM PAKISTAN" decoded exactly in both conditions.

| One gap | Added receiver filter | Experiment 19 | Reordering alone | Combined redesign |
|---|---|---:|---:|---:|
| None | None | 20/20 | — | 20/20 |
| 50% | None | 19/20 | — | 20/20 |
| 60% | None | 0/20 | 3/20 | 20/20 |
| 60% | 40 Hz | 0/20 | — | 15/20 |

All unsuccessful attempts returned blank. Both main methods stayed blank on all 21 unfiltered noise controls. Filtered noise acquisition remains an open issue from Experiment 19. Counts describe these runs only. No personal message was transmitted by radio.

## What changed

Each of 162 encoder steps produces four different coded bits. Send the first output of every step, then the second, third and fourth. Within each layer visit steps in jumps of seven modulo 162, chosen to spread the six neighboring steps in time. This keeps nearby bits from disappearing together.

A 60% gap inside the old payload could leave only 11.088 s of payload intact. The new layout moves 19 of the 31 synchronization symbols from each end into the middle. Only the outer 12 on each side are scored for timing. A 60% contiguous gap anywhere inside the frame necessarily covers the middle 20%, including the entire relocated 4.56 s marker block. That leaves at least 15.648 s of payload intact. Reliability smoothing runs separately on each payload half. Both endpoints need the new layout. Total energy, 700 Hz carrier, pulse lengths, text capacity and convolutional code stay fixed.

As a geometry check, a 464-slot gap (27.84 s rounded up) at 309 whole-slot positions left up to 47 encoder steps completely uncovered in the original, 25 with only the marker move and zero with either ordered design. Coverage alone does not guarantee decoding. The order-only follow-up recovered just three texts. The combined comparison also changes timing and smoothing, so the contribution of marker placement alone remains unmeasured.

## Reproduce

From this directory with sibling experiments intact, NumPy 2.3.5 and SciPy 1.17.0, run

    OPENBLAS_NUM_THREADS=1 python run.py
    OPENBLAS_NUM_THREADS=1 python ablation.py
    python report.py

The main trial pairs seeds 51000–51019 (four groups of four random letters) and 51020 (greeting) across methods. Seeded gap placement is uniform over valid sample starts. The receiver gets samples only. Experiment 16 supplies simulated propagation and noise. Experiment 18 supplies coding and the baseline receiver. Noise continues during the gap. Filter width 0 denotes no added filter. Width 40 uses the Experiment 19 offline forward/reverse Butterworth filter with 680 and 720 Hz design edges. Positions are samples from frame start at 48 kHz. The report checks grouping and paired positions across 231 rows. Repeated conditions are dependent. Tests cover a single bounded gap and a small synthetic sample. Shorter synchronization markers may perform differently at lower signal strengths.
