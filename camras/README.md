# Experiment 02 · Dwingeloo lunar echoes

[CAMRAS recordings](https://data.camras.nl/moon_radar_2026/2026-10-24_eme/) · 24 October 2026 · 1299.650 MHz

| Start time (UTC) | Signal | Best delay estimate | Fitted frequency shift |
| --- | --- | ---: | ---: |
| 18:01:59 | Continuous tone | ≈ 2.48 s | Fixed filter at +2575 Hz |
| 18:10:59 | Q65 | 2.47152 s | +2528 Hz |
| 18:11:59 | Q65 | 2.47192 s | +2522 Hz |

The Q65 values show grid positions. Report the delay as approximately **2.47 seconds**.

![Delay scans for both Q65 recordings](delay.png)

## Reproduce with Python 3.12

Run from this directory in a virtual environment.

~~~sh
python -m pip install numpy scipy matplotlib
python measure.py
~~~

The first run downloads about 83 MB from CAMRAS. The script reuses local files, regenerates the chart and prints the estimates for comparison with [results.txt](results.txt).

The strong local signal is treated as the transmit reference. The weaker
frequency-shifted tail is treated as a candidate return. In two Q65 captures
one minute apart the best fits give a delay of about 2.47 seconds. A CW
trailing-edge check agrees to about 0.01 s. This is consistent with lunar
reflection. CAMRAS made the transmissions and recordings.

## Method

Read interleaved signed little-endian I/Q samples at 250 ksample/s.
Compare 27.1 to 28.8 s with 23 to 27 s after downsampling to 12.5 ksample/s.
Correct the tail by 2400 to 2600 Hz in 2 Hz steps. For each of 17 consecutive
100 ms blocks, scan delays of 2.2 to 2.9 s. Average squared correlation
magnitudes scaled by block energy and mean reference power. Plot each
record at its winning offset. Scores are relative, not confidence levels.
The reference index for each block is its relative offset plus 4.1 s
minus trial delay. For CW, compare the last 10 ms bins above fixed amplitude
thresholds at 0 Hz and +2575 Hz. Fading and bin width limit this check.

## Limits

Windows and frequency ranges were selected after inspecting spectra.
Grid resolution is not measurement accuracy. The two Q65 transmissions
repeat the same pattern. The tests do not establish a false alarm rate.
Receiver switching, clipping, propagation spread and equipment latency
are uncalibrated. Confirm the timing reference and station delay with
CAMRAS before attempting precision ranging. No claim of personal transmission.
