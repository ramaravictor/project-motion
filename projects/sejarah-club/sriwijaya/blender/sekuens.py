# Render sekuens kamera bergerak per scene dari builder yang sudah disetujui.
#   Blender -b --factory-startup --python sekuens.py -- <builder> <mode> <out-root> <RES%> <fps> <shot,..|all> [durasi.json]
#   builder: jakabaring | peta | tangga     mode: siang | bola | peta
# Builder di-exec dengan filter kamera "zz" (tidak ada studi yang dirender), lalu SHOTS[builder:mode] dianimasikan.
# Gerak = fungsi murni dari indeks frame (deterministik). Output: <out-root>/<shot>/0001.jpg ...
import bpy, sys, os, math, json, time
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
BUILDER, MODE, ROOT, RES, FPS = argv[0], argv[1], argv[2], int(argv[3]), float(argv[4])
WANT = None if argv[5] == 'all' else set(argv[5].split(','))
DUR = json.load(open(argv[6])) if len(argv) > 6 and argv[6] else {}
HERE = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(HERE, BUILDER + '.py')
g = {'__file__': src, '__name__': '__main__'}
sys.argv = ['blender', '--', '/tmp/_sekuens-null', str(RES), 'zz', MODE]
exec(compile(open(src).read(), src, 'exec'), g)

sc = bpy.context.scene; r = sc.render
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 86
try: sc.eevee.taa_render_samples = 32
except Exception: pass
cam = sc.camera; cd = cam.data; cd.clip_start = .05

def V(x):
    if isinstance(x, dict):
        off = Vector(x.get('off', (0, 0, 0)))
        if 'city' in x: return Vector(g['M'](*g['CITY'][x['city']])) + off
        if 'geo' in x: return Vector(g['P'](*x['geo'])) + off
        if 'on' in x: return Vector(g['emblem_on'](x['on'])) + off
    return Vector(x)
def ease(e, k):
    if k == 'lin': return e
    if k == 'out': return 1 - (1 - e) ** 3
    if k == 'in': return e ** 3
    return e * e * (3 - 2 * e)
def win(e, w): return min(1, max(0, (e - w[0]) / max(1e-6, w[1] - w[0])))
lerp = lambda a, b, k: a + (b - a) * k

