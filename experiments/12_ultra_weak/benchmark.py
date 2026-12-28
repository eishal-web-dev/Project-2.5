"""Paired simulation. Decoders receive samples only, at a known speed."""
import csv
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.io.wavfile import read
from scipy.signal import hilbert, butter, sosfiltfilt

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / '11_personal_message'
fs = 48000
unit = .12
N = round(fs*unit)

alphabet = dict(zip(
    ".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..".split(),
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
))

alphabet["--..--"]=","
alphabet[".----."]="'"

def baseline(rx):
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

    return message

def coherent(rx):
    # Acquire tone, interpolate log peak, then refine by maximizing coherence.
    from scipy.fft import rfft, next_fast_len
    n = next_fast_len(len(rx), real=True)
    lo, hi = round(650*n/fs), round(750*n/fs)
    spectrum = abs(rfft(rx,n))
    k = lo + np.argmax(spectrum[lo:hi])
    left, center, right = np.log(spectrum[k-1:k+2]+1e-30)
    if spectrum[k] < 5*np.median(spectrum[lo:hi]):
        return ''
    hz = (k + .5*(left-right)/(left-2*center+right))*fs/n
    # Sum 2.5 ms chunks, then maximize the carrier over a fine grid.
    m = 120
    a = rx[:len(rx)//m*m]
    z = (a*np.exp(-2j*np.pi*hz*np.arange(len(a))/fs)).reshape(-1,m).sum(1)
    time = np.arange(len(z))*m/fs
    shifts = np.linspace(-.6,.6,41)/time[-1]
    scores = [abs(np.sum(z*np.exp(-2j*np.pi*v*time))) for v in shifts]
    z *= np.exp(-2j*np.pi*shifts[np.argmax(scores)]*time)
    real = (z*np.exp(-1j*np.angle(z.sum()))).real
    # Infer clock alignment by maximum variance of integrated dot intervals.
    w = N//m
    blocks = [real[i:i+((len(real)-i)//w)*w].reshape(-1,w).sum(1)
              for i in range(w)]
    v = max(blocks,key=np.var)
    threshold = np.percentile(v,85)/2
    for _ in range(10):
        on = v > threshold
        if on.all() or not on.any():
            return ''
        threshold = (v[on].mean()+v[~on].mean())/2
    bits = ''.join(np.where(v>threshold,'1','0')).strip('0')
    words = []
    for word in bits.split('00000'):
        letters = []
        for letter in word.strip('0').split('00'):
            code = ''.join('-' if len(run)>1 else '.' for run in letter.split('0') if run)
            if code:
                letters.append(alphabet.get(code,'?'))
        words.append(''.join(letters))
    return ' '.join(words)

def encode(text):
    morse = {v:k for k,v in alphabet.items()}
    def letter(c):
        return '0'.join('1' if s=='.' else '111' for s in morse[c])
    bits = '0000000'.join('000'.join(map(letter,w)) for w in text.split())
    gate = np.repeat(np.array(list('0000000'+bits+'0000000'),int),N)
    return (gate*.8*np.sin(2*np.pi*700*np.arange(len(gate))/fs)*32767).astype('int16')/32767

def score(rx, row):
    for method in (baseline,coherent):
        result = method(rx)
        row[method.__name__] = result
        row[method.__name__+'_exact'] = int(result==row['text'])
    return row

def run():
    rate, audio = read(SOURCE/'eishal_message.wav')
    assert rate == fs
    personal = json.loads((SOURCE/'message.json').read_text())['message']
    original = hilbert(audio.astype(float)/32767)
    with ThreadPoolExecutor(4) as pool, (ROOT/'trials.csv').open('w',newline='') as file:
        writer = None
        for group, seed in [('personal',2027),('unseen',2028),('noise',2029)]:
            rng = np.random.default_rng(seed)
            for snr in (range(-10,-51,-5) if group!='noise' else [None]):
                jobs = []
                for i in range(10):
                    text, x = personal, original
                    if group=='unseen':
                        text = ' '.join(''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),4)) for _ in range(4))
                        x = hilbert(encode(text))
                    d, lag = rng.uniform(-15,15),rng.uniform(2.4,2.7)
                    signal = (x*np.exp(2j*np.pi*d*np.arange(len(x))/fs)).real
                    rx = np.pad(signal,(round(lag*fs),fs))
                    if group=='noise':
                        text = ''
                        rx = rng.normal(size=len(rx))
                    else:
                        rx += rng.normal(0,np.sqrt(np.mean(signal**2)/10**(snr/10)),len(rx))
                    jobs.append(pool.submit(score,rx,dict(group=group,snr_db=snr,trial=i,text=text,doppler=d,delay=lag)))
                rows = [j.result() for j in jobs]
                if writer is None:
                    writer = csv.DictWriter(file,fieldnames=rows[0])
                    writer.writeheader()
                writer.writerows(rows)
                file.flush()
                print(group,snr,*[sum(r[key+'_exact'] for r in rows) for key in ('baseline','coherent')],flush=True)

if __name__ == '__main__':
    run()
