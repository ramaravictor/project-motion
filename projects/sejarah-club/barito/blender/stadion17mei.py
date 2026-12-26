# Stadion 17 Mei Banjarmasin (studi bentuk, ilustrasi) + 22 pemain + bola.
#   Blender -b --factory-startup --python stadion17mei.py -- <out> [RES%] [kamera,..] [siang|malam]
# Kerangka (Mesh numpy, mat_attr, lamp) dari skill blender-video-3d; bentuk stadion ditulis baru:
# stadion atletik (lintasan 400 m oval), mangkuk satu tingkat, tribun utama beratap kanopi di sisi +y.
# Mengikuti 2 foto udara dari user (riset/referensi): atap merah marun + lis kuning di tribun utama melengkung
# dan tribun seberang, ujung beton terbuka, fasad kuning bersirip putih, lintasan merah, lapangan latihan. Tetap ilustrasi.
import bpy, sys, os, math, time, random, numpy as np
from mathutils import Vector

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if len(argv) > 0 else "/tmp/stadion17mei"
RES = int(argv[1]) if len(argv) > 1 else 30
ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
MODE = argv[3] if len(argv) > 3 else 'siang'
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

# ---------- denah: lintasan 400 m (lurus 84,39 m, jari-jari dalam 36,5 m) ----------
SX, RT, TW = 42.195, 36.5, 9.76
RS = RT + TW + 1.4                       # tepi depan tribun
COUNTS = [160, 300, 160, 300]
AIS_X = np.arange(-35, 36, 14.0); ARC_U = np.array([.17, .33, .5, .67, .83])
VOM_X = np.array([-28., 28.]); VOM_U = np.array([.5])

def ring(r, counts=None, sp=.52):
    pcs = [('L', (SX, r), (-SX, r), (0, 1)), ('A', (-SX, 0), math.pi / 2), ('L', (-SX, -r), (SX, -r), (0, -1)), ('A', (SX, 0), -math.pi / 2)]
    Ps, Ns, AX, CO = [], [], [], []
    for i, pc in enumerate(pcs):
        if pc[0] == 'L':
            _, p0, p1, n = pc; p0 = np.array(p0, float); p1 = np.array(p1, float)
            k = counts[i] if counts else max(1, int(round(np.linalg.norm(p1 - p0) / sp))); u = (np.arange(k) + .5) / k
            P = p0 + (p1 - p0) * u[:, None]; Nn = np.tile(np.array(n, float), (k, 1)); co = P[:, 0]; ax = np.zeros(k)
        else:
            _, c, a0 = pc
            k = counts[i] if counts else max(1, int(round(r * math.pi / sp))); u = (np.arange(k) + .5) / k; ang = a0 + u * math.pi
            Nn = np.stack([np.cos(ang), np.sin(ang)], 1); P = np.array(c, float) + Nn * r; co = u; ax = np.full(k, 2)
        Ps.append(P); Ns.append(Nn); AX.append(ax); CO.append(co)
    return np.concatenate(Ps), np.concatenate(Ns), np.concatenate(AX), np.concatenate(CO), r
def path(d, counts=None, sp=.52): return ring(RS + d, counts, sp)

def near(co, pos, tol): return np.min(np.abs(co[:, None] - pos[None, :]), 1) < tol
def aisle_mask(AX, CO, r, tol=.55):
    L = r * math.pi
    return ((AX == 0) & near(CO, AIS_X, tol)) | ((AX == 2) & near(CO * L, ARC_U * L, tol))
def vom_mask(AX, CO, r=RS + 6, tol=1.8):
    L = r * math.pi
    return ((AX == 0) & near(CO, VOM_X, tol)) | ((AX == 2) & near(CO * L, VOM_U * L, tol))
def to3(P, z): return np.column_stack([P, np.broadcast_to(np.asarray(z, float), (len(P),))])
def n3(N): return np.column_stack([N, np.zeros(len(N))])
def t3(N): return np.column_stack([-N[:, 1], N[:, 0], np.zeros(len(N))])
def hsh(i): x = np.sin(np.asarray(i, float) * 12.9898 + 78.233) * 43758.5453; return x - np.floor(x)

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
    def boxes(s, C, T, N, w, d, h, col):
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

