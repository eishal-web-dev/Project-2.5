"""Project 2.5 | Eishal. Measure repeats in a WAV. No transmitter controls."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile

RATE = 16000
CODE = ['.', '..', '...', '....', '.-', '.-..']

def synth(delay=2.456, strength=0.115, shift=18, seed=25):
    """Key EISHAL at 30 WPM. Add one artificial return, mild fading and noise."""
    rng = np.random.default_rng(seed)
    key = '000'.join('0'.join('1' if c == '.' else '111' for c in letter) for letter in CODE)
    envelope = np.repeat(np.array(list(key), float), int(.04 * RATE))
    envelope = np.convolve(envelope, np.hanning(81) / 40, mode='same')
    t = np.arange(len(envelope)) / RATE
    audio = rng.normal(0, .022, 6 * RATE)
    for onset, level, freq in [(.4, .44, 700), (.4+delay, strength, 700+shift)]:
        i = round(onset * RATE)
        gain = 1 if onset == .4 else .85 + .15*np.cos(2*np.pi*t)
        audio[i:i+len(t)] += level * gain * envelope * np.sin(2*np.pi*freq*t)
    return (np.clip(audio, -1, 1)*32767).astype(np.int16)

def detect(samples, rate, start=.4, duration=1.8):
    """Select by normalized envelope correlation independent of the injected delay."""
    if not 4000 <= rate <= 192000 or samples.ndim != 1:
        raise ValueError('Use mono WAV at 4–192 kHz.')
    if not np.isfinite([start,duration]).all() or start < 0 or not .25 <= duration <= 2.2:
        raise ValueError('Use nonnegative start and a 0.25–2.20 second reference.')
    data = samples.astype(float)
    if not np.isfinite(data).all():
        raise ValueError('Invalid audio values.')
    if samples.dtype == np.uint8:
        data -= 128
    data -= np.mean(data)
    # Average power in 2 ms bins. Smooth over 10 ms to suppress carrier ripple.
    edges = np.rint(np.arange(int(len(data)*500/rate)+1)*rate/500).astype(int)
    s = int(round(start*500))
    length = int(round(duration*500))
    lags = np.arange(1100,1451)
    if s + length + lags[-1] >= len(edges):
        raise ValueError('Recording must cover reference start + length + 2.90 seconds.')
    power = np.diff(np.r_[0., np.cumsum(data**2)][edges])/np.diff(edges)
    env = np.sqrt(np.maximum(0.,signal.convolve(power,np.ones(5)/5,mode='same')))
    ref = env[s:s+length]
    x = ref-ref.mean()
    if np.linalg.norm(x) == 0 or ref.std() < .10*ref.mean():
        raise ValueError('Reference lacks distinct pulses. Select a short keyed burst.')
    candidates = np.lib.stride_tricks.sliding_window_view(env, length)[s+lags]
    candidates -= candidates.mean(axis=1,keepdims=True)
    denom = np.linalg.norm(candidates,axis=1)*np.linalg.norm(x)
    scores = np.divide(np.sum(candidates*x,axis=1),denom,out=np.zeros(len(lags)),where=denom>0)
    peak = int(scores.argmax())
    margin = float(scores[peak]-scores[np.abs(lags-lags[peak])>=40].max())
    ok = bool(scores[peak]>=.70 and margin>=.12 and 0<peak<len(lags)-1)
    return dict(candidate_seconds=float(lags[peak]/500) if ok else None,
                peak_score=round(float(scores[peak]),5),margin=round(margin,5),
                sample_step_ms=2,reference_start=s/500,reference_length=length/500), env, lags/500, scores

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('wav',nargs='?',type=Path,help='Mono WAV with a direct reference and possible return')
    p.add_argument('--start',type=float,default=.4)
    p.add_argument('--length',type=float,default=1.8)
    p.add_argument('--out',type=Path,default=Path('run'))
    a=p.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    if not a.wav:
        a.wav=a.out/'simulation.wav'
        if a.wav.exists():
            p.error('Choose a fresh --out folder for a new simulation.')
        wavfile.write(a.wav,RATE,synth())
        print('SIMULATION | Artificial EISHAL Morse return. No transmission.')
    rate, samples=wavfile.read(a.wav)
    try:
        result,env,lags,scores=detect(samples,rate,a.start,a.length)
    except ValueError as e:
        p.error(str(e))
    result['input']=a.wav.name
    print(json.dumps(result,indent=2))
    print('A time match alone cannot identify a lunar reflection.')
    (a.out/'result.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    with (a.out/'correlation.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['delay_seconds','normalized_correlation'])
        writer.writerows(zip(lags,scores))
