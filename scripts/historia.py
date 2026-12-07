#!/usr/bin/env python3
"""Builds one "¿Qué haces?" horror story video from content/historias/<id>.json.

    python3 scripts/historia.py <id> [--no-render] [--scale 1]

1. Narrates every line with Kokoro (offline, Spanish male voice em_alex, pitched down).
2. Lays out shots/lines/words on a timeline from the real voice durations.
3. Synthesises the sound effects and the ambient drone and mixes everything.
4. Renders the Remotion composition "Historia" and encodes historias/<id>.mp4.

Voice model: downloaded on first use to ~/.cache/kokoro (huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX). Needs: pip install kokoro-onnx
In the lines, *words between asterisks* are the highlighted words of the captions.
"""
import argparse, hashlib, json, os, re, subprocess, sys, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
SR = 44100
KOKORO = "https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/"
VOICE = "em_alex"   # Kokoro Spanish male voice, pitched down to a deep narrator
PITCH = 0.92
CACHE = os.path.expanduser("~/.cache/kokoro")
GAP = 0.34
_k = None


def sh(*a, **k):
    return subprocess.run(a, check=True, capture_output=True, **k)


def voice_model():
    global _k
    if _k:
        return _k
    os.makedirs(CACHE, exist_ok=True)
    model = os.path.join(CACHE, "model.onnx")
    if not os.path.exists(model):
        sh("curl", "-sfL", "-o", model, KOKORO + "onnx/model.onnx")
    vb = os.path.join(CACHE, VOICE + ".bin")
    if not os.path.exists(vb):
        sh("curl", "-sfL", "-o", vb, KOKORO + "voices/" + VOICE + ".bin")
    vz = os.path.join(CACHE, "voices.npz")
    np.savez(vz, **{VOICE: np.fromfile(vb, dtype=np.float32).reshape(-1, 1, 256)})
    from kokoro_onnx import Kokoro
    _k = Kokoro(model, vz)
    return _k


def read_wav(p):
    out = sh("ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-").stdout
    return np.frombuffer(out, dtype=np.float32).copy()


