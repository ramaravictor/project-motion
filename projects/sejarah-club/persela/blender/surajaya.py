# Stadion Surajaya Lamongan (ilustrasi, mengikuti foto udara pasca-renovasi dari user) + ruang ganti Persela.
#   Blender -b --factory-startup --python surajaya.py -- <out> [RES%] [kamera,..] [siang|senja|malam]
# Kerangka (Mesh numpy, path, mat_attr, lamp) dari skill blender-video-3d; bentuk stadion ditulis baru untuk Surajaya.
import bpy, sys, os, math, time, random, numpy as np
from mathutils import Vector

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if len(argv) > 0 else "/tmp/surajaya"
RES = int(argv[1]) if len(argv) > 1 else 30
ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
MODE = argv[3] if len(argv) > 3 else 'siang'   # siang | senja | malam
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

# ---------- denah: lapangan 105×68 + lintasan biru muda, mangkuk persegi panjang membulat ----------
A, B, RC = 58.0, 40.0, 16.0
SX, SY = A - RC, B - RC
COUNTS = [int(2 * SY), 24, int(2 * SX), 24, int(2 * SY), 24, int(2 * SX), 24]
AIS_X = np.arange(-35, 36, 10.0); AIS_Y = np.arange(-20, 21, 10.0); ARC_U = np.array([0.33, 0.66])
VOM_X = np.array([-25., 25.]); VOM_Y = np.array([0.])

def path(d, counts=None, sp=0.52):
    a, b, rc = A + d, B + d, RC + d
    pcs = [('L', (a, -SY), (a, SY), (1, 0), 1), ('A', (SX, SY), 0.0), ('L', (SX, b), (-SX, b), (0, 1), 0), ('A', (-SX, SY), math.pi / 2),
           ('L', (-a, SY), (-a, -SY), (-1, 0), 1), ('A', (-SX, -SY), math.pi), ('L', (-SX, -b), (SX, -b), (0, -1), 0), ('A', (SX, -SY), 1.5 * math.pi)]
    Ps, Ns, AX, CO = [], [], [], []
    for i, pc in enumerate(pcs):
        if pc[0] == 'L':
            _, p0, p1, n, ax = pc; p0 = np.array(p0, float); p1 = np.array(p1, float); L = np.linalg.norm(p1 - p0)
            k = counts[i] if counts else max(1, int(round(L / sp))); u = (np.arange(k) + .5) / k
            P = p0 + (p1 - p0) * u[:, None]; Nn = np.tile(np.array(n, float), (k, 1)); co = P[:, 0] if ax == 0 else P[:, 1]; axv = np.full(k, ax)
        else:
            _, c, a0 = pc; L = rc * math.pi / 2
            k = counts[i] if counts else max(1, int(round(L / sp))); u = (np.arange(k) + .5) / k; ang = a0 + u * math.pi / 2
            Nn = np.stack([np.cos(ang), np.sin(ang)], 1); P = np.array(c, float) + Nn * rc; co = u; axv = np.full(k, 2)
        Ps.append(P); Ns.append(Nn); AX.append(axv); CO.append(co)
    return np.concatenate(Ps), np.concatenate(Ns), np.concatenate(AX), np.concatenate(CO), rc

def near(co, pos, tol): return np.min(np.abs(co[:, None] - pos[None, :]), 1) < tol
def aisle_mask(AX, CO, rc, tol=0.55):
    L = rc * math.pi / 2
    return ((AX == 0) & near(CO, AIS_X, tol)) | ((AX == 1) & near(CO, AIS_Y, tol)) | ((AX == 2) & near(CO * L, ARC_U * L, tol))
def vom_mask(AX, CO, tol=1.8): return ((AX == 0) & near(CO, VOM_X, tol)) | ((AX == 1) & near(CO, VOM_Y, tol))
def to3(P, z): return np.column_stack([P, np.broadcast_to(np.asarray(z, float), (len(P),))])
def n3(N): return np.column_stack([N, np.zeros(len(N))])
def t3(N): return np.column_stack([-N[:, 1], N[:, 0], np.zeros(len(N))])