# key = (loc, tgt, lens). orbit = derajat putar loc mengelilingi tgt (sumbu z). st = keadaan tangga awal/akhir.
S = {}
S['jakabaring:siang'] = {
    's01': dict(a=((260, -330, 210), (0, 0, 8), 30), b=((180, -235, 120), (0, 0, 10), 30), orbit=10),
    's04': dict(a=((120, -170, 70), (20, 0, 18), 22), b=((152, -80, 10), (128, -30, 34), 22)),        # stadion -> obor PON (garis pandang bebas tiang 104,-80)
    's06': dict(a=((30, -41.5, 1.6), (-60, 40, 8), 20), b=((-8, -41.5, 1.6), (-80, 40, 8), 20)),       # dolly lintasan
    's07': dict(a=((6, -74, 17.6), (0, 0, 0), 22), b=((4, -58, 11), (0, 0, 2), 24)),                   # tribun turun ke lapangan
    's09': dict(a=((0, -30, 1.7), (0, -64, 30), 16), b=((0, -44, 1.7), (0, -64, 44), 16)),             # mendongak ke atap
    's10': dict(a=((130, -185, 30), (0, 0, 8), 26), b=((95, -150, 22), (0, 0, 10), 28)),               # dari LRT
    's15': dict(a=((150, -165, 48), (0, 15, 14), 22), b=((150, -165, 90), (0, 0, 8), 24), orbit=-28),
}
S['peta:peta'] = {
    's02': dict(a=((10, -130, 120), (0, -10, 0), 28), b=({'city': 'jaktim', 'off': (6, -20, 14)}, {'city': 'jaktim', 'off': (0, 0, 2.5)}, 24)),
    's03': dict(a=({'city': 'jaktim', 'off': (6, -20, 16)}, {'city': 'jaktim', 'off': (0, 0, 2.5)}, 24),
                b=({'city': 'solo', 'off': (12, -20, 13)}, {'city': 'solo', 'off': (0, 0, 2.5)}, 24)),
    's05': dict(a=({'city': 'solo', 'off': (18, -22, 30)}, {'city': 'palembang', 'off': (0, 0, 3)}, 30),
                b=({'city': 'palembang', 'off': (12, -18, 16)}, {'city': 'palembang', 'off': (0, 0, 3)}, 24)),
}
S['peta:bola'] = {
    's08': dict(a=({'geo': (103, -8, 14)}, {'geo': (104.75, -2.98)}, 26), b=({'geo': (122, 12, 40)}, (0, 0, 0), 50)),  # Palembang -> Osaka/Seoul
}
E = lambda n: {'on': n}
S['tangga:siang'] = {
    's01': dict(a=((62, -56, 32), (18, 0, 7), 32), b=((52, -46, 24), (18, 0, 7), 30),
                st=(dict(em=E(0)), dict(em=E(3), emrot=-6.28)), sw=(.35, .9), hop=4.0),
    's11': dict(a=((14, -22, 23), (5, 0, 15), 26), b=((28, -40, 20), (9, 0, 9), 26),
                st=(dict(em=E(0), retak=True), dict(em=E(1), emrot=-3.14, col=.6)), sw=(.25, .8), hop=3.0),
    's12': dict(a=((22, -40, 14), (15, 0, 10), 28), b=((34, -36, 12), (25, 0, 7), 28),
                st=(dict(em=E(1), col=.6), dict(em=E(2), emrot=-3.14, col=.75)), sw=(.4, .85), hop=3.0),
    's13': dict(a=((38, -26, 15), (25, 0, 9), 26), b=((45, -15, 8), (35, -1, 5.6), 30),
                st=(dict(em=E(2), col=.75, palu=60), dict(em=E(3), emrot=-3.14, col=1.0, palu=-8)), sw=(.15, .75), hop=3.0, palu_w=(0, .2)),
    's14': dict(a=((20, -2, 60), (20, 0, 0), 32), b=((20, -2, 110), (20, 0, 0), 32), rotz=math.pi / 2,
                st=(dict(em=E(3), col=1.0), dict(em=E(3), col=1.0))),
}

def state(sp, e):
    a, b = sp['st']; k = ease(win(e, sp.get('sw', (0, 1))), 'io')
    ea, eb = V(a['em']), V(b['em'])
    em = ea.lerp(eb, k) + Vector((0, 0, sp.get('hop', 0) * math.sin(math.pi * k)))
    palu = None
    if 'palu' in a:
        kp = ease(win(e, sp.get('palu_w', (0, 1))), 'in'); palu = lerp(a['palu'], b.get('palu', a['palu']), kp)
    g['set_state'](em, lerp(a.get('emrot', 0), b.get('emrot', 0), k), lerp(a.get('col', 0), b.get('col', 0), k), a.get('retak', False) and k < .02, palu)

T0 = time.time()
for name, sp in S.get(BUILDER + ':' + MODE, {}).items():
    if WANT and name not in WANT: continue
    n = max(2, round(DUR.get(name, 9.0) * FPS)); out = os.path.join(ROOT, name); os.makedirs(out, exist_ok=True)
    (la, ta, fa), (lb, tb, fb) = sp['a'], sp['b']; la, ta, lb, tb = V(la), V(ta), V(lb), V(tb)
    for f in range(n):
        e = f / (n - 1); k = ease(e, sp.get('ease', 'io'))
        loc, tgt = la.lerp(lb, k), ta.lerp(tb, k)
        if sp.get('orbit'):
            th = math.radians(sp['orbit']) * k; d = loc - tgt
            loc = tgt + Vector((d.x * math.cos(th) - d.y * math.sin(th), d.x * math.sin(th) + d.y * math.cos(th), d.z))
        cam.location = loc; cd.lens = lerp(fa, fb, k)
        if 'rotz' in sp: cam.rotation_euler = (0, 0, sp['rotz'])
        else: g['aim'](cam, tuple(tgt))
        if 'st' in sp: state(sp, e)
        r.filepath = os.path.join(out, f"{f + 1:04d}.jpg"); bpy.ops.render.render(write_still=True)
    print(f"{name} {n} frame {time.time() - T0:.0f} dtk", flush=True)
print(f"selesai {time.time() - T0:.0f} dtk")
