import numpy as np
from scipy.io.wavfile import write
from pathlib import Path
import json

root = Path(__file__).resolve().parent

message = "HI, I'M EISHAL FROM PAKISTAN"

morse = dict(zip(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    ".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..".split()
))
morse[","] = "--..--"
morse["'"] = ".----."

fs = 48000
frequency = 700
unit = 0.12

def tone(units):
    t = np.arange(round(fs*unit*units))/fs
    return 0.8*np.sin(2*np.pi*frequency*t)

def silence(units):
    return np.zeros(round(fs*unit*units))

parts = [silence(7)]
words = message.split()

for wi, word in enumerate(words):
    for ci, char in enumerate(word):
        for si, symbol in enumerate(morse[char]):
            if si:
                parts.append(silence(1))
            parts.append(tone(1 if symbol=="." else 3))
        if ci < len(word)-1:
            parts.append(silence(3))
    if wi < len(words)-1:
        parts.append(silence(7))

parts.append(silence(7))
signal = np.concatenate(parts)

write(root/"eishal_message.wav",fs,
      (signal*32767).astype(np.int16))

encoded = " / ".join(
    " ".join(morse[c] for c in word)
    for word in words
)

metadata = {
    "message":message,
    "morse":encoded,
    "sample_rate_hz":fs,
    "audio_tone_hz":frequency,
    "duration_seconds":len(signal)/fs,
    "transmitted":False
}

(root/"message.json").write_text(
    json.dumps(metadata,indent=2)
)

print(json.dumps(metadata,indent=2))
print("MESSAGE WAVEFORM CREATED")
