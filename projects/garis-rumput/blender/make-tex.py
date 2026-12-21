# Tekstur papan LED pinggir lapangan dan layar raksasa (merek fiktif / milik channel, tanpa logo pihak lain).
#   ~/omnivoice/.venv/bin/python -I make-tex.py <folder-out>
import sys, os
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
CON = '/System/Library/Fonts/Avenir Next Condensed.ttc'
def font(sz, idx=8): return ImageFont.truetype(CON, sz, index=idx)

# papan LED: 8 panel x 512 px, tinggi 64 px (rasio papan 8 m x 1 m per panel)
ADS = [("CHILLDEV", (10, 10, 14), (255, 85, 0)), ("RUMPUT RAPI", (0, 70, 40), (235, 255, 235)),
       ("@ramarvctr_", (255, 85, 0), (255, 255, 255)), ("KOPI TRIBUN", (30, 20, 12), (255, 196, 90)),
       ("EDUKASI STADION", (10, 30, 70), (120, 220, 255)), ("SEPATU GOLGOL", (240, 240, 235), (200, 20, 30)),
       ("CHILLDEV", (255, 85, 0), (10, 10, 14)), ("AIR SEGAR 600", (0, 90, 170), (255, 255, 255))]
W, H = 512, 64
im = Image.new('RGB', (W * len(ADS), H)); d = ImageDraw.Draw(im)
for i, (txt, bg, fg) in enumerate(ADS):
    d.rectangle([i * W, 0, (i + 1) * W - 1, H - 1], fill=bg)
    f = font(46); w = d.textlength(txt, font=f)
    d.text((i * W + (W - w) / 2, H / 2), txt, font=f, fill=fg, anchor='lm')
im.save(os.path.join(OUT, 'led.png'))

# layar raksasa 22 m x 8 m
SW, SH = 1100, 400
im = Image.new('RGB', (SW, SH), (6, 14, 28)); d = ImageDraw.Draw(im)
for y in range(SH): d.line([(0, y), (SW, y)], fill=(6, 14 + y // 20, 28 + y // 8))
d.rectangle([0, 0, SW, 70], fill=(255, 85, 0))
d.text((40, 35), "EDUKASI STADION", font=font(52), fill=(10, 10, 14), anchor='lm')
d.text((SW - 40, 35), "#3", font=font(52), fill=(10, 10, 14), anchor='rm')
d.text((SW / 2, 175), "KENAPA RUMPUT", font=font(118), fill=(255, 255, 255), anchor='mm')
d.text((SW / 2, 295), "BERGARIS?", font=font(118), fill=(61, 220, 255), anchor='mm')
d.text((SW / 2, 372), "ChillDev  ·  @ramarvctr_", font=font(34, 5), fill=(170, 190, 210), anchor='mm')
im.save(os.path.join(OUT, 'layar.png'))
print('ok', os.listdir(OUT))
