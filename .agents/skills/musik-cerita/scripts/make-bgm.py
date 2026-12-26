# Mesin backsound orisinal deterministik yang mengikuti rencana suasana per scene (bgm-plan.json).
# Pakai: ~/omnivoice/.venv/bin/python -I make-bgm.py <bgm-plan.json> <out.wav|out.mp3>   (butuh numpy; .mp3 lewat ffmpeg)
# Mood: pembuka tumbuh puncak duka tegang bangkit penutup netral. Momen: sorak, fill.
# Tempo dan kunci (bila null di plan) dipilih dari hash `seed`, jadi tiap project beda tapi hasil selalu sama.
import hashlib, json, os, subprocess, sys, wave
import numpy as np

plan = json.load(open(sys.argv[1], encoding='utf-8')); OUT = sys.argv[2]
DUR = float(plan['durasi']); JENIS = plan.get('jenis', 'kisah')
hv = int(hashlib.sha1(str(plan.get('seed', 'musik')).encode()).hexdigest(), 16)
BPM = float(plan.get('bpm') or ((76 + hv % 13) if JENIS == 'kisah' else (86 + hv % 9)))
NAMA = {'Cm': 48, 'C#m': 49, 'Dm': 50, 'Ebm': 51, 'Em': 52, 'Fm': 53, 'F#m': 54, 'Gm': 55, 'G#m': 56, 'Am': 57, 'Bbm': 58, 'Bm': 59}
KEYS = ['Am', 'Dm', 'Em', 'Gm', 'Cm', 'Bm', 'F#m', 'Fm']
KUNCI = plan.get('kunci') or KEYS[(hv >> 4) % len(KEYS)]
ROOT = NAMA[KUNCI]
i_, iv, V_, VI, III, VII = [0, 3, 7], [-7, -4, 0], [-5, -1, 2], [-4, 0, 3], [3, 7, 10], [-2, 2, 5]
PROGS = [[i_, VI, III, VII], [i_, iv, VII, III], [i_, VI, iv, V_], [i_, VII, VI, VII]]
PROG = PROGS[(hv >> 8) % 4]
MELPAT = [[2, 1, 0, 1], [0, 1, 2, 1], [2, 2, 1, 0], [1, 2, 1, 0]][(hv >> 12) % 4]
CHORD_BARS = 2 if JENIS == 'kisah' else 1
SR = 44100; B = 60 / BPM; BAR = 4 * B; N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(hv % 2**32)
mix = np.zeros((N, 2))

#            pad  bass       arp mel   drum    pulse
MOOD = {
    'pembuka': (1.0, 'tidak',  4, 0.0, 'tidak', 0),
    'tumbuh':  (1.0, 'empat',  8, 1.0, 'tidak', 0),
    'puncak':  (1.0, 'empat',  8, 1.3, 'penuh', 0),
    'duka':    (0.8, 'satu',   0, 0.6, 'tidak', 0),
    'tegang':  (0.6, 'denyut', 0, 0.0, 'tom',   1),
    'bangkit': (1.0, 'empat',  8, 1.2, 'penuh', 0),
    'penutup': (0.9, 'satu',   4, 0.7, 'tidak', 0),
    'netral':  (0.9, 'dua',    8, 0.0, 'lembut', 0),
}
SEC = sorted(plan['bagian'], key=lambda b: b['t0'])
def sec_at(x):
    for b in SEC:
        if b['t0'] <= x < b['t1']: return b
    return SEC[-1] if x >= SEC[-1]['t0'] else SEC[0]
RAMP = 1.5
def inten(x):  # intensitas dengan transisi halus 1,5 dtk di batas scene
    b = sec_at(x); v = float(b.get('intensitas', .7)); k = SEC.index(b)
    if k > 0 and x - b['t0'] < RAMP:
        p = float(SEC[k - 1].get('intensitas', .7)); a = (x - b['t0']) / RAMP; v = p + (v - p) * a
    return v

def add(sig, start, gain=1.0, pan=0.0, ikut=True):
    i = int(start * SR); j = min(N, i + len(sig))
    if i >= N or j <= i or i < 0: return
    s = sig[:j - i] * gain * (inten(start) if ikut else 1.0)
    mix[i:j, 0] += s * (1 - pan) * .707; mix[i:j, 1] += s * (1 + pan) * .707

def note(f, d, kind):
    n = int(SR * d); x = np.arange(n) / SR
    if kind == 'pad':
        s = sum(np.sin(2 * np.pi * f * k * x * (1 + dt)) / k for k in (1, 2, 3) for dt in (-.003, .003)) * .25
        a = np.minimum(1, x / .8) * np.minimum(1, (d - x) / 1.0)
    elif kind == 'pluck':
        s = np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * 2 * f * x); a = np.exp(-x * 6)
    elif kind == 'lead':
        vib = 1 + .004 * np.sin(2 * np.pi * 5 * x)
        s = np.sin(2 * np.pi * f * x * vib) + .2 * np.sin(2 * np.pi * 2 * f * x * vib)
        a = np.minimum(1, x / .25) * np.minimum(1, (d - x) / .4)
    else:
        s = np.sin(2 * np.pi * f * x) + .25 * np.sin(2 * np.pi * 2 * f * x); a = np.minimum(1, x / .01) * np.exp(-x * 2.0)
    return s * np.maximum(a, 0)
def kick():
    x = np.arange(int(SR * .35)) / SR; f = 48 + 90 * np.exp(-x * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 9)
