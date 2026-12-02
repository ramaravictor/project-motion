"""VO: clone suara Bagas per paragraf, pangkas hening, loudnorm, timestamp kata Whisper.
Pakai: ~/omnivoice/.venv/bin/python vo_gen.py <folder-project>"""
import re, sys, json, subprocess, numpy as np, soundfile as sf, torch
from omnivoice import OmniVoice
SR = 24000
OUT = sys.argv[1]
REF = "/Users/ramaravictor/rvctr_remotion_demo/projects/_shared/voices/ref-suara-bagas.wav"
lines = open(f"{OUT}/vo-script.txt", encoding="utf-8").read().splitlines()
text = "\n".join(l for l in lines if not l.lstrip().startswith("#"))
paras = [" ".join(x.split()) for x in text.split("\n\n") if x.strip()]
PRON = {"PSSI": "pe es es i", "FFI": "ef ef i", "AFC": "a ef si", "FIFA": "fifa", "KLB": "ka el be", "Eksko": "eksko"}
def spoken(s):
    for k, v in PRON.items(): s = re.sub(rf"\b{re.escape(k)}\b", v, s)
    return s
def trim(a, inner_max=0.32):
    hop = int(.01 * SR); n = len(a) // hop
    rms = np.array([np.sqrt(np.mean(a[i*hop:(i+1)*hop] ** 2)) for i in range(n)])
    on = rms > 10 ** (-38 / 20); idx = np.where(on)[0]
    if not len(idx): return a
    s, e = max(0, idx[0] - 4), min(n, idx[-1] + 8); keep, run = [], 0
    for i in range(s, e):
        run = 0 if on[i] else run + 1
        if run * .01 <= inner_max: keep.append(i)
    return np.concatenate([a[i*hop:(i+1)*hop] for i in keep])
m = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="mps", dtype=torch.float16)
prompt = m.create_voice_clone_prompt(ref_audio=REF, ref_text=None)
gap = np.zeros(int(0.3 * SR), dtype=np.float32); parts = []
for i, p in enumerate(paras):
    torch.manual_seed(41 + i)
    a = trim(m.generate(text=spoken(p), voice_clone_prompt=prompt, language="id", speed=1.0)[0].astype(np.float32))
    print(f"beat {i+1}: {len(a)/SR:.2f}s | {p}", flush=True); parts += [a, gap]
out = np.concatenate(parts[:-1]); sf.write(f"{OUT}/_vo-raw.wav", out, SR)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{OUT}/_vo-raw.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "1", f"{OUT}/vo.wav"], check=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{OUT}/vo.wav", "-b:a", "192k", f"{OUT}/vo.mp3"], check=True)
print("TOTAL", f"{len(out)/SR:.2f}s", flush=True)
from transformers import pipeline
asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device="cpu")
r = asr(f"{OUT}/vo.wav", return_timestamps="word", generate_kwargs={"task": "transcribe", "language": "indonesian"})
W = [{"w": c["text"].strip(), "t0": round(c["timestamp"][0], 2), "t1": round(c["timestamp"][1] or c["timestamp"][0] + .3, 2)} for c in r["chunks"]]
json.dump(W, open(f"{OUT}/words.json", "w"), ensure_ascii=False, indent=0)
print("WORDS", " ".join(f'{w["w"]}@{w["t0"]}' for w in W))
