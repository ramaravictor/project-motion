import re, sys
B = 'projects/sejarah-club/persebaya-2010/'
src = open('projects/sejarah-club/persib-2006/index.html', encoding='utf-8').read().split('\n')
L = lambda a, b: src[a - 1:b]          # baris 1-based inklusif
assert src[110].strip().startswith('/* ===================== SCENES'), src[110]
assert src[294].strip().startswith('// ---------- adegan'), src[294]
assert src[753].strip().startswith('// ---------- Rama stiker'), src[753]

# ---- timing dari vo-script (2,5 kata/detik + jeda 0,6) ----
paras = [p.strip() for p in re.split(r'\n\s*\n', '\n'.join(l for l in open(B + 'vo-script.txt', encoding='utf-8').read().split('\n') if not l.startswith('#'))) if p.strip()]
assert len(paras) == 9, len(paras)
# ---- timing asli: whisper + align (wt.json), batas scene = titik tengah jeda silencedetect ----
import json
WT = json.load(open(B + '_build/wh/wt.json', encoding='utf-8'))
assert len(WT) == 9
for p, w in zip(paras, WT):
    assert len(p.split()) == len(w['words']), (p[:30], len(p.split()), len(w['words']))
BND = [0, 6.41, 19.48, 30.60, 39.81, 52.16, 61.81, 76.05, 92.33]
for i in range(1, 9):
    assert WT[i - 1]['end'] - .6 < BND[i] < WT[i]['st'][0] + .3, (i, BND[i])
DUR = round(101.85 + 1.2, 2)
T0 = BND[:]; T1 = BND[1:] + [DUR]
def wsub(m):
    pi, w, off = int(m.group(1)), m.group(2), float(m.group(3) or 0)
    toks = paras[pi - 1].split(); assert w in toks, (pi, w)
    return f'{WT[pi - 1]["st"][toks.index(w)] - T0[pi - 1] + off:.2f}'
def fill(s):
    s = s.replace('@DUR@', f'{T1[-1]:.2f}')
    s = re.sub(r'@T0:(\d)@', lambda m: f'{T0[int(m.group(1)) - 1]:.2f}', s)
    s = re.sub(r'@T1:(\d)@', lambda m: f'{T1[int(m.group(1)) - 1]:.2f}', s)
    s = re.sub(r'@W:(\d):([^@+]+?)(?:\+([\d.]+))?@', wsub, s)
    assert '@' not in re.sub(r'@ramarvctr_', '', s), re.findall(r'@[^\s]*@', s)[:5]
    return s
scenes = fill(open(B + '_build/scenes.js', encoding='utf-8').read())
world = fill(open(B + '_build/world.js', encoding='utf-8').read())

head = '\n'.join(L(1, 110))
head = head.replace('<title>Persib 2006 · ChillDev</title>', '<title>Persebaya 2010 · ChillDev</title>')
head = re.sub(r'/\* Momen Klub Besar #3.*?\*/', '/* Momen Klub Besar #4 · S9 Stadion malam 3D: Gelora Sriwijaya Jakabaring (style-options/style-brief.md).\n   Stadion ILUSTRASI (three.js) dari foto udara, bukan model ukur. Tanda tangan: stadion ramai lalu kosong; transisi titik LED papan skor. */', head, flags=re.S)
head = head.replace(':root{--pb:#1E5BC6;--pb2:#153F93;--sky:#5FA8FF;--amber:#FFB22E;--ice:#CFE0FF}', ':root{--pb:#1C7A3F;--pb2:#0F5A2C;--sky:#3FE07A;--amber:#FFB22E;--ice:#D8F5E2}')
head = head.replace('rgba(2,6,18,', 'rgba(2,10,8,').replace('rgba(4,10,26,', 'rgba(3,12,8,').replace('rgba(95,168,255,', 'rgba(63,224,122,')
extra = """.chip.red{border-left-color:#ff4b3a}
.tk{position:relative;width:640px;height:150px;background:#f1e6cc;border-radius:10px;box-shadow:0 16px 34px rgba(0,0,0,.55);display:flex;overflow:hidden}
.tk .bar{display:block;width:18px;background:var(--pb);flex:none}
.tk .mn{flex:1;padding:16px 24px}
.tk small{display:block;font:800 20px 'Plus Jakarta Sans',sans-serif;letter-spacing:3px;color:#6a5a3c}
.tk b{display:block;margin-top:6px;font:400 60px/1.05 'Permanent Marker',cursive;color:#1d1a12}
.stp{position:absolute;right:28px;top:40px;padding:0 16px;border:6px solid #c62828;border-radius:8px;font:400 44px/1.3 'Permanent Marker',cursive;color:#c62828;opacity:0}
.score{display:flex;align-items:center;gap:24px;padding:12px 26px;background:rgba(3,12,8,.88);border-top:6px solid var(--pb);box-shadow:0 10px 24px rgba(0,0,0,.4)}
.score b{font:400 112px/1 'Share Tech Mono',monospace;color:#fff;text-shadow:0 0 18px rgba(63,224,122,.6)}
.score span{font:800 26px/1.5 'Plus Jakarta Sans',sans-serif;color:var(--ice);letter-spacing:3px;text-align:center}
.tbl{width:640px;background:rgba(3,12,8,.88);border-top:6px solid var(--pb);padding:8px 24px 10px;box-shadow:0 10px 24px rgba(0,0,0,.4)}
.tbl .r{display:grid;font:400 42px/1.5 'Share Tech Mono',monospace;color:#d9e6dd}
.tbl.c3 .r{grid-template-columns:70px 1fr 110px}.tbl.c4 .r{grid-template-columns:70px 1fr 110px 110px}
.tbl .r span:nth-child(n+3){text-align:right}
.tbl .h{font:800 20px/2.2 'Plus Jakarta Sans',sans-serif;letter-spacing:3px;color:#8fb59c}
.tbl .me{color:#ff6a58}.tbl .up{color:var(--sky)}
"""
head = head.replace('/* ===== akhir dunia ===== */', extra + '/* ===== akhir dunia ===== */')
head = re.sub(r'\s*<div id="map">.*?</div>\n', '\n', head)
assert 'id="map"' not in head

