# Backsound orisinal deterministik untuk Barito Putera (salinan make-bgm.py skill, disesuaikan alur cerita):
# D minor 88 BPM. Pad sepanjang video; arpeggio di bagian asal-usul; drum di kebangkitan → juara (s09–s11) dan kebangkitan ulang (s14–s15);
# bagian jatuh (s07–s08) dan turun kasta (s13) lebih tipis; bagian pendiri wafat (s12) cuma pad pelan. Sorakan singkat hanya di gol juara 2012.
# Pakai: python3 make-bgm.py <out.wav> <durasi>   (butuh numpy)
import numpy as np, wave, sys
SR, BPM, DUR = 44100, 88.0, float(sys.argv[2]); OUT = sys.argv[1]
B = 60 / BPM; N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(21)
mix = np.zeros((N, 2))
# batas scene dari VO (world.js BND)
BND = [0, 11.5, 25.61, 36.42, 49.21, 62.06, 69.27, 76.66, 83.83, 91.17, 101.94, 112.34, 116.53, 129.75, 143.12, 158.6]
FALL0, FALL1 = BND[6], BND[8]          # s07–s08 kalah semifinal, terjun
RISE0, PEAK, PEAK1 = BND[8], BND[9], BND[11]   # s09 kebangkitan, s10–s11 juara & kasta tertinggi
DUKA0, DUKA1 = BND[11], BND[12]        # s12 pendiri wafat
TURUN0, TURUN1 = BND[12], BND[13]      # s13 turun kasta
BANGKIT = BND[13]                      # s14–s15
def env_at(x):
    return np.interp(x, [0, 11, 12, BND[5], BND[6], FALL0 + 1, FALL1 - 1, RISE0 + 1, PEAK, PEAK + 2, PEAK1 - 1, DUKA0 + .5, DUKA1 - .5, TURUN0 + 1, TURUN1 - 1, BANGKIT + 1, DUR - 3, DUR],
                     [.55, .6, .5, .55, .7, .45, .4, .6, .9, 1.15, 1.0, .3, .3, .45, .45, .7, .8, 0])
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
    return np.diff(np.concatenate([[0], nz])) * np.exp(-x * 22) * .5
def hat():
    x = np.arange(int(SR * .06)) / SR; nz = rng.standard_normal(len(x))
    return np.diff(np.concatenate([[0], nz])) * np.exp(-x * 70) * .25
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = [[50, 53, 57], [46, 50, 53], [48, 52, 55], [45, 49, 52]]          # Dm Bb C A
bar = 4 * B; nbars = int(DUR / bar) + 1
for b in range(nbars):
    t0 = b * bar; ch = CH[(b // 2) % 4]
    if t0 >= DUR: break
    duka = DUKA0 - bar * .5 <= t0 < DUKA1
    sepi = duka or FALL0 <= t0 < FALL1 or TURUN0 <= t0 < TURUN1
    drum = (RISE0 - .5 <= t0 and t0 + bar <= DUKA0 - .5) or (BANGKIT - .5 <= t0)
    if b % 2 == 0:
        for m in ch: add(note(hz(m + 12), 2 * bar, 'pad'), t0, .10)
    if not duka:
        for k in range(1 if sepi else 4): add(note(hz(ch[0] - 12), B * .95, 'bass'), t0 + k * B, .15 if sepi else .28)
    arp = [ch[0] + 24, ch[1] + 24, ch[2] + 24, ch[1] + 24]
    if t0 > 2 and not sepi:
        for k in range(8): add(note(hz(arp[k % 4]), B * .5, 'pluck'), t0 + k * B / 2, .06, pan=(-.4 if k % 2 else .4))
    if drum:
        for k in (0, 2): add(kick(), t0 + k * B, .45)
        for k in (1, 3): add(clap(), t0 + k * B, .16)
        for k in range(8): add(hat(), t0 + k * B / 2 + (B * .04 if k % 2 else 0), .4 if k % 2 else .25, pan=.3)
# sorakan singkat di "Juara Divisi Utama" (s10, ±70 % durasi scene)
n = int(SR * 6); x = np.arange(n) / SR; nz = rng.standard_normal(n)
lp = np.convolve(nz, np.ones(18) / 18, 'same') - np.convolve(nz, np.ones(160) / 160, 'same')
crowd = lp * np.minimum(1, x / 1.2) * np.minimum(1, (6 - x) / 2.5) * (1 + .3 * np.sin(2 * np.pi * .7 * x))
add(crowd, PEAK + (BND[10] - PEAK) * .68, 1.6)
mix *= 1 / max(1e-9, np.abs(mix).max()) * .8
fade = np.minimum(1, t / 1.5); mix *= fade[:, None]
pcm = (mix * 32767).astype(np.int16)
with wave.open(OUT, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', OUT, DUR)
