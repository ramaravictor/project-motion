"""Generate VO per baris (nama|kalimat) dengan satu model load.
Pakai: ~/omnivoice/.venv/bin/python scripts/gen-vo.py <ref.wav> <file.txt> <akhiran> [speed]
Hasil: work/hook/<nama>-<akhiran>.wav"""
import sys, os
import soundfile as sf
import torch
from omnivoice import OmniVoice

ref, src, suf = sys.argv[1], sys.argv[2], sys.argv[3]
speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
os.makedirs("work/hook", exist_ok=True)
lines = [l.strip() for l in open(src, encoding="utf-8") if l.strip() and not l.startswith("#")]
model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="mps", dtype=torch.float16)
prompt = model.create_voice_clone_prompt(ref_audio=ref, ref_text=None)
for l in lines:
    name, text = l.split("|", 1)
    audio = model.generate(text=text, voice_clone_prompt=prompt, language="id", speed=speed)[0]
    sf.write(f"work/hook/{name}-{suf}.wav", audio, 24000)
    print(name, "%.2f s" % (len(audio) / 24000))
