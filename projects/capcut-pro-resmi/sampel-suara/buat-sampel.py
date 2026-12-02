"""Buat opsi suara cowok muda kalem: voice design -> acuan -> clone cuplikan VO."""
import numpy as np, soundfile as sf, torch
from omnivoice import OmniVoice

SR = 24000
OUT = "projects/capcut-pro-resmi/sampel-suara"
REF_TEXT = "Halo, aku mau cerita sedikit. Pelan-pelan aja, santai, nggak usah buru-buru."
SAMPLE = ("Langganan yang resmi, langsung aktif di tangan sendiri. Aman dan jelas. "
          "Caranya gampang: checkout di Vitore Premium, chat admin, langsung aktif.")
SPEED = 0.92

OPSI = [
    ("D1-muda-rendah-a", "male, young adult, low pitch", 11),
    ("D2-muda-rendah-b", "male, young adult, low pitch", 27),
    ("D3-muda-sedang",   "male, young adult, moderate pitch", 42),
]

model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="mps", dtype=torch.float16)

def clone_sample(ref_path, ref_text, name):
    prompt = model.create_voice_clone_prompt(ref_audio=ref_path, ref_text=ref_text)
    torch.manual_seed(0)
    audio = model.generate(text=SAMPLE, voice_clone_prompt=prompt, language="id", speed=SPEED)[0]
    sf.write(f"{OUT}/{name}.wav", audio.astype(np.float32), SR)
    print("selesai:", name)

for name, instruct, seed in OPSI:
    torch.manual_seed(seed)
    ref = model.generate(text=REF_TEXT, instruct=instruct, language="id", speed=SPEED)[0]
    ref_path = f"{OUT}/ref-{name}.wav"
    sf.write(ref_path, ref.astype(np.float32), SR)
    clone_sample(ref_path, REF_TEXT, name)

# Opsi B lama (pria muda rendah), dibaca lebih pelan
clone_sample("projects/futsal-ffi-pssi/part-3/shorts/sampel/B-pria-muda-rendah.wav", None, "B-muda-rendah-pelan")