def tts(text, model, cache_dir, monster=False):
    h = hashlib.md5((VOICE + f"|rb{PITCH}|{monster}|" + text).encode()).hexdigest()[:12]
    raw = os.path.join(cache_dir, f"k_{h}.wav")
    if not os.path.exists(raw):
        a, sr = voice_model().create(text, voice=VOICE, speed=0.78 if monster else 0.86, lang="es")
        tmp = raw + ".tmp.wav"
        with wave.open(tmp, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
        # deeper, close and a little roomy, like a late-night narrator
        sh("ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
           ("rubberband=pitch=0.72:formant=shifted:pitchq=quality,tremolo=f=7:d=0.25,aecho=0.8:0.7:60|130|260:0.5|0.35|0.2,lowpass=f=3200,highpass=f=80,volume=1.3"
            if monster else
            f"rubberband=pitch={PITCH}:formant=preserved:pitchq=quality,bass=g=2.5:f=140,deesser=i=0.4,acompressor=threshold=0.1:ratio=3:attack=5:release=120,aecho=0.8:0.35:35|80:0.10|0.05,highpass=f=60"),
           "-ar", str(SR), "-ac", "1", raw)
        os.remove(tmp)
    a = read_wav(raw)
    env = np.abs(a)
    idx = np.where(env > 0.008)[0]
    if len(idx):
        a = a[max(0, idx[0] - 800): min(len(a), idx[-1] + int(0.3 * SR))]
        fade = min(len(a), int(0.08 * SR))
        a[-fade:] *= np.linspace(1, 0, fade)
    return a


# ------------------------------------------------------------------ sound effects
def t_(d):
    return np.arange(int(d * SR)) / SR


def env_exp(n, k):
    return np.exp(-np.arange(n) / SR * k)


def lowpass(x, cut):
    a = np.exp(-2 * np.pi * cut / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):  # small buffers only
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def lp_fast(x, cut):
    # one-pole low-pass via FFT-free cumulative trick: repeated moving average
    w = max(1, int(SR / cut / 2))
    k = np.ones(w) / w
    y = np.convolve(x, k, mode="same")
    return np.convolve(y, k, mode="same")


R = np.random.default_rng(5)


def thump(freq=90, d=0.35, noise=0.4):
    t = t_(d)
    s = np.sin(2 * np.pi * freq * t * (1 - 0.3 * t)) * env_exp(len(t), 14)
    s += noise * lp_fast(R.standard_normal(len(t)), 900) * env_exp(len(t), 30)
    return s


def sfx(name):
    if name == "knock3":
        out = np.zeros(int(1.4 * SR))
        for i in range(3):
            k = thump(140, 0.3, 0.9) * 0.9
            st = int(i * 0.42 * SR)
            out[st:st + len(k)] += k
        return out
    if name == "knock1":
        return thump(140, 0.35, 0.9)
    if name == "steps":
        out = np.zeros(int(3.0 * SR))
        for i in range(4):
            k = thump(70, 0.3, 0.6) * 0.8
            st = int(i * 0.72 * SR)
            out[st:st + len(k)] += k
        return lp_fast(out, 600) * 1.6
    if name == "creak":
        t = t_(1.0)
        f = 380 + 90 * np.sin(2 * np.pi * 3.1 * t) + 140 * t
        ph = np.cumsum(f) / SR
        s = (2 * (ph % 1) - 1) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t) ** 2)
        s = lp_fast(s, 1800) - lp_fast(s, 250)
        return s * np.sin(np.pi * t / t[-1]) * 1.6
    if name == "drip":
        t = t_(0.25)
        f = 900 + 1400 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(len(t), 22) * 0.8
    if name == "ring":
        out = []
        for _ in range(3):
            t = t_(0.9)
            s = (np.sin(2 * np.pi * 880 * t) + np.sin(2 * np.pi * 1320 * t)) * 0.3 * (np.sin(2 * np.pi * 14 * t) > 0)
            s[int(0.7 * SR):] = 0
            out.append(s)
            out.append(np.zeros(int(0.5 * SR)))
        return np.concatenate(out)
    if name == "alert":
        out = []
        for _ in range(4):
            t = t_(0.28)
            out.append(np.sign(np.sin(2 * np.pi * 1050 * t)) * 0.25)
            out.append(np.zeros(int(0.12 * SR)))
        return lp_fast(np.concatenate(out), 4000)
    if name == "buzz":
        out = []
        for _ in range(2):
            t = t_(0.45)
            out.append(np.sin(2 * np.pi * 160 * t) * np.sign(np.sin(2 * np.pi * 40 * t)) * 0.5)
            out.append(np.zeros(int(0.25 * SR)))
        return lp_fast(np.concatenate(out), 500) * 1.5
    if name == "msg":
        t = t_(0.5)
        return (np.sin(2 * np.pi * 1318 * t) * (t < 0.12) + np.sin(2 * np.pi * 1760 * t) * (t >= 0.12)) * env_exp(len(t), 7) * 0.35
    if name == "static":
        t = t_(1.2)
        s = R.standard_normal(len(t))
        s = s - lp_fast(s, 1500)
        return s * 0.22 * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t)) * np.minimum(1, (t[-1] - t) * 6)
    if name == "whoosh":
        t = t_(0.7)
        s = lp_fast(R.standard_normal(len(t)), 700) * np.sin(np.pi * t / t[-1]) ** 2
        return s * 1.8
    if name == "hit":
        t = t_(2.2)
        s = np.sin(2 * np.pi * 45 * t * (1 - 0.15 * t)) * env_exp(len(t), 2.2)
        s += lp_fast(R.standard_normal(len(t)), 300) * env_exp(len(t), 4) * 0.8
        return s * 0.9
    if name == "heart":
        out = np.zeros(int(3.4 * SR))
        for i in range(4):
            for j, d in enumerate((0, 0.22)):
                k = thump(55, 0.25, 0.1) * (1 if j == 0 else 0.7)
                st = int((i * 0.8 + d) * SR)
                out[st:st + len(k)] += k
        return out * 1.2
    if name == "intercom":
        t = t_(1.1)
        return lp_fast(np.sign(np.sin(2 * np.pi * 440 * t)) * 0.22 * (np.sin(2 * np.pi * 9 * t) > -0.3), 3000)
    if name == "elevator":
        t = t_(3.0)
        s = (np.sin(2 * np.pi * 62 * t) + 0.5 * np.sin(2 * np.pi * 124 * t)) * 0.35
        s += lp_fast(R.standard_normal(len(t)), 200) * 0.3
        return s * np.minimum(1, t * 2) * np.minimum(1, (t[-1] - t) * 2)
    if name == "click":
        t = t_(0.08)
        return R.standard_normal(len(t)) * env_exp(len(t), 120) * 0.7
    if name == "breath":
        t = t_(1.6)
        s = R.standard_normal(len(t))
        s = lp_fast(s, 1800) - lp_fast(s, 300)
        return s * np.sin(np.pi * t / t[-1]) ** 2 * 0.5
    if name == "scratch":
        t = t_(1.8)
        s = R.standard_normal(len(t))
        s = lp_fast(s, 2500) - lp_fast(s, 400)
        return s * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 1.6 * t))) * np.sin(np.pi * t / t[-1]) * 0.8
    if name == "tentknock":
        out = np.zeros(int(1.6 * SR))
        for i in range(3):
            k = thump(95, 0.3, 0.5) * 0.8
            st = int(i * 0.5 * SR)
            out[st:st + len(k)] += k
        return lp_fast(out, 900) * 1.4
    if name == "snow":
        out = np.zeros(int(3.2 * SR))
        for i in range(5):
            L = int(0.22 * SR)
            c = R.standard_normal(L) * (R.random(L) > 0.6) * np.exp(-np.arange(L) / SR * 14)
            c = c - lp_fast(c, 500)
            st = int(i * 0.62 * SR)
            out[st:st + L] += c * 0.9
        return out
    if name == "zip":
        t = t_(1.1)
        s = R.standard_normal(len(t)) * (np.sin(2 * np.pi * 38 * t) > 0.2)
        return (s - lp_fast(s, 1200)) * np.sin(np.pi * t / t[-1]) * 0.6
    raise ValueError("sfx desconocido: " + name)