SG = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float)
FT = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
Z3 = np.array([0, 0, 1.0]); X1 = np.array([[1., 0, 0]]); Y1 = np.array([[0, 1., 0]])
class Mesh:
    def __init__(s): s.V, s.F, s.C, s.n = [], [], [], 0
    def _col(s, col, k): return np.broadcast_to(np.asarray(col, float).reshape(-1, 3), (k, 3))
    def box8(s, V8, col):
        k = len(V8)
        if not k: return
        s.V.append(V8.reshape(-1, 3)); s.F.append((FT[None] + (s.n + 8 * np.arange(k))[:, None, None]).reshape(-1, 4))
        s.C.append(np.repeat(s._col(col, k), 6, 0)); s.n += 8 * k
    def boxes(s, C, T, N, w, d, h, col):   # C = tengah alas; w sepanjang T, d sepanjang N
        C = np.asarray(C, float).reshape(-1, 3); k = len(C)
        T = np.broadcast_to(np.asarray(T, float).reshape(-1, 3), (k, 3)); N = np.broadcast_to(np.asarray(N, float).reshape(-1, 3), (k, 3))
        w, d, h = [np.broadcast_to(np.asarray(x, float).reshape(-1), (k,)).reshape(-1, 1, 1) for x in (w, d, h)]
        s.box8(C[:, None, :] + SG[None, :, 0:1] * T[:, None, :] * w / 2 + SG[None, :, 1:2] * N[:, None, :] * d / 2 + SG[None, :, 2:3] * Z3 * h, col)
    def bars(s, P, Q, th, col):
        P = np.asarray(P, float).reshape(-1, 3); Q = np.asarray(Q, float).reshape(-1, 3)
        u = Q - P; u = u / np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-6)
        ref = np.where(np.abs(u[:, 2:3]) > .9, np.array([[1., 0, 0]]), np.array([[0, 0, 1.]]))
        v = np.cross(u, ref); v /= np.linalg.norm(v, axis=1, keepdims=True); w = np.cross(u, v); r = th / 2
        cn = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        s.box8(np.stack([P + (a * v + b * w) * r for a, b in cn] + [Q + (a * v + b * w) * r for a, b in cn], 1), col)
    def quads(s, Q, col):
        k = len(Q)
        if not k: return
        s.V.append(Q.reshape(-1, 3)); s.F.append(np.arange(4)[None] + s.n + 4 * np.arange(k)[:, None]); s.C.append(s._col(col, k)); s.n += 4 * k
    def obj(s, name, mat):
        if not s.V: return None
        V = np.concatenate(s.V).astype(np.float32); F = np.concatenate(s.F).astype(np.int32); C = np.concatenate(s.C).astype(np.float32)
        me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
        me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
        me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32))
        try: me.polygons.foreach_set('loop_total', np.full(len(F), 4, np.int32))
        except Exception: pass
        me.update(calc_edges=True)
        a = me.attributes.new('c', 'FLOAT_COLOR', 'FACE'); a.data.foreach_set('color', np.hstack([C, np.ones((len(C), 1), np.float32)]).ravel())
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat)
        print(f"{name}: {len(F)} face", flush=True); return o

def strip(m, d0, z0, d1, z1, col, cut=None):
    P0, N0, AX, CO, _ = path(d0, COUNTS); P1 = path(d1, COUNTS)[0]
    n = len(P0); i = np.arange(n); j = (i + 1) % n
    Q = np.stack([to3(P0[i], z0), to3(P0[j], z0), to3(P1[j], z1), to3(P1[i], z1)], 1)
    col = np.broadcast_to(np.asarray(col, float).reshape(-1, 3), (n, 3))
    if cut is not None: keep = ~(cut(AX[i], CO[i]) | cut(AX[j], CO[j])); Q, col = Q[keep], col[keep]
    m.quads(Q, col)

def aisle_pts(d):
    a, b, rc = A + d, B + d, RC + d; C, N = [], []
    for x in AIS_X: C += [(x, b), (x, -b)]; N += [(0, 1), (0, -1)]
    for y in AIS_Y: C += [(a, y), (-a, y)]; N += [(1, 0), (-1, 0)]
    for cx, cy, a0 in [(SX, SY, 0), (-SX, SY, math.pi / 2), (-SX, -SY, math.pi), (SX, -SY, 1.5 * math.pi)]:
        for u in ARC_U:
            g = a0 + u * math.pi / 2; n = (math.cos(g), math.sin(g)); C.append((cx + n[0] * rc, cy + n[1] * rc)); N.append(n)
    return np.array(C, float), np.array(N, float)

def hsh(i): x = np.sin(np.asarray(i, float) * 12.9898 + 78.233) * 43758.5453; return x - np.floor(x)

# ---------- warna (dari foto udara user) ----------
CONC, CONC2, DARK = (.62, .62, .6), (.5, .5, .49), (.1, .11, .14)
LB, MB, NV, YE = np.array([.30, .58, .88]), np.array([.10, .30, .72]), np.array([.03, .08, .26]), np.array([.95, .74, .06])
VIPG, WHITE, TRACK = np.array([.2, .21, .24]), (.9, .91, .93), (.36, .62, .82)
LAMP_E = 9.0 if MODE == 'malam' else 1.1

tri, seat, roof, pit, land, emit, memb, room = Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh()

def seat_cols(k, r, key):
    base = NV if r < 4 else (MB if r < 12 else LB)
    col = base[None] * (0.9 + 0.15 * hsh(np.arange(k) + r * 977 + key))[:, None]
    col[hsh(np.arange(k) * 3.7 + r * 51 + key) < .03] = YE
    return col

