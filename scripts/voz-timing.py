#!/usr/bin/env python3
"""Word timings for a narration recorded as one wav per line.

    python3 scripts/voz-timing.py guion.txt public/tren out.json --gap 0.45 --pause 7:1.0,11:0.8

Sentences in a line are matched to speech segments found with ffmpeg silencedetect,
then words are spread inside each sentence by length. --pause adds extra silence
before the given (1-based) lines. Writes {lines:[{file,start,dur,words:[{w,s,e}]}], total}.
"""
import argparse, json, re, subprocess

ap = argparse.ArgumentParser()
ap.add_argument('script'); ap.add_argument('dir'); ap.add_argument('out')
ap.add_argument('--gap', type=float, default=0.3); ap.add_argument('--lead', type=float, default=0.5)
ap.add_argument('--tail', type=float, default=2.5); ap.add_argument('--pause', default='')
a = ap.parse_args()
extra = {int(k): float(v) for k, v in (p.split(':') for p in a.pause.split(',') if p)}
lines = [l.strip() for l in open(a.script, encoding='utf8') if l.strip()]
pub = a.dir.split('public/', 1)[1]
t, out = a.lead, []
for i, text in enumerate(lines, 1):
    t += extra.get(i, 0)
    wav = f'{a.dir}/l{i}.wav'
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav]))
    log = subprocess.run(['ffmpeg', '-i', wav, '-af', 'silencedetect=noise=-38dB:d=0.2', '-f', 'null', '-'], capture_output=True, text=True).stderr
    ss = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
    se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
    segs, cur = [], 0.0
    for s0, e0 in zip(ss, se + [dur] * (len(ss) - len(se))):
        if s0 - cur > .05: segs.append((cur, s0))
        cur = e0
    if dur - cur > .05: segs.append((cur, dur))
    sents = [s for s in re.split(r'(?<=[.!?])\s+', text) if s]
    if len(segs) != len(sents):
        s0, e0 = (segs[0][0], segs[-1][1]) if segs else (0, dur); tot = sum(map(len, sents)); acc = s0; segs = []
        for s in sents: d = (e0 - s0) * len(s) / tot; segs.append((acc, acc + d)); acc += d
    words = []
    for s, (s0, e0) in zip(sents, segs):
        ws = s.split(); k = [len(w) + 2 + (4 if w[-1] in ',.' else 0) for w in ws]; tot = sum(k); acc = s0
        for w, kk in zip(ws, k): d = (e0 - s0) * kk / tot; words.append({'w': w, 's': round(t + acc, 3), 'e': round(t + acc + d, 3)}); acc += d
    out.append({'file': f'{pub}/l{i}.wav', 'start': round(t, 3), 'dur': round(dur, 3), 'words': words})
    print(i, len(sents), len(segs), round(t, 2))
    t += dur + a.gap
json.dump({'lines': out, 'total': round(t - a.gap + a.tail, 3)}, open(a.out, 'w'), ensure_ascii=False, indent=1)
print('total', round(t - a.gap + a.tail, 2))
