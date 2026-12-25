# Stadion mangkuk utuh (prosedural, low-poly bersih) untuk video "proses bikin koreo".
# Tribun keliling 360°: tingkat bawah + concourse + tingkat atas, tangga, vomitory/terowongan, atap space frame,
# fasad, lapangan bergaris, layar, kota di sekitar. Lalu merender daftar sudut kamera (gaya video referensi).
#   Blender -b --factory-startup --python stadion.py -- <folder-out> [RES%] [kamera,kamera,...]
import bpy, sys, os, math, time, random, numpy as np
from mathutils import Vector

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if len(argv) > 0 else "/tmp/stadion"
RES = int(argv[1]) if len(argv) > 1 else 30
ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
MODE = argv[3] if len(argv) > 3 else 'siang'   # siang | malam
POLA = argv[4] if len(argv) > 4 else 'satu'    # satu (oranye rata) | mosaik (5 warna acak, makin terang ke atas)
MOSAIK = np.array([(.16, .09, .05), (.10, .20, .08), (.30, .45, .16), (.40, .40, .38), (.85, .85, .82)])
ISI = float(argv[5]) if len(argv) > 5 else 0.0  # 0..1 = bagian kursi yang diduduki penonton (deterministik)
BAJU = np.array([(.75, .75, .72), (.08, .08, .09), (.10, .18, .45), (.55, .08, .06), (.20, .32, .16), (.45, .40, .32), (.80, .55, .10)])
KULIT = np.array([(.42, .26, .17), (.30, .18, .11), (.55, .36, .24)])
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

# ---------- denah: persegi panjang membulat (lapangan 105×68 + run-off), di-offset keluar ----------
A, B, RC = 60.0, 42.0, 18.0
SX, SY = A - RC, B - RC
COUNTS = [int(2 * SY), 24, int(2 * SX), 24, int(2 * SY), 24, int(2 * SX), 24]
AIS_X = np.arange(-38.5, 39, 7.0); AIS_Y = np.arange(-21, 22, 7.0); ARC_U = np.array([0.25, 0.5, 0.75])
VOM_X = np.array([-28., -14., 14., 28.]); VOM_Y = np.array([-10.5, 10.5])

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

# ---------- pembuat mesh (numpy) ----------
SG = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float)
FT = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
Z3 = np.array([0, 0, 1.0])
class Mesh:
    def __init__(s): s.V, s.F, s.C, s.n = [], [], [], 0
    def _col(s, col, k): return np.broadcast_to(np.asarray(col, float).reshape(-1, 3), (k, 3))
    def box8(s, V8, col):
        k = len(V8)
        if not k: return
        s.V.append(V8.reshape(-1, 3)); s.F.append((FT[None] + (s.n + 8 * np.arange(k))[:, None, None]).reshape(-1, 4))
        s.C.append(np.repeat(s._col(col, k), 6, 0)); s.n += 8 * k
    def boxes(s, C, T, N, w, d, h, col):   # C = tengah alas; w sepanjang T, d sepanjang N
        w, d, h = [np.asarray(x, float).reshape(-1, 1, 1) for x in (w, d, h)]
        s.box8(C[:, None, :] + SG[None, :, 0:1] * T[:, None, :] * w / 2 + SG[None, :, 1:2] * N[:, None, :] * d / 2 + SG[None, :, 2:3] * Z3 * h, col)
    def bars(s, P, Q, th, col):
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

# ---------- warna ----------
CONC, CONC2, DARK = (.56, .56, .54), (.47, .47, .46), (.12, .13, .15)
ORANGE, VIPC, WHITE, STEEL = np.array([.85, .27, .05]), np.array([.22, .24, .28]), (.9, .9, .9), (.86, .87, .9)

tri, seat, roof, pit, city, emit, memb = Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh()

