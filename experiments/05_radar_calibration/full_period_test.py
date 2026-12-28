import numpy as np
from scipy.fft import fft, ifft
from pathlib import Path

root = Path(__file__).resolve().parent

fs = 250000
n = 60*fs
delay = 250
doppler = -5.2667

raw = np.memmap(
    root.parent/"04_multi_echo/data/tx.sigmf-data",
    dtype="<i2",mode="r"
).reshape(-1,2)

x = (
    raw[:n,0].astype(np.float32)
    + 1j*raw[:n,1].astype(np.float32)
)

x /= np.sqrt(np.mean(abs(x)**2))

print("Samples:",n,flush=True)

t = np.arange(n,dtype=np.float64)/fs
phase = np.exp(2j*np.pi*doppler*t).astype(np.complex64)

y = np.roll(x,delay)*phase

# Remove the known synthetic Doppler.
y *= phase.conj()

del phase,t

print("Computing full-period FFT",flush=True)

X = fft(x,workers=2)
Y = fft(y,workers=2)

Y *= X.conj()
c = ifft(Y,workers=2)

power = abs(c)**2
peak = int(np.argmax(power))
main = float(power[peak])

# Exclude the immediate correlation main lobe.
for k in range(-10,11):
    power[(peak+k)%n] = 0

secondary = float(power.max())

print("Injected delay:",delay)
print("Recovered delay:",peak)
print("Delay error:",peak-delay)
print("Secondary peak index:",np.argmax(power))
print("Secondary peak dB:",
      10*np.log10(secondary/main))
print("Full-period test completed.")
