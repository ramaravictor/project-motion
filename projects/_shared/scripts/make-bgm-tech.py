# Backsound orisinal deterministik bergaya "tech / motion graphics viral" (terinspirasi rasa, bukan salinan nada).
# G minor 123 BPM, progresi Gm Eb Bb F. Energi rata (cocok di bawah VO), build + riser di ~88–98 % durasi, ending hit.
#   0–6 %   intro  : pad + arp tersaring
#   6–88 %  groove : kick 4/4, bass sidechain, arp pluck, hat; tiap 8 bar ada variasi (break 1 bar)
#   88–98 % build  : snare roll + riser noise, filter terbuka
#   98–100% hit    : impact + tail
# Pakai: python3 make-bgm-tech.py <out.wav> [durasi=76]   (butuh numpy)
import numpy as np, wave, sys
#   --bpm=<n>  ganti tempo (default 123)   --lembut  drum tipis setengah tempo, arp 8th, build tanpa snare roll rapat
args = [a for a in sys.argv[1:] if not a.startswith('--')]
OUT = args[0]; DUR = float(args[1]) if len(args) > 1 else 76.0
SOFT = '--lembut' in sys.argv
NOHIT = '--tanpa-ledakan' in sys.argv   # buang impact + riser di akhir, ganti pad memudar
BPM = next((float(a.split('=')[1]) for a in sys.argv if a.startswith('--bpm=')), 123.0)
SR = 44100
B = 60 / BPM; bar = 4 * B; N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(123)
mix = np.zeros((N, 2)); duck = np.ones(N)
INTRO, BUILD, HIT = DUR * .06, DUR * .88, DUR * .98

def add(sig, start, gain=1.0, pan=0.0, ducked=True, buf=None):
    i = int(start * SR); j = min(N, i + len(sig))
    if i >= N or j <= i or i < 0: return
    s = sig[:j - i] * gain
    tgt = buf if buf is not None else mix
    tgt[i:j, 0] += s * (1 - pan) * .707; tgt[i:j, 1] += s * (1 + pan) * .707

def saw(f, x, voices=(-.006, 0, .006)):
    return sum(2 * ((f * (1 + d) * x) % 1) - 1 for d in voices) / len(voices)
def lowpass(s, k):
    k = max(1, int(k)); return np.convolve(s, np.ones(k) / k, 'same')
def pad(f, d):
    n = int(SR * d); x = np.arange(n) / SR
    s = lowpass(saw(f, x) + .5 * saw(f * 1.5, x), 14)
    return s * np.minimum(1, x / .4) * np.minimum(1, (d - x) / .5) * .5
def pluck(f, d, bright=1.0):
    n = int(SR * d); x = np.arange(n) / SR
    s = lowpass(saw(f, x, (0,)), 2 + 8 / max(.2, bright)) + .3 * np.sin(2 * np.pi * 2 * f * x)
    return s * np.exp(-x * 9)
def bass(f, d):
    n = int(SR * d); x = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * x) + .35 * lowpass(saw(f, x, (0,)), 20)
    return s * np.minimum(1, x / .005) * np.minimum(1, (d - x) / .02)
def kick():
    x = np.arange(int(SR * .3)) / SR; f = 45 + 120 * np.exp(-x * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 10)
def snare(g=1.0):
    x = np.arange(int(SR * .18)) / SR; nz = rng.standard_normal(len(x))
    return (np.diff(np.concatenate([[0], nz])) * .4 + .5 * np.sin(2 * np.pi * 190 * x)) * np.exp(-x * 25) * g
def hat(o=False):
    x = np.arange(int(SR * (.18 if o else .05))) / SR; nz = rng.standard_normal(len(x))
    return np.diff(np.concatenate([[0], nz])) * np.exp(-x * (18 if o else 80)) * .3