mid = '\n'.join(L(168, 294))
mid = re.sub(r"const TAGS = \{.*?\};", "const TAGS = { s01: 'Persebaya · 2010', s02: 'Liga Super 2009/10', s03: 'Persik vs Persebaya', s04: 'Stadion Brawijaya', s05: 'Jakabaring',\n    s06: 'Keputusan liga', s07: 'Hitungan sendiri', s08: 'Sesudahnya', s09: 'Momen Klub Besar' };", mid, flags=re.S)
anchor = "      el.querySelectorAll('[data-in]')"
assert anchor in mid
slide = "((1 - a) * 60 * side).toFixed(1)"
assert slide in mid
mid = mid.replace(slide, "((1 - a) * -40 * side).toFixed(1)")  # masuk dari arah tengah: tidak pernah keluar safe zone
mid = mid.replace(anchor,"      el.querySelectorAll('[data-st]').forEach(p => { const a = clamp01((lt - +p.dataset.st) / .22), e = easeOut(a);\n        p.style.opacity = (a > 0 ? Math.min(1, a * 3) : 0).toFixed(3); p.style.transform = `rotate(-8deg) scale(${(1.9 - .9 * e).toFixed(4)})`; });\n" + anchor, 1)
wa, wb = mid.index('  // tanda tangan: sapuan'), mid.index('  c += (h12(floor(gl_FragCoord.xy) + seed')
mid = mid[:wa] + """  // tanda tangan: layar berubah jadi titik LED papan skor (hijau/amber) lalu terbuka lagi, dari atas ke bawah
  if (wipe > -0.5) {
    vec2 cell = vec2(27.0), id = floor(gl_FragCoord.xy / cell), f = fract(gl_FragCoord.xy / cell);
    float d = 1.0 - id.y * cell.y / res.y, k = wipe * 1.6 - d * 0.6 - h12(id) * 0.35;
    float cov = smoothstep(0.0, 0.15, k) * (1.0 - smoothstep(0.55, 0.75, k));
    float m = (1.0 - smoothstep(0.44 * cov - 0.05, 0.44 * cov, length(f - 0.5))) * step(0.02, cov);
    vec3 dc = mix(vec3(.13, .9, .38), vec3(1.0, .68, .12), step(0.82, h12(id + 3.0)));
    c = mix(c, dc * (0.7 + 0.5 * cov), m);
  }
""" + mid[wb:]
tail = '\n'.join(L(754, len(src)))
out = '\n'.join([head, scenes, mid, world, '', tail])
for bad in ['Persib', 'persib', 'LOGO', 'bobotoh', 'BOBOTOH']:
    if bad in out: print('SISA', bad, [l.strip()[:90] for l in out.split('\n') if bad in l][:4])
open(B + 'index.html', 'w', encoding='utf-8').write(out)
print('ok', T0, T1)