def tier(d0, z0, rows, D, R, zfront, front_col, vom_rows=()):
    for r in range(rows):
        d, z = d0 + r * D, z0 + r * R
        cut = vom_mask if r in vom_rows else None
        strip(tri, d, z, d + D, z, CONC, cut)
        strip(tri, d, zfront if r == 0 else z - R, d, z, front_col if r == 0 else CONC2, cut)
        P, N, AX, CO, rc = path(d + D * .45)
        keep = ~aisle_mask(AX, CO, rc)
        if r in vom_rows: keep &= ~vom_mask(AX, CO)
        P, N = P[keep], N[keep]; k = len(P)
        col = seat_cols(k, r, 0)
        col[(N[:, 1] > .5) & (np.abs(P[:, 0]) < 9) & (r < 8)] = VIPG          # VIP tengah tribun utama
        C, T3, N3 = to3(P, z), t3(N), n3(N)
        seat.boxes(C, T3, N3, .46, .42, .42, col)
        seat.boxes(C + N3 * .19, T3, N3, .46, .06, .8, col * .85)
        Ca, Na = aisle_pts(d + .75 * D)
        tri.boxes(to3(Ca, z), t3(Na), n3(Na), 1.0, D / 2, R / 2, (.7, .7, .68))

# mangkuk satu tingkat keliling
L_D0, L_Z0, L_ROWS, L_D, L_R = 0.0, 1.4, 20, .8, .42
tier(L_D0, L_Z0, L_ROWS, L_D, L_R, 0.0, (.08, .2, .5), vom_rows=range(5, 11))
TOP_D, TOP_Z = L_D0 + L_ROWS * L_D, L_Z0 + (L_ROWS - 1) * L_R
strip(tri, TOP_D, TOP_Z, TOP_D, TOP_Z + 1.1, WHITE)                          # dinding pagar belakang
strip(tri, TOP_D + .3, 0.0, TOP_D + .3, TOP_Z + 1.1, (.8, .82, .85))          # dinding luar
strip(tri, TOP_D, TOP_Z + 1.1, TOP_D + .3, TOP_Z + 1.1, WHITE)
for c in VOM_X:                                                                # mulut vomitory (gelap)
    for s in (1, -1):
        tri.boxes([[c, s * (B + L_D0 + 8 * L_D), 0]], X1, Y1, 3.4, 6 * L_D, L_Z0 + 4.6 * L_R, DARK)
for s in (1, -1):
    tri.boxes([[s * (A + L_D0 + 8 * L_D), 0, 0]], Y1, X1, 3.4, 6 * L_D, L_Z0 + 4.6 * L_R, DARK)
# pagar putih depan tribun
P0, N0 = path(-.2, sp=2.0)[:2]
tri.bars(to3(P0, 1.6), to3(np.roll(P0, -1, 0), 1.6), .06, WHITE)

# tribun utama (+y): bagian atas lebih tinggi + atap lengkung putih
UY0, U_ROWS, U_D, U_R = B + TOP_D + .5, 14, .85, .5
UZ0 = TOP_Z + 2.2
tri.boxes([[0, UY0 - .2, 0]], X1, Y1, 77.2, .4, UZ0, DARK)                   # dinding concourse
for r in range(U_ROWS):
    y, z = UY0 + r * U_D + U_D / 2, UZ0 + r * U_R
    tri.boxes([[0, y, 0]], X1, Y1, 77, U_D, z, CONC if r % 2 else CONC2)
    xs = np.arange(-38.2, 38.3, .52); xs = xs[~near(xs, AIS_X, .55)]; k = len(xs)
    col = seat_cols(k, r + 4, 1301)
    col[(np.abs(xs) < 9) & (r < 6)] = VIPG
    C = np.column_stack([xs, np.full(k, y - U_D * .1), np.full(k, z)])
    seat.boxes(C, X1, Y1, .46, .42, .42, col); seat.boxes(C + np.array([0, .19, 0]), X1, Y1, .46, .06, .8, col * .85)
    tri.boxes(np.column_stack([AIS_X, np.full(len(AIS_X), y), np.full(len(AIS_X), z)]), X1, Y1, 1.0, U_D / 2, U_R / 2, (.7, .7, .68))
UY1 = UY0 + U_ROWS * U_D
UZ1 = UZ0 + U_ROWS * U_R
for sx in (-1, 1): tri.boxes([[sx * 38.8, (UY0 + UY1) / 2, 0]], X1, Y1, .5, UY1 - UY0, UZ1 + .6, (.82, .84, .87))
tri.boxes([[0, UY1 + .2, 0]], X1, Y1, 78, .4, UZ1 + 2.0, (.82, .84, .87))

def zroof(x, y):   # atap kantilever: miring ke belakang, melengkung sepanjang x
    return 23.0 + (y - 44) / 26 * -1.8 + 2.4 * np.cos(np.clip(x / 47, -1, 1) * math.pi / 2)
