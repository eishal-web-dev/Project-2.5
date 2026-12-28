# Experiment 16 — Unknown frame start and irregular blackouts

The decoder recovered 18 of 20 fresh random messages with outages, 20 of 20 without outages and returned blank on all 20 paired noise controls. The same two messages failed when the true start was supplied to the nearest 2.5 ms. Seeds 47006 and 47019 returned blanks with 28.27% and 33.33% of frame time erased. Neither returned a wrong nonempty message.

The separate greeting (seed 47020) decoded exactly with and without outages. Its start was 8.992354 s and was estimated at 8.992500 s. Blackouts erased 13.502 seconds in total across the 46.32 s frame. This is simulated audio only.

## Reproduce

Run from this directory with the sibling experiments intact, NumPy 2.3.5 and SciPy 1.17.0. The first command replaces results.csv. The second summarizes the checked-in data without rerunning the simulation.

    OPENBLAS_NUM_THREADS=1 python experiment.py
    python report.py

## Protocol

Seeds 47000 through 47019 each generate four groups of four letters. Payloads are space padded to 28 characters before Experiment 15 coding. Two known 31-bit synchronization markers bracket the 324 encoded bits. Manchester keying at 120 ms per bit gives a 46.32 s frame including 7.44 s of markers. The receiver knows the frame format, duration and symbol clock. Experiment 14 estimates frequency and drift, then the receiver maximizes the joint marker score over all fitting arrival times in a 58 s capture, with a single decoding attempt. The known-start control uses the same frequency acquisition. Empty decoder output represents rejection. Known-start cells are unused for noise.

Start times are uniform between 0.5 and 10 seconds. The 700 Hz waveform has fixed mean power of 10^(-23/10) relative to unit noise variance at 48 kHz before channel effects. Received power is never rescaled. Simulated drift spans −0.165 to −0.092 Hz/s. Gain varies sinusoidally by ±60% at 0.25 Hz. Two delayed copies have relative amplitudes 0.30 and 0.18, delays 3 and 9 ms and frequency offsets +1.2 and −3.1 Hz. The first outage starts within 3 s. Outages last 0.25–1.75 s with clear gaps of 1–5 s. Each seed reuses the same Gaussian noise for all conditions. Erased time measures frame duration, not lost information or energy.

Across random messages, average erased time was 24.85%. Median absolute timing error was 0.604 ms with outages. The decoder had the benefit of an exact symbol rate and known packet format. These tests do not establish performance on real lunar links, calibrated sensitivity or a general false-alarm rate. Results are not directly comparable with Experiment 15 because packet length, power convention and channel model changed.
