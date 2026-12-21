#!/usr/bin/env python3
# index.src.html + kerangka aturan dari index Sriwijaya (CSS header/Rama/panel, header, Rama stiker, cek aturan, preview)
# + timing.json + wt.json + assets/proj.json (+ envelope yang sudah tertanam) -> index.html
#   python3 make-index.py
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
P = lambda *f: os.path.join(H, *f)
b = open(P('..', 'sejarah-club', 'sriwijaya', 'index.html')).read().replace('../../_shared/', '../_shared/')

def cut(a, z, incl=False):
    i = b.index(a); j = b.index(z, i)
    if incl: j = b.index('\n', j) + 1
    return b[i:j]
css = cut('#safe{', 'body.render #ctrl', True)
hdr = cut('    <div class="hdr">', '    <div id="copy">').rstrip() + '\n'
rama = cut('  // ---------- Rama stiker ----------', '  // ---------- kontrak seek')
checks = cut('  // ---------- Cek Aturan Video v2 ----------', "  seekTo(Number(Q.get('t'))")
prev = cut('<script id="preview-only">', '</body>')

timing = json.load(open(P('timing.json')))
wt = json.load(open(P('wt.json'))) if os.path.exists(P('wt.json')) else None
# Subtitle menulis angka ("18", "5,5"), script menulis ucapannya. Peta: indeks kata subtitle -> indeks kata script.
SUBMAP = {5: list(range(0, 6)) + [7] + list(range(8, 15)) + list(range(17, 24))}   # scene 6 (indeks 5)
if wt:
    wt = [[p['st'][k] for k in SUBMAP[i]] if i in SUBMAP else p['st'] for i, p in enumerate(wt)]
proj = json.load(open(P('assets', 'proj.json')))
env = '[]'
if os.path.exists(P('index.html')):
    m = re.search(r'/\*ENV\*/([\s\S]*?)/\*ENV\*/', open(P('index.html')).read())
    if m: env = m.group(1)
src = open(P('index.src.html')).read()
for k, v in (('/*@CSS@*/', css), ('<!--@HDR@-->', hdr), ('/*@TIMING@*/null', json.dumps(timing)), ('/*@WT@*/null', json.dumps(wt)),
             ('/*@PROJ@*/null', json.dumps(proj, separators=(',', ':'))), ('/*ENV*/[]/*ENV*/', '/*ENV*/' + env + '/*ENV*/'),
             ('/*@RAMA@*/', rama), ('/*@CHECKS@*/', checks), ('<!--@PREVIEW@-->', prev)):
    assert k in src, k
    src = src.replace(k, v, 1)
open(P('index.html'), 'w').write(src)
print('index.html', len(src) // 1024, 'KB | envelope', 'ada' if env != '[]' else 'kosong', '| wt', 'ada' if wt else 'estimasi')
