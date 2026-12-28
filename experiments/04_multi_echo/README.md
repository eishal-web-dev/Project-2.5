# Experiment 04 - Lunar Delay-Doppler Reconstruction

## Objective
Reconstruct distributed lunar radar reflections
from public CAMRAS radio telescope recordings.

## Dataset
Westerbork channel 0, 24 October 2026,
20:56:50 UTC, 1299.650 MHz.

## Method
Block-based matched filtering, approximate
Doppler compensation, coherent FFT processing
and background-relative power visualization.

## Preliminary results
- 15 million complex samples processed.
- 60-second waveform period.
- 3000 processing blocks.
- Lunar boundary recovered near 2.456 seconds.
- Visible echo spread approximately 11-12 ms.
- Qualitative agreement with CAMRAS reference.
- Maximum refined power above estimated
  background: 52.27 dB.

## Limitations
Duplicate ambiguity structures remain.
Timing and Doppler corrections are approximate.
Reference-guided visualization is not blind
validation. Individual craters are not identified.

## Attribution
Raw observations and reference results:
CAMRAS, Dwingeloo and Westerbork observatories.

https://data.camras.nl/moon_radar_2026/

## Status
Preliminary reconstruction successful.
Further calibration and ambiguity suppression
required.
