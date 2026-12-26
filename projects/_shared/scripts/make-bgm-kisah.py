# Backsound orisinal deterministik untuk video "Kisah Klub" / cerita sepak bola (umum, tidak terikat satu project).
# A minor 80 BPM, progresi Am F C G. Alur emosi berdasarkan porsi durasi:
#   0–15 %  pembuka : pad + arpeggio tipis (asal-usul)
#   15–40 % tumbuh  : bass masuk, arpeggio penuh
#   40–56 % puncak  : drum + sorakan singkat (juara / masa jaya)
#   56–68 % duka    : pad pelan saja (jatuh, krisis, tragedi)
#   68–88 % bangkit : drum kembali, lebih lebar
#   88–100% penutup : drum turun, resolusi ke Am, fade out
# Pakai: python3 make-bgm-kisah.py <out.wav> [durasi=120] [--tanpa-sorak]   (butuh numpy)
import numpy as np, wave, sys
args = [a for a in sys.argv[1:] if not a.startswith('--')]
OUT = args[0]; DUR = float(args[1]) if len(args) > 1 else 120.0
SORAK = '--tanpa-sorak' not in sys.argv
SR, BPM = 44100, 80.0
B = 60 / BPM; N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(7)
mix = np.zeros((N, 2))
P = lambda f: f * DUR
TUMBUH, PUNCAK, DUKA, BANGKIT, TUTUP = P(.15), P(.40), P(.56), P(.68), P(.88)

def env_at(x):
    return np.interp(x, [0, TUMBUH, PUNCAK - 2, PUNCAK + 2, DUKA - 1, DUKA + 1.5, BANGKIT - 1, BANGKIT + 2, TUTUP, DUR - 4, DUR],
                     [.5, .6, .75, 1.1, 1.0, .32, .35, .85, .95, .6, 0])

def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR); j = min(N, i + len(sig))
    if i >= N or j <= i: return
    s = sig[:j - i] * gain * env_at(start)
    mix[i:j, 0] += s * (1 - pan) * .5 ** .5 * 1.2; mix[i:j, 1] += s * (1 + pan) * .5 ** .5 * 1.2

def note(f, d, kind='pad'):
    n = int(SR * d); x = np.arange(n) / SR
    if kind == 'pad':
        s = sum(np.sin(2 * np.pi * f * k * x * (1 + dt)) / k for k in (1, 2, 3) for dt in (-.003, .003)) * .25
        a = np.minimum(1, x / .8) * np.minimum(1, (d - x) / 1.0)
    elif kind == 'pluck':
        s = np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * 2 * f * x); a = np.exp(-x * 6)
    elif kind == 'lead':  # melodi lembut ala string/flute
        vib = 1 + .004 * np.sin(2 * np.pi * 5 * x)
        s = np.sin(2 * np.pi * f * x * vib) + .2 * np.sin(2 * np.pi * 2 * f * x * vib)
        a = np.minimum(1, x / .25) * np.minimum(1, (d - x) / .4)
    else:  # bass
        s = np.sin(2 * np.pi * f * x) + .25 * np.sin(2 * np.pi * 2 * f * x); a = np.minimum(1, x / .01) * np.exp(-x * 2.0)
    return s * a

def kick():
    x = np.arange(int(SR * .35)) / SR; f = 48 + 90 * np.exp(-x * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 9)
def clap():
    x = np.arange(int(SR * .25)) / SR; nz = rng.standard_normal(len(x))
    return np.diff(np.concatenate([[0], nz])) * np.exp(-x * 22) * .5
def hat():
    x = np.arange(int(SR * .06)) / SR; nz = rng.standard_normal(len(x))
    return np.diff(np.concatenate([[0], nz])) * np.exp(-x * 70) * .25
def tom(f0):
    x = np.arange(int(SR * .5)) / SR; f = f0 + 60 * np.exp(-x * 18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 6)

hz = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]   # Am F C G
MEL = [[76, 74, 72, 71], [72, 69, 72, 74], [76, 79, 76, 74], [74, 71, 74, 72]]  # motif per akor
bar = 4 * B; nbars = int(DUR / bar) + 1
for b in range(nbars):
    t0 = b * bar
    if t0 >= DUR: break
    ch = CH[(b // 2) % 4] if t0 < DUR - 2 * bar else CH[0]   # 2 bar terakhir resolusi Am
    duka = DUKA <= t0 < BANGKIT
    pembuka = t0 < TUMBUH
    drum = (PUNCAK - .5 <= t0 and t0 + bar <= DUKA + .5) or (BANGKIT - .5 <= t0 < TUTUP)
    if b % 2 == 0 or t0 >= DUR - 2 * bar:
        for m in ch: add(note(hz(m), 2 * bar, 'pad'), t0, .10)
    if not duka and not pembuka:
        for k in range(4): add(note(hz(ch[0] - 24), B * .95, 'bass'), t0 + k * B, .26 if drum else .18)
    elif duka:
        add(note(hz(ch[0] - 24), bar * .9, 'bass'), t0, .10)
    arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]
    if not duka:
        step = 4 if pembuka else 8
        for k in range(step): add(note(hz(arp[k % 4]), B * (1 if pembuka else .5), 'pluck'), t0 + k * bar / step, .06, pan=(-.4 if k % 2 else .4))
    # melodi: masuk di tumbuh, lebih jelas di puncak & bangkit, tipis di duka
    if t0 >= TUMBUH and b % 2 == 1:
        mel = MEL[(b // 2) % 4]
        g = .05 if duka else (.08 if drum else .06)
        for k, m in enumerate(mel): add(note(hz(m), B * 1.8, 'lead'), t0 - bar + k * B * 2, g, pan=.15)
    if drum:
        for k in (0, 2): add(kick(), t0 + k * B, .45)
        for k in (1, 3): add(clap(), t0 + k * B, .15)
        for k in range(8): add(hat(), t0 + k * B / 2 + (B * .04 if k % 2 else 0), .38 if k % 2 else .22, pan=.3)
# fill tom menjelang puncak dan bangkit
for tt in (PUNCAK, BANGKIT):
    for k, f0 in enumerate((110, 95, 80, 65)): add(tom(f0), tt - B + k * B / 4, .35, pan=(-.3 + .2 * k))
# sorakan singkat di tengah puncak
if SORAK:
    n = int(SR * 6); x = np.arange(n) / SR; nz = rng.standard_normal(n)
    lp = np.convolve(nz, np.ones(18) / 18, 'same') - np.convolve(nz, np.ones(160) / 160, 'same')
    crowd = lp * np.minimum(1, x / 1.2) * np.minimum(1, (6 - x) / 2.5) * (1 + .3 * np.sin(2 * np.pi * .7 * x))
    add(crowd, PUNCAK + (DUKA - PUNCAK) * .45, 1.5)
mix *= 1 / max(1e-9, np.abs(mix).max()) * .8
mix *= np.minimum(1, t / 2.0)[:, None]
pcm = (mix * 32767).astype(np.int16)
with wave.open(OUT, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', OUT, DUR, 'bagian:', [round(v, 1) for v in (TUMBUH, PUNCAK, DUKA, BANGKIT, TUTUP)])
