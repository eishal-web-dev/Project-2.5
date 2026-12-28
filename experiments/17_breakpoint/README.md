# Experiment 17 — How much missing signal time can the decoder tolerate?

## Protocol

The Experiment 16 receiver is unchanged. Twenty fresh four-group random messages (seeds 48000–48019) and one separate greeting (48020) each use one 46.32 s frame inside a 58 s recording. Every message is tested at 11 loss levels. The 231 rows are paired observations on 21 messages, not independent transmissions.

Each frame is divided into 100 equal-duration blocks (463.2 ms, edges rounded to samples). A random ordering per seed determines which blocks lose the signal. Adjacent erased blocks can merge. Higher loss levels retain all prior gaps. Noise, unknown arrival time, frequency drift, echoes and fading stay fixed within each seed. Erasures leave the original white noise intact. Power is fixed at the Experiment 16 setting before propagation, with no gain compensation. Time lost differs from energy lost and from the percentage of encoded bits lost. This gap distribution differs from Experiment 16.

Exact recovery requires the full original text. A blank means no accepted output. The known-start comparison supplies timing to the nearest 2.5 ms after the same carrier acquisition. It does not correct frequency estimation errors. The 30 ms timing diagnostic is half a Manchester half-symbol and does not affect scoring. A start error, carrier rejection and decoding error are different outcomes. Diagnostic counts may overlap.

## Reproduction

Use NumPy 2.3.5 and SciPy 1.17.0 with the sibling experiments available. Run from this folder. The first command regenerates trials.csv. Run only the second to verify and summarize existing trials.

    OPENBLAS_NUM_THREADS=1 python sweep.py
    python report.py

The summary columns count the 20 random messages except greeting_exact (a separate single trial) and mean_energy_loss_pct. This simulation uses a known frame format and symbol rate. The results do not measure real Earth–Moon–Earth link performance.

## Findings

Exact recovery was 20/20 at 0% and 10%, 19/20 at 20%, 18/20 at 25%, 13/20 at 30%, 7/20 at 35%, 2/20 at 40%, and 0/20 at 50%, 60%, 70% and 80%. The observed transition below half occurred between 30% and 35%. This is specific to the tested channel, gap placement and seeds. The greeting survived 25% but failed at 30%.

No failed blind trial was recovered by supplying start timing. At 35% the known-start variant actually lost one successful trial, which can happen when a small timing shift changes soft decisions. No incorrect nonempty text was accepted. A useful next comparison is a decoder that estimates signal reliability during gaps, tested against this version on fresh paired messages.