def noise_hit(d, decay, g):
    x = np.arange(int(SR * d)) / SR; nz = rng.standard_normal(len(x))
    return np.diff(np.concatenate([[0], nz])) * np.exp(-x * decay) * g
def tom(f0):
    x = np.arange(int(SR * .5)) / SR; f = f0 + 60 * np.exp(-x * 18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 6)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

nb = int(DUR / BAR) + 1
for b in range(nb):
    t0 = b * BAR
    if t0 >= DUR: break
    s = sec_at(t0 + .01); padg, bassm, arpn, melg, drum, pulse = MOOD.get(s['mood'], MOOD['netral'])
    akhir = plan.get('akhir', 'fade') == 'fade' and t0 >= DUR - 2 * BAR
    ch = [ROOT + o for o in (i_ if akhir else PROG[(b // CHORD_BARS) % 4])]
    if b % CHORD_BARS == 0 or akhir:
        for m in ch: add(note(hz(m), CHORD_BARS * BAR, 'pad'), t0, .10 * padg)
    lo = hz(ch[0] - 24)
    if bassm == 'empat':
        for k in range(4): add(note(lo, B * .95, 'bass'), t0 + k * B, .26 if drum == 'penuh' else .18)
    elif bassm == 'dua':
        for k in (0, 2): add(note(lo, B * 1.9, 'bass'), t0 + k * B, .18)
    elif bassm == 'satu':
        add(note(lo, BAR * .9, 'bass'), t0, .11)
    elif bassm == 'denyut':
        for k in range(8): add(note(hz(ROOT - 24), B * .45, 'bass'), t0 + k * B / 2, .2 if k % 2 == 0 else .12)
    if arpn:
        arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]
        for k in range(arpn): add(note(hz(arp[k % 4]), BAR / arpn * 1.6, 'pluck'), t0 + k * BAR / arpn, .06, pan=(-.4 if k % 2 else .4))
    if melg and b % 2 == 1:
        prev = [ROOT + o for o in PROG[((b - 1) // CHORD_BARS) % 4]]
        for k, idx in enumerate(MELPAT): add(note(hz(prev[idx] + 12 + (12 if idx < 2 else 0)), B * 1.8, 'lead'), t0 - BAR + k * 2 * B, .06 * melg, pan=.15)
    if drum == 'penuh':
        for k in (0, 2): add(kick(), t0 + k * B, .45)
        for k in (1, 3): add(noise_hit(.25, 22, .5), t0 + k * B, .15)
        for k in range(8): add(noise_hit(.06, 70, .25), t0 + k * B / 2 + (B * .04 if k % 2 else 0), .38 if k % 2 else .22, pan=.3)
    elif drum == 'lembut':
        for k in (0, 2.5): add(kick(), t0 + k * B, .35)
        for k in range(4): add(noise_hit(.06, 70, .25), t0 + k * B + B / 2, .12, pan=.25)
    elif drum == 'tom':
        for k in (0, 2): add(tom(70), t0 + k * B, .3)
    if pulse:  # nada tinggi tipis berdenyut, memberi rasa waswas
        for k in range(4): add(note(hz(ROOT + 13), B * .4, 'pluck'), t0 + k * B + B / 2, .025, pan=-.2)

# fill tom otomatis saat masuk scene berdrum penuh, plus momen dari plan
for k in range(1, len(SEC)):
    if MOOD.get(SEC[k]['mood'], MOOD['netral'])[4] == 'penuh' and MOOD.get(SEC[k - 1]['mood'], MOOD['netral'])[4] != 'penuh':
        for j, f0 in enumerate((110, 95, 80, 65)): add(tom(f0), SEC[k]['t0'] - B + j * B / 4, .35, pan=-.3 + .2 * j)
for m in plan.get('momen', []):
    if m['jenis'] == 'sorak':
        n = int(SR * 6); x = np.arange(n) / SR; nz = rng.standard_normal(n)
        lp = np.convolve(nz, np.ones(18) / 18, 'same') - np.convolve(nz, np.ones(160) / 160, 'same')
        add(lp * np.minimum(1, x / 1.2) * np.minimum(1, (6 - x) / 2.5) * (1 + .3 * np.sin(2 * np.pi * .7 * x)), m['t'], float(m.get('vol', 1.5)))
    elif m['jenis'] == 'fill':
        for j, f0 in enumerate((110, 95, 80, 65)): add(tom(f0), m['t'] - B + j * B / 4, .35, pan=-.3 + .2 * j)
if plan.get('akhir') == 'hit':
    x = np.arange(int(SR * 2.5)) / SR
    add(np.sin(2 * np.pi * np.cumsum(40 + 80 * np.exp(-x * 8)) / SR) * np.exp(-x * 1.8), DUR - 2.5, .5, ikut=False)

mix *= .8 / max(1e-9, np.abs(mix).max())
mix *= (np.minimum(1, t / 2.0) * np.minimum(1, (DUR - t) / (3.0 if plan.get('akhir', 'fade') == 'fade' else .6)))[:, None]
pcm = (mix * 32767).astype(np.int16)
wav = OUT if OUT.endswith('.wav') else OUT + '.tmp.wav'
with wave.open(wav, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
if wav != OUT:
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-b:a', '192k', OUT], check=True); os.remove(wav)
print(f'ok {OUT}  {DUR:.1f} dtk · {KUNCI} · {BPM:.0f} BPM · progresi {PROGS.index(PROG)} · {len(SEC)} bagian · {len(plan.get("momen", []))} momen')