XR = np.linspace(-47, 47, 37); YR = np.linspace(43, UY1 + 1.5, 9)
GX, GY = np.meshgrid(XR, YR); GZ = zroof(GX, GY); G = np.stack([GX, GY, GZ], -1)
Q = np.stack([G[:-1, :-1], G[:-1, 1:], G[1:, 1:], G[1:, :-1]], 2).reshape(-1, 4, 3)
memb.quads(Q, (.93, .94, .95))
for x in np.arange(-44, 45, 11.0):
    ys = np.linspace(43, UY1 + 1.5, 9); pts = np.column_stack([np.full(9, x), ys, zroof(x, ys) - .6])
    roof.bars(pts[:-1], pts[1:], .5, (.85, .86, .88))
    roof.bars([[x, UY1 + 1.2, 0]], [[x, UY1 + 1.2, zroof(x, UY1 + 1.2) - .6]], 1.0, WHITE)
    emit.boxes([[x + 5.5, 45.5, zroof(x + 5.5, 45.5) - 1.0]], X1, Y1, 2.2, .8, .2, (LAMP_E, LAMP_E, LAMP_E * .94))
roof.bars(np.column_stack([XR[:-1], np.full(36, 43.0), zroof(XR[:-1], 43) - .3]), np.column_stack([XR[1:], np.full(36, 43.0), zroof(XR[1:], 43) - .3]), .7, WHITE)

# fasad kisi vertikal biru-putih + gerbang
P, N = path(TOP_D + 2.4, sp=1.1)[:2]
keep = ~((N[:, 1] > .9) & (np.abs(P[:, 0]) < 40)); P, N = P[keep], N[keep]
idx = np.arange(len(P))
fcol = np.where((idx % 3 == 0)[:, None], np.array([[.9, .92, .95]]), np.where((idx % 3 == 1)[:, None], np.array([[.18, .45, .85]]), np.array([[.55, .75, .95]])))
for q in range(len(P)): tri.bars(to3(P[q:q + 1], .9), to3(P[q:q + 1], TOP_Z + 2.4), .45, fcol[q])
xs = np.arange(-40, 40.1, 1.1); ii = np.arange(len(xs))
for q, x in enumerate(xs): tri.bars([[x, UY1 + 2.2, .9]], [[x, UY1 + 2.2, UZ1 + 2.6]], .45, fcol[q % len(fcol)])
pP, pN = path(TOP_D + 2.4, sp=7.0)[:2]
roof.bars(to3(pP, 0), to3(pP, .9), .7, WHITE)                                   # pilotis
for g in [(0, -(B + TOP_D + 4.2), 0, 1), (A + TOP_D + 4.2, 0, 1, 0), (-(A + TOP_D + 4.2), 0, 1, 0)]:
    T = X1 if g[2] == 0 else Y1; Nn = Y1 if g[2] == 0 else X1
    tri.boxes([[g[0], g[1], 0]], T, Nn, 9, 3.6, TOP_Z + 5, (.22, .27, .36))
    tri.boxes([[g[0], g[1], TOP_Z + 2]], T, Nn, 9.4, 3.8, .6, (.12, .32, .7))

# ---------- lapangan + lintasan biru muda ----------
pit.boxes([[0, 0, -.04]], X1, Y1, 2 * A + 4, 2 * B + 4, .03, TRACK)
for s in range(14):
    x0 = -55.5 + s * (111 / 14)
    pit.boxes([[x0 + 111 / 28, 0, -.02]], X1, Y1, 111 / 14, 74, .02, (.07, .3, .06) if s % 2 else (.09, .37, .07))
def line(p, q, th=.12): pit.bars([[p[0], p[1], .02]], [[q[0], q[1], .02]], th, (.95, .95, .95))
for y in (-34, 34): line((-52.5, y), (52.5, y))
for x in (-52.5, 0, 52.5): line((x, -34), (x, 34))
for sg in (-1, 1):
    X = 52.5 * sg
    for dx, hw in ((16.5, 20.16), (5.5, 9.16)):
        line((X, -hw), (X - sg * dx, -hw)); line((X, hw), (X - sg * dx, hw)); line((X - sg * dx, -hw), (X - sg * dx, hw))
    pit.bars([[X, -3.66, 0], [X, 3.66, 0], [X, -3.66, 2.44]], [[X, -3.66, 2.44], [X, 3.66, 2.44], [X, 3.66, 2.44]], .14, (1, 1, 1))
    # jaring: kisi tipis di belakang gawang
    for yy in np.arange(-3.66, 3.7, .3): pit.bars([[X + sg * 1.8, yy, 0]], [[X + sg * .1, yy, 2.4]], .02, (.92, .92, .92))
    for zz in np.arange(.1, 2.45, .3): pit.bars([[X + sg * (1.8 - zz * .7), -3.66, zz]], [[X + sg * (1.8 - zz * .7), 3.66, zz]], .02, (.92, .92, .92))
ang = np.linspace(0, 2 * math.pi, 49)
pit.bars(np.column_stack([9.15 * np.cos(ang[:-1]), 9.15 * np.sin(ang[:-1]), np.full(48, .02)]),
         np.column_stack([9.15 * np.cos(ang[1:]), 9.15 * np.sin(ang[1:]), np.full(48, .02)]), .12, (.95, .95, .95))
