# Experiment 15 — Error correction through repeated dropouts

The strongest comparison holds binary framing, signal energy, timing information, channel parameters, noise and duration fixed. Both methods interleave bits and check a CRC. One duplicates each bit, the other uses convolutional coding and soft Viterbi decoding.

| Exact matches out of 20 | Triple Morse | Binary repetition | Coded binary |
|---|---:|---:|---:|
| Fading, drift and delayed paths | 2 | 12 | 20 |
| Same model with recurring blackouts | 0 | 0 | 20 |
| Correct blank on noise | 20 | 20 | 20 |

The 20 fresh four-group messages (seeds 46000–46019) are paired across conditions. Seed 46020 separately tests HI, I'M EISHAL FROM PAKISTAN. Only coded binary recovered that greeting through blackouts. Its duration was 38.88 s versus 96.12 s for three Morse copies, excluding capture padding. Mean random-message durations were 28.08 and 74.376 s respectively.

## Reproduce

From this folder with sibling experiments 12–14, NumPy 2.3.5 and SciPy 1.17.0, run the following. The middle command regenerates results.csv. Empty text in a decoder column means rejection or no output.

    python coding.py
    OPENBLAS_NUM_THREADS=1 python run.py
    python report.py

## Scope and limitations

Binary frames use five bits per character, CRC-16 (initial value 65535), six termination bits, rate 1/2 coding with octal generators 171 and 133 or two copies per bit, a fixed seeded permutation and two 60 ms Manchester on/off intervals per encoded bit. Carrier is 700 Hz. Experiment 14 estimates frequency and drift. The binary receiver is given exact frame boundaries and length. Morse estimates its dot alignment. This is a change of signaling format requiring sender cooperation.

All three methods receive the same total clean signal energy per message after propagation, equivalent to the energy of one Morse clip at −23 dB mean power relative to unit variance white noise at 48 kHz. Scaling occurs after blackouts, boosting surviving segments. This does not hold transmit power fixed. The simulated channel repeats unchanged for all Morse copies with fresh noise. It has a sinusoidal gain, linear frequency drift and two delayed echoes as in Experiment 14. Blackouts zero one second every four seconds with a randomized initial phase. Noise tests have no transmitted signal.

No universal recovery claim. In the separate deterministic bit corruption check, flipping every 17th interleaved bit starting at index zero prevented recovery of the full alphabet probe, while the greeting survived. Both survived every 41st bit. Future work should remove known frame alignment, test fixed transmit power and use actual radio recordings. No physical transmission occurred.