def tier(d0, z0, rows, D, R, zfront, front_col, vom_rows=(), sp=0.52):
    for r in range(rows):
        d, z = d0 + r * D, z0 + r * R
        cut = vom_mask if r in vom_rows else None
        strip(tri, d, z, d + D, z, CONC, cut)
        strip(tri, d, zfront if r == 0 else z - R, d, z, front_col if r == 0 else CONC2, cut)
        P, N, AX, CO, rc = path(d + D * .45, sp=sp)
        keep = ~aisle_mask(AX, CO, rc)
        if r in vom_rows: keep &= ~vom_mask(AX, CO)
        P, N = P[keep], N[keep]; k = len(P)
        col = ORANGE[None] * (0.88 + 0.14 * hsh(np.arange(k) + r * 977))[:, None]
        if POLA == 'mosaik':
            lift = (z0 + r * R) / 30.0                       # 0 di bawah → ±1 di atas
            u = np.clip(hsh(np.arange(k) * 3.1 + r * 577 + d0 * 41) * 0.75 + lift * 0.45 - 0.1, 0, .999)
            col = MOSAIK[(u * len(MOSAIK)).astype(int)].copy()
        vip = (N[:, 1] < -.5) & (np.abs(P[:, 0]) < 10) & (d0 < 10)
        col[vip] = VIPC
        C, T3, N3 = to3(P, z), t3(N), n3(N)
        seat.boxes(C, T3, N3, .46, .42, .42, col)
        seat.boxes(C + N3 * .19, T3, N3, .46, .06, .8, col * .85)
        if ISI > 0:
            ix = np.arange(k)
            occ = hsh(ix * 7.7 + r * 131 + d0 * 3.3) < ISI
            if occ.any():
                Co, To, No = C[occ], T3[occ], N3[occ]; io = ix[occ]
                body = BAJU[(hsh(io * 5.3 + r * 17) * len(BAJU)).astype(int)]
                skin = KULIT[(hsh(io * 2.9 + r * 7) * len(KULIT)).astype(int)]
                seat.boxes(Co + No * .05 + Z3 * .42, To, No, .44, .30, .58, body)
                seat.boxes(Co + No * .03 + Z3 * 1.0, To, No, .22, .22, .24, skin)
        Ca, Na = aisle_pts(d + .75 * D)
        tri.boxes(to3(Ca, z), t3(Na), n3(Na), 1.0, D / 2, R / 2, (.66, .66, .64))