for sx in (-1, 1):                                                             # bangku cadangan beratap bening di depan tribun utama
    tri.boxes([[sx * 12, B - 3, 0]], X1, Y1, 9, 1.6, 1.1, (.6, .12, .12))
    memb.boxes([[sx * 12, B - 3.2, 1.1]], X1, Y1, 9.4, 2.0, .9, (.75, .85, .92))

# ---------- sekitar: plaza, parkir, sawah, kampung, tiang lampu ----------
OUTD = TOP_D + 22
land.boxes([[0, 0, -.27]], X1, Y1, 2600, 2600, .05, (.2, .32, .13))
land.boxes([[0, 0, -.18]], X1, Y1, 2 * (A + OUTD), 2 * (B + OUTD), .05, (.6, .6, .58))
PKY = -(B + OUTD + 20)
land.boxes([[0, PKY, -.17]], X1, Y1, 170, 40, .05, (.17, .17, .18))
for yy in (PKY + 12, PKY - 12):
    for x in np.arange(-80, 81, 3.0): land.bars([[x, yy - 5, -.11]], [[x + 1.2, yy + 5, -.11]], .12, (.9, .9, .9))
land.boxes([[-260, 0, -.17]], Y1, X1, 2600, 9, .05, (.25, .25, .26))         # jalan raya
land.boxes([[-275, 0, -.2]], Y1, X1, 2600, 4, .25, (.35, .3, .26))            # rel/jalur kereta
FC = [(.25, .45, .12), (.12, .3, .08), (.1, .14, .16), (.33, .25, .14)]
Cs, Cl = [], []
for i in range(-26, 27):
    for j in range(-34, 35):
        cx, cy = i * 32.0, j * 24.0
        if abs(cx) < A + OUTD + 30 and abs(cy) < B + OUTD + 60: continue
        if abs(cx + 260) < 40: continue
        u = hsh(i * 57.3 + j * 3.1); Cs.append((cx, cy, -.25)); Cl.append(FC[0 if u < .45 else 1 if u < .7 else 2 if u < .85 else 3])
land.boxes(np.array(Cs), X1, Y1, 30, 22, .05, np.array(Cl))
rng = random.Random(7); H, HC, R_, TR = [], [], [], []
for _ in range(160):
    x = rng.choice([-235, -290, -320]) + rng.uniform(-14, 14); y = rng.uniform(-700, 700)
    if abs(x + 260) < 8: x -= 16
    H.append((x, y, -.2)); HC.append((rng.uniform(.75, .92), rng.uniform(.72, .88), rng.uniform(.62, .8)))
for _ in range(260):
    a = rng.uniform(0, 2 * math.pi); r = rng.uniform(150, 600)
    TR.append((r * math.cos(a), r * math.sin(a), -.2))
H = np.array(H)
land.boxes(H, X1, Y1, 8, 10, 4, np.array(HC)); land.boxes(H + np.array([0, 0, 4]), X1, Y1, 9, 11, 1.2, (.45, .16, .1))
TR = np.array(TR)
land.boxes(TR, X1, Y1, .5, .5, 3, (.3, .22, .14)); land.boxes(TR + np.array([0, 0, 2.6]), X1, Y1, 5, 5, 4, (.08, .22, .07))
for sx in (-1, 1):
    for sy in (-1, 1):
        bx, by = sx * (A + TOP_D + 14), sy * (B + TOP_D + 12)
        for dx, dy in ((-1, -1), (1, -1), (0, 1.2)): roof.bars([[bx + dx * 1.5, by + dy * 1.5, 0]], [[bx, by, 42]], .4, (.6, .62, .65))
        d = np.array([-bx, -by]); d /= np.linalg.norm(d); T = np.array([[-d[1], d[0], 0]]); Nn = np.array([[d[0], d[1], 0]])
        roof.boxes([[bx, by, 40]], T, Nn, 8, .6, 4.5, (.35, .36, .38))
        emit.boxes([[bx + d[0] * .4, by + d[1] * .4, 40.3]], T, Nn, 7.4, .1, 3.9, (LAMP_E * 1.2, LAMP_E * 1.2, LAMP_E * 1.1))