def wind(n):
    """Howling mountain wind: band-passed noise with slow gusts and a whistle."""
    t = np.arange(n) / SR
    s = R.standard_normal(n)
    s = lp_fast(s, 700) - lp_fast(s, 120)
    gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.09 * t) * np.sin(2 * np.pi * 0.031 * t + 1)
    whistle = np.sin(2 * np.pi * np.cumsum(520 + 120 * np.sin(2 * np.pi * 0.07 * t)) / SR) * 0.12 * np.clip(gust - 0.6, 0, 1)
    out = s * 6 * gust + whistle
    return out * np.minimum(1, t / 2) * np.minimum(1, (t[-1] - t) / 2)


def drone(n, swell_at):
    t = np.arange(n) / SR
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t)
    s = (np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 82.4 * t + 1) + 0.25 * np.sin(2 * np.pi * 110.3 * t)) * lfo
    noise = lp_fast(R.standard_normal(n), 180) * 2.5
    s = s * 0.5 + noise * 0.5
    sw = np.clip((t - swell_at + 6) / 6, 0, 1) * (t < swell_at + 0.2)
    high = np.sin(2 * np.pi * 220 * t * (1 + 0.02 * np.sin(2 * np.pi * 0.3 * t))) * 0.25
    s = s * (1 + 0.8 * sw) + high * sw
    fade = np.minimum(1, t / 1.0) * np.minimum(1, (t[-1] - t) / 1.5)
    return s * fade


