# Animasi s04: close-up rumput dipotong mesin silinder (stadion pagi, kosong).
# Helai di depan mesin tinggi & tegak; setelah reel lewat jadi pendek dan rebah searah jalan mesin (+y).
# Lajur kiri (pita 4) sudah dipotong arah sebaliknya (-y), jadi arah potongan bolak-balik terlihat.
#   Blender -b --factory-startup --python potong.py -- <out> [RES%] [a-b | a,b,c]
import bpy, sys, os, math, time
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]; RES = int(argv[1]) if len(argv) > 1 else 40
FPS, T_END = 15, 7.2
FR = argv[2] if len(argv) > 2 else f"0-{int(T_END * FPS)}"
FRAMES = list(range(*map(int, FR.split('-')))) if '-' in FR else [int(x) for x in FR.split(',')]
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'stadion-rumput.py')
src = open(SRC).read().split('# ---------- kamera per scene ----------')[0]
sys.argv = ['blender', '--', OUT, str(RES)]
g = {'__name__': '__main__', '__file__': SRC}
exec(compile(src, SRC, 'exec'), g)
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; aim = g['aim']; Mesh = g['Mesh']; mat_attr = g['mat_attr']; G = g['G']
XS, DIR, LW, pitch = g['XS'], g['DIR'], g['LW'], g['pitch']
for n in ("Penonton", "LapanganPita", "LapanganPotong", "Helai"): bpy.data.objects[n].hide_render = True
for o in g['MESIN']: o.hide_render = True

XL = XS[5]                       # batas pita 4 (rebah -y) | pita 5 (sedang dipotong, rebah +y)
MXr = XL + LW / 2                # mesin di lajur pertama pita 5
Y0, SPD = -6.0, 1.1              # posisi reel awal, kecepatan jalan (m/dtk)
yr_at = lambda t: Y0 + SPD * t

# ---------- lapangan: pita 0..4 selesai, lajur M dipotong sampai reel, sisanya belum ----------
rects = [(XS[i], XS[i + 1], -48, 48, DIR(i)) for i in range(5)]
rects += [(XL, XL + LW, -48, Y0, DIR(5)), (XL, XL + LW, Y0, 48, 0.0), (XL + LW, XS[6], -48, 48, 0.0)]
rects += [(XS[i], XS[i + 1], -48, 48, 0.0) for i in range(6, len(XS) - 1)]
PL = pitch("LapanganAnim", rects); PV = PL.data.vertices
def set_cut(y):
    for vi in (22, 23, 24, 25): PV[vi].co.y = y
    PL.data.update()

# ---------- helai rumput ----------
rng = np.random.default_rng(11); nb = 650000                     # ± 20 ribu helai/m² di area yang terlihat kamera
bx = rng.uniform(XL - LW, XL + 2 * LW, nb); by = rng.uniform(-8.0, 3.5, nb)
lane = np.where(bx < XL, 0, np.where(bx < XL + LW, 1, 2))
hu = rng.uniform(.05, .078, nb); hc = rng.uniform(.022, .03, nb); wb = rng.uniform(.0028, .0042, nb)
sa = rng.uniform(0, math.pi, nb); side = np.column_stack([np.cos(sa), np.sin(sa), np.zeros(nb)])
ra = rng.uniform(0, 2 * math.pi, nb); rl = rng.uniform(.05, .25, nb)
rnd = np.column_stack([np.cos(ra) * rl, np.sin(ra) * rl])
jx = rng.uniform(-.3, .3, nb); ph = rng.uniform(0, 2 * math.pi, nb); lean_c = rng.uniform(.6, .85, nb)
base = np.column_stack([bx, by, np.zeros(nb)])
me = bpy.data.meshes.new("HelaiAnim"); NV = 8 * nb
me.vertices.add(NV); F = np.arange(NV).reshape(-1, 4)
me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32))
try: me.polygons.foreach_set('loop_total', np.full(len(F), 4, np.int32))
except Exception: pass
DA = me.attributes.new("dir", 'FLOAT', 'FACE')
HL = bpy.data.objects.new("HelaiAnim", me); sc.collection.objects.link(HL); me.materials.append(G)