# ---------- ruang ganti (lokasi terpisah, jauh dari stadion) ----------
R0 = np.array([0., -1500., 0.])
RW, RDp, RH = 13.0, 8.0, 3.4
room.boxes([R0 + [0, 0, -.1]], X1, Y1, RW, RDp, .1, (.18, .19, .21))                       # lantai
room.boxes([R0 + [0, 0, RH]], X1, Y1, RW, RDp, .15, (.22, .23, .25))                       # plafon
room.boxes([R0 + [0, RDp / 2, 0]], X1, Y1, RW, .2, RH, (.1, .2, .42))                      # dinding belakang (biru Persela)
room.boxes([R0 + [0, -RDp / 2, 0]], X1, Y1, RW, .2, RH, (.16, .17, .19))
for sx in (-1, 1): room.boxes([R0 + [sx * RW / 2, 0, 0]], Y1, X1, RDp, .2, RH, (.2, .21, .24))
SEG = {'a': (0, .5, 1), 'b': (.5, .25, 0), 'c': (.5, -.25, 0), 'd': (0, -.5, 1), 'e': (-.5, -.25, 0), 'f': (-.5, .25, 0), 'g': (0, 0, 1)}
DIG = {0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcfgd'}
def digit(m, n, C, T, Nn, h, col):
    w, th = h * .55, h * .13; C = np.asarray(C, float); T = np.asarray(T, float); dx0 = -w / 2 if n == 1 else 0
    for sname in DIG[n]:
        sx, sy, hor = SEG[sname]
        base = C + T * (sx * w + dx0) + Z3 * (sy * h)
        if hor: m.boxes([base - Z3 * th / 2], T, Nn, w + th, th, th, col)
        else: m.boxes([base - Z3 * h / 4], T, Nn, th, th, h / 2 + th * .5, col)
def jersey(m, C, T, Nn, s, col, num=None, numcol=(.95, .95, .95)):
    C = np.asarray(C, float); T = np.asarray(T, float)
    m.boxes([C], T, Nn, .52 * s, .07 * s, .68 * s, col)
    for sx in (-1, 1): m.bars([C + T * sx * .25 * s + Z3 * .62 * s], [C + T * sx * .48 * s + Z3 * .38 * s], .18 * s, col)
    m.boxes([C + Z3 * .66 * s], T, Nn, .2 * s, .075 * s, .05 * s, numcol)
    if num is not None: digit(m, num, C + Z3 * .36 * s + np.asarray(Nn) * .05 * s, T, Nn, .34 * s, numcol)
WOOD, NAVY = (.36, .24, .15), (.1, .28, .68)
xs = np.arange(-5.0, 5.01, 1.25); nums = [6, 4, 8, 3, 1, 5, 9, 7, 2]
Tb, Nb = np.array([1., 0, 0]), np.array([0, -1., 0])                                        # loker menghadap -y
for x, num in zip(xs, nums):
    bx = R0 + [x, RDp / 2 - .35, 0]
    room.boxes([bx + [0, .25, 0]], X1, Y1, 1.15, .06, 2.3, WOOD)
    for sx in (-1, 1): room.boxes([bx + [sx * .57, 0, 0]], X1, Y1, .05, .55, 2.3, WOOD)
    room.boxes([bx + [0, 0, 2.25]], X1, Y1, 1.2, .58, .06, WOOD)
    room.boxes([bx + [0, -.05, .42]], X1, Y1, 1.1, .5, .05, WOOD)
    room.boxes([bx + [0, -.27, 2.42]], X1, Y1, .5, .04, .36, (.92, .92, .9))               # papan nomor
    digit(room, num, bx + [0, -.3, 2.6], Tb, Nb, .26, (.05, .08, .2))
    room.bars([bx + [-.45, .1, 1.95]], [bx + [.45, .1, 1.95]], .03, (.75, .75, .76))       # gantungan
    if num != 1: jersey(room, bx + [0, .05, 1.2], Tb, Nb, 1.0, NAVY, num)
room.boxes([R0 + [0, RDp / 2 - 1.6, 0]], X1, Y1, 11.5, .45, .45, WOOD)                     # bangku panjang
for x in (-5, 0, 5): room.boxes([R0 + [x, RDp / 2 - 1.6, 0]], X1, Y1, .1, .3, .42, (.3, .3, .3))
FR = R0 + [-RW / 2 + .12, 0, 1.0]                                                           # bingkai jersey nomor 1 di dinding kiri
room.boxes([FR + [.03, 0, 0]], Y1, X1, 1.5, .08, 1.7, (.06, .05, .04))
room.boxes([FR + [.07, 0, .08]], Y1, X1, 1.34, .04, 1.54, (.85, .84, .8))
jersey(room, FR + [.14, 0, .38], np.array([0, 1., 0]), np.array([1., 0, 0]), 1.45, NAVY, 1)
room.boxes([FR + [.12, 0, -.32]], Y1, X1, .9, .04, .18, (.75, .62, .28))                   # plakat
emit.boxes([R0 + [x, 0, RH - .06] for x in (-4, 0, 4)], X1, Y1, 2.2, .4, .04, (2.4, 2.35, 2.2))
# rak lima trofi (piala bentukan sendiri, bukan replika) di dinding kanan
SHX = RW / 2 - .38; GOLD = (.86, .62, .2)
room.boxes([R0 + [SHX, 0, 1.05]], Y1, X1, 6.4, .5, .06, WOOD)
room.boxes([R0 + [SHX + .2, 0, .95]], Y1, X1, 6.4, .08, 1.4, (.08, .12, .24))
TROPHY_Y = [-2.6, -1.3, 0.0, 1.3, 2.6]
for y in TROPHY_Y:
    b = R0 + [SHX, y, 1.11]
    roof.boxes([b], X1, Y1, .24, .24, .12, (.12, .1, .08))
    roof.bars([b + [0, 0, .12]], [b + [0, 0, .36]], .06, GOLD)
    for k, (wd, z0) in enumerate(((.16, .36), (.24, .42), (.3, .5), (.32, .6))):
        roof.boxes([b + [0, 0, z0]], X1, Y1, wd, wd, .1, GOLD)
    for s in (-1, 1): roof.bars([b + [0, s * .16, .64]], [b + [0, s * .24, .5]], .035, GOLD)

# ---------- material, objek, cahaya ----------
def mat_attr(name, rough=.75, emit_=False, metal=0.0, vary=0.0, bump=0.0, nscale=1.0, spec=0.5, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = 'c'
    if emit_:
        b.inputs["Base Color"].default_value = (0, 0, 0, 1); nt.links.new(at.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.0
        return m
    src = at.outputs["Color"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs: b.inputs[k].default_value = spec; break
    if coat and "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = coat
    if vary or bump:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = nscale; nz.inputs["Detail"].default_value = 10; nz.inputs["Roughness"].default_value = .6
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        if vary:
            cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (1 - vary, 1 - vary, 1 - vary, 1); cr.color_ramp.elements[1].color = (1, 1, 1, 1)
            nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
            nt.links.new(src, mx.inputs[6]); nt.links.new(cr.outputs["Color"], mx.inputs[7]); src = mx.outputs[2]
        if bump:
            bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump; bm.inputs["Distance"].default_value = .02
            nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(src, b.inputs["Base Color"])
    return m
MA = mat_attr("Beton", rough=.88, vary=.3, bump=.25, nscale=.9, spec=.3)
MS = mat_attr("Plastik", rough=.36, vary=.08, nscale=3, spec=.55, coat=.15)
MR = mat_attr("Baja", rough=.35, metal=.6, vary=.06, nscale=2)
MM = mat_attr("Membran", rough=.5, spec=.35)
MP = mat_attr("Rumput", rough=.92, vary=.28, bump=.35, nscale=1.6, spec=.2)
ML = mat_attr("Tanah", rough=.8, vary=.25, nscale=.02, spec=.35)
MRm = mat_attr("Ruang", rough=.6, vary=.12, bump=.1, nscale=4, spec=.4)
ME = mat_attr("Lampu", emit_=True)
for m_, n_, mt in ((tri, "Tribun", MA), (seat, "Kursi", MS), (roof, "Rangka", MR), (memb, "Atap", MM), (pit, "Lapangan", MP),
                   (land, "Sekitar", ML), (room, "RuangGanti", MRm), (emit, "Cahaya", ME)): m_.obj(n_, mt)

def aim(o, t): o.rotation_euler = (Vector(t) - o.location).to_track_quat('-Z', 'Y').to_euler()
def lamp(kind, name, loc, tgt, power, col=(1, 1, 1), size=None, spot=None, shadow=True):
    ld = bpy.data.lights.new(name, kind); ld.energy = power; ld.color = col; ld.use_shadow = shadow
    if size is not None:
        if kind == 'AREA': ld.size = size
        elif kind != 'SUN': ld.shadow_soft_size = size
    if spot: ld.spot_size, ld.spot_blend = spot
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
    if tgt: aim(o, tgt)
    return o
def haze(density, col):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 40)); c = bpy.context.object; c.name = "Kabut"; c.scale = (900, 900, 80)
    m = bpy.data.materials.new("Kabut"); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED": nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (*col, 1); v.inputs["Density"].default_value = density; v.inputs["Anisotropy"].default_value = .5
    nt.links.new(v.outputs[0], out.inputs["Volume"]); c.data.materials.append(m)

w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; wn = w.node_tree
bg = next(n for n in wn.nodes if n.type == "BACKGROUND")
if MODE in ('siang', 'senja'):
    SUN_EL, SUN_AZ = (math.radians(48), math.radians(205)) if MODE == 'siang' else (math.radians(6), math.radians(250))
    sky = wn.nodes.new("ShaderNodeTexSky")
    types = [i.identifier for i in sky.bl_rna.properties["sky_type"].enum_items]
    for t in types:
        if t not in ('PREETHAM', 'HOSEK_WILKIE'): sky.sky_type = t; break
    for k, v in (("sun_disc", MODE == 'senja'), ("sun_elevation", SUN_EL), ("sun_rotation", SUN_AZ), ("altitude", 200.0), ("air_density", 1.2), ("dust_density", 2.2 if MODE == 'senja' else 1.4)):
        try: setattr(sky, k, v)
        except Exception: pass
    wn.links.new(sky.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = .32 if MODE == 'siang' else .45
    sd = lamp('SUN', "Matahari", (0, 0, 100), None, 4.4 if MODE == 'siang' else 2.6, (1, .95, .88) if MODE == 'siang' else (1, .6, .36)); sd.data.angle = math.radians(1.2)
    sd.rotation_euler = (math.pi / 2 - SUN_EL, 0, SUN_AZ + math.pi / 2)
    haze(.00045 if MODE == 'siang' else .0009, (.78, .86, 1.0) if MODE == 'siang' else (1, .8, .65))
else:
    bg.inputs["Color"].default_value = (.01, .016, .04, 1); bg.inputs["Strength"].default_value = 1.0
    lamp('SUN', "Bulan", (0, 0, 100), None, .06, (.6, .7, 1.0)).rotation_euler = (math.radians(50), 0, math.radians(120))
    for sx in (-1, 1):
        for sy in (-1, 1):
            lamp('SPOT', f"Tiang{sx}{sy}", (sx * (A + TOP_D + 13), sy * (B + TOP_D + 11), 40), (sx * 8, sy * 6, 0), 3.2e5, (.95, .97, 1.0), size=1.0, spot=(math.radians(62), .3), shadow=sy < 0)
    lamp('AREA', "Isi", (0, 0, 60), (0, 0, 0), 6e4, (.8, .86, 1.0), size=120, shadow=False)
    haze(.0011, (.85, .88, 1.0))
# lampu ruang ganti (selalu)
lamp('AREA', "RuangIsi", tuple(R0 + [0, -1, RH - .2]), tuple(R0 + [0, 0, 0]), 90, (1, .93, .82), size=5, shadow=False)
lamp('SPOT', "SorotLoker1", tuple(R0 + [0, RDp / 2 - 2.6, RH - .15]), tuple(R0 + [0, RDp / 2 - .3, 1.3]), 260, (1, .9, .75), size=.15, spot=(math.radians(28), .5))
lamp('SPOT', "SorotTrofi", tuple(R0 + [SHX - 1.6, 0, RH - .15]), tuple(R0 + [SHX, 0, 1.4]), 300, (1, .9, .72), size=.2, spot=(math.radians(70), .6))
lamp('SPOT', "SorotBingkai", tuple(R0 + [-RW / 2 + 2.6, 0, RH - .15]), tuple(FR + [0, 0, .8]), 220, (1, .92, .8), size=.15, spot=(math.radians(30), .5))

r = sc.render
try: r.engine = 'BLENDER_EEVEE'
except TypeError as e: print("engine:", e)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, RES
ee = sc.eevee
for k, v in (("taa_render_samples", 64), ("use_raytracing", True), ("ray_tracing_method", 'SCREEN'), ("use_shadows", True), ("shadow_ray_count", 2),
             ("shadow_step_count", 8), ("use_fast_gi", True), ("fast_gi_method", 'GLOBAL_ILLUMINATION'), ("fast_gi_distance", 6.0),
             ("volumetric_tile_size", '8'), ("volumetric_samples", 64), ("volumetric_end", 900.0), ("use_volumetric_shadows", True)):
    try: setattr(ee, k, v)
    except Exception as e: print("eevee", k, e)
try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("look:", e)
r.image_settings.file_format = 'PNG'
print(f"bangun {time.time() - T0:.1f} dtk", flush=True)

# ---------- sudut kamera ----------
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_end = 4000; cd.clip_start = .05
RG = tuple(R0)
CAMS = [
    ("01-drone",          (170, -250, 130), (0, 5, 0), 30),            # establishing + sawah
    ("02-udara-ref",      (35, -175, 95), (0, 12, 0), 24),             # mirip sudut foto user (dari sisi parkir)
    ("03-sudut-atas",     (66, -48, 12.5), (-15, 18, 2), 20),          # pojok bibir tribun, diagonal ke tribun utama
    ("04-ke-tribun-utama",(8, -22, 1.7), (0, 62, 9), 22),              # setinggi mata, tribun utama beratap
    ("05-balik-gawang",   (56.2, 0, 1.3), (20, 0, 1.4), 24),           # dari balik jaring gawang
    ("06-top-down",       (0, 0, 240), None, 30),
    ("07-ruang-ganti",    (RG[0], RG[1] - 3.4, 1.55), (RG[0], RG[1] + 4, 1.6), 24),
    ("08-bingkai",        (RG[0] - 2.6, RG[1] + .2, 1.75), (RG[0] - 6.5, RG[1], 1.75), 30),
    ("10-rak-trofi",      (RG[0] + SHX - 1.7, RG[1] - 3.9, 1.55), (RG[0] + SHX, RG[1] + 1.6, 1.5), 38),
    ("09-tribun-biru",    (-34, -(B + 9.5), L_Z0 + 11 * L_R + 1.2), (30, -(B + 2), 2.5), 28),
]
for name, loc, tgt, lens in CAMS:
    if ONLY and name not in ONLY and name[:2] not in ONLY: continue
    t = time.time(); cam.location = loc; cd.lens = lens
    if tgt is None: cam.rotation_euler = (0, 0, 0)
    else: aim(cam, tgt)
    r.filepath = os.path.join(OUT, f"{name}-{MODE}.png"); bpy.ops.render.render(write_still=True)
    print(f"{name} {time.time() - t:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
