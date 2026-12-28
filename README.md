# Project 2.5 • Eishal

## Experiment 02 · Measuring a candidate lunar echo

Two recordings from the Dwingeloo Radio Telescope show the strongest match near **2.47 seconds**. A separate continuous tone gave a rough 2.48-second estimate. CAMRAS made the transmissions and recordings on 24 October 2026. This project analyses their [public data](https://data.camras.nl/moon_radar_2026/2026-10-24_eme/).

![Two Q65 delay scans peak near 2.47 seconds](camras/delay.png)

The delay is consistent with a lunar reflection. Equipment latency remains uncalibrated, so the peak positions alone cannot establish a precise Earth–Moon distance.

[Reproduce the analysis](camras/) · [Python code](camras/measure.py) · [Results](camras/results.txt)

## Experiment 01 · Simulating a Morse code echo

[Download ZIP](https://github.com/eishal-web-dev/Project-2.5/archive/refs/heads/main.zip), extract the folder and open the HTML demo. No Python installation is needed for playback.

The detector recovered the programmed **2.456 s** delay with a peak correlation of **0.9738**. [View the results](demo/result.json) or [inspect the correlation scores](demo/correlation.csv).

Open Project_2_5.html locally in a browser. Press Play at a low listening volume. The dots and dashes spell E I S H A L. A second, softer copy begins at 2.856 seconds, 2.456 seconds after the original starts. This is a synthetic proof of concept. No signal went to the Moon.

### Reproduce on Windows with Python 3.12
Extract the project, open PowerShell in the folder containing echo.py and run

~~~powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python plan.py
.venv\Scripts\python echo.py --out first_run
.venv\Scripts\python -m unittest -v
~~~

Use a fresh output folder each time. To rebuild the HTML from the bundled synthetic WAV, run report.py from this directory. That renderer is specific to experiment 01. For other recordings use the JSON and CSV produced by echo.py.

### Real observation protocol
Ask a licensed station to supply an approved mono WAV, with a clean, distinctive keyed reference and its receive window on one timebase. A separate receive-only recording without known timing cannot determine the delay. Record the UTC time, station coordinates, frequency, timing calibration, receiver processing and permission for analysis or publication. No transmission from this software is possible.

Example for a 1.8 s burst starting at 0.40 s in a short mono file, sampled at 4–192 kHz

~~~powershell
.venv\Scripts\python echo.py station.wav --start 0.40 --length 1.80 --out observation01
~~~

Use the actual reference window in seconds. Keep at least 2.9 seconds after the reference. The app looks for repeated amplitude patterns, so pure steady tones and very weak echoes require different processing. A reference of 0.25 to 2.2 seconds is supported. Run plan.py with --time 2026-12-29T01:00:00+05:00 --lat 34.01 --lon 71.52, substituting the actual time and station coordinates. The near-surface estimate assumes a co-located transmitter and receiver, a spherical Moon and no instrumental delay. A distant transmitting station needs a different path calculation.

### Reading the results
The program compares a smoothed RMS envelope to 351 shifted windows from 2.20 to 2.90 seconds. Normalized correlation must reach 0.70, beat peaks 80 ms or more away by at least 0.12 and avoid the search edges. These exploratory thresholds have no calibrated false-positive probability. A null candidate means no clear match under those rules. A 2 ms grid is not a claim of physical measurement accuracy.

Repeat across several bursts and a no-transmission control. Check the delay against independently predicted geometry, radio logs, audio latency, local replay and multipath. The demo includes artificial noise, fading and an illustrative 18 Hz offset. It does not model a full RF link, Doppler spread or lunar scattering. Tests cover synthetic data only.

### References
- https://wsjt.sourceforge.io/wsjtx-main_en.html — WSJT-X Echo mode, a separate method for narrowband echoes.
- https://www.camras.nl/en/visitor-info/listen-in/ — public reception, sometimes archived.
- https://www.camras.nl/en/about-camras/contact/ — telescope contact.
- https://pars.pk/contact/ — Pakistan Amateur Radio Society.
