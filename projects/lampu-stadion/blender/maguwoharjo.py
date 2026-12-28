# Stadion Maguwoharjo (Sleman) untuk Edukasi Stadion #5 (lampu stadion). ILUSTRASI dari 5 foto user (riset/referensi):
# stadion persegi tanpa lintasan, apron merah bata, tribun 2 tingkat di 4 sisi, atap busur bergelombang hijau-putih
# di 2 sisi panjang (ujung terbuka), 4 menara tangga bundar di pojok, tiang lampu di pojok, kursi hijau-putih
# bertulisan STADION MAGUWOHARJO di tribun +y, Merapi di utara (+y). Ukuran & tinggi tiang = perkiraan, bukan data resmi.
#   Blender -b --factory-startup --python maguwoharjo.py -- <out> [RES%] [kamera,..] [siang|malam]
# TOWER_H (default 50 m): kepala lampu di (±84, ±66), jarak ±107 m dari tengah → ≈ 25° (batas bawah UEFA).
import bpy, sys, os, math, time, random, numpy as np
from mathutils import Vector

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if len(argv) > 0 else "/tmp/maguwoharjo"
RES = int(argv[1]) if len(argv) > 1 else 30
ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
MODE = argv[3] if len(argv) > 3 else 'siang'
TH = globals().get('TOWER_H', 50.0)
LENS_K = float(os.environ.get('LENS_K', '1'))   # plate video: 0.8333 → 1296×2304 dengan bagian tengah = frame 1080×1920
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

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
        if not k: return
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

# ---------- warna ----------
CONC, CONC2, DARK, WHITE = (.62, .62, .6), (.5, .5, .49), (.06, .07, .08), (.9, .91, .9)
GRN, GRN2, SWHT, SDRK = np.array([.04, .4, .17]), np.array([.08, .5, .3]), np.array([.88, .9, .88]), np.array([.05, .06, .07])
BEIGE, BRICK = (.78, .66, .4), (.5, .2, .13)
LAMP_E = 9.0 if MODE == 'malam' else 1.1
# isolasi untuk perbandingan: LIGHTS=tiang | atap | semua (default). Lampu yang dimatikan = ilustrasi model, bukan kondisi nyata.
LIGHTS = os.environ.get('LIGHTS', 'semua')
E_TIANG = LAMP_E if LIGHTS in ('semua', 'semua-iso', 'tiang') else .04
E_ATAP = LAMP_E if LIGHTS in ('semua', 'semua-iso', 'atap') else .04
tri, seat, roof, memb, pit, land, emit, ppl, mount = Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh()
fan = Mesh()

