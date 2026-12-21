# Waktu subtitle + batas scene dari VO sebenarnya.
#   python3 build-timing.py   (butuh vo.wav atau vo.mp3, wt.json, vo-script.txt, subtitle-en.txt) -> timing.json
# Batas scene = titik tengah 14 jeda panjang (silencedetect -32 dB, >= 1.0 dtk) antar-paragraf.
# Kata VO yang dieja (angka, singkatan) diganti tampilan subtitle; waktunya = waktu kata pertama.
import json, re, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(HERE, f)
src = P('vo.wav') if os.path.exists(P('vo.wav')) else P('vo.mp3')

out = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af', 'silencedetect=noise=-32dB:d=0.5', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
ss = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', out)]
se = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', out)]
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                           capture_output=True, text=True).stdout)
gaps = [(a, b) for a, b in zip(ss, se) if b - a >= 1.0 and b < dur - .05]

def paras(f):
    t = open(P(f)).read().split('\n\n')
    t = [' '.join(l for l in p.splitlines() if l.strip() and not l.startswith('#')) for p in t]
    return [p for p in t if p]
ID, EN = paras('vo-script.txt'), paras('subtitle-en.txt')
WT = json.load(open(P('wt.json')))
assert len(gaps) == len(ID) - 1 == 14, f"jeda {len(gaps)}"
assert len(EN) == len(ID) == len(WT)

DISP = {
    'seribu sembilan ratus tujuh puluh enam': '1976', 'dua ribu dua puluh lima dua puluh enam': '2025-26',
    'dua ribu dua puluh enam': '2026', 'dua ribu sebelas dua belas': '2011-12', 'dua ribu delapan belas': '2018',
    'dua ribu delapan': '2008', 'dua ribu empat': '2004', 'dua ribu dua': '2002', 'sembilan puluh dua': "'92",
    'dua puluh tiga': '23', 'dua puluh lima': '25', 'dua puluh satu': '21', 'tiga puluh enam': '36',
    'delapan belas': '18', 'enam belas': '16', 'dua belas': '12', 'sepuluh februari': '10 Februari',
    'tiga satu': '3-1', 'dua poin': '2 poin', 'tiga musim': '3 musim',
    'pe es em es': 'PSMS', 'i es el': 'ISL', 'en de er ce': 'NDRC',
}
PAT = sorted(((k.split(), v) for k, v in DISP.items()), key=lambda kv: -len(kv[0]))
norm = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())

BND = [0.0] + [round((a + b) / 2, 3) for a, b in gaps] + [round(dur + .6, 2)]
SC = []
for i, (p, w) in enumerate(zip(ID, WT)):
    toks = p.split(); st = list(w['st'])
    assert len(toks) == len(st), f"paragraf {i + 1}: {len(toks)} kata vs {len(st)} waktu"
    lo = gaps[i - 1][1] if i else 0.0                                   # suara paragraf ini baru mulai di akhir jeda
    hi = gaps[i][0] if i < len(gaps) else dur
    for k in range(len(st)):
        st[k] = min(max(st[k], lo + .03 * k), hi - .1)
    for k in range(1, len(st)): st[k] = max(st[k], st[k - 1] + .04)
    words, k = [], 0
    while k < len(toks):
        hitp = next(((pat, v) for pat, v in PAT if [norm(x) for x in toks[k:k + len(pat)]] == pat), None)
        if hitp:
            pat, v = hitp; last = toks[k + len(pat) - 1]; tail = re.sub(r'^.*?([.,?!:]*)$', r'\1', last)
            words.append([v + tail, round(st[k], 3)]); k += len(pat)
        else:
            words.append([toks[k], round(st[k], 3)]); k += 1
    SC.append({'id': f's{i + 1:02d}', 'wt': words, 'en': EN[i], 'end': round(min(hi, w['end']), 3)})

json.dump({'DURATION': BND[-1], 'BND': BND, 'SC': SC}, open(P('timing.json'), 'w'), ensure_ascii=False)
print('durasi VO', dur, '| DURATION', BND[-1])
for i, s in enumerate(SC):
    print(s['id'], f"{BND[i]:7.2f}-{BND[i + 1]:7.2f}", ' '.join(w[0] for w in s['wt'])[:110])