def strip_r(m, r0, z0, r1, z1, col, cut=None):
    P0, N0, AX, CO, _ = ring(r0, COUNTS); P1 = ring(r1, COUNTS)[0]
    n = len(P0); i = np.arange(n); j = (i + 1) % n
    Q = np.stack([to3(P0[i], z0), to3(P0[j], z0), to3(P1[j], z1), to3(P1[i], z1)], 1)
    col = np.broadcast_to(np.asarray(col, float).reshape(-1, 3), (n, 3))
    if cut is not None: keep = ~(cut(AX[i], CO[i]) | cut(AX[j], CO[j])); Q, col = Q[keep], col[keep]
    m.quads(Q, col)
def strip(m, d0, z0, d1, z1, col, cut=None): strip_r(m, RS + d0, z0, RS + d1, z1, col, cut)

def aisle_pts(d):
    r = RS + d; C, N = [], []
    for x in AIS_X: C += [(x, r), (x, -r)]; N += [(0, 1), (0, -1)]
    for cx, a0 in ((-SX, math.pi / 2), (SX, -math.pi / 2)):
        for u in ARC_U:
            g = a0 + u * math.pi; n = (math.cos(g), math.sin(g)); C.append((cx + n[0] * r, n[1] * r)); N.append(n)
    return np.array(C, float), np.array(N, float)

# ---------- warna ----------
CONC, CONC2, DARK = (.6, .6, .58), (.48, .48, .47), (.08, .09, .11)
YE, BL, BL2, WHITE = np.array([.96, .72, .04]), np.array([.05, .22, .62]), np.array([.12, .36, .78]), (.9, .91, .93)
LAMP_E = 9.0 if MODE == 'malam' else 1.1

tri, seat, roof, pit, land, emit, memb, ppl, water = Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh()

def seat_cols(P, AX, CO, r_, key):
    k = len(P)
    ang = np.arctan2(P[:, 1], P[:, 0] * .8)
    sect = np.floor((ang + math.pi) / (2 * math.pi) * 12).astype(int)
    base = np.where((sect % 2 == 0)[:, None], YE[None], BL[None])
    base = np.where((r_ >= 13), BL2[None], base)                   # baris atas biru muda
    return base * (0.9 + 0.14 * hsh(np.arange(k) + r_ * 977 + key))[:, None]

# zona tribun (dari foto user): 1 = tribun utama beratap melengkung (+y, sampai sepertiga lengkung),
# 2 = tribun lurus beratap di seberang (-y), 0 = tribun beton terbuka di kedua ujung
def zone(P):
    x, y = P[:, 0], P[:, 1]
    zz = np.zeros(len(P), int)
    phiL = np.arctan2(y, x + SX); phiR = np.arctan2(y, x - SX)
    main = (y > 0) & ((np.abs(x) <= SX) | ((x < -SX) & (phiL < math.radians(150))) | ((x > SX) & (phiR > math.radians(30))))
    opp = (y < 0) & (np.abs(x) < SX * .8)
    zz[main] = 1; zz[opp] = 2
    return zz
RED, YEL, NAVS = np.array([.6, .09, .06]), np.array([.96, .74, .05]), np.array([.05, .1, .26])
PAL = np.array([YEL, RED, NAVS])
OPEN_C = (.78, .78, .75)
def zcol(d, col):
    Zr = zone(ring(RS + d, COUNTS)[0]); return np.where((Zr == 0)[:, None], np.array([OPEN_C]), np.array([col], float))
def seat_cols(P, r_, key):
    k = len(P); s = np.floor((np.arctan2(P[:, 1], P[:, 0] * .8) + math.pi) / (2 * math.pi) * 18).astype(int) % 3
    return PAL[s] * (0.9 + 0.14 * hsh(np.arange(k) + r_ * 977 + key))[:, None]

