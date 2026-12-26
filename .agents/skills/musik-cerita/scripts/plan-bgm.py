# Draf rencana musik dari cerita: baca vo-script.txt + batas scene, beri label suasana per scene, tulis bgm-plan.json.
# Label dari kata kunci hanya DRAF. Agen wajib membaca ceritanya sendiri dan mengoreksi mood/intensitas/momen.
# Pakai: python3 plan-bgm.py projects/<nama> [--jenis kisah|dev] [--bnd 0,11.5,25.6,...] [--out bgm-plan.json]
# Batas scene diambil berurutan dari: --bnd, BND0 di index.html, silencedetect vo.mp3, lalu estimasi 2,5 kata/dtk.
import json, os, re, subprocess, sys

args = sys.argv[1:]
def opt(k, d=None):
    return args[args.index(k) + 1] if k in args and args.index(k) + 1 < len(args) else d
proj = next(a for a in args if not a.startswith('--') and a not in (opt('--jenis'), opt('--bnd'), opt('--out')))
jenis = opt('--jenis', 'kisah')
out = opt('--out', os.path.join(proj, 'bgm-plan.json'))

# 1. paragraf VO
txt = open(os.path.join(proj, 'vo-script.txt'), encoding='utf-8').read()
lines = [l for l in txt.splitlines() if not l.lstrip().startswith('#')]
paras = [p.strip().replace('\n', ' ') for p in re.split(r'\n\s*\n', '\n'.join(lines)) if p.strip()]
n = len(paras)

# 2. batas scene
def durasi(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True)
    return float(r.stdout.strip())
bnd, sumber = None, ''
if opt('--bnd'):
    bnd, sumber = [float(x) for x in opt('--bnd').split(',')], '--bnd'
if bnd is None and os.path.exists(os.path.join(proj, 'index.html')):
    m = re.search(r'BND0\s*=\s*\[([\d.,\s]+)\]', open(os.path.join(proj, 'index.html'), encoding='utf-8').read())
    if m and len(m.group(1).split(',')) == n + 1:
        bnd, sumber = [float(x) for x in m.group(1).split(',')], 'BND0 index.html'
vo = os.path.join(proj, 'vo.mp3')
if bnd is None and os.path.exists(vo):
    D = durasi(vo)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', vo, '-af', 'silencedetect=noise=-32dB:d=0.22', '-f', 'null', '-'], capture_output=True, text=True)
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r.stderr)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r.stderr)]
    gaps = [(e - s, (s + e) / 2) for s, e in zip(st, en) if s > 0.3 and e < D - 0.3]
    if len(gaps) >= n - 1:
        mids = sorted(m for _, m in sorted(gaps, reverse=True)[:n - 1])
        bnd, sumber = [0.0] + mids + [D], 'silencedetect vo.mp3'
if bnd is None:
    t, bnd = 0.0, [0.0]
    for p in paras:
        t += len(p.split()) / 2.5 + 0.4; bnd.append(round(t, 2))
    sumber = 'estimasi 2,5 kata/dtk'

# 3. label suasana dari kata kunci (draf)
KW = {
    'duka': ['wafat', 'meninggal', 'tragedi', 'duka', 'sedih', 'kehilangan', 'bangkrut', 'degradasi', 'turun ke', 'turun kasta', 'jatuh', 'bubar', 'korban', 'tewas'],
    'tegang': ['sanksi', 'rusuh', 'kerusuhan', 'konflik', 'dibekukan', 'dualisme', 'skandal', 'suap', 'ricuh', 'mogok', 'krisis', 'tunggak', 'larangan', 'diskualifikasi'],
    'puncak': ['juara', 'gelar', 'trofi', 'menang', 'kasta tertinggi', 'promosi', 'rekor', 'final', 'gol'],
    'bangkit': ['bangkit', 'membangkitkan', 'kembali', 'comeback', 'lagi ke', 'naik lagi'],
    'tumbuh': ['naik', 'tumbuh', 'peringkat', 'semifinal', 'mulai', 'berkembang', 'pertama'],
}
if jenis == 'dev':
    KW = {'puncak': ['ternyata', 'hasilnya', 'gratis', 'rilis', 'sekarang bisa'], 'tegang': ['bahaya', 'bocor', 'hack', 'error', 'rungkad', 'boncos']}
INT = {'pembuka': .55, 'tumbuh': .7, 'puncak': 1.0, 'duka': .35, 'tegang': .6, 'bangkit': .85, 'penutup': .6, 'netral': .65}
bagian, momen = [], []
for i, p in enumerate(paras):
    low = p.lower()
    skor = {m: sum(low.count(k) for k in ks) for m, ks in KW.items()}
    best = max(skor, key=lambda m: skor[m]) if max(skor.values()) else ('netral' if jenis == 'dev' else 'tumbuh')
    if i == 0: best = 'pembuka'
    if i == n - 1 and n > 2: best = 'penutup'
    t0, t1 = round(bnd[i], 2), round(bnd[i + 1], 2)
    bagian.append({'t0': t0, 't1': t1, 'mood': best, 'intensitas': INT[best], 'teks': p[:70]})
    if best == 'puncak' and jenis == 'kisah' and any(k in low for k in ('juara', 'gol', 'menang')):
        momen.append({'t': round(t0 + .65 * (t1 - t0), 2), 'jenis': 'sorak'})
plan = {'durasi': round(bnd[-1], 2), 'jenis': jenis, 'seed': os.path.basename(os.path.abspath(proj)),
        'bpm': None, 'kunci': None, 'akhir': 'fade', 'sumber_batas': sumber, 'bagian': bagian, 'momen': momen}
json.dump(plan, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'tulis {out}  ({n} scene, batas dari {sumber}, durasi {plan["durasi"]} dtk)')
for b in bagian: print(f"  {b['t0']:7.2f}–{b['t1']:7.2f}  {b['mood']:8s} {b['intensitas']:.2f}  {b['teks'][:55]}")
for m in momen: print(f"  momen {m['jenis']} @ {m['t']}")
print('DRAF: baca ceritanya dan koreksi mood/intensitas/momen sebelum render musik.')