def music(n, swell_at):
    """Very soft, tense bed: slow minor pad + sparse high piano notes with echo."""
    t = np.arange(n) / SR
    chords = [(73.42, 110.0, 174.61), (58.27, 116.54, 146.83), (49.0, 98.0, 146.83), (55.0, 110.0, 138.59)]
    pad = np.zeros(n)
    seg = 8.0
    for i in range(int(n / SR / seg) + 1):
        a, b = int(i * seg * SR), min(n, int((i + 1) * seg * SR + SR))
        if a >= n:
            break
        tt = np.arange(b - a) / SR
        env = np.minimum(1, tt / 2.5) * np.minimum(1, (tt[-1] - tt) / 1.5)
        for fq in chords[i % 4]:
            for d in (0.997, 1.003):
                ph = 2 * np.pi * fq * d * tt
                pad[a:b] += (np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * env
    pad = lp_fast(pad, 900)
    pno = np.zeros(n)
    notes = [587.3, 698.5, 880.0, 523.3, 659.3, 440.0, 622.3]
    rr = np.random.default_rng(3)
    tpos = 1.5
    while tpos < n / SR - 2:
        fq = notes[rr.integers(len(notes))]
        L = int(2.5 * SR)
        tt = np.arange(L) / SR
        nt = (np.sin(2 * np.pi * fq * tt) + 0.4 * np.sin(4 * np.pi * fq * tt) + 0.1 * np.sin(6 * np.pi * fq * tt)) * np.exp(-tt * 2.2)
        i = int(tpos * SR)
        for k, g in ((0, 1.0), (int(0.38 * SR), 0.35), (int(0.76 * SR), 0.12)):
            j = i + k
            pno[j:j + L] += nt[: max(0, min(L, n - j))] * g
        tpos += 2.2 + rr.random() * 2.5
    sw = 1 + 1.2 * np.clip((t - swell_at + 8) / 8, 0, 1) * (t < swell_at + 0.3)
    fade = np.minimum(1, t / 2.0) * np.minimum(1, (t[-1] - t) / 2.0)
    out = (pad / max(1e-6, np.max(np.abs(pad))) * 0.8 + pno / max(1e-6, np.max(np.abs(pno))) * 0.45) * sw * fade
    return out


# ------------------------------------------------------------------ images
STYLE = ("cinematic stylized 3D animated film still, moody night scene, deep blue moonlight with warm accents, "
         "volumetric light, highly detailed, dramatic composition, vertical 9:16, no text, no watermark")
FLUX = "https://black-forest-labs-flux-1-schnell.hf.space"
_flux = None


def gen_image(prompt, story_id, seed=11):
    """Flux schnell on Hugging Face (free). Cached by prompt; returns the static path."""
    global _flux
    h = hashlib.md5(f"{prompt}|{seed}|v1".encode()).hexdigest()[:12]
    cache = os.path.join(ROOT, "out/historias/img", h + ".jpg")
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    if not os.path.exists(cache):
        from gradio_client import Client
        if _flux is None:
            _flux = Client(FLUX, verbose=False)
        for attempt in range(4):
            try:
                r = _flux.predict(prompt=prompt + ", " + STYLE, seed=seed, randomize_seed=False, width=768, height=1344,
                                  num_inference_steps=4, api_name="/infer")
                break
            except Exception as e:  # queue hiccups
                print("  reintento imagen:", str(e)[:80])
                if attempt == 3:
                    raise
        src = r[0] if isinstance(r, (list, tuple)) else r
        sh("ffmpeg", "-v", "error", "-y", "-i", src, "-q:v", "2", cache)
        print("  imagen", h, prompt[:60])
    rel = f"historias/{story_id}/{h}.jpg"
    dst = os.path.join(ROOT, "public", rel)
    if not os.path.exists(dst):
        import shutil
        shutil.copy(cache, dst)
    return rel


# ------------------------------------------------------------------ main
def words_of(line):
    out = []
    key = False
    for tok in line.split():
        starts = tok.startswith("*") or tok.startswith("«*") or tok.startswith("¿*") or tok.startswith("¡*")
        if starts:
            key = True
        clean = tok.replace("*", "")
        out.append((clean, key))
        if tok.rstrip(".,:;!?…»").endswith("*"):
            key = False
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--scale", default="1")
    a = ap.parse_args()
    story = json.load(open(os.path.join(ROOT, "content/historias", a.id + ".json")))
    pub = os.path.join(ROOT, "public/historias", a.id)
    os.makedirs(pub, exist_ok=True)
    cache = os.path.join(ROOT, "out/historias/cache")
    os.makedirs(cache, exist_ok=True)
    model = voice_model()

    keyed = {}
    for key, prompt in story.get("images", {}).items():
        try:
            keyed[key] = gen_image(prompt, a.id)
        except Exception as e:
            print("  sin cuota para", key, "->", str(e)[:60])

    def img_for(im):
        if "p" in im:
            return gen_image(im["p"], a.id, im.get("seed", 11))
        if im["k"] in keyed:
            return keyed[im["k"]]
        if not keyed:
            raise SystemExit("No se ha podido generar ninguna imagen (cuota de Hugging Face agotada).")
        return next(iter(keyed.values()))

    cur = 0.0
    shots, words, lines, events, voice_parts = [], [], [], [], []
    for sh_ in story["shots"]:
        s0 = cur
        line_starts = []
        for txt in sh_.get("lines", []):
            monster = txt.startswith("@")
            txt = txt.lstrip("@")
            spoken = txt.replace("*", "")
            audio = tts(spoken, model, cache, monster and not story.get("clean"))
            d = len(audio) / SR
            voice_parts.append((cur, audio))
            line_starts.append(cur)
            ws = words_of(txt)
            wts = []
            for w, _ in ws:
                wt = len(re.sub(r"[^\wáéíóúñü]", "", w, flags=re.I)) + 1.5
                wts.append(wt)
            pauses = [3.5 if re.search(r"[,.:…;?!»]$", w) else 0 for w, _ in ws]
            tot = sum(wts) + sum(pauses[:-1])
            acc = 0.0
            li = len(lines)
            for i, (w, k) in enumerate(ws):
                ws_t = cur + d * acc / tot
                acc += wts[i]
                we_t = cur + d * acc / tot
                acc += pauses[i] if i < len(ws) - 1 else 0
                words.append({"w": w, "s": round(ws_t * FPS), "e": round(we_t * FPS), "k": k, "line": li, "m": monster and not story.get("clean")})
            lines.append({"s": round(cur * FPS), "e": round((cur + d) * FPS)})
            cur += d + GAP + (0.25 if txt.rstrip().endswith(("…", "?")) else 0)
        if not sh_.get("lines"):
            line_starts.append(cur)
        cur += sh_.get("hold", 0)
        if sh_.get("dur"):
            cur = max(cur, s0 + sh_["dur"])
        for e in sh_.get("sfx", []):
            base = line_starts[min(e.get("l", 0), len(line_starts) - 1)]
            events.append((base + e.get("o", 0), e["n"], e.get("v", 1.0)))
        start_f = round(s0 * FPS)
        shots.append({
            "start": start_f,
            "dur": max(1, round(cur * FPS) - start_f),
            "scene": sh_.get("scene", "bedroom"),
            "cam": sh_.get("cam", "bedroom.top"),
            "params": sh_.get("params", {}),
            "overlay": sh_.get("overlay"),
            "rings": sh_.get("rings"),
            "shake": sh_.get("shake", 0),
            "flash": sh_.get("flash", False),
            "tags": sh_.get("tags"),
            "lineStarts": [round(x * FPS) - start_f for x in line_starts],
            "images": [{"src": img_for(im), "m": im.get("m", "in"),
                        "start": round(line_starts[min(i, len(line_starts) - 1)] * FPS) - start_f}
                       for i, im in enumerate(sh_.get("img", []))] or None,
        })
        ov = shots[-1]["overlay"]
        if ov and ov.get("type") == "choice":
            ov = json.loads(json.dumps(ov))
            for k in ("a", "b"):
                if ov[k].get("img"):
                    ov[k]["src"] = gen_image(ov[k]["img"], a.id)
                if ov[k].get("k"):
                    ov[k]["src"] = img_for(ov[k])
            shots[-1]["overlay"] = ov
        if sh_.get("cut", True) and len(shots) > 1 and not story.get("clean"):
            events.append((s0 - 0.05, "whoosh", 0.25))
    cur += 0.6
    total = round(cur * FPS)
    shots[-1]["dur"] = total - shots[-1]["start"]

    n = int(cur * SR) + SR
    mix = np.zeros(n, dtype=np.float64)
    for st, aud in voice_parts:
        i = int(st * SR)
        mix[i:i + len(aud)] += aud * 1.0
    choice_t = next((s["start"] / FPS for s in shots if (s.get("overlay") or {}).get("type") == "choice"), cur)
    if story.get("clean"):
        events = []
    elif story.get("ambient") == "wind":
        mix += wind(n) * 0.09
    else:
        mix += drone(n, choice_t) * 0.05
    mix += music(n, choice_t) * (0.03 if story.get("clean") else 0.045)
    for st, name, v in events:
        s = sfx(name) * 0.42 * v
        i = max(0, int(st * SR))
        mix[i:i + len(s)] += s[: max(0, n - i)]
    mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.92
    wav = os.path.join(pub, "audio.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())

    props = {"audio": f"historias/{a.id}/audio.wav", "shots": shots, "words": words, "lines": lines, "total": total}
    pfile = os.path.join(pub, "props.json")
    json.dump(props, open(pfile, "w"), ensure_ascii=False, indent=1)
    print(f"{a.id}: {cur:.1f}s, {len(shots)} planos, {len(lines)} frases")
    if a.no_render:
        return
    raw = os.path.join(ROOT, "out/historias", a.id + "-raw.mp4")
    browser = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell"
    cmd = ["npx", "remotion", "render", "Historia", raw, f"--props={pfile}", "--gl=angle", f"--scale={a.scale}", "--concurrency=4"]
    if os.path.exists(browser):
        cmd.append(f"--browser-executable={browser}")
    subprocess.run(cmd, cwd=ROOT, check=True)
    os.makedirs(os.path.join(ROOT, "historias"), exist_ok=True)
    final = os.path.join(ROOT, "historias", a.id + ".mp4")
    sh("ffmpeg", "-y", "-v", "error", "-i", raw, "-c:v", "libx264", "-crf", "22", "-preset", "medium", "-pix_fmt", "yuv420p",
       "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", final)
    print("->", final, f"{os.path.getsize(final) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