# mangkuk satu tingkat keliling
B_ROWS, B_D, B_R, B_Z0 = 18, .8, .45, 1.2
for r_ in range(B_ROWS):
    d, z = r_ * B_D, B_Z0 + r_ * B_R
    cut = vom_mask if 5 <= r_ <= 10 else None
    strip(tri, d, z, d + B_D, z, zcol(d, CONC), cut)
    strip(tri, d, 0 if r_ == 0 else z - B_R, d, z, (.95, .95, .95) if r_ == 0 else zcol(d, CONC2) * .92, cut)
    P, N, AX, CO, rr = path(d + B_D * .45)
    keep = ~aisle_mask(AX, CO, rr) & (zone(P) > 0)
    if cut: keep &= ~vom_mask(AX, CO)
    P, N = P[keep], N[keep]
    col = seat_cols(P, r_, 0)
    C, T3, N3 = to3(P, z), t3(N), n3(N)
    seat.boxes(C, T3, N3, .46, .42, .42, col); seat.boxes(C + N3 * .19, T3, N3, .46, .06, .78, col * .85)
    Ca, Na = aisle_pts(d + .75 * B_D)
    tri.boxes(to3(Ca, z), t3(Na), n3(Na), 1.0, B_D / 2, B_R / 2, (.72, .72, .7))
TOP_D, TOP_Z = B_ROWS * B_D, B_Z0 + (B_ROWS - 1) * B_R
strip(tri, TOP_D, TOP_Z, TOP_D, TOP_Z + 1.2, (.85, .86, .88))
strip(tri, TOP_D + .3, 0.0, TOP_D + .3, TOP_Z + 1.2, (.8, .8, .8))
strip(tri, TOP_D, TOP_Z + 1.2, TOP_D + .3, TOP_Z + 1.2, WHITE)
for c in VOM_X:
    for s in (1, -1): tri.boxes([[c, s * (RS + 8 * B_D), 0]], X1, Y1, 3.4, 6 * B_D, B_Z0 + 4.6 * B_R, DARK)
for s in (1, -1): tri.boxes([[s * (SX + RS + 8 * B_D), 0, 0]], Y1, X1, 3.4, 6 * B_D, B_Z0 + 4.6 * B_R, DARK)
P0 = ring(RS - .25, sp=2.0)[0]
tri.bars(to3(P0, 1.15), to3(np.roll(P0, -1, 0), 1.15), .06, (.2, .22, .25))
for k in range(0, len(P0), 2): tri.bars(to3(P0[k:k + 1], 0), to3(P0[k:k + 1], 1.15), .05, (.2, .22, .25))

# fasad luar kuning + sirip vertikal putih
FO = TOP_D + 2.2
strip(tri, FO, 0, FO, TOP_Z + 2.0, YEL * .93)
strip(tri, FO + .05, TOP_Z + 1.2, FO + .05, TOP_Z + 2.0, WHITE)
pP = ring(RS + FO + .25, sp=2.2)[0]
roof.bars(to3(pP, .4), to3(pP, TOP_Z + 1.6), .35, WHITE)

# atap merah marun bersegmen + lis kuning + sirip, ditopang kolom di belakang
def roof_zone(zid, r0, r1, zf, zb):
    P0 = ring(r0, COUNTS)[0]; P1 = ring(r1, COUNTS)[0]
    Zr = zone(P0); n = len(P0); i = np.arange(n); j = (i + 1) % n
    keep = (Zr[i] == zid) & (Zr[j] == zid); i, j = i[keep], j[keep]
    seg = (i // 14) % 2
    memb.quads(np.stack([to3(P0[i], zf), to3(P0[j], zf), to3(P1[j], zb), to3(P1[i], zb)], 1), np.where(seg[:, None] == 0, RED[None], RED[None] * .8))
    memb.quads(np.stack([to3(P0[i], zf - 1.3), to3(P0[j], zf - 1.3), to3(P0[j], zf), to3(P0[i], zf)], 1), YEL)          # lis depan
    memb.quads(np.stack([to3(P1[i], TOP_Z + 1.2), to3(P1[j], TOP_Z + 1.2), to3(P1[j], zb), to3(P1[i], zb)], 1), YEL * .9)  # dinding belakang
    f = i[i % 14 == 0]
    roof.bars(to3(P0[f], zf + .25), to3(P1[f], zb + .25), .35, YEL * .85)
    c = i[i % 20 == 0]
    roof.bars(to3(P1[c], 0), to3(P1[c], zb), .7, WHITE)
    Pm = (P0[c] * .8 + P1[c] * .2)
    emit.boxes(to3(Pm, zf - .4), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), 1.6, .6, .12, (LAMP_E, LAMP_E, LAMP_E * .94))
