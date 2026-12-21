# Ganti paragraf tertentu di vo.mp3 dengan hasil generate ulang (_vo-fc/pNN.wav), jeda antar-paragraf tetap.
#   ~/omnivoice/.venv/bin/python splice-vo.py      -> vo.mp3 baru (lama disimpan sebagai _vo-lama.mp3)
# Inti paragraf lama = akhir jeda sebelumnya - 0.2 s s.d. awal jeda berikutnya + 0.2 s (silencedetect -32 dB, >= 1.0 s).
# Paragraf baru dipangkas heningnya lalu diberi margin 0.2 s yang sama. Sambungan: hening 0.7 s (--gap aslinya).
import os, re, glob, shutil, subprocess
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); P = lambda *f: os.path.join(HERE, *f)
SR, GAP, M = 44100, 0.7, 0.2
src = P('_vo-lama.mp3') if os.path.exists(P('_vo-lama.mp3')) else P('vo.mp3')
if src.endswith('vo.mp3'): shutil.copy(src, P('_vo-lama.mp3')); src = P('_vo-lama.mp3')

def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
old = load(src); dur = len(old) / SR
err = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af', 'silencedetect=noise=-32dB:d=0.5', '-f', 'null', '-'], capture_output=True, text=True).stderr
ss = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', err)]; se = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', err)]
gaps = [(a, b) for a, b in zip(ss, se) if b - a >= 1.0 and b < dur - .05]
assert len(gaps) == 14, len(gaps)
cores = []
for i in range(15):
    a = gaps[i - 1][1] - M if i else 0.0
    b = gaps[i][0] + M if i < 14 else dur
    cores.append(old[int(a * SR):int(b * SR)])

def trim(x, thr=10 ** (-40 / 20)):
    idx = np.where(np.abs(x) > thr)[0]
    return x[max(0, idx[0] - int(M * SR)):min(len(x), idx[-1] + int(M * SR))]
new = {}
for f in sorted(glob.glob(P('_vo-fc', 'p*.wav'))):
    n = int(os.path.basename(f)[1:3]); new[n] = trim(load(f)); cores[n - 1] = new[n]
sil = np.zeros(int(GAP * SR), np.float32)
out = np.concatenate([c for k, c in enumerate(cores) for c in ([c, sil] if k < 14 else [c])])
sf.write(P('vo.wav'), out, SR)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', P('vo.wav'), '-ar', '44100', '-ac', '1', '-b:a', '192k', P('vo.mp3')], check=True)
print('diganti paragraf', sorted(new), '| durasi', round(len(out) / SR, 2), 's (lama', round(dur, 2), 's)')
