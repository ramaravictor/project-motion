# Backsound orisinal deterministik untuk Persela (salinan make-bgm.py skill, disesuaikan):
# pad sepanjang video, arpeggio di luar bagian duka, drum hanya di bagian kebangkitan (scene 4-6),
# bagian Choirul Huda (scene 7-9) cuma pad pelan, tanpa sorakan penonton.
# Pakai: python3 make-bgm.py <out.wav> <durasi> [detik_puncak] [detik_cta]   (butuh numpy)
import numpy as np, wave, sys
SR, BPM, DUR = 44100, 84.0, float(sys.argv[2]); OUT = sys.argv[1]
B = 60 / BPM; N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(7)
mix = np.zeros((N, 2))
REVEAL = float(sys.argv[3]) if len(sys.argv) > 3 else DUR * .8
CTA = float(sys.argv[4]) if len(sys.argv) > 4 else DUR * .93
RISE, DUKA, DUKA_END = 65.58, 99.8, 127.08
def env_at(x):   # intensitas per waktu: intro lembut, utama, puncak, outro
    return np.interp(x, [0, 8.3, RISE, 80.05, 92.56, DUKA - 1, DUKA + 1, DUKA_END - 1, DUKA_END + 1, DUR - 3, DUR], [.4, .55, .8, 1, .9, .85, .32, .32, .5, .55, 0])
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
    for k in range(4 if not (DUKA - bar <= t0 < DUKA_END) else 1): add(note(hz(ch[0] - 24), B * .95, 'bass'), t0 + k * B, .30 if not (DUKA - bar <= t0 < DUKA_END) else .15)
    arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]
    duka = DUKA - bar <= t0 < DUKA_END
    if t0 > 8 and not duka:
        for k in range(8): add(note(hz(arp[k % 4]), B * .5, 'pluck'), t0 + k * B / 2, .06, pan=(-.4 if k % 2 else .4))
    if RISE - .5 <= t0 and t0 + bar <= DUKA - .5:
        for k in (0, 2): add(kick(), t0 + k * B, .45)
        for k in (1, 3): add(clap(), t0 + k * B, .16)
        for k in range(8): add(hat(), t0 + k * B / 2 + (B * .04 if k % 2 else 0), .4 if k % 2 else .25, pan=.3)
# sorakan penonton di puncak (noise disaring + ombak)
n = int(SR * 9); x = np.arange(n) / SR; nz = rng.standard_normal(n)
lp = np.convolve(nz, np.ones(18) / 18, 'same') - np.convolve(nz, np.ones(160) / 160, 'same')
crowd = lp * np.minimum(1, x / 1.5) * np.minimum(1, (9 - x) / 3) * (1 + .3 * np.sin(2 * np.pi * .7 * x))
# (sorakan dimatikan: tidak pantas untuk kisah duka)
mix *= 1 / max(1e-9, np.abs(mix).max()) * .8
fade = np.minimum(1, t / 1.5); mix *= fade[:, None]
pcm = (mix * 32767).astype(np.int16)
with wave.open(OUT, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', OUT, DUR)