roof_zone(1, RS + 1.0, RS + TOP_D + 1.2, TOP_Z + 8.5, TOP_Z + 5.5)
roof_zone(2, RS + 3.0, RS + TOP_D + 1.2, TOP_Z + 6.5, TOP_Z + 5.0)

# lapangan latihan berpagar hijau di samping stadion
TPX, TPY = 55.0, -112.0
land.boxes([[TPX, TPY, -.19]], X1, Y1, 50, 32, .05, (.12, .45, .12))
for xx, yy, ww, hh in ((TPX, TPY - 16, 50, 0), (TPX, TPY + 16, 50, 0), (TPX - 25, TPY, 0, 32), (TPX + 25, TPY, 0, 32)):
    land.boxes([[xx, yy, 0]], X1, Y1, max(ww, .1), max(hh, .1), 6, (.1, .4, .18))

# ---------- lintasan + lapangan ----------
def fill(m, r, z, col):                    # isi oval (kipas dari pusat)
    P = ring(r, COUNTS)[0]; n = len(P); i = np.arange(n); j = (i + 1) % n
    c = np.zeros((n, 3)) + [0, 0, z]
    m.quads(np.stack([c, c, to3(P[j], z), to3(P[i], z)], 1), col)
strip_r(pit, RT, -.03, RT + TW + 1.4, -.03, (.55, .2, .12))                    # lintasan merah bata
for k in range(9):
    P = ring(RT + k * TW / 8, sp=1.5)[0]
    pit.bars(to3(P, -.02), to3(np.roll(P, -1, 0), -.02), .05, (.92, .92, .9))
fill(pit, RT, -.04, (.09, .34, .08))
for s in range(14):
    x0 = -52.5 + s * 7.5
    pit.boxes([[x0 + 3.75, 0, -.03]], X1, Y1, 7.5, 68, .02, (.07, .3, .06) if s % 2 else (.09, .37, .07))
def line(p, q, th=.12): pit.bars([[p[0], p[1], .0]], [[q[0], q[1], .0]], th, (.95, .95, .95))
for y in (-34, 34): line((-52.5, y), (52.5, y))
for x in (-52.5, 0, 52.5): line((x, -34), (x, 34))
for sg in (-1, 1):
    X = 52.5 * sg
    for dx, hw in ((16.5, 20.16), (5.5, 9.16)):
        line((X, -hw), (X - sg * dx, -hw)); line((X, hw), (X - sg * dx, hw)); line((X - sg * dx, -hw), (X - sg * dx, hw))
    pit.bars([[X, -3.66, 0], [X, 3.66, 0], [X, -3.66, 2.44]], [[X, -3.66, 2.44], [X, 3.66, 2.44], [X, 3.66, 2.44]], .14, (1, 1, 1))
    for yy in np.arange(-3.66, 3.7, .3): pit.bars([[X + sg * 1.8, yy, 0]], [[X + sg * .1, yy, 2.4]], .02, (.92, .92, .92))
    for zz in np.arange(.1, 2.45, .3): pit.bars([[X + sg * (1.8 - zz * .7), -3.66, zz]], [[X + sg * (1.8 - zz * .7), 3.66, zz]], .02, (.92, .92, .92))
ang = np.linspace(0, 2 * math.pi, 49)
pit.bars(np.column_stack([9.15 * np.cos(ang[:-1]), 9.15 * np.sin(ang[:-1]), np.zeros(48)]),
         np.column_stack([9.15 * np.cos(ang[1:]), 9.15 * np.sin(ang[1:]), np.zeros(48)]), .12, (.95, .95, .95))
for sx in (-1, 1):                                                              # bangku cadangan
    tri.boxes([[sx * 10, RT - 1.0, 0]], X1, Y1, 8, 1.6, 1.1, (.05, .22, .62))
    memb.boxes([[sx * 10, RT - 1.2, 1.1]], X1, Y1, 8.4, 2.0, .9, (.75, .85, .92))

