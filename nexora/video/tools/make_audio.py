"""Generate voice-overs (Kokoro TTS, local) and original background music for the short videos.

Usage: python3 tools/make_audio.py --model kokoro.onnx --voices voices.bin [--only v01-visto]
Writes public/gen/<id>/sNN.wav, public/gen/<id>/music.wav and public/gen/manifest.json.
Model files: https://github.com/thewh1teagle/kokoro-onnx (Apache-2.0). Music is synthesized here, so it is royalty-free.
"""
import argparse, json, math, os
import numpy as np
import soundfile as sf
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from music import make_track

ROOT = os.path.join(os.path.dirname(__file__), '..')
SR = 44100
FPS = 30
LEAD, TAIL = 6, 10  # frames of breathing room before/after each line


# ---------------- music ----------------
def midi_hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def env(n, a, d, s, r):
    a, d, r = min(int(a * SR), n), int(d * SR), min(int(r * SR), n)
    e = np.full(n, s, dtype=np.float32)
    if a: e[:a] = np.linspace(0, 1, a)
    dd = max(0, min(d, n - a))
    if dd: e[a:a + dd] = np.linspace(1, s, d)[:dd]
    if r: e[n - r:] *= np.linspace(1, 0, r)
    return e


def osc(freq, n, kind='saw', detune=0.0):
    t = np.arange(n) / SR
    out = np.zeros(n, dtype=np.float32)
    for dt in ([0.0] if not detune else [-detune, 0.0, detune]):
        ph = (freq * (1 + dt)) * t
        if kind == 'saw':
            out += (2 * (ph % 1) - 1)
        elif kind == 'sq':
            out += np.sign(np.sin(2 * np.pi * ph))
        elif kind == 'tri':
            out += 2 * np.abs(2 * (ph % 1) - 1) - 1
        else:
            out += np.sin(2 * np.pi * ph)
    return out / (3 if detune else 1)


def lp_fast(x, cutoff):
    # vectorised approximation: moving-average smoothing (fast enough for long buffers)
    k = max(1, int(SR / cutoff / 2))
    kernel = np.ones(k, dtype=np.float32) / k
    y = np.convolve(x, kernel, mode='same')
    return np.convolve(y, kernel, mode='same').astype(np.float32)


def kick(n):
    t = np.arange(n) / SR
    f = 50 + 110 * np.exp(-t * 30)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)).astype(np.float32)


def snare(n, rng):
    t = np.arange(n) / SR
    noise = rng.standard_normal(n).astype(np.float32)
    noise = noise - lp_fast(noise, 1200)
    return (0.6 * noise * np.exp(-t * 18) + 0.4 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25)).astype(np.float32)


def hat(n, rng):
    t = np.arange(n) / SR
    noise = rng.standard_normal(n).astype(np.float32)
    noise = noise - lp_fast(noise, 6000)
    return (noise * np.exp(-t * 60)).astype(np.float32)


MINOR = [0, 2, 3, 5, 7, 8, 10]
MAJOR = [0, 2, 4, 5, 7, 9, 11]


