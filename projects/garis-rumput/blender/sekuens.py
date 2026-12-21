# Sekuens kamera bergerak per scene (stadion koreo siang + 18 pita UEFA). s04 dirender terpisah oleh potong.py.
#   Blender -b --factory-startup --python sekuens.py -- <out-root> <RES%> <fps> <shot,..|all> [durasi.json]
# Gerak = fungsi murni dari indeks frame (deterministik). Output: <out-root>/<shot>/0001.jpg ...
import bpy, sys, os, math, json, time
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
ROOT, RES, FPS = argv[0], int(argv[1]), float(argv[2])
WANT = None if argv[3] == 'all' else set(argv[3].split(','))
DUR = json.load(open(argv[4])) if len(argv) > 4 and argv[4] else {}
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'stadion-rumput.py')
src = open(SRC).read().split('# ---------- kamera per scene ----------')[0]
sys.argv = ['blender', '--', '/tmp/_sekuens-null', str(RES)]
g = {'__name__': '__main__', '__file__': SRC}
exec(compile(src, SRC, 'exec'), g)
sc = bpy.context.scene; aim = g['aim']; X = g['X']; XB, YB = g['XB'], g['YB']
r = sc.render; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 86
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_end = 3000

OBJ = bpy.data.objects
def mode(m):
    OBJ["Penonton"].hide_render = m != 'laga'
    OBJ["LapanganPita"].hide_render = False; OBJ["LapanganPotong"].hide_render = True
    for o in g['MESIN']: o.hide_render = True
    g['HELAI'].hide_render = m != 'makro'
    cd.dof.use_dof = m == 'makro'; cd.clip_start = .005 if m == 'makro' else .05
    if m == 'makro': cd.dof.aperture_fstop = 4.0

def ease(e): return e * e * (3 - 2 * e)
L = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b))
lin = lambda a, b, k: a + (b - a) * k

def s03(e):                        # orbit 180° (elips, tetap di dalam mangkuk), pita bertukar terang/gelap
    k = ease(e); a0 = math.atan2(-45, -35); th = a0 + math.pi * k
    return (57 * math.cos(th), 46 * math.sin(th), 30 + 4 * math.sin(math.pi * k)), (0, 0, 0), 24, None

def key(a, b, la, lb, ta=None, tb=None, rotz=None):
    def f(e):
        k = ease(e); return L(a, b, k), (L(ta, tb, k) if ta else None), lin(la, lb, k), rotz
    return f

SHOTS = {
    's01': ('laga', key((-40, -120, 150), (-30, -92, 112), 30, 30, (0, -4, 0), (0, 0, 0))),          # drone push-in
    's02': ('laga', key((5, -63.1, 9.4), (11, -63.1, 9.4), 24, 24, (-10, 0, 1.0), (-2, 0, 1.0))),     # balik kursi, pan kanan
    's03': ('laga', s03),
    's05': ('makro', key((XB + .03, YB - .42, .1), (XB + .03, YB - .14, .085), 32, 32, (XB, YB + .55, 0), (XB, YB + .85, 0))),
    's06': ('laga', key((0, 0, 260), (-30, 0, 150), 30, 30, rotz=-math.pi / 2)),                      # top-down (pita 1 di bawah frame), zoom ke kotak penalti pita 1-4
    's07': ('laga', key((X[7], -40, 3.0), (X[7], -31, 2.2), 26, 26, (X[7], 20, 0), (X[7], 20, 0))),   # rendah sepanjang batas pita
    's08': ('laga', key((80.5, -62.5, 23.4), (78, -58, 21), 22, 22, (-20, 10, 0), (-25, 14, 0))),
    's09': ('laga', key((-18, -37, 1.7), (-14, -37, 2.4), 22, 26, (8, 40, 9), (-80, 0, 24))),         # pan ke layar raksasa
}
FOC = {'s05': lambda: (Vector((XB, YB + .1, .02)) - cam.location).length}

T0 = time.time()
for name, (md, fn) in SHOTS.items():
    if WANT and name not in WANT: continue
    mode(md); n = max(2, round(DUR.get(name, 6.0) * FPS)); out = os.path.join(ROOT, name); os.makedirs(out, exist_ok=True)
    for f in range(n):
        loc, tgt, lens, rotz = fn(f / (n - 1)); cam.location = loc; cd.lens = lens
        if rotz is not None: cam.rotation_euler = (0, 0, rotz)
        else: aim(cam, tgt)
        if name in FOC: cd.dof.focus_distance = FOC[name]()
        r.filepath = os.path.join(out, f"{f + 1:04d}.jpg"); bpy.ops.render.render(write_still=True)
    print(f"{name} {n} frame {time.time() - T0:.0f} dtk", flush=True)
print(f"selesai {time.time() - T0:.0f} dtk")
