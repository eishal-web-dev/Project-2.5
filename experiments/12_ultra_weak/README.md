# Experiment 12 — Weak Morse recovery

In 30 fresh paired simulations at −23 dB, coherent integration recovered all 30 messages exactly. The Experiment 11 envelope detector recovered two. At −20 dB the same decoders recovered 30 and 29 respectively. This is evidence at two operating points. A precise sensitivity threshold would require more trials and a finer sweep.

## Reproduce

Run from the repository root with NumPy 2.3.5 and SciPy 1.17.0. The scripts overwrite their own generated outputs. Each benchmark uses multiple threads. Reduce the worker count if memory is limited.

```sh
python experiments/11_personal_message/encode.py
python experiments/12_ultra_weak/benchmark.py
python experiments/12_ultra_weak/challenge.py
```

## Method

Both decoders receive the same samples, with a known 120 ms dot and a 650–750 Hz carrier search. Neither receives the text, exact start, message length in characters or frequency offset. The baseline reproduces the Experiment 11 envelope threshold and run-length decoder. The new decoder refines the carrier estimate, aligns phase, and searches 48 possible clock alignments for maximum variance after integrating each dot interval. It estimates the on/off threshold from the recording and translates Morse symbols without a word list. It returns blank if the strongest spectral amplitude is below five times the in-band median. The original has no such rejection stage.

Each trial shifts the analytic waveform by a constant random frequency within ±15 Hz and pads it with 2.4–2.7 seconds of initial silence plus one trailing second. Independent white Gaussian noise is added throughout. SNR uses mean signal power over the encoded clip including its internal silence and original padding, divided by expected noise variance per sample at 48 kHz. These figures depend on bandwidth and duty cycle. They cannot be compared directly with published radio-mode sensitivity figures.

## Initial sweep

Exact text matches out of ten per cell in trials.csv. Personal trials use the Experiment 11 WAV. Unseen trials have four groups of four random letters each. Seeds 2027 and 2028 respectively.

| SNR (dB) | Personal baseline | Personal coherent | Unseen baseline | Unseen coherent |
|---|---:|---:|---:|---:|
| −10 | 10 | 10 | 10 | 10 |
| −15 | 10 | 10 | 10 | 10 |
| −20 | 9 | 10 | 10 | 10 |
| −25 | 0 | 8 | 0 | 8 |
| −30 through −50 in 5 dB steps | 0 | 0 | 0 | 0 |

Ten Gaussian noise-only controls (seed 2029) produced ten blank outputs from the coherent decoder. The baseline emitted nonempty strings on all ten. This tests silence rejection only.

## Follow-up at 3 dB lower power

After seeing the initial sweep, I selected −20 and −23 dB for challenge.csv. The 30 new messages use seeds 34000–34029. The suffixes 20 and 23 mean −20 and −23 dB. The same noise samples, message, frequency and timing are used within each pair. Only signal amplitude changes by a factor of 10 raised to −3/20, giving roughly half the power. All 120 random strings across both runs were distinct.

This is a simulation with stable tone phase, exact keying speed and no direct-path interference, scattering, oscillator drift or fading. It does not establish performance over a lunar link or superiority to other EME software. Next test the frozen decoder with time-varying Doppler and fading before interpreting radio recordings.
