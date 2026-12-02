#!/usr/bin/env python3
"""Caption terjemahan (mis. siaran bahasa Inggris -> subtitle Indonesia), gaya sama dengan make_ass.py.
Input: work/cap/<nama>.id.json = [{"a": detik_mulai, "b": detik_akhir, "t": "kalimat terjemahan"}, ...]
       (waktu dari whisper per kalimat bahasa asli; kalimat diterjemahkan manual/oleh agen).
Tiap kalimat dibagi potongan maks 3 kata; waktu dibagi menurut panjang kata; kata aktif kuning.
Pakai: python3 make_ass_id.py <in.id.json> <out.ass>"""
import json, sys

src, out = sys.argv[1], sys.argv[2]
segs = json.load(open(src, encoding="utf-8"))

def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def esc(x):
    return x.replace("{", "(").replace("}", ")").upper()

lines, nk = [], 0
for seg in segs:
    words = seg["t"].split()
    if not words:
        continue
    a, b = float(seg["a"]), float(seg["b"])
    w = [len(x) + 2 for x in words]; tot = sum(w)
    # waktu mulai tiap kata
    starts, acc = [], a
    for x in w:
        starts.append(acc); acc += (b - a) * x / tot
    chunks, cur = [], []
    for i, x in enumerate(words):
        if cur and (len(cur) == 3 or words[cur[-1]][-1] in ".?!,"):
            chunks.append(cur); cur = []
        cur.append(i)
    if cur:
        chunks.append(cur)
    for ch in chunks:
        for j, i in enumerate(ch):
            s0 = starts[i]
            s1 = starts[ch[j + 1]] if j + 1 < len(ch) else (starts[ch[-1] + 1] if ch[-1] + 1 < len(words) else b)
            txt = " ".join(("{\\c&H0000D2FF&}" + esc(words[k]) + "{\\c&H00FFFFFF&}") if k == i else esc(words[k]) for k in ch)
            lines.append(f"Dialogue: 0,{ts(s0)},{ts(max(s1, s0 + 0.08))},Cap,,0,0,0,,{txt}")
            nk += 1

head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,7,3,2,80,130,470,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(out, "w", encoding="utf-8").write(head + "\n".join(lines) + "\n")
print(f"{out}: {len(segs)} kalimat, {nk} event")
