# index.src.html + kerangka Borneo (header, CSS Rama/panel, Rama stiker, cek aturan, preview) + timing.json + jumlah frame -> index.html
#   python3 make-index.py      (envelope /*ENV*/ yang sudah tertanam di index.html dipertahankan)
import json, os, re, glob
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *f: os.path.join(HERE, *f)
b = open(P('..', 'borneo', 'index.html')).read()

def cut(a, z, incl=False):
    i = b.index(a); j = b.index(z, i)
    if incl: j = b.index('\n', j) + 1
    return b[i:j]
css = cut('#safe{', 'body.render #ctrl', True)
hdr = cut('    <div class="hdr">', '    <div id="copy">')
rama = cut('  // ---------- Rama stiker ----------', '  // ---------- kontrak seek ----------')
checks = cut('  // ---------- Cek Aturan Video v2 ----------', "  seekTo(Number(Q.get('t'))")
prev = cut('<script id="preview-only">', '</body>')

timing = json.load(open(P('timing.json')))
dur = json.load(open(P('blender', 'durasi.json'))); dur1 = json.load(open(P('blender', 'durasi-s01-separuh.json')))
SHOTS = {'peta': ['s02', 's03', 's05'], 'bola': ['s08'], 'stadion': ['s01', 's04', 's06', 's07', 's09', 's10', 's15'],
         'tangga': ['s01', 's11', 's12', 's13', 's14']}
seqn, kurang = {}, []
for bld, shots in SHOTS.items():
    d = dur1 if bld in ('stadion', 'tangga') else dur
    for s in shots:
        n = max(2, round(d[s] * 12)); have = len(glob.glob(P('seq', bld, s, '*.jpg')))
        seqn[f'{bld}/{s}'] = n
        if have < n: kurang.append(f'{bld}/{s} {have}/{n}')

src = open(P('index.src.html')).read()
env = '[]'
if os.path.exists(P('index.html')):
    m = re.search(r'/\*ENV\*/([\s\S]*?)/\*ENV\*/', open(P('index.html')).read())
    if m: env = m.group(1)
for k, v in (('/*@CSS@*/', css), ('<!--@HDR@-->', hdr), ('/*@TIMING@*/null', json.dumps(timing, ensure_ascii=False)),
             ('/*@SEQN@*/null', json.dumps(seqn)), ('/*ENV*/[]/*ENV*/', '/*ENV*/' + env + '/*ENV*/'),
             ('/*@RAMA@*/', rama), ('/*@CHECKS@*/', checks), ('<!--@PREVIEW@-->', prev)):
    assert k in src, k
    src = src.replace(k, v, 1)
open(P('index.html'), 'w').write(src)
print('index.html', len(src), 'byte |', len(seqn), 'sekuens | envelope', 'ada' if env != '[]' else 'kosong')
if kurang: print('frame belum lengkap:', ', '.join(kurang))