# ---------- pemain (figur low-poly, tanpa wajah) ----------
SKIN, HAIR, SHOE = (.5, .34, .22), (.05, .04, .04), (.04, .04, .05)
HOME = ((.96, .72, .04), (.05, .2, .6), (.96, .72, .04))       # Barito: kuning, celana biru
AWAY = ((.92, .93, .95), (.12, .12, .14), (.92, .93, .95))     # lawan fiktif: putih-hitam
GKH, GKA, REF = ((.1, .62, .32), (.08, .3, .15), (.1, .62, .32)), ((.95, .45, .08), (.2, .2, .2), (.95, .45, .08)), ((.08, .08, .09), (.08, .08, .09), (.08, .08, .09))
def person(m, p, yaw, ph, kit, run=1.0):
    shirt, shorts, socks = kit
    f = np.array([math.cos(yaw), math.sin(yaw), 0.]); s = np.array([-math.sin(yaw), math.cos(yaw), 0.])
    a = .6 * math.sin(ph) * run
    legs = []
    for side, aa in ((1, a), (-1, -a)):
        hip = s * side * .11 + Z3 * .93
        kn = hip + f * math.sin(aa) * .46 - Z3 * math.cos(aa) * .46
        bend = max(0., -aa) * 1.5 + .12 * run
        ft = kn + f * math.sin(aa - bend) * .46 - Z3 * math.cos(aa - bend) * .46
        legs.append((hip, kn, ft))
    dz = .07 - min(l[2][2] for l in legs)
    o = np.array([p[0], p[1], dz])
    for hip, kn, ft in legs:
        m.bars([o + hip], [o + kn], .15, SKIN); m.bars([o + kn], [o + ft], .12, socks)
        m.boxes([o + ft - Z3 * .07 + f * .05], s, f, .11, .27, .09, SHOE)
    m.boxes([o + Z3 * .74], s, f, .42, .26, .28, shorts)
    m.boxes([o + Z3 * .98 + f * .03], s, f, .44, .25, .52, shirt)
    for side, aa in ((1, -a), (-1, a)):
        sh = o + s * side * .27 + Z3 * 1.44
        el = sh + f * math.sin(aa) * .3 - Z3 * math.cos(aa) * .3 + s * side * .04
        hd = el + f * math.sin(aa + .9) * .27 - Z3 * math.cos(aa + .9) * .27
        m.bars([sh], [el], .13, shirt); m.bars([el], [hd], .09, SKIN)
    m.boxes([o + Z3 * 1.5], s, f, .12, .12, .08, SKIN)
    m.boxes([o + Z3 * 1.56], s, f, .2, .22, .24, SKIN)
    m.boxes([o + Z3 * 1.77 - f * .01], s, f, .21, .23, .06, HAIR)

BALL = np.array([23.0, 6.6])
SQUAD = [  # (x, y, kit, run)
    (-48, 0, GKH, .15), (-14, -22, HOME, .6), (-18, -7, HOME, .5), (-17, 8, HOME, .5), (-10, 24, HOME, .7),
    (6, -14, HOME, .9), (10, 2, HOME, 1.), (14, 18, HOME, .9), (22, 6, HOME, 1.), (28, -10, HOME, 1.), (30, 20, HOME, 1.),
    (51, 0, GKA, .3), (36, -14, AWAY, .8), (34, -2, AWAY, 1.), (35, 9, AWAY, .9), (31, 22, AWAY, .7),
    (25.4, 4.2, AWAY, 1.), (18, 12, AWAY, .8), (20, -20, AWAY, .7), (-2, 4, AWAY, .5), (0, -12, AWAY, .5), (4, 16, AWAY, .5),
    (14, -4, REF, .7)]
for k, (x, y, kit, run) in enumerate([] if globals().get('NO_PEOPLE') else SQUAD):
    d = BALL - np.array([x, y]); yaw = math.atan2(d[1], d[0]) + (hsh(k * 7.1) - .5) * .6
    if kit is GKA: yaw = math.pi
    if kit is GKH: yaw = 0.
    person(ppl, (x, y), yaw, hsh(k * 3.3) * 2 * math.pi, kit, run)

