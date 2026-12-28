import numpy as np
import json
from pathlib import Path
from scipy.io.wavfile import read, write
from scipy.signal import hilbert, butter, sosfiltfilt

root = Path(__file__).resolve().parent
fs, audio = read(root/"eishal_message.wav")
x = audio.astype(np.float64)/32767

rng = np.random.default_rng(2026)

delay = 2.5
doppler = 8.0
attenuation = 0.025
noise_std = 0.08
unit = 0.12

t = np.arange(len(x))/fs

shifted = np.real(
    hilbert(x)*np.exp(2j*np.pi*doppler*t)
)

rx = np.concatenate([
    np.zeros(round(delay*fs)),
    attenuation*shifted,
    np.zeros(fs)
])

rx += rng.normal(0,noise_std,len(rx))

write(
    root/"simulated_lunar_echo.wav",
    fs,
    (np.clip(rx,-1,1)*32767).astype(np.int16)
)

spectrum = abs(np.fft.rfft(rx))
freqs = np.fft.rfftfreq(len(rx),1/fs)
band = (freqs>=650)&(freqs<=750)

carrier = freqs[band][np.argmax(spectrum[band])]

t = np.arange(len(rx))/fs
mixed = rx*np.exp(-2j*np.pi*carrier*t)

sos = butter(4,15,fs=fs,output="sos")
envelope = abs(sosfiltfilt(sos,mixed))

threshold = 0.4*np.percentile(envelope,90)
active = envelope>threshold

edges = np.flatnonzero(
    np.diff(active.astype(int),prepend=0,append=0)
)

runs = [
    (a,b) for a,b in zip(edges[::2],edges[1::2])
    if (b-a)/fs>0.05
]

merged = []

for a,b in runs:
    if merged and (a-merged[-1][1])/fs<0.04:
        merged[-1]=(merged[-1][0],b)
    else:
        merged.append((a,b))

alphabet = dict(zip(
    ".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..".split(),
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
))

alphabet["--..--"]=","
alphabet[".----."]="'"

decoded = []
symbols = ""

for i,(a,b) in enumerate(merged):
    if i:
        gap = (a-merged[i-1][1])/fs/unit

        if gap>=2:
            decoded.append(alphabet.get(symbols,"?"))
            symbols=""

            if gap>=5:
                decoded.append(" ")

    duration = (b-a)/fs/unit
    symbols += "." if duration<2 else "-"

if symbols:
    decoded.append(alphabet.get(symbols,"?"))

message = "".join(decoded)

expected = json.loads(
    (root/"message.json").read_text()
)["message"]

result = {
    "experiment":"simulated lunar message recovery",
    "injected_delay_seconds":delay,
    "injected_doppler_hz":doppler,
    "estimated_audio_carrier_hz":float(carrier),
    "decoded_message":message,
    "exact_match":message==expected,
    "real_lunar_transmission":False
}

(root/"decode_results.json").write_text(
    json.dumps(result,indent=2)
)

print(json.dumps(result,indent=2))
