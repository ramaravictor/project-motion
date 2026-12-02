"""Generate VO OmniVoice per paragraf (= per bab) ke file terpisah.

Pakai (dari root repo):
  ~/omnivoice/.venv/bin/python projects/blender-coba/vo-per-bab.py \
      --ref projects/_shared/voices/ref-suara-bagas.wav \
      --script projects/blender-coba/vo-script.txt --outdir projects/blender-coba/vo [--only 3]

Sama dengan _shared/scripts/omnivoice-clone.py (model, kamus PRONOUNCE, bahasa "id"),
bedanya tiap paragraf disimpan sebagai vo/bab<N>.wav, tidak disambung.
--only N: generate ulang satu bab saja (untuk memperbaiki salah ucap).
"""
import argparse, os, re, importlib.util
import soundfile as sf
import torch
from omnivoice import OmniVoice

SR = 24000
p = argparse.ArgumentParser()
p.add_argument("--ref", required=True)
p.add_argument("--ref-text", default=None)
p.add_argument("--script", required=True)
p.add_argument("--outdir", required=True)
p.add_argument("--speed", type=float, default=1.0)
p.add_argument("--only", type=int, default=0)
a = p.parse_args()

# ambil kamus PRONOUNCE dari skrip bersama tanpa menjalankannya
src = open(os.path.join(os.path.dirname(__file__), "..", "_shared", "scripts", "omnivoice-clone.py"), encoding="utf-8").read()
m = re.search(r"^PRONOUNCE = \{.*?^\}", src, re.S | re.M)
ns = {}
exec(m.group(0), ns)
PRONOUNCE = ns["PRONOUNCE"]
def spoken(s):
    for k, v in PRONOUNCE.items():
        s = re.sub(rf"\b{re.escape(k)}\b", v, s)
    return s

lines = open(a.script, encoding="utf-8").read().splitlines()
text = "\n".join(l for l in lines if not l.lstrip().startswith("#"))
paras = [spoken(" ".join(x.split())) for x in text.split("\n\n") if x.strip()]
os.makedirs(a.outdir, exist_ok=True)

model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="mps", dtype=torch.float16)
prompt = model.create_voice_clone_prompt(ref_audio=a.ref, ref_text=a.ref_text)
for i, para in enumerate(paras, 1):
    if a.only and i != a.only:
        continue
    print(f"[{i}/{len(paras)}] {para[:60]}...", flush=True)
    audio = model.generate(text=para, voice_clone_prompt=prompt, language="id", speed=a.speed)[0]
    out = os.path.join(a.outdir, f"bab{i}.wav")
    sf.write(out, audio, SR)
    print(f"   -> {out} {len(audio) / SR:.2f} s", flush=True)
print("VO_OK")