# ---------- sekitar: plaza, kota padat, sungai, tiang lampu ----------
OUTR = RS + FO + 18
land.boxes([[0, 0, -.3]], X1, Y1, 3000, 3000, .05, (.22, .3, .14))
fill(land, OUTR, -.2, (.58, .58, .56))
rng = random.Random(17); H, HC, HH, TR = [], [], [], []
RIV = lambda x: 260 + 60 * math.sin(x / 140)                                    # sungai lebar (ilustrasi)
for i in range(-40, 41):
    for j in range(-40, 41):
        x, y = i * 16.0 + rng.uniform(-3, 3), j * 16.0 + rng.uniform(-3, 3)
        if abs(x) < SX + OUTR + 12 and abs(y) < OUTR + 12: continue
        if abs(x - TPX) < 32 and abs(y - TPY) < 24: continue
        if abs(y - RIV(x)) < 55: continue
        if abs(x - 160) < 7 or abs(y + 140) < 7: continue                        # dua jalan raya
        if rng.random() < .16: TR.append((x, y, -.2)); continue
        H.append((x, y, -.2)); HH.append(rng.choice([3.5, 3.5, 4, 7, 7, 10.5]) if math.hypot(x, y) > 200 else rng.choice([3.5, 4, 7]))
        HC.append(rng.choice([(.78, .74, .66), (.85, .82, .76), (.7, .66, .6), (.82, .78, .7)]))
H = np.array(H); HH = np.array(HH)
land.boxes(H, X1, Y1, 11, 11, HH, np.array(HC))
RC = np.array([rng.choice([(.5, .16, .1), (.18, .32, .55), (.55, .55, .56), (.4, .12, .1)]) for _ in H])
land.boxes(H + np.column_stack([np.zeros(len(H)), np.zeros(len(H)), HH]), X1, Y1, 11.6, 11.6, .6, RC)
TR = np.array(TR)
land.boxes(TR, X1, Y1, .5, .5, 4, (.3, .22, .14)); land.boxes(TR + [0, 0, 3.5], X1, Y1, 6, 6, 4, (.08, .24, .07))
land.boxes([[160, 0, -.24]], Y1, X1, 3000, 12, .05, (.2, .2, .21)); land.boxes([[0, -140, -.24]], X1, Y1, 3000, 12, .05, (.2, .2, .21))
xs = np.linspace(-1500, 1500, 301); W = 70
for k in range(len(xs) - 1):
    a0, a1 = xs[k], xs[k + 1]
    water.quads(np.array([[[a0, RIV(a0) - W / 2, -.25], [a1, RIV(a1) - W / 2, -.25], [a1, RIV(a1) + W / 2, -.25], [a0, RIV(a0) + W / 2, -.25]]]), (.16, .2, .18))
TOWERS = []
for ang0 in (math.radians(35), math.radians(145), math.radians(215), math.radians(325)):
    bx, by = (SX + OUTR - 8) * math.cos(ang0) * 1.05, (OUTR - 4) * math.sin(ang0) * 1.25
    TOWERS.append((bx, by))
    roof.bars([[bx, by, 0]], [[bx, by, 44]], .9, (.6, .62, .65))
    d = np.array([-bx, -by]); d /= np.linalg.norm(d); T = np.array([[-d[1], d[0], 0]]); Nn = np.array([[d[0], d[1], 0]])
    roof.boxes([[bx, by, 42]], T, Nn, 9, .6, 5, (.32, .33, .35))
    emit.boxes([[bx + d[0] * .4, by + d[1] * .4, 42.3]], T, Nn, 8.4, .1, 4.4, (LAMP_E * 1.2, LAMP_E * 1.2, LAMP_E * 1.1))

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
MK = mat_attr("Kain", rough=.68, vary=.06, nscale=6, spec=.4)
MW = mat_attr("Air", rough=.12, spec=.6)
ME = mat_attr("Lampu", emit_=True)
for m_, n_, mt in ((tri, "Tribun", MA), (seat, "Kursi", MS), (roof, "Rangka", MR), (memb, "Atap", MM), (pit, "Lapangan", MP),
                   (land, "Kota", ML), (ppl, "Pemain", MK), (water, "Sungai", MW), (emit, "Cahaya", ME)): m_.obj(n_, mt)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.11, location=(BALL[0], BALL[1], .11), segments=16, ring_count=8)
ball = bpy.context.object; ball.name = "Bola"
mb = bpy.data.materials.new("Bola"); mb.use_nodes = True
next(n for n in mb.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.95, .95, .95, 1)
ball.data.materials.append(mb)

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
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 40)); c = bpy.context.object; c.name = "Kabut"; c.scale = (1200, 1200, 80)
    m = bpy.data.materials.new("Kabut"); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED": nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (*col, 1); v.inputs["Density"].default_value = density; v.inputs["Anisotropy"].default_value = .5
    nt.links.new(v.outputs[0], out.inputs["Volume"]); c.data.materials.append(m)