# tingkat bawah
L_D0, L_Z0, L_ROWS, L_D, L_R = 6.0, 1.2, 22, .85, .42
tier(L_D0, L_Z0, L_ROWS, L_D, L_R, 0.0, DARK, vom_rows=range(6, 14))
L_TOP_D, L_TOP_Z = L_D0 + L_ROWS * L_D, L_Z0 + (L_ROWS - 1) * L_R
# papan iklan LED di dinding depan
P0 = path(5.95, COUNTS)[0]; nq = len(P0); qi = np.arange(nq)
strip(emit, 5.95, .15, 5.95, 1.05, np.where(((qi // 6) % 2)[:, None] == 0, np.array([[2.4, .9, .15]]), np.array([[.3, .6, 2.2]])))
# concourse di antara tingkat
U_D0, U_Z0, U_ROWS, U_D, U_R = 27.0, 15.4, 18, .9, .55
U_LAST_Z = U_Z0 + (U_ROWS - 1) * U_R; U_TOP_D = U_D0 + U_ROWS * U_D
strip(tri, L_TOP_D, L_TOP_Z, 31.0, L_TOP_Z, CONC)
soff = lambda d: 14.0 + (d - U_D0) / (U_TOP_D - U_D0) * (U_LAST_Z - 1.0 - 14.0)
strip(tri, 31.0, L_TOP_Z, 31.0, soff(31.0), DARK)
strip(tri, U_D0, 14.0, U_TOP_D, U_LAST_Z - 1.0, (.3, .31, .33))                 # plafon bawah tingkat atas
# tingkat atas + fasia putih + pita LED
tier(U_D0, U_Z0, U_ROWS, U_D, U_R, 14.0, WHITE, sp=0.55)
strip(emit, U_D0 - .05, 14.45, U_D0 - .05, 14.95, (2.6, .8, .12))
strip(tri, U_TOP_D, U_LAST_Z, U_TOP_D, 28.5, WHITE)
strip(tri, 44.5, 0.0, 44.5, 24.0, (.78, .78, .76))                              # dinding luar

# vomitory: celah di tribun bawah + terowongan ke bawah tribun
dd = lambda r: L_D0 + r * L_D
d6, d14, zf, zc = dd(6), dd(14), L_Z0 + 5 * L_R, 6.3
for axis, vals in (('x', VOM_X), ('y', VOM_Y)):
    for c in vals:
        for s in (1, -1):
            def pt(t, d, z, axis=axis, c=c, s=s):
                return np.array([[c + t, s * (B + d), z]]) if axis == 'x' else np.array([[s * (A + d), c + t, z]])
            Nv = np.array([[0, s, 0.]]) if axis == 'x' else np.array([[s, 0, 0.]]); Tv = np.array([[-Nv[0, 1], Nv[0, 0], 0.]])
            for t in (-1.95, 1.95):
                tri.boxes(pt(t, (d6 + d14) / 2, zf), Tv, Nv, .3, d14 - d6, L_Z0 + 13 * L_R + .9 - zf, (.62, .62, .6))
                tri.boxes(pt(t, (d14 + 31) / 2, zf), Tv, Nv, .3, 31 - d14, zc + .3 - zf, (.42, .42, .43))
            tri.boxes(pt(0, (d6 + 31) / 2, zf - .3), Tv, Nv, 3.6, 31 - d6, .3, (.36, .36, .37))
            tri.boxes(pt(0, (d14 + 31) / 2, zc), Tv, Nv, 4.2, 31 - d14, .3, (.42, .42, .43))
            tri.boxes(pt(0, d14, zc), Tv, Nv, 3.9, .3, L_Z0 + 14 * L_R - zc, CONC2)
            tri.boxes(pt(0, 31, zf), Tv, Nv, 3.6, .3, zc - zf, (.5, .5, .5))
            emit.boxes(pt(0, 30.75, zf + .6), Tv, Nv, 3.0, .05, 2.0, (2.2, 2.2, 2.1))
            for dl in np.arange(15.5, 30, 2.5): emit.boxes(pt(0, dl, zc - .06), Tv, Nv, .25, 1.2, .05, (7, 7, 6.4))

# ---------- atap space frame ----------
RD = np.linspace(6, 46, 9)
ztop = lambda d: 34 - (d - 6) / 40 * 3.5
TP, BP = [], []
for d in RD:
    P = path(d, COUNTS)[0][::2]; TP.append(to3(P, ztop(d))); BP.append(to3(P, ztop(d) - 2.6))
TP, BP = np.array(TP), np.array(BP); nr = TP.shape[1]; i = np.arange(nr); j = (i + 1) % nr
for L in (TP, BP):
    roof.bars(L[:, i].reshape(-1, 3), L[:, j].reshape(-1, 3), .28, STEEL)
    roof.bars(L[:-1].reshape(-1, 3), L[1:].reshape(-1, 3), .28, STEEL)
roof.bars(TP.reshape(-1, 3), BP.reshape(-1, 3), .16, STEEL)
roof.bars(BP[:-1].reshape(-1, 3), TP[1:].reshape(-1, 3), .16, STEEL)
roof.bars(TP[:, i].reshape(-1, 3), BP[:, j].reshape(-1, 3), .16, STEEL)
for k in range(len(RD) - 1):                                                    # membran di setengah luar
    if RD[k] < 26: continue
    Q = np.stack([TP[k, i], TP[k, j], TP[k + 1, j], TP[k + 1, i]], 1) + np.array([0, 0, .2]); memb.quads(Q, (.93, .93, .94))
P46, N46 = path(46, COUNTS)[0][::2], path(46, COUNTS)[1][::2]
for q in range(0, nr, 6):                                                       # kolom + penopang miring
    roof.bars(to3(P46[q:q + 1], 0), BP[-1, q:q + 1], 1.1, WHITE)
    roof.bars(to3(P46[q:q + 1] + N46[q:q + 1] * 6, 0), BP[-1, q:q + 1], .7, WHITE)
fP = path(46.8, COUNTS)[0][::2]
roof.bars(to3(fP, 0), to3(fP, 27.6), .35, (.82, .82, .8))                       # sirip fasad
emit.boxes(BP[0, ::3] - np.array([0, 0, .2]), np.tile([[1., 0, 0]], (len(BP[0, ::3]), 1)), np.tile([[0, 1., 0]], (len(BP[0, ::3]), 1)), 1.4, 1.4, .15, (9, 9, 8.5))

# ---------- lapangan ----------
for s in range(14):
    x0 = -A + s * (2 * A / 14)
    pit.boxes(np.array([[x0 + A / 14, 0, -.02]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), 2 * A / 14, 2 * B + 12, .02, (.07, .3, .06) if s % 2 else (.09, .36, .07))
def line(p, q, th=.12): pit.bars(np.array([[p[0], p[1], .02]]), np.array([[q[0], q[1], .02]]), th, (.95, .95, .95))
for y in (-34, 34): line((-52.5, y), (52.5, y))
for x in (-52.5, 0, 52.5): line((x, -34), (x, 34))
for sg in (-1, 1):
    X = 52.5 * sg
    for dx, hw in ((16.5, 20.16), (5.5, 9.16)):
        line((X, -hw), (X - sg * dx, -hw)); line((X, hw), (X - sg * dx, hw)); line((X - sg * dx, -hw), (X - sg * dx, hw))
    pit.bars(np.array([[X, -3.66, 0], [X, 3.66, 0], [X, -3.66, 2.44]]), np.array([[X, -3.66, 2.44], [X, 3.66, 2.44], [X, 3.66, 2.44]]), .14, (1, 1, 1))
ang = np.linspace(0, 2 * math.pi, 49)
pit.bars(np.column_stack([9.15 * np.cos(ang[:-1]), 9.15 * np.sin(ang[:-1]), np.full(48, .02)]),
         np.column_stack([9.15 * np.cos(ang[1:]), 9.15 * np.sin(ang[1:]), np.full(48, .02)]), .12, (.95, .95, .95))
# layar besar di ujung barat, menggantung di bawah atap
emit.boxes(np.array([[-(A + 20.5), 0, 21.0]]), np.array([[0, 1., 0]]), np.array([[1., 0, 0]]), 22, .2, 8, (.25, .5, 1.6))
tri.boxes(np.array([[-(A + 21.0), 0, 20.6]]), np.array([[0, 1., 0]]), np.array([[1., 0, 0]]), 23, .8, 8.8, DARK)

# ---------- sekitar: plaza + kota ----------
city.boxes(np.array([[0, 0, -.2]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), 1800, 1800, .05, (.27, .32, .24))
city.boxes(np.array([[0, 0, -.13]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), 290, 250, .05, (.62, .62, .6))
rng = random.Random(5); Cs, Ws, Ds, Hs, Cols = [], [], [], [], []
while len(Cs) < 150:
    r, g = rng.uniform(190, 560), rng.uniform(0, 2 * math.pi)
    bx, by = r * math.cos(g), r * math.sin(g); cx, cy = 170.0, -240.0; L2 = cx * cx + cy * cy
    u = max(0.0, min(1.5, (bx * cx + by * cy) / L2))
    if math.hypot(bx - u * cx, by - u * cy) < 70: continue                      # koridor pandang drone bebas gedung
    Cs.append((r * math.cos(g), r * math.sin(g), 0)); Ws.append(rng.uniform(14, 34)); Ds.append(rng.uniform(14, 34)); Hs.append(rng.uniform(18, 140))
    v = rng.uniform(.55, .85); Cols.append((v * .92, v * .95, v))
city.boxes(np.array(Cs), np.tile([[1., 0, 0]], (150, 1)), np.tile([[0, 1., 0]], (150, 1)), Ws, Ds, Hs, np.array(Cols))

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
MA = mat_attr("Beton", rough=.88, vary=.32, bump=.25, nscale=.9, spec=.3)
MS = mat_attr("Plastik", rough=.36, vary=.08, nscale=3, spec=.55, coat=.15)
MR = mat_attr("Baja", rough=.3, metal=.75, vary=.06, nscale=2)
MM = mat_attr("Membran", rough=.55, spec=.35)
MP = mat_attr("Rumput", rough=.92, vary=.28, bump=.35, nscale=1.6, spec=.2)
MC = mat_attr("Kota", rough=.7, vary=.18, nscale=.05, spec=.4)
ME = mat_attr("Lampu", emit_=True)
tri.obj("Tribun", MA); seat.obj("Kursi", MS); roof.obj("Atap", MR); memb.obj("Membran", MM); pit.obj("Lapangan", MP); city.obj("Kota", MC); emit.obj("Cahaya", ME)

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
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 40)); c = bpy.context.object; c.name = "Kabut"; c.scale = (700, 700, 80)
    m = bpy.data.materials.new("Kabut"); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED": nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (*col, 1); v.inputs["Density"].default_value = density; v.inputs["Anisotropy"].default_value = .5
    nt.links.new(v.outputs[0], out.inputs["Volume"]); c.data.materials.append(m)

w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; wn = w.node_tree
bg = next(n for n in wn.nodes if n.type == "BACKGROUND")
SUN_EL, SUN_AZ = math.radians(34), math.radians(212)
if MODE == 'siang':
    sky = wn.nodes.new("ShaderNodeTexSky")
    types = [i.identifier for i in sky.bl_rna.properties["sky_type"].enum_items]; print("sky:", types)
    for t in types:
        if t not in ('PREETHAM', 'HOSEK_WILKIE'): sky.sky_type = t; break
    for k, v in (("sun_disc", False), ("sun_elevation", SUN_EL), ("sun_rotation", SUN_AZ), ("altitude", 200.0), ("air_density", 1.2), ("dust_density", 1.6)):
        try: setattr(sky, k, v)
        except Exception: pass
    wn.links.new(sky.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = .32
    sd = lamp('SUN', "Matahari", (0, 0, 100), None, 4.6, (1, .95, .88)); sd.data.angle = math.radians(1.2)
    sd.rotation_euler = (math.pi / 2 - SUN_EL, 0, SUN_AZ + math.pi / 2)
    haze(.00045, (.78, .86, 1.0))
else:
    bg.inputs["Color"].default_value = (.012, .02, .045, 1); bg.inputs["Strength"].default_value = 1.0
    lamp('SUN', "Bulan", (0, 0, 100), None, .08, (.6, .7, 1.0)).rotation_euler = (math.radians(50), 0, math.radians(120))
    P = path(24, COUNTS)[0][::38]
    for q, p in enumerate(P):                                                     # lampu sorot di cincin dalam atap
        lamp('SPOT', f"Sorot{q}", (p[0] * 1.5, p[1] * 1.5, 31.5), (p[0] * .15, p[1] * .15, 0), 2.6e5, (.93, .96, 1.0), size=.6, spot=(math.radians(75), .35), shadow=q % 3 == 0)
    lamp('AREA', "Isi", (0, 0, 60), (0, 0, 0), 1.2e5, (.8, .86, 1.0), size=80, shadow=False)
    haze(.0012, (.85, .88, 1.0))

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
try: ee.ray_tracing_options.resolution_scale = '2'
except Exception: pass
try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("look:", e)
r.image_settings.file_format = 'PNG'
print(f"bangun {time.time() - T0:.1f} dtk", flush=True)

# ---------- daftar sudut kamera (tata bahasa kamera video referensi) ----------
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_end = 3000
CAMS = [
    ("01-drone",            (170, -240, 160), (0, 0, 0), 30),        # establishing: mangkuk utuh + kota
    ("02-sudut-atas",       (80.5, -62.5, 23.4), (-30, 20, 0), 22),  # pojok tingkat atas, diagonal menyeberang mangkuk
    ("03-top-down",         (0, 0, 260), None, 30),                  # tegak lurus ke bawah menembus atap
    ("04-balik-kursi",      (6, -63.1, 9.4), (0, 0, 1.5), 26),       # over-the-shoulder di belakang barisan kursi
    ("05-sepanjang-baris",  (36, -62.0, 9.1), (-40, -57.5, 5.0), 35),# lateral, kursi menjauh
    ("06-lapangan-ke-ujung",(25, 0, 1.7), (-80, 0, 16), 22),         # mata manusia dari lapangan ke tribun ujung
    ("07-mendongak",        (0, -28, 1.5), (0, -60, 40), 16),        # worm's eye ke tepi atap
    ("08-terowongan",       (14, -70, 4.9), (14, -20, 4.2), 20),     # one-point dari dalam vomitory
    ("09-pojok",            (50, -31, 1.7), (82, -66, 14), 18),      # dari bendera sudut ke tribun melengkung
    ("10-bibir-atas",       (-17.5, -69.5, 17.0), (-10, -45, 2), 18),# dari tepi tingkat atas melihat tingkat bawah
]
for name, loc, tgt, lens in CAMS:
    if ONLY and name not in ONLY and name[:2] not in ONLY: continue
    t = time.time(); cam.location = loc; cd.lens = lens
    if tgt is None: cam.rotation_euler = (0, 0, math.pi / 2)
    else: aim(cam, tgt)
    r.filepath = os.path.join(OUT, name + ("" if MODE == "siang" else "-malam") + ".png"); bpy.ops.render.render(write_still=True)
    print(f"{name} {time.time() - t:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