def chord(root, degree, scale):
    return [root + scale[(degree + i) % 7] + 12 * ((degree + i) // 7) for i in (0, 2, 4)]


def make_music(seconds, bpm, key, prog, mood, seed):
    rng = np.random.default_rng(seed)
    scale = MINOR if mood in ('dark', 'chill', 'drive') else MAJOR
    beat = 60 / bpm
    bar = 4 * beat
    n = int((seconds + 2) * SR)
    pad = np.zeros(n, np.float32); bass = np.zeros(n, np.float32); arp = np.zeros(n, np.float32)
    drums = np.zeros(n, np.float32); side = np.ones(n, np.float32)
    bars = int(math.ceil((seconds + 2) / bar))
    for b in range(bars):
        deg = prog[b % len(prog)]
        notes = chord(key, deg, scale)
        s0 = int(b * bar * SR)
        ln = min(int(bar * SR), n - s0)
        if ln <= 0: break
        # pad
        p = sum(osc(midi_hz(m), ln, 'saw', 0.004) for m in notes) / 3
        pad[s0:s0 + ln] += p * env(ln, 0.25, 0.3, 0.8, 0.3)
        # bass (root, eighth or quarter notes)
        step = beat / 2 if mood in ('drive', 'bright') else beat
        k = 0
        while k * step < bar - 1e-6:
            st = s0 + int(k * step * SR); l = min(int(step * SR * 0.9), n - st)
            if l > 0:
                note = notes[0] - 24 + (12 if (mood == 'drive' and k % 2) else 0)
                bass[st:st + l] += osc(midi_hz(note), l, 'sq' if mood == 'drive' else 'tri') * env(l, 0.005, 0.1, 0.6, 0.03)
            k += 1
        # arpeggio (sixteenths or eighths)
        astep = beat / 4 if mood in ('drive', 'bright') else beat / 2
        pattern = [0, 1, 2, 1, 2, 0, 1, 2] if mood != 'dark' else [0, 2, 1, 2]
        k = 0
        while k * astep < bar - 1e-6:
            st = s0 + int(k * astep * SR); l = min(int(astep * SR), n - st)
            if l > 0:
                m = notes[pattern[k % len(pattern)]] + 12
                arp[st:st + l] += osc(midi_hz(m), l, 'tri' if mood == 'chill' else 'sq') * env(l, 0.003, 0.08, 0.25, 0.04)
            k += 1
        # drums
        for q in range(4):
            st = s0 + int(q * beat * SR)
            if st >= n: break
            kk = kick(min(int(0.4 * SR), n - st))
            if mood != 'chill' or q in (0, 2):
                drums[st:st + len(kk)] += kk * 0.9
                dl = min(int(beat * SR), n - st)
                side[st:st + dl] = np.minimum(side[st:st + dl], 1 - 0.55 * np.exp(-np.arange(dl) / SR * 9))
            if q in (1, 3):
                sn = snare(min(int(0.25 * SR), n - st), rng)
                drums[st:st + len(sn)] += sn * (0.35 if mood == 'chill' else 0.5)
            for h in (0, 0.5) if mood != 'dark' else (0.5,):
                hs = st + int(h * beat * SR)
                if hs < n:
                    hh = hat(min(int(0.06 * SR), n - hs), rng)
                    drums[hs:hs + len(hh)] += hh * 0.12
    cutoff = {'chill': 1400, 'dark': 1100, 'drive': 2600, 'bright': 3200}[mood]
    pad = lp_fast(pad, cutoff * 0.7)
    arp = lp_fast(arp, cutoff)
    mix = 0.22 * pad * side + 0.45 * lp_fast(bass, 400) * side + 0.16 * arp * side + 0.55 * drums
    # simple stereo delay for space
    d = int(beat * 0.75 * SR)
    left = mix.copy(); right = mix.copy()
    right[d:] += 0.25 * (0.16 * arp[:-d] + 0.1 * pad[:-d])
    h = d // 2
    left[h:] += 0.18 * (0.16 * arp[:-h])
    st = np.stack([left, right], axis=1)[: int(seconds * SR)]
    # fade in/out
    fi, fo = int(0.3 * SR), int(1.2 * SR)
    st[:fi] *= np.linspace(0, 1, fi)[:, None]
    st[-fo:] *= np.linspace(1, 0, fo)[:, None]
    st /= max(1e-6, np.abs(st).max())
    return (st * 0.9).astype(np.float32)


# ---------------- sound effects ----------------
def make_sfx(out_dir):
    rng = np.random.default_rng(7)
    os.makedirs(out_dir, exist_ok=True)
    def save(name, x):
        x = x / max(1e-6, np.abs(x).max()) * 0.9
        sf.write(os.path.join(out_dir, name + '.wav'), x.astype(np.float32), SR)
    # whoosh: noise swept through a moving band, swelling then fading
    n = int(0.55 * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n).astype(np.float32)
    out = np.zeros(n, np.float32)
    for k, c in enumerate(np.linspace(300, 3500, 12)):
        seg = slice(k * n // 12, (k + 1) * n // 12)
        band = lp_fast(noise, c * 1.6) - lp_fast(noise, c * 0.6)
        out[seg] = band[seg]
    save('whoosh', out * np.sin(np.pi * t / t[-1]) ** 2)
    # pop: quick pitch-drop sine
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 25) + 300
    save('pop', np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35))
    # click: tiny tick
    n = int(0.04 * SR); t = np.arange(n) / SR
    save('click', (rng.standard_normal(n) * 0.4 + np.sin(2 * np.pi * 2200 * t)) * np.exp(-t * 160))
    # ding: bell-like (inharmonic partials)
    n = int(1.4 * SR); t = np.arange(n) / SR
    bell = sum(a * np.sin(2 * np.pi * 1320 * r * t) * np.exp(-t * d) for a, r, d in [(1, 1, 3), (.5, 2.76, 5), (.3, 5.4, 8), (.2, 1.5, 4)])
    save('ding', bell)
    # impact: low boom for hooks
    n = int(0.9 * SR); t = np.arange(n) / SR
    f = 40 + 80 * np.exp(-t * 12)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) + 0.3 * lp_fast(rng.standard_normal(n).astype(np.float32), 800) * np.exp(-t * 10)
    save('impact', boom)
    # typing: a burst of soft key ticks
    n = int(1.0 * SR); x = np.zeros(n, np.float32)
    for k in range(14):
        st = int((k * 0.07 + rng.uniform(0, 0.02)) * SR); l = int(0.03 * SR)
        tt = np.arange(l) / SR
        x[st:st + l] += (rng.standard_normal(l) * 0.5 + np.sin(2 * np.pi * rng.uniform(1500, 2500) * tt)) * np.exp(-tt * 200)
    save('typing', x)


