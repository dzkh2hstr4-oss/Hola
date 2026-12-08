#!/usr/bin/env python3
"""One wav per script line with Kokoro (local neural TTS, ONNX), then a darker narrator treatment.

    python3 scripts/voz-kokoro.py guion.txt out_dir --model model.onnx --voices voices.npz --voice em_alex --speed 0.88
"""
import argparse, subprocess, soundfile as sf
from kokoro_onnx import Kokoro
ap = argparse.ArgumentParser(); ap.add_argument('script'); ap.add_argument('out')
ap.add_argument('--model', required=True); ap.add_argument('--voices', required=True)
ap.add_argument('--voice', default='em_alex'); ap.add_argument('--speed', type=float, default=.88)
a = ap.parse_args()
k = Kokoro(a.model, a.voices)
lines = [l.strip() for l in open(a.script, encoding='utf8') if l.strip()]
for i, text in enumerate(lines, 1):
    audio, sr = k.create(text, voice=a.voice, speed=a.speed, lang='es')
    raw = f'{a.out}/raw{i}.wav'; sf.write(raw, audio, sr)
    # a touch lower and warmer, with a small room: a late-night storyteller
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af',
        f'asetrate={sr}*0.96,aresample={sr},atempo=1.0417,bass=g=3:f=110,treble=g=-2:f=6000,aecho=0.8:0.6:45:0.10,'
        'apad=pad_dur=0.15', f'{a.out}/l{i}.wav'], check=True)
    subprocess.run(['rm', raw]); print(i, text[:40])