# ---------- huruf 5x7 untuk mosaik kursi ----------
FONT = {
 'S': [" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "], 'T': ["#####"] + ["  #  "] * 6,
 'A': [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"], 'D': ["#### "] + ["#   #"] * 5 + ["#### "],
 'I': ["#####"] + ["  #  "] * 5 + ["#####"], 'O': [" ### "] + ["#   #"] * 5 + [" ### "],
 'N': ["#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"], 'M': ["#   #", "## ##", "# # #", "#   #", "#   #", "#   #", "#   #"],
 'G': [" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "], 'U': ["#   #"] * 6 + [" ### "],
 'W': ["#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"], 'H': ["#   #"] * 3 + ["#####"] + ["#   #"] * 3,
 'R': ["#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"], 'J': ["  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "]}
def bitmap(word):
    W = len(word) * 6 - 1; B = np.zeros((7, W), bool)
    for k, ch in enumerate(word):
        for r, row in enumerate(FONT[ch]):
            for c, v in enumerate(row):
                if v == '#': B[r, k * 6 + c] = True
    return B
TXT = {'bawah': (bitmap("MAGUWOHARJO"), 1.0, 12), 'atas': (bitmap("STADION"), .5, 12)}   # (bitmap, m per piksel, baris teratas)

# ---------- denah: lapangan 105 x 68, apron sampai ±58 x ±40 ----------
FX, FY = 58.0, 40.0
SIDES = [  # nama, titik depan-tengah, arah sepanjang (T), arah keluar (N), setengah panjang, beratap
    ('utara', (0, FY), (1, 0), (0, 1), FX, True), ('selatan', (0, -FY), (-1, 0), (0, -1), FX, True),
    ('timur', (FX, 0), (0, -1), (1, 0), FY, False), ('barat', (-FX, 0), (0, 1), (-1, 0), FY, False)]
L_ROWS, L_D, L_R, L_Z0 = 14, .8, .42, 1.3
CONC_W = 2.6
U_ROWS, U_D, U_R = 14, .85, .56
D1 = L_ROWS * L_D; D2 = D1 + CONC_W; DTOP = D2 + U_ROWS * U_D
Z1 = L_Z0 + L_ROWS * L_R; ZU0 = Z1 + 1.4; ZTOP = ZU0 + U_ROWS * U_R

def rowsets():
    for r in range(L_ROWS): yield 'bawah', r, r * L_D, L_D, L_Z0 + r * L_R
    for r in range(U_ROWS): yield 'atas', r, D2 + r * U_D, U_D, ZU0 + r * U_R

FANS = []   # (posisi kursi, T, N, sisi)
ROOF_LAMPS = []   # (posisi, target) lampu sorot atap, satu per lengkung
for nm, O, T, N, HL, roofed in SIDES:
    O, T, N = np.array(O, float), np.array(T, float), np.array(N, float)
    T3, N3 = np.append(T, 0), np.append(N, 0)
    AU = np.arange(-HL + 6, HL - 5, 12.0)
    VU = AU[1::2] + 6 if len(AU) > 2 else AU
    def P(u, d): return O + T * u + N * d
    tri.boxes([np.append(P(0, -.15), 0)], T3, N3, 2 * HL, .3, 1.2, WHITE)                    # dinding depan
    for tier, r, d, dd, z in rowsets():
        tri.boxes([np.append(P(0, d + dd / 2), 0)], T3, N3, 2 * HL, dd, z, CONC if r % 2 else CONC2)
        us = np.arange(-HL + .5, HL - .4, .5)
        keep = np.min(np.abs(us[:, None] - AU[None]), 1) > .7
        vom = tier == 'bawah' and 5 <= r <= 8
        if vom: keep &= np.min(np.abs(us[:, None] - VU[None]), 1) > 1.8
        us = us[keep]
        col = np.where((hsh(np.arange(len(us)) + r * 31 + len(nm)) > .82)[:, None], GRN2[None], GRN[None]).astype(float)
        band = ((r // 3) % 2 == 1) if nm in ('timur', 'barat') else False
        if band: col[:] = SWHT
        if nm == 'utara':
            B, mpp, top = TXT[tier]
            pr = top - r; u0 = -B.shape[1] * mpp / 2
            pc = np.floor((us - u0) / mpp).astype(int)
            inb = (pc >= -1) & (pc <= B.shape[1]) & (pr >= -1) & (pr <= 7)
            col[inb] = SWHT
            on = (pc >= 0) & (pc < B.shape[1]) & (pr >= 0) & (pr < 7)
            idx = np.where(on)[0]; on[idx] = B[pr, pc[idx]] if 0 <= pr < 7 else False
            col[on] = SDRK
        col *= (.9 + .14 * hsh(np.arange(len(us)) * 1.7 + r))[:, None]
        C = np.column_stack([O[0] + T[0] * us + N[0] * (d + dd * .45), O[1] + T[1] * us + N[1] * (d + dd * .45), np.full(len(us), z)])
        seat.boxes(C, T3, N3, .46, .42, .42, col); seat.boxes(C + N3 * .19, T3, N3, .46, .06, .78, col * .85)
        ok = ~inb if nm == 'utara' else np.ones(len(us), bool)                  # blok tulisan tetap kosong
        FANS.append((C[ok], np.tile(T3, (ok.sum(), 1)), np.tile(N3, (ok.sum(), 1)), np.full(ok.sum(), ['utara', 'selatan', 'timur', 'barat'].index(nm))))
        tri.boxes([np.append(P(u, d + dd * .7), z) for u in AU], T3, N3, 1.1, dd * .5, .21, (.74, .73, .7))   # anak tangga
    for v in VU:
        tri.boxes([np.append(P(v, 6.5 * L_D), 0)], T3, N3, 3.2, 3.2, L_Z0 + 8 * L_R + .5, DARK)              # vomitory
    tri.boxes([np.append(P(0, D1 + CONC_W / 2), 0)], T3, N3, 2 * HL, CONC_W, Z1, (.7, .7, .68))               # concourse
    roof.bars([np.append(P(-HL, D1 + .1), Z1 + 1.1)], [np.append(P(HL, D1 + .1), Z1 + 1.1)], .06, BEIGE)
    tri.boxes([np.append(P(0, D1 + .1), Z1)], T3, N3, 2 * HL, .15, 1.1, (.25, .25, .25))
    # fasad: dinding gelap + sirip horizontal putih
    tri.boxes([np.append(P(0, DTOP + .4), 0)], T3, N3, 2 * HL, .4, ZTOP + 1.5, (.28, .29, .3))
    for zz in np.arange(2.5, ZTOP + 1, 2.4):
        tri.boxes([np.append(P(0, DTOP + .8), zz)], T3, N3, 2 * HL, .5, .35, WHITE)
    # pagar apron
    roof.bars([np.append(P(-HL, -.9), 1.25)], [np.append(P(HL, -.9), 1.25)], .07, BEIGE)
    for u in np.arange(-HL, HL + .1, 2.5): roof.bars([np.append(P(u, -.9), 0)], [np.append(P(u, -.9), 1.25)], .05, BEIGE)
    # atap busur bergelombang (sisi panjang saja)
    if roofed:
        PER, AMP = 11.6, 3.0
        zf, zb = ZTOP + 5.2, ZTOP + 3.4
        us = np.linspace(-HL, HL, int(2 * HL / .6) + 1); ds = np.linspace(D2 - 2, DTOP + 1.2, 9)
        Q, CC = [], []
        for i in range(len(us) - 1):
            for j in range(len(ds) - 1):
                pts = []
                for u, d in ((us[i], ds[j]), (us[i + 1], ds[j]), (us[i + 1], ds[j + 1]), (us[i], ds[j + 1])):
                    f = (d - ds[0]) / (ds[-1] - ds[0]); z = zf + (zb - zf) * f + AMP * abs(math.sin(math.pi * (u + HL) / PER)) * (1 - .35 * f)
                    pts.append(np.append(P(u, d), z))
                Q.append(pts); k = int((us[i] + HL) // PER)
                CC.append((.1, .5, .3) if (k + (j > 3)) % 2 == 0 else (.86, .9, .88))
        memb.quads(np.array(Q), np.array(CC))
        for k in range(int(2 * HL / PER) + 1):
            u = -HL + k * PER
            roof.bars([np.append(P(u, D2 - 2), zf)], [np.append(P(u, DTOP + 1.2), zb)], .45, WHITE)               # rusuk lembah
            roof.bars([np.append(P(u, DTOP + 1.0), 0)], [np.append(P(u, DTOP + 1.0), zb)], .8, (.72, .66, .5))      # kolom belakang
            if k < int(2 * HL / PER):
                emit.boxes([np.append(P(u + PER / 2, D2 - 1), zf + AMP - .4)], T3, N3, 1.4, .5, .12, (E_ATAP, E_ATAP, E_ATAP * .94))
                # lampu sorot di bibir depan atap: 3 per lengkung (dari foto 4 user), menghadap lapangan
                for du in (-3.0, 0.0, 3.0):
                    uu = u + PER / 2 + du
                    ze = zf + AMP * abs(math.sin(math.pi * (uu + HL) / PER))
                    a = np.append(P(uu, D2 - 2.0), ze - .2); b = np.append(P(uu, D2 - 2.7), ze - 1.0)
                    roof.bars([a], [b], .14, (.4, .41, .43))                                                    # bracket
                    roof.boxes([b], T3, N3, 1.5, .55, 1.0, (.16, .17, .18))                                     # rumah lampu
                    emit.boxes([b - N3 * .3 + Z3 * .05], T3, N3, 1.3, .05, .85, (E_ATAP * 1.2, E_ATAP * 1.2, E_ATAP * 1.1))
                    if du == 0.0: ROOF_LAMPS.append((tuple(b - N3 * .5), tuple(np.append(P(uu, -38.0), 0))))

# ---------- suporter (figur low-poly tanpa wajah/logo; fungsi waktu, loop 6 dtk) ----------
FC = np.concatenate([f[0] for f in FANS]); FTt = np.concatenate([f[1] for f in FANS]); FNn = np.concatenate([f[2] for f in FANS]); FS = np.concatenate([f[3] for f in FANS])
_h = hsh(np.arange(len(FC)) * 1.37 + 5.1)
_k = _h < np.where(FS == 1, .93, .74)                                   # selatan (ultras) lebih penuh
FC, FTt, FNn, FS = FC[_k], FTt[_k], FNn[_k], FS[_k]
_h2, _h3 = hsh(np.arange(len(FC)) * 2.71 + 9.3), hsh(np.arange(len(FC)) * 4.13 + 1.7)
_PAL = np.array([[.04, .38, .16], [.88, .89, .9], [.05, .05, .06], [.9, .72, .1]])
_ci = np.searchsorted([.5, .7, .92], _h2)                               # hijau 50 %, putih 20 %, hitam 22 %, kuning 8 %
_ci = np.where(FS == 1, np.where(_h2 < .82, 2, 0), _ci)                 # ultras: hitam 82 %
FCOL = _PAL[_ci] * (.85 + .2 * _h3)[:, None]
FJ = (FS == 1) | (_h3 < .07)                                             # yang melompat
FARM = (_h3 > .9)                                                        # yang mengangkat tangan
FPH = np.where(FS == 1, (_h3 - .5) * .5, _h3 * 6.283)                    # ultras serempak
SKIN_F = np.array([[.5, .34, .22]]) * (.85 + .25 * _h2)[:, None]
def fans(m, t=0.0):
    sn = np.sin(2 * math.pi * 2 * t + FPH)                              # 2 Hz = 12 lompatan per 6 dtk
    dz = np.where(FJ, .32 * np.maximum(0, sn), .03 * np.sin(2 * math.pi * t / 3 + FPH))
    B = FC - FNn * .02; B[:, 2] += .32 + dz
    m.boxes(B, FTt, -FNn, .42, .26, .56, FCOL)
    m.boxes(B + Z3 * .6, FTt, -FNn, .2, .21, .23, SKIN_F)
    m.boxes(B + Z3 * .81, FTt, -FNn, .21, .22, .05, (.05, .04, .04))
    up = (FJ & (sn > 0)) | FARM
    Bu, Tu = B[up], FTt[up]
    for sd in (1, -1):
        m.bars(Bu + Tu * sd * .2 + Z3 * .5, Bu + Tu * sd * .3 + Z3 * 1.05, .09, FCOL[up])
print("suporter:", len(FC), flush=True)
if not globals().get('NO_FANS'): fans(fan, 0.0)

# ---------- menara tangga bundar di 4 pojok ----------
CR = 9.5
TWRS = [(sx * (FX + DTOP * .55), sy * (FY + DTOP * .55)) for sx in (1, -1) for sy in (1, -1)]
for cx, cy in TWRS:
    nseg = 36; a = (np.arange(nseg) + .5) / nseg * 2 * math.pi
    Nn = np.column_stack([np.cos(a), np.sin(a), np.zeros(nseg)]); Tt = np.column_stack([-np.sin(a), np.cos(a), np.zeros(nseg)])
    for k in range(6):
        z = k * 3.3
        C = np.column_stack([cx + np.cos(a) * (CR - 1.4), cy + np.sin(a) * (CR - 1.4), np.full(nseg, z)])
        tri.boxes(C, Tt, Nn, 2 * math.pi * CR / nseg + .05, 2.8, .4, WHITE)
        C2 = np.column_stack([cx + np.cos(a) * CR, cy + np.sin(a) * CR, np.full(nseg, z + .4)])
        tri.boxes(C2, Tt, Nn, 2 * math.pi * CR / nseg + .05, .12, 1.0, (.82, .82, .8))
    a2 = np.arange(12) / 12 * 2 * math.pi
    roof.bars(np.column_stack([cx + np.cos(a2) * (CR - .4), cy + np.sin(a2) * (CR - .4), np.zeros(12)]),
              np.column_stack([cx + np.cos(a2) * (CR - .4), cy + np.sin(a2) * (CR - .4), np.full(12, 17.2)]), .5, (.84, .84, .82))
    C = np.column_stack([cx + np.cos(a) * 3.4, cy + np.sin(a) * 3.4, np.zeros(nseg)])
    tri.boxes(C, Tt, Nn, 2 * math.pi * 3.4 / nseg + .05, 1.2, 18.2, (.55, .55, .53))
    C = np.column_stack([cx + np.cos(a) * (CR - 2.6), cy + np.sin(a) * (CR - 2.6), np.full(nseg, 17.0)])
    tri.boxes(C, Tt, Nn, 2 * math.pi * (CR - 2.6) / nseg + .05, 5.4, .6, (.7, .7, .7))

# ---------- tiang lampu di pojok ----------
TOWERS = [(sx * 84.0, sy * 66.0) for sx in (1, -1) for sy in (1, -1)]
for bx, by in TOWERS:
    roof.bars([[bx, by, 0]], [[bx, by, TH + 1.5]], 1.0, (.62, .64, .67))
    d = np.array([-bx, -by]); d /= np.linalg.norm(d); T = np.array([[-d[1], d[0], 0]]); Nn = np.array([[d[0], d[1], 0]])
    roof.boxes([[bx, by, TH]], T, Nn, 10, .6, 5.5, (.3, .31, .33))
    emit.boxes([[bx + d[0] * .4, by + d[1] * .4, TH + .3]], T, Nn, 9.4, .1, 4.9, (E_TIANG * 1.2, E_TIANG * 1.2, E_TIANG * 1.1))

# ---------- lapangan ----------
pit.boxes([[0, 0, -.06]], X1, Y1, 2 * FX, 2 * FY, .04, BRICK)
for s in range(14):
    x0 = -52.5 + s * 7.5
    pit.boxes([[x0 + 3.75, 0, -.04]], X1, Y1, 7.5, 68, .03, (.07, .3, .06) if s % 2 else (.09, .37, .07))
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
for sx in (-1, 1):                                                              # bangku cadangan berkanopi bening
    tri.boxes([[sx * 10, -37.6, 0]], X1, Y1, 8, 1.6, 1.1, (.1, .12, .14))
    memb.boxes([[sx * 10, -37.4, 1.1]], X1, Y1, 8.4, 2.0, .9, (.75, .85, .92))

# ---------- pemain (figur low-poly, tanpa wajah, seragam fiktif) ----------
SKIN, HAIR, SHOE = (.5, .34, .22), (.05, .04, .04), (.04, .04, .05)
HOME = ((.92, .93, .95), (.06, .35, .15), (.92, .93, .95))
AWAY = ((.75, .1, .08), (.12, .12, .14), (.75, .1, .08))
GKH, GKA, REF = ((.95, .7, .1), (.2, .2, .2), (.95, .7, .1)), ((.2, .3, .7), (.2, .2, .2), (.2, .3, .7)), ((.08, .08, .09), (.08, .08, .09), (.08, .08, .09))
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
SQUAD = [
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

# ---------- sekitar: parkir aspal, pohon, rumah, Merapi (ilustrasi) ----------
OX, OY = FX + DTOP + 2, FY + DTOP + 2
land.boxes([[0, 0, -.3]], X1, Y1, 4000, 4000, .05, (.2, .32, .13))
land.boxes([[0, 0, -.22]], X1, Y1, 2 * OX + 70, 2 * OY + 60, .1, (.22, .22, .23))
rng = random.Random(21); H, HC, HH, TR = [], [], [], []
for i in range(-45, 46):
    for j in range(-45, 46):
        x, y = i * 15.0 + rng.uniform(-3, 3), j * 15.0 + rng.uniform(-3, 3)
        if abs(x) < OX + 42 and abs(y) < OY + 37:
            if abs(x) > OX + 30 or abs(y) > OY + 26:
                if rng.random() < .7: TR.append((x, y, -.2))
            continue
        if abs(x - 170) < 7 or abs(y + 160) < 7: continue
        if rng.random() < .22: TR.append((x, y, -.2)); continue
        H.append((x, y, -.2)); HH.append(rng.choice([3.5, 3.5, 4, 4, 7]))
        HC.append(rng.choice([(.8, .76, .68), (.86, .83, .77), (.72, .68, .62)]))
H = np.array(H); HH = np.array(HH)
land.boxes(H, X1, Y1, 10, 10, HH, np.array(HC))
RC = np.array([rng.choice([(.55, .22, .12), (.45, .18, .1), (.5, .5, .5)]) for _ in H])
land.boxes(H + np.column_stack([np.zeros(len(H)), np.zeros(len(H)), HH]), X1, Y1, 10.6, 10.6, .6, RC)
TR = np.array(TR)
land.boxes(TR, X1, Y1, .5, .5, 5, (.3, .22, .14)); land.boxes(TR + [0, 0, 4.0], X1, Y1, 7, 7, 4.5, (.08, .26, .07))
land.boxes([[170, 0, -.24]], Y1, X1, 4000, 12, .05, (.2, .2, .21)); land.boxes([[0, -160, -.24]], X1, Y1, 4000, 12, .05, (.2, .2, .21))
# Merapi: kerucut berlekuk di utara (skala dikecilkan supaya masuk frame; bukan jarak/tinggi nyata)
MC, MRAD, MH = np.array([-300., 3600.]), 2400., 1150.
na, nr = 96, 18
for i in range(na):
    for j in range(nr):
        pts = []
        for ii, jj in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
            a = ii / na * 2 * math.pi; rr = MRAD * (1 - jj / nr) ** 1.15 + 40
            rr *= 1 + .05 * math.sin(a * 7 + jj * .4)
            z = MH * (jj / nr) ** .85 * (1 + .03 * math.sin(a * 11)) - 5
            pts.append((MC[0] + math.cos(a) * rr, MC[1] + math.sin(a) * rr, z))
        mount.quads(np.array([pts]), (.32, .36, .34) if j > nr * .55 else (.14, .26, .14))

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
MM = mat_attr("Atap", rough=.45, metal=.3, spec=.4)
MP = mat_attr("Rumput", rough=.92, vary=.28, bump=.35, nscale=1.6, spec=.2)
ML = mat_attr("Tanah", rough=.8, vary=.25, nscale=.02, spec=.35)
MK = mat_attr("Kain", rough=.68, vary=.06, nscale=6, spec=.4)
MG = mat_attr("Gunung", rough=.95, vary=.35, nscale=.004, spec=.2)
ME = mat_attr("Lampu", emit_=True)
for m_, n_, mt in ((tri, "Tribun", MA), (seat, "Kursi", MS), (roof, "Rangka", MR), (memb, "AtapBusur", MM), (pit, "Lapangan", MP),
                   (land, "Kota", ML), (ppl, "Pemain", MK), (mount, "Merapi", MG), (emit, "Cahaya", ME), (fan, "Suporter", MK)): m_.obj(n_, mt)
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
    SUN_EL, SUN_AZ = math.radians(38), math.radians(120)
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
    bg.inputs["Color"].default_value = (.012, .013, .016, 1); bg.inputs["Strength"].default_value = 1.0   # malam netral, tidak kebiruan
    lamp('SUN', "Bulan", (0, 0, 100), None, .06, (.9, .92, .96)).rotation_euler = (math.radians(50), 0, math.radians(120))
    for k, (bx, by) in enumerate(TOWERS if LIGHTS in ('semua', 'semua-iso', 'tiang') else []):
        lamp('SPOT', f"Tiang{k}", (bx, by, TH), (bx * .12, by * .12, 0), 3.0e5, (1.0, .98, .95), size=1.0, spot=(math.radians(64), .3), shadow=by < 0)
    for k, (lp, lt) in enumerate(ROOF_LAMPS if LIGHTS in ('semua', 'semua-iso', 'atap') else []):
        lamp('SPOT', f"Atap{k}", lp, lt, 1.6e4, (1.0, .98, .95), size=.8, spot=(math.radians(70), .4), shadow=False)
    # cahaya isi diredam saat isolasi supaya arah cahaya tiap jenis lampu terbaca
    lamp('AREA', "Isi", (0, 0, 60), (0, 0, 0), 5e4 if LIGHTS == 'semua' else 1.2e4, (1.0, .97, .92), size=130, shadow=False)
    haze(.0011, (.95, .95, .94))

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
cd.clip_end = 8000; cd.clip_start = .05
HEAD = (84.0, 66.0, TH)
CAMS = [
    ("01-drone",         (120, -250, 130), (0, 15, 0), 30),
    ("02-sudut-atas",    (36, -62, 17.5), (-8, 12, 3), 20),
    ("03-tribun",        (6, -47.4, 6.0), (0, 60, 12), 22),
    ("06-top-down",      (0, 0, 240), None, 30),
    ("08-udara-merapi",  (-40, -300, 95), (0, 80, 30), 26),
    ("10-samping-tiang", (60, -200, 32), (45, 30, 24), 24),
    ("11-mata-kiper",    (-51.5, 0, 1.7), (40, 34, 16), 20),
    ("12-mendongak",     (88, 56, 1.8), HEAD, 18),
    ("13-tengah",        (0, 0, 1.7), HEAD, 22),
    ("14-atap-dan-tiang", (-35, -25, 10), (25, 50, 26), 22),
    ("15-lampu-atap",    (5, 25, 1.7), (5, 51, 21), 26),
]
for name, loc, tgt, lens in ([] if globals().get('NO_RENDER') else CAMS):
    if ONLY and name not in ONLY and name[:2] not in ONLY: continue
    t = time.time(); cam.location = loc; cd.lens = lens * LENS_K
    if tgt is None: cam.rotation_euler = (0, 0, math.pi / 2)
    else: aim(cam, tgt)
    sfx = '' if LIGHTS == 'semua' else f"-{LIGHTS}"
    r.filepath = os.path.join(OUT, f"{name}-{MODE}{sfx}.png"); bpy.ops.render.render(write_still=True)
    print(f"{name} {time.time() - t:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