def blades(t, yr):
    cutM = (lane == 1) & (by < yr)
    under = (lane == 1) & (by >= yr - .45) & (by < yr + .7)          # tertekan di bawah mesin
    d = np.where(lane == 0, -1.0, np.where(cutM, 1.0, 0.0))
    cut = d != 0
    h = np.where(cut, hc, np.where(under, .018, hu))
    sway = .025 * np.sin(t * 1.9 + ph + by * .8)
    lx = np.where(cut, jx * .3, rnd[:, 0] + sway); ly = np.where(cut, d, rnd[:, 1] + sway * .4)
    ll = np.where(cut, h * lean_c, h * .6 * np.hypot(lx, ly))
    nrm = np.maximum(np.hypot(lx, ly), 1e-6)
    lv = np.column_stack([lx / nrm * ll, ly / nrm * ll, np.zeros(nb)])
    zz = np.where(cut, h * (1 - .55 * lean_c), h)
    up = np.column_stack([np.zeros(nb), np.zeros(nb), zz])
    mid = base + lv * .3 + up * .55; tip = base + lv + up
    hw = (wb / 2)[:, None] * side
    tw = np.where(cut, .7, .05)[:, None]                                  # ujung terpotong rata vs runcing
    Q1 = np.stack([base - hw, base + hw, mid + hw * .8, mid - hw * .8], 1)
    Q2 = np.stack([mid - hw * .8, mid + hw * .8, tip + hw * tw, tip - hw * tw], 1)
    me.vertices.foreach_set('co', np.concatenate([Q1, Q2]).astype(np.float32).ravel())
    DA.data.foreach_set('value', np.concatenate([d, d]).astype(np.float32))
    me.update()

# ---------- serpihan rumput yang terlempar ke bak ----------
NC = 1400; tb = np.arange(NC) / NC * T_END
cu = rng.uniform(-.42, .42, NC); cv = rng.uniform(0, 1, (NC, 3)); cr = rng.uniform(0, 2 * math.pi, NC)
mc = bpy.data.meshes.new("Serpih"); mc.vertices.add(4 * NC); FC = np.arange(4 * NC).reshape(-1, 4)
mc.loops.add(FC.size); mc.loops.foreach_set('vertex_index', FC.ravel())
mc.polygons.add(NC); mc.polygons.foreach_set('loop_start', np.arange(0, FC.size, 4, dtype=np.int32))
try: mc.polygons.foreach_set('loop_total', np.full(NC, 4, np.int32))
except Exception: pass
SP = bpy.data.objects.new("Serpih", mc); sc.collection.objects.link(SP)
msp = mat_attr("SerpihMat", rough=.8, spec=.2); mc.materials.append(msp)
mc.attributes.new('c', 'FLOAT_COLOR', 'FACE').data.foreach_set('color', np.tile([.06, .22, .03, 1], NC).astype(np.float32))
def clips(t):
    age = t - tb; yb = yr_at(tb)
    p = np.column_stack([MXr + cu, yb + .12, np.full(NC, .06)])
    v = np.column_stack([(cv[:, 0] - .5) * .5, SPD + 1.0 + 1.4 * cv[:, 1], .9 + 1.3 * cv[:, 2]])
    P = p + v * age[:, None] + np.column_stack([np.zeros(NC), np.zeros(NC), -4.9 * age ** 2])
    alive = (age > 0) & (age < .32) & (P[:, 2] > .02)
    a = cr + age * 30; u = np.column_stack([np.cos(a), np.sin(a), np.sin(a * .7)]) * .009
    w = np.column_stack([-np.sin(a), np.cos(a), np.zeros(NC)]) * .0025
    Q = np.stack([P - u - w, P + u - w, P + u + w, P - u + w], 1)
    Q[~alive] = (0, 0, -5)
    mc.vertices.foreach_set('co', Q.astype(np.float32).ravel()); mc.update()

# ---------- mesin potong silinder (koordinat lokal: reel di titik asal, jalan ke +y) ----------
rig = bpy.data.objects.new("MesinRig", None); sc.collection.objects.link(rig)
TX, NY = np.array([[1., 0, 0]]), np.array([[0, 1., 0]])
GRN, GRY, RED, BLK, STL = (.03, .2, .07), (.55, .57, .6), (.55, .05, .03), (.03, .03, .03), (.35, .36, .38)
MCAT = mat_attr("CatMesin", rough=.38, vary=.06, nscale=8, spec=.6, coat=.3)
def part(name, build, loc=(0, 0, 0)):
    m = Mesh(); build(m); o = m.obj(name, MCAT); o.parent = rig; o.location = loc; return o
def B(m, c, w, d, h, col): m.boxes(np.array([c], float), TX, NY, w, d, h, col)
def body(m):
    for sx in (-.47, .47):
        B(m, (sx, -.12, .02), .03, .78, .26, GRN)                         # pelat samping
    B(m, (0, -.02, .23), .94, .34, .03, GRN)                              # kap reel
    B(m, (0, -.3, .2), .94, .12, .05, GRN)
    B(m, (0, .42, .05), .88, .5, .02, GRY)                                # bak rumput: alas, depan, samping
    B(m, (0, .67, .05), .88, .02, .26, GRY)
    for sx in (-.44, .44): B(m, (sx, .42, .05), .02, .5, .26, GRY)
    B(m, (0, .17, .2), .88, .02, .11, GRY)
    B(m, (0, -.27, .27), .44, .34, .26, RED)                              # mesin
    B(m, (0, -.24, .53), .3, .22, .07, BLK)
    B(m, (.17, -.3, .3), .1, .1, .18, STL)                                # knalpot
    for sx in (-.26, .26):
        m.bars(np.array([[sx, -.4, .42]]), np.array([[sx * 1.15, -1.0, .95]]), .03, BLK)
    m.bars(np.array([[-.32, -1.0, .95]]), np.array([[.32, -1.0, .95]]), .035, BLK)
    for sx in (-.3, .3): m.bars(np.array([[sx, -1.0, .95]]), np.array([[sx, -1.1, .97]]), .05, (.02, .02, .02))
