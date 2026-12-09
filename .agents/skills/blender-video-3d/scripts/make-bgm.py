# Backsound orisinal deterministik (A minor, 96 BPM): pad + arpeggio + bass + drum ringan, naik di puncak + sorakan.
# Pakai: python3 make-bgm.py <out.wav> <durasi> [detik_puncak] [detik_cta]   (butuh numpy)
import numpy as np, wave, sys
SR, BPM, DUR = 44100, 96.0, float(sys.argv[2]); OUT = sys.argv[1]
B = 60 / BPM; N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(7)
mix = np.zeros((N, 2))
REVEAL = float(sys.argv[3]) if len(sys.argv) > 3 else DUR * .8
CTA = float(sys.argv[4]) if len(sys.argv) > 4 else DUR * .93
def env_at(x):   # intensitas per waktu: intro lembut, utama, puncak, outro
    return np.interp(x, [0, 7, 9, 112, REVEAL, REVEAL + 2, CTA, DUR - 3, DUR], [.35, .45, 1, 1, 1.35, 1.35, .9, .6, 0])
def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR); j = min(N, i + len(sig))
    if i >= N or j <= i: return
    s = sig[:j - i] * gain * env_at(start)
    mix[i:j, 0] += s * (1 - pan) * .5 ** .5 * 1.2; mix[i:j, 1] += s * (1 + pan) * .5 ** .5 * 1.2
def note(f, d, kind='pad'):
    n = int(SR * d); x = np.arange(n) / SR
    if kind == 'pad':
        s = sum(np.sin(2 * np.pi * f * k * x * (1 + dt)) / k for k in (1, 2, 3) for dt in (-.003, .003)) * .25
        a = np.minimum(1, x / .6) * np.minimum(1, (d - x) / .8)
    elif kind == 'pluck':
        s = np.sin(2 * np.pi * f * x) + .4 * np.sin(2 * np.pi * 2 * f * x); a = np.exp(-x * 7)
    else:  # bass
        s = np.sin(2 * np.pi * f * x) + .25 * np.sin(2 * np.pi * 2 * f * x); a = np.minimum(1, x / .01) * np.exp(-x * 2.2)
    return s * a
def kick():
    x = np.arange(int(SR * .35)) / SR; f = 50 + 90 * np.exp(-x * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 9)
def clap():
    x = np.arange(int(SR * .25)) / SR; nz = rng.standard_normal(len(x))
    nz = np.diff(np.concatenate([[0], nz]))
    return nz * np.exp(-x * 22) * .5
def hat():
    x = np.arange(int(SR * .06)) / SR; nz = rng.standard_normal(len(x))
    return np.diff(np.concatenate([[0], nz])) * np.exp(-x * 70) * .25
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]          # Am F C G
bar = 4 * B; nbars = int(DUR / bar) + 1
for b in range(nbars):
    t0 = b * bar; ch = CH[(b // 2) % 4]
    if t0 >= DUR: break
    if b % 2 == 0:
        for m in ch: add(note(hz(m), 2 * bar, 'pad'), t0, .10)
    for k in range(4): add(note(hz(ch[0] - 24), B * .95, 'bass'), t0 + k * B, .30)
    arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]
    if t0 > 8:
        for k in range(8): add(note(hz(arp[k % 4]), B * .5, 'pluck'), t0 + k * B / 2, .07, pan=(-.4 if k % 2 else .4))
        for k in (0, 2): add(kick(), t0 + k * B, .55)
        for k in (1, 3): add(clap(), t0 + k * B, .22)
        for k in range(8): add(hat(), t0 + k * B / 2 + (B * .04 if k % 2 else 0), .5 if k % 2 else .3, pan=.3)
# sorakan penonton di puncak (noise disaring + ombak)
n = int(SR * 9); x = np.arange(n) / SR; nz = rng.standard_normal(n)
lp = np.convolve(nz, np.ones(18) / 18, 'same') - np.convolve(nz, np.ones(160) / 160, 'same')
crowd = lp * np.minimum(1, x / 1.5) * np.minimum(1, (9 - x) / 3) * (1 + .3 * np.sin(2 * np.pi * .7 * x))
add(crowd, REVEAL - .3, 2.2)
mix *= 1 / max(1e-9, np.abs(mix).max()) * .8
fade = np.minimum(1, t / 1.5); mix *= fade[:, None]
pcm = (mix * 32767).astype(np.int16)
with wave.open(OUT, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', OUT, DUR)
