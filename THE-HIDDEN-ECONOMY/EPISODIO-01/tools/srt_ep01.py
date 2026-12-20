"""Subtítulos EN y ES del episodio completo a partir de timeline.json y EPISODIO-01-GUION.md.

EN: una entrada por frase narrada (tiempos reales de la voz).
ES: cada línea ES del guion corresponde a la línea EN del mismo bloque; se reparte entre las frases
EN de esa línea (por frases si coinciden en número, si no proporcional a la longitud).
Uso: python3 srt_ep01.py <repo> <outdir>
"""
import json
import os
import re
import difflib
import sys

repo, out = sys.argv[1], sys.argv[2]
tl = json.load(open(os.path.join(repo, "src/HiddenEconomy/doc/timeline.json")))
SEN = tl["sentences"]
md = open(os.path.join(repo, "THE-HIDDEN-ECONOMY/EPISODIO-01-GUION.md")).read()


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower().replace("’", "'"))


def clean(line):
    line = re.sub(r"\*\([^)]*\)\*", "", line)
    return line.replace("*", "").replace("///", " ").replace("//", " ").strip()


def wrap(text, n=42):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    if len(lines) > 2:  # máx. 2 líneas: reequilibrar
        half = len(text) // 2
        k = text.rfind(" ", 0, half + 10)
        lines = [text[:k].strip(), text[k:].strip()]
    return "\n".join(lines)


def split_sent(s):
    parts = re.split(r"(?<=[.?!…])\s+", s.strip())
    return [p for p in parts if p]


# ---------- EN
en = []
for s in SEN:
    en.append((s["start"], s["end"] + 0.25, s["text"]))

# ---------- ES
blocks = re.findall(r"\*\*EN\*\*\n(.*?)\n\*\*ES\*\*\n(.*?)(?=\n---|\n### |\Z)", md, re.S)
es = []
si = 0
for ben, bes in blocks:
    le = [clean(x) for x in ben.strip().split("\n") if clean(x)]
    ls = [clean(x) for x in bes.strip().split("\n") if clean(x)]
    if len(le) != len(ls):
        raise SystemExit(f"bloque desparejado: {le[0][:40]}")
    for a, b in zip(le, ls):
        target = norm(a)

        words = set(re.findall(r"[a-z0-9']+", a.lower().replace("’", "'")))

        def inside(i):
            w = re.findall(r"[a-z0-9']+", SEN[i]["text"].lower().replace("’", "'"))
            return sum(x in words for x in w) >= 0.7 * len(w)

        got = []
        while si < len(SEN) and inside(si):
            got.append(SEN[si])
            si += 1
        if not got:
            print("  (línea no narrada, se omite):", a[:60])
            continue
        pieces = split_sent(b)
        if len(pieces) == len(got):
            for g, pc in zip(got, pieces):
                es.append((g["start"], g["end"] + 0.25, pc))
        elif len(got) == 1 or len(pieces) < len(got):
            # agrupar frases EN para cubrir las ES
            t0, t1 = got[0]["start"], got[-1]["end"] + 0.25
            L = sum(len(p) for p in pieces)
            t = t0
            for pc in pieces:
                d = (t1 - t0) * len(pc) / L
                es.append((t, t + d, pc))
                t += d
        else:
            # más frases ES que EN: repartir proporcionalmente dentro de cada frase EN
            L = sum(len(p) for p in pieces)
            t0, t1 = got[0]["start"], got[-1]["end"] + 0.25
            t = t0
            for pc in pieces:
                d = (t1 - t0) * len(pc) / L
                es.append((t, t + d, pc))
                t += d
if si != len(SEN):
    raise SystemExit(f"quedan frases sin subtítulo ES: {si}/{len(SEN)}")


def write(path, items):
    with open(path, "w", encoding="utf-8") as f:
        for i, (a, b, t) in enumerate(items, 1):
            f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{wrap(t)}\n\n")


os.makedirs(out, exist_ok=True)
write(os.path.join(out, "EP01_subtitulos_EN.srt"), en)
write(os.path.join(out, "EP01_subtitulos_ES.srt"), es)
print(len(en), len(es))