def voice_line(tts, text, voice, speed, lang, existing=None):
    if tts is None:
        return sf.read(existing, dtype='float32')
    audio, sr = tts.create(text, voice=voice, speed=speed, lang=lang)
    audio = np.asarray(audio, dtype=np.float32)
    nz = np.where(np.abs(audio) > 0.01)[0]
    if len(nz): audio = audio[max(0, nz[0] - int(0.03 * sr)): nz[-1] + int(0.08 * sr)]
    return audio / max(1e-6, np.abs(audio).max()) * 0.92, sr


def duck_under_voice(music, scenes, depth=0.5):
    """Music louder between lines, softer (smoothly) while the voice talks."""
    g = np.ones(len(music), np.float32)
    pos = 0
    for s in scenes:
        a = int((pos + s['lead']) / FPS * SR); b = int((pos + s['lead'] + s['voiceFrames']) / FPS * SR)
        g[a:b] = depth
        pos += s['frames']
    k = int(0.15 * SR)
    g = np.convolve(g, np.ones(k) / k, mode='same').astype(np.float32)
    return music * g[:, None]


PROMO_BASE = [90, 72, 75, 105, 120, 105, 78, 105]


# ---------------- main ----------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model')
    ap.add_argument('--voices')
    ap.add_argument('--only')
    ap.add_argument('--skip-tts', action='store_true', help='reuse existing public/gen/<id>/sNN.wav (e.g. from voice_chatterbox.py)')
    args = ap.parse_args()

    if args.skip_tts:
        tts = None
    else:
        from kokoro_onnx import Kokoro
        tts = Kokoro(args.model, args.voices)
    cfg = json.load(open(os.path.join(ROOT, 'content/videos.json'), encoding='utf-8'))
    out_root = os.path.join(ROOT, 'public/gen')
    os.makedirs(out_root, exist_ok=True)
    make_sfx(os.path.join(ROOT, 'public/sfx'))
    man_path = os.path.join(out_root, 'manifest.json')
    manifest = json.load(open(man_path)) if os.path.exists(man_path) else {}

    for vi, v in enumerate(cfg['videos']):
        if args.only and v['id'] != args.only:
            continue
        d = os.path.join(out_root, v['id']); os.makedirs(d, exist_ok=True)
        scenes = []
        for si, s in enumerate(v['scenes']):
            f = f's{si:02d}.wav'
            audio, sr = voice_line(tts, s.get('tts', s['say']), cfg['voice'], cfg['speed'], 'es', os.path.join(d, f))
            if tts is not None:
                sf.write(os.path.join(d, f), audio, sr)
            voice_frames = math.ceil(len(audio) / sr * FPS)
            extra = 24 if s['type'] == 'cta' else 0
            scenes.append({'audio': f'gen/{v["id"]}/{f}', 'voiceFrames': voice_frames, 'lead': LEAD, 'frames': LEAD + voice_frames + TAIL + extra})
        total = sum(s['frames'] for s in scenes)
        music = duck_under_voice(make_track(total / FPS, v['music']['style'], v['music']['key'], seed=vi + 1), scenes)
        sf.write(os.path.join(d, 'music.wav'), music, SR)
        manifest[v['id']] = {'scenes': scenes, 'total': total, 'music': f'gen/{v["id"]}/music.wav'}
        print(f'{v["id"]}: {total / FPS:.1f}s')

    for pid, pv in cfg.get('promos', {}).items():
        if args.only and pid != args.only:
            continue
        d = os.path.join(out_root, pid); os.makedirs(d, exist_ok=True)
        scenes = []
        for si, line in enumerate(pv['lines']):
            f = f's{si:02d}.wav'
            audio, sr = voice_line(tts, line.get('tts', line['say']), pv['voice'], cfg['speed'], pv['lang'], os.path.join(d, f))
            if tts is not None:
                sf.write(os.path.join(d, f), audio, sr)
            voice_frames = math.ceil(len(audio) / sr * FPS)
            need = LEAD + voice_frames + TAIL + (30 if si == len(pv['lines']) - 1 else 0)
            scenes.append({'audio': f'gen/{pid}/{f}', 'voiceFrames': voice_frames, 'lead': LEAD, 'frames': max(PROMO_BASE[si], need)})
        total = sum(s['frames'] for s in scenes)
        music = duck_under_voice(make_track(total / FPS, pv['music']['style'], pv['music']['key'], seed=99), scenes)
        sf.write(os.path.join(d, 'music.wav'), music, SR)
        manifest[pid] = {'scenes': scenes, 'total': total, 'music': f'gen/{pid}/music.wav'}
        print(f'{pid}: {total / FPS:.1f}s')
    json.dump(manifest, open(man_path, 'w'), indent=1)


if __name__ == '__main__':
    main()
