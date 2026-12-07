#!/usr/bin/env python3
"""Builds src/CorazonRoto/timing.json from the narration lines in public/corazon/lN.wav.

Each line's sentences are matched to its speech segments (found with ffmpeg
silencedetect) and words are spread inside each sentence by their length.
"""
import json, re, subprocess, sys

lines = [l.strip() for l in open(sys.argv[1], encoding="utf8") if l.strip()]
GAP = 0.18  # silence between lines
t = 0.35
out = []
for i, text in enumerate(lines, 1):
    wav = f"public/corazon/l{i}.wav"
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]))
    log = subprocess.run(["ffmpeg", "-i", wav, "-af", "silencedetect=noise=-38dB:d=0.16", "-f", "null", "-"], capture_output=True, text=True).stderr
    ss = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    se = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    sil = list(zip(ss, se + [dur] * (len(ss) - len(se))))
    # speech segments = complement of silences
    segs, cur = [], 0.0
    for a, b in sil:
        if a - cur > 0.05:
            segs.append((cur, a))
        cur = b
    if dur - cur > 0.05:
        segs.append((cur, dur))
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    if len(segs) != len(sents):
        # merge/fallback: one span for the whole line, split by sentence length
        a, b = (segs[0][0], segs[-1][1]) if segs else (0, dur)
        tot = sum(len(s) for s in sents)
        segs, acc = [], a
        for s in sents:
            d = (b - a) * len(s) / tot
            segs.append((acc, acc + d)); acc += d
    words = []
    for s, (a, b) in zip(sents, segs):
        ws = s.split()
        weights = [len(w) + 2 + (4 if w[-1] in ",." else 0) for w in ws]
        tot, acc = sum(weights), a
        for w, k in zip(ws, weights):
            d = (b - a) * k / tot
            words.append({"w": w, "s": round(t + acc, 3), "e": round(t + acc + d, 3)})
            acc += d
    out.append({"file": f"corazon/l{i}.wav", "start": round(t, 3), "dur": round(dur, 3), "words": words})
    print(i, len(sents), len(segs), round(dur, 2))
    t += dur + GAP
json.dump({"lines": out, "total": round(t + 1.6, 3)}, open("src/CorazonRoto/timing.json", "w"), ensure_ascii=False, indent=1)
print("total", round(t + 1.6, 2))
