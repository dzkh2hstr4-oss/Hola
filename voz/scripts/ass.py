off = 0.2
words = [("Son",0.0),("las",0.52),("tres,",0.74),("y",1.22),("él",1.5),("sigue",1.64),("mirándote.",1.9)]
lines = [[0,1,2],[3,4,5,6]]
end_t = 3.0
def ts(t):
    cs = int(round(t*100)); return f"0:00:{cs//100:02d}.{cs%100:02d}"
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 576
PlayResY: 1024

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Inter,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,0,2,8,40,40,170,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
for li, idx in enumerate(lines):
    for k, wi in enumerate(idx):
        start = words[wi][1] + off
        if k+1 < len(idx): stop = words[idx[k+1]][1] + off
        elif li+1 < len(lines): stop = words[lines[li+1][0]][1] + off
        else: stop = end_t
        parts = []
        for j in idx[:k+1]:
            w = words[j][0]
            parts.append("{\\b1\\c&HFFFFFF&}"+w+"{\\b0}" if j == wi else "{\\c&HC8C8C8&}"+w)
        ev.append(f"Dialogue: 0,{ts(start)},{ts(stop)},C,,0,0,0,,{' '.join(parts)}")
open("/tmp/claude-0/s/062106279584/scratchpad/subs.ass","w").write(hdr+"\n".join(ev)+"\n")
