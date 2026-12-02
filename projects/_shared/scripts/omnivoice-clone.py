"""Clone suara ke VO bahasa Indonesia pakai OmniVoice.

Pakai:
  ~/omnivoice/.venv/bin/python ~/omnivoice/clone.py \
      --ref rekaman-saya.wav --ref-text "transkrip persis rekaman" \
      --script vo-script.txt --out vo.wav

--ref-text boleh dikosongkan (otomatis ditranskrip Whisper).
--script: file teks; paragraf dipisah baris kosong, tiap paragraf digenerate
terpisah lalu disambung dengan jeda --gap detik.
"""
import argparse
import numpy as np
import soundfile as sf
import torch
from omnivoice import OmniVoice

SR = 24000

p = argparse.ArgumentParser()
p.add_argument("--ref", required=True, help="audio referensi 3-10 detik")
p.add_argument("--ref-text", default=None)
p.add_argument("--script", required=True)
p.add_argument("--out", default="vo.wav")
p.add_argument("--gap", type=float, default=0.6)
p.add_argument("--speed", type=float, default=1.0)
a = p.parse_args()

lines = open(a.script, encoding="utf-8").read().splitlines()
text = "\n".join(l for l in lines if not l.lstrip().startswith("#"))
paras = [" ".join(x.split()) for x in text.split("\n\n") if x.strip()]

# Kamus pengucapan: singkatan dieja per huruf supaya tidak dibaca sebagai kata.
import re
PRONOUNCE = {
    "PSSI": "pe es es i",
    "FFI": "ef ef i",
    "Plt": "pe el te",
    "APBN": "a pe be en",
    "KLB": "ka el be",
    "OTP": "o te pe",
    "SMS": "es em es",
    # Ejaan hasil uji whisper (Nov 2026): ejaan biasa salah dibaca OmniVoice
    "rap-rap": "raap raap",      # "rap rap" terbaca "rep-rep" (psms-medan-kisah)
    "rap rap": "raap raap",
    "FC": "ef cé",               # "ef ce" terbaca "FCE" (semen-padang-kisah)
    "Indocement": "Indosemen",   # psps-pekanbaru-kisah
}
def spoken(s):
    for k, v in PRONOUNCE.items():
        s = re.sub(rf"\b{re.escape(k)}\b", v, s)
    return s
paras = [spoken(x) for x in paras]

model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="mps", dtype=torch.float16)
prompt = model.create_voice_clone_prompt(ref_audio=a.ref, ref_text=a.ref_text)

silence = np.zeros(int(a.gap * SR), dtype=np.float32)
parts = []
for i, para in enumerate(paras, 1):
    print(f"[{i}/{len(paras)}] {para[:60]}...")
    audio = model.generate(text=para, voice_clone_prompt=prompt, language="id", speed=a.speed)[0]
    parts += [audio.astype(np.float32), silence]

sf.write(a.out, np.concatenate(parts[:-1]), SR)
print("selesai:", a.out)
