# Titik 3D -> piksel layar 1080x1920 per frame tiap shot, untuk overlay HTML (garis ukur, label, panah).
#   Blender -b --factory-startup --python proj.py -- <out.json> <fps> [durasi.json]
# Kamera persis sama dengan sekuens.py / potong.py (fungsi yang sama dipanggil), jadi overlay menempel di benda.
import bpy, sys, os, math, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:]
OUTJ, FPS = argv[0], float(argv[1]); DURF = argv[2] if len(argv) > 2 else ''
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'sekuens.py')
s = open(SRC).read().split('T0 = time.time()')[0]
sys.argv = ['blender', '--', '/tmp/_proj-null', '25', str(FPS), 'none', DURF]
g = {'__name__': '__main__', '__file__': SRC}; exec(compile(s, SRC, 'exec'), g)
sc = bpy.context.scene; cam = g['cam']; cd = g['cd']; X = g['X']; XB, YB = g['XB'], g['YB']
sc.render.resolution_percentage = 100
C = lambda i: (X[i - 1] + X[i]) / 2          # tengah pita UEFA ke-i (1..18)
P = {
    's01': {'b0': (X[8], -34, 0), 'b1': (X[8], 34, 0), 'la': (C(8), 4, 0), 'lb': (C(9), 4, 0)},
    's02': {'st1': (-14, -8, 0), 'st2': (12, 6, 0)},
    's03': {'c': (C(6), 0, 0), 'q0': (X[5], -34, 0), 'q1': (X[6], -34, 0), 'q2': (X[6], 34, 0), 'q3': (X[5], 34, 0)},
    's05': {'kiri': (XB - .25, YB + .35, .01), 'kanan': (XB + .25, YB + .35, .01)},
    's06': dict([(f'n{i}', (C(i), 12, 0)) for i in range(1, 19)] +
                [(f'r{i}', (X[i], 21, 0)) for i in range(0, 5)] + [('pa', (X[0], -10, 0)), ('pb', (X[3], -10, 0))]),
    's07': {'o0': (X[7], -34, 0), 'o1': (X[7], 34, 0)},
    's08': dict([('d0', (-52.5, -34, 0)), ('d1', (52.5, 34, 0))] +
                [(f'c{k}', (20 * math.cos(k * math.pi / 12), 20 * math.sin(k * math.pi / 12), 0)) for k in range(24)]),
    's09': {'terang': (C(7), -22, 0), 'gelap': (C(8), -22, 0)},
}
def proj(p):
    v = world_to_camera_view(sc, cam, Vector(p))
    return [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1), 1 if v.z > 0 else 0]
out = {}
for name, (md, fn) in g['SHOTS'].items():
    n = max(2, round(g['DUR'].get(name, 6.0) * FPS)); fr = []
    for f in range(n):
        loc, tgt, lens, rotz = fn(f / (n - 1)); cam.location = loc; cd.lens = lens
        if rotz is not None: cam.rotation_euler = (0, 0, rotz)
        else: g['aim'](cam, tgt)
        bpy.context.view_layer.update()
        fr.append({k: proj(p) for k, p in P.get(name, {}).items()})
    out[name] = {'n': n, 'f': fr}
    print(name, n, flush=True)

# s04: kamera & mesin dari potong.py (tanpa membangun helai: cukup fungsi kamera)
src4 = open(os.path.join(HERE, 'potong.py')).read()
Y0, SPD, T_CUT, FP4 = -6.0, 1.1, 3.6, 15
XS = g['g']['XS']; LW = g['g']['LW']; XL = XS[5]; MXr = XL + LW / 2; yr_at = lambda t: Y0 + SPD * t
def camera(t, yr):
    if t < T_CUT:
        cam.location = (XL - .12, yr - 1.0, .3); tgt = Vector((XL + .32, yr - .25, .0)); cd.lens = 30
    else:
        y0 = yr_at(T_CUT) - 1.6; cam.location = (XL - .25, y0, .62); tgt = Vector((XL + .2, yr - .4, 0)); cd.lens = 24
    g['aim'](cam, tgt)
assert "cam.location = (XL - .12, yr - 1.0, .3)" in src4 and "cam.location = (XL - .25, y0, .62)" in src4, "kamera potong.py berubah"
fr = []
for f in range(108):
    t = f / FP4; yr = yr_at(t); camera(t, yr); bpy.context.view_layer.update()
    y0 = yr_at(T_CUT) - 1.6
    fr.append({'rol': proj((MXr, yr - .33, .13)), 'ka': proj((XL - .35, y0 + 3.0, 0)), 'kb': proj((XL - .35, y0 + 1.6, 0)),
               'ma': proj((MXr, y0 + 1.6, 0)), 'mb': proj((MXr, y0 + 3.0, 0))})
out['s04'] = {'n': 108, 'f': fr}
json.dump(out, open(OUTJ, 'w'), separators=(',', ':'))
print('ok', {k: v['n'] for k, v in out.items()})