part("MesinBadan", body)
def reel(m):                                                              # 6 bilah heliks
    for k in range(6):
        P, Q = [], []
        for s in range(8):
            x0, x1 = -.43 + s * .1075, -.43 + (s + 1) * .1075
            a0, a1 = k * math.pi / 3 + x0 * 1.6, k * math.pi / 3 + x1 * 1.6
            P.append((x0, .095 * math.cos(a0), .095 * math.sin(a0))); Q.append((x1, .095 * math.cos(a1), .095 * math.sin(a1)))
        m.bars(np.array(P), np.array(Q), .012, (.75, .76, .78))
    m.bars(np.array([[-.45, 0, 0]]), np.array([[.45, 0, 0]]), .03, STL)
REEL = part("Reel", reel, (0, 0, .1))
def roller(r, n):
    def f(m):
        ang = np.linspace(0, 2 * math.pi, 25)[:-1]
        for i in range(24):
            a0, a1 = ang[i], ang[(i + 1) % 24]
            for x0 in np.linspace(-.43, .33, 4):                          # 4 segmen drum
                P = [(x0, r * math.cos(a0), r * math.sin(a0)), (x0 + .2, r * math.cos(a0), r * math.sin(a0)),
                     (x0 + .2, r * math.cos(a1), r * math.sin(a1)), (x0, r * math.cos(a1), r * math.sin(a1))]
                m.quads(np.array([P], float), (.42, .43, .45) if i % 6 else (.2, .2, .21))
    return f
ROLL = [(part("RolBelakang", roller(.13, 'b'), (0, -.33, .13)), .13), (part("RolDepan", roller(.045, 'd'), (0, .22, .045)), .045)]
# operator: kaki berengsel di pinggul
HIP_Y = -1.32
def leg(m):
    B(m, (0, 0, -.86), .14, .17, .86, (.1, .12, .11)); B(m, (0, .06, -.88), .13, .29, .1, BLK)
LEGS = [part("KakiKiri", leg, (-.1, HIP_Y, .88)), part("KakiKanan", leg, (.1, HIP_Y, .88))]
def torso(m):
    B(m, (0, HIP_Y, .86), .42, .26, .6, (.04, .22, .1)); B(m, (0, HIP_Y + .02, 1.46), .21, .22, .24, (.5, .34, .24))
    B(m, (0, HIP_Y + .03, 1.68), .27, .3, .06, (.04, .22, .1))
    for sx in (-.25, .25): m.bars(np.array([[sx, HIP_Y, 1.38]]), np.array([[sx * 1.2, -1.04, .97]]), .1, (.04, .22, .1))
TORSO = part("Badan", torso)

# ---------- shot ----------
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_start = .01; cd.clip_end = 3000; cd.dof.use_dof = True
r = sc.render; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
T_CUT = 3.6
def camera(t, yr):
    if t < T_CUT:          # A: close-up rendah di samping-belakang reel, ikut mesin: kiri pendek rebah, tengah baru dipotong, kanan tinggi
        cam.location = (XL - .12, yr - 1.0, .3); tgt = Vector((XL + .32, yr - .25, .0)); cd.lens = 30; f = 4.0
        foc = Vector((XL + .25, yr - .55, .02))
    else:                  # B: diam di belakang, rendah; mesin menjauh, arah potongan bolak-balik
        y0 = yr_at(T_CUT) - 1.6
        cam.location = (XL - .25, y0, .62); tgt = Vector((XL + .2, yr - .4, 0)); cd.lens = 24; f = 8.0
        foc = Vector((XL + .2, y0 + 1.6, 0))
    aim(cam, tgt); cd.dof.focus_distance = (foc - cam.location).length; cd.dof.aperture_fstop = f

def frame(t):
    yr = yr_at(t)
    rig.location = (MXr, yr, 0)
    REEL.rotation_euler.x = -(yr - Y0) / .095 * 2.5
    for o, rr in ROLL: o.rotation_euler.x = -(yr - Y0) / rr
    p = 2 * math.pi * (yr - Y0) / 1.4
    LEGS[0].rotation_euler.x = .36 * math.sin(p); LEGS[1].rotation_euler.x = -.36 * math.sin(p)
    TORSO.location.z = .015 * math.cos(2 * p)
    set_cut(yr); blades(t, yr); clips(t); camera(t, yr)

T0 = time.time()
for f in FRAMES:
    t = f / FPS; frame(t)
    r.filepath = os.path.join(OUT, f"{f:04d}.jpg"); bpy.ops.render.render(write_still=True)
    print(f"frame {f} t={t:.2f} {time.time() - T0:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