hz = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = [[55, 58, 62], [51, 55, 58], [58, 62, 65], [53, 57, 60]]   # Gm Eb Bb F
ARP = [0, 2, 1, 2, 0, 1, 2, 1, 0, 2, 1, 2, 0, 1, 2, 2]
music = np.zeros((N, 2))
nb = int(DUR / bar) + 1
for b in range(nb):
    t0 = b * bar
    if t0 >= DUR: break
    ch = CH[b % 4]
    intro = t0 < INTRO; build = BUILD <= t0 < HIT; brk = (b % 8 == 7) and not build and not intro
    bright = .4 if intro else (.6 + 1.4 * (t0 - BUILD) / max(1, HIT - BUILD) if build else 1.0)
    add(pad(hz(ch[0]), bar), t0, .09, buf=music); add(pad(hz(ch[2]), bar), t0, .06, pan=.2, buf=music)
    steps = 8 if SOFT else 16
    for k in range(steps):
        n = ch[ARP[k]] + 12 + (12 if k % 8 == 6 and not SOFT else 0)
        add(pluck(hz(n), B * (.9 if SOFT else .45), bright), t0 + k * bar / steps, .07 if not intro else .05, pan=(-.35 if k % 2 else .35), buf=music)
    if SOFT and not intro and not brk:
        for k in range(4):  # bass seperempat, lembut
            add(bass(hz(ch[0] - 24), B * .9), t0 + k * B, .22 if k == 0 else .14, buf=music)
        for k in (0, 2.5):  # kick setengah tempo
            add(kick(), t0 + k * B, .4); duck[int((t0 + k * B) * SR):int((t0 + k * B + B * .3) * SR)] = 0
        add(snare(.6), t0 + 2 * B, .1)
        for k in range(4): add(hat(), t0 + k * B + B / 2, .1, pan=.25)
    elif not intro and not brk:
        for k in range(8):  # bass off-beat 8th
            add(bass(hz(ch[0] - 24), B * .45), t0 + k * B / 2, .32 if k % 2 else .18, buf=music)
        for k in range(4):
            add(kick(), t0 + k * B, .7); duck[int((t0 + k * B) * SR):int((t0 + k * B + B * .5) * SR)] = 0
        for k in (1, 3): add(snare(), t0 + k * B, .25)
        for k in range(8): add(hat(k % 2 == 1), t0 + k * B / 2, .25 if k % 2 else .15, pan=.25)
    if brk:
        add(kick(), t0, .6)
        add(snare(), t0 + 3.5 * B, .2); add(snare(), t0 + 3.75 * B, .25)
    if build and not SOFT:
        div = 8 if t0 < (BUILD + HIT) / 2 else 16
        for k in range(div): add(snare(.6 + .4 * k / div), t0 + k * bar / div, .2)
    elif build:
        for k in range(4): add(snare(.5 + .5 * k / 4), t0 + k * B, .08)
# sidechain: duck musik setelah tiap kick
idx = np.arange(N); env = np.ones(N)
last = -10**9
for i in np.flatnonzero(np.diff(np.concatenate([[1], duck])) < 0): pass
kicks = [k for k in np.flatnonzero((duck[1:] == 0) & (duck[:-1] == 1)) + 1]
if len(duck) and duck[0] == 0: kicks = [0] + kicks
for k in kicks:
    L = int(B * SR); seg = np.minimum(1, (.75 if SOFT else .45) + (.25 if SOFT else .55) * (np.arange(L) / L) ** .6)
    j = min(N, k + L); env[k:j] = np.minimum(env[k:j], seg[:j - k])
mix += music * env[:, None]
# riser noise di build
i0, i1 = int(BUILD * SR), int(HIT * SR)
if i1 > i0 and not NOHIT:
    nz = rng.standard_normal((i1 - i0, 2)); r = np.linspace(0, 1, i1 - i0)
    hp = nz - np.stack([lowpass(nz[:, c], 30) for c in range(2)], 1)
    mix[i0:i1] += hp * (r ** 2)[:, None] * (.05 if SOFT else .12)
# impact di HIT
x = np.arange(int(SR * min(3, DUR - HIT + .01))) / SR
if len(x):
    imp = (np.sin(2 * np.pi * np.cumsum(40 + 80 * np.exp(-x * 8)) / SR) + .3 * lowpass(rng.standard_normal(len(x)), 6)) * np.exp(-x * 1.8)
    if not NOHIT: add(imp, HIT, .45 if SOFT else .9)
    add(pad(hz(43), len(x) / SR), HIT, .15)
mix *= 1 / max(1e-9, np.abs(mix).max()) * .8
mix *= np.minimum(1, t / .8)[:, None] * np.minimum(1, (DUR - t) / (3.0 if NOHIT else .6))[:, None]
pcm = (mix * 32767).astype(np.int16)
with wave.open(OUT, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', OUT, DUR, 'intro/build/hit:', round(INTRO, 1), round(BUILD, 1), round(HIT, 1))