w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; wn = w.node_tree
bg = next(n for n in wn.nodes if n.type == "BACKGROUND")
if MODE == 'siang':
    SUN_EL, SUN_AZ = math.radians(40), math.radians(230)
    sky = wn.nodes.new("ShaderNodeTexSky")
    for t in [i.identifier for i in sky.bl_rna.properties["sky_type"].enum_items]:
        if t not in ('PREETHAM', 'HOSEK_WILKIE'): sky.sky_type = t; break
    for k, v in (("sun_disc", False), ("sun_elevation", SUN_EL), ("sun_rotation", SUN_AZ), ("altitude", 200.0), ("air_density", 1.2), ("dust_density", 1.6)):
        try: setattr(sky, k, v)
        except Exception: pass
    wn.links.new(sky.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = .32
    sd = lamp('SUN', "Matahari", (0, 0, 100), None, 4.4, (1, .95, .88)); sd.data.angle = math.radians(1.2)
    sd.rotation_euler = (math.pi / 2 - SUN_EL, 0, SUN_AZ + math.pi / 2)
    haze(.0005, (.8, .87, 1.0))
else:
    bg.inputs["Color"].default_value = (.01, .016, .04, 1); bg.inputs["Strength"].default_value = 1.0
    lamp('SUN', "Bulan", (0, 0, 100), None, .06, (.6, .7, 1.0)).rotation_euler = (math.radians(50), 0, math.radians(120))
    for k, (bx, by) in enumerate(TOWERS):
        lamp('SPOT', f"Tiang{k}", (bx, by, 42), (bx * .15, by * .15, 0), 3.4e5, (.95, .97, 1.0), size=1.0, spot=(math.radians(62), .3), shadow=by < 0)
    lamp('AREA', "Isi", (0, 0, 60), (0, 0, 0), 6e4, (.8, .86, 1.0), size=130, shadow=False)
    haze(.0011, (.85, .88, 1.0))

r = sc.render
try: r.engine = 'BLENDER_EEVEE'
except TypeError as e: print("engine:", e)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, RES
ee = sc.eevee
for k, v in (("taa_render_samples", 64), ("use_raytracing", True), ("ray_tracing_method", 'SCREEN'), ("use_shadows", True), ("shadow_ray_count", 2),
             ("shadow_step_count", 8), ("use_fast_gi", True), ("fast_gi_method", 'GLOBAL_ILLUMINATION'), ("fast_gi_distance", 6.0),
             ("volumetric_tile_size", '8'), ("volumetric_samples", 64), ("volumetric_end", 1200.0), ("use_volumetric_shadows", True)):
    try: setattr(ee, k, v)
    except Exception as e: print("eevee", k, e)
try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("look:", e)
r.image_settings.file_format = 'PNG'
print(f"bangun {time.time() - T0:.1f} dtk", flush=True)

# ---------- sudut kamera ----------
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_end = 5000; cd.clip_start = .05
CAMS = [
    ("01-drone",        (150, -235, 125), (0, 8, 0), 30),
    ("02-sudut-atas",   (58, -62, 13.5), (-12, 14, 2), 20),
    ("03-tribun-utama", (6, -22, 1.7), (0, 70, 10), 22),
    ("04-aksi",         (31.5, -3.5, .9), (21, 6.5, 1.0), 32),
    ("05-tele-pemain",  (2, -44, 7), (19, 4, 1), 70),
    ("06-top-down",     (0, 0, 230), None, 30),
    ("07-balik-gawang", (56.6, -1.2, 1.5), (22, 4, 1.2), 26),
    ("08-udara-ref",    (70, 190, 110), (0, -8, 0), 26),
    ("09-bangku",       (3.5, 33.2, 1.3), (-2, -10, 2.4), 24),
]
for name, loc, tgt, lens in ([] if globals().get('NO_RENDER') else CAMS):
    if ONLY and name not in ONLY and name[:2] not in ONLY: continue
    t = time.time(); cam.location = loc; cd.lens = lens
    if tgt is None: cam.rotation_euler = (0, 0, math.pi / 2)
    else: aim(cam, tgt)
    r.filepath = os.path.join(OUT, f"{name}-{MODE}.png"); bpy.ops.render.render(write_still=True)
    print(f"{name} {time.time() - t:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
