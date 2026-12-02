#!/usr/bin/env python3
"""Ubah JSON whisper-cli (-ml 1 -sow -oj) jadi caption ASS per kata, 1080x1920.
Pakai: python3 make_ass.py <whisper.json> <out.ass> [koreksi.json nama-klip]
Kata dikelompokkan maks 3 per baris; kata yang sedang diucapkan diwarnai kuning."""
import json, sys

src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding="utf-8"))
raw = []
for s in d.get("transcription", []):
    w = s.get("text", "").strip()
    if w:
        raw.append([s["offsets"]["from"] / 1000, s["offsets"]["to"] / 1000, w])

# koreksi manual per indeks (indeks sama dengan daftar di work/cap/kata.txt)
if len(sys.argv) > 4:
    k = json.load(open(sys.argv[3], encoding="utf-8")).get(sys.argv[4], {})
    drop = set()
    for a, b in k.get("drop", []):
        drop.update(range(a, b + 1))
    for i, w in k.get("fix", {}).items():
        raw[int(i)][2] = w
    raw = [w for i, w in enumerate(raw) if i not in drop]

words = [w for w in raw if not (w[2].startswith("[") or w[2].startswith("("))]

chunks, cur = [], []
for w in words:
    if cur and (len(cur) == 3 or w[0] - cur[-1][1] > 0.6 or cur[-1][2][-1] in ".?!,"):
        chunks.append(cur); cur = []
    cur.append(w)
if cur:
    chunks.append(cur)

def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def esc(x):
    return x.replace("{", "(").replace("}", ")").upper()

lines = []
for ci, ch in enumerate(chunks):
    nxt = chunks[ci + 1][0][0] if ci + 1 < len(chunks) else ch[-1][1] + 0.5
    end_chunk = min(ch[-1][1] + 0.35, nxt)
    for wi, w in enumerate(ch):
        a = w[0]
        b = ch[wi + 1][0] if wi + 1 < len(ch) else end_chunk
        if b <= a:
            b = a + 0.08
        txt = " ".join(
            ("{\\c&H0000D2FF&}" + esc(x[2]) + "{\\c&H00FFFFFF&}") if j == wi else esc(x[2])
            for j, x in enumerate(ch)
        )
        lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{txt}")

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
print(f"{out}: {len(words)} kata, {len(chunks)} baris")
