#!/usr/bin/env python3
"""Soft emotional background track (procedural, numpy only, royalty-free).

Minor progression (Am F C G), warm pad, felt-piano arpeggio and a light
heartbeat-like pulse.  A "--lift" time brightens the mix for the ending.

    python3 scripts/musica-emocional.py --seconds 58 --lift 49 --out public/corazon/musica.wav
"""
import argparse, wave
import numpy as np

SR = 44100
def midi(n): return 440.0 * 2 ** ((n - 69) / 12)

def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y

def add(buf, sig, start):
    e = min(len(buf), start + len(sig))
    if start < e: buf[start:e] += sig[: e - start]

def piano(f, ln):
    t = np.arange(ln) / SR
    s = sum(np.sin(2 * np.pi * f * k * t) * (0.6 ** (k - 1)) * np.exp(-t * (1.6 + k)) for k in range(1, 6))
    return s * np.minimum(1, t / 0.004)

def make(seconds, lift):
    n = int(seconds * SR)
    bpm = 76; beat = 60 / bpm
    prog = [(57, [0, 3, 7]), (53, [0, 4, 7]), (48, [0, 4, 7]), (55, [0, 4, 7])]  # Am F C G
    pad = np.zeros(n); pno = np.zeros(n); pulse = np.zeros(n); sub = np.zeros(n)
    bar = 4 * beat; bl = int(bar * SR)
    for b in range(int(seconds / bar) + 1):
        root, iv = prog[b % 4]; st = int(b * bar * SR)
        t = np.arange(bl) / SR
        p = np.zeros(bl)
        for i in iv:
            for det in (-0.15, 0.15):
                p += np.sin(2 * np.pi * midi(root + i) * (1 + det / 100) * t)
        envp = np.minimum(1, t / 0.8) * np.minimum(1, (bar - t) / 0.6 + 0.2)
        add(pad, p * envp * 0.05, st)
        add(sub, np.sin(2 * np.pi * midi(root - 24) * t) * envp * 0.12, st)
        arp = [0, 1, 2, 1, 2, 3, 2, 1]
        notes = [root + 12 + i for i in iv] + [root + 24]
        for e in range(8):
            if b == 0 and e < 4: continue
            add(pno, piano(midi(notes[arp[e]]), int(1.6 * SR)) * (0.11 if e % 2 == 0 else 0.07), st + int(e * beat / 2 * SR))
        if b >= 1:  # heartbeat pulse: lub-dub on beat 1 and 3
            for k in (0, 2):
                for off, amp in ((0, 0.5), (0.18, 0.32)):
                    ln = int(0.25 * SR); tt = np.arange(ln) / SR
                    f = 55 * np.exp(-tt * 9) + 38
                    sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 14) * amp
                    add(pulse, sig, st + int((k * beat + off) * SR))
    t_all = np.arange(n) / SR
    bright = np.clip((t_all - lift) / 2.0, 0, 1)
    mix = pad * (1 + 0.6 * bright) + lp(pno, 3500) * (1 + 0.5 * bright) + pulse * 0.6 + sub
    d = int(0.017 * SR)
    L = mix + np.concatenate([np.zeros(d), pno[:-d]]) * 0.2
    R = mix + pno * 0.2
    stv = np.stack([L, R], 1)
    f = int(1.2 * SR); stv[:int(0.3*SR)] *= np.linspace(0, 1, int(0.3*SR))[:, None]; stv[-f:] *= np.linspace(1, 0, f)[:, None]
    stv /= np.max(np.abs(stv)) + 1e-9
    return (stv * 0.8 * 32767).astype(np.int16)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=58)
    ap.add_argument("--lift", type=float, default=49)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    data = make(a.seconds, a.lift)
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
    print(a.out)
