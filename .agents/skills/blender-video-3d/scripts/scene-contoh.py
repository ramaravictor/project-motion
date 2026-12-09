# CONTOH dari projects/koreo-suporter-proses/blender/scene.py: 16 frame kunci (stadion.py + penonton, kertas, kain, gudang).
# Salin ke projects/<nama>/blender/ bersama stadion.py, lalu ubah objek adegan dan dict SC (kamera per scene).
# Tekstur desain dibaca dari ../assets/koreo/ (atau env KOREO_ASSETS), hasil ekspor board-koreo.html.
# Frame kunci per scene "proses bikin koreo": stadion (stadion.py) + elemen koreo + gudang.
#   Blender -b --factory-startup --python scene.py -- <out> <RES%> <siang|malam> [s01,s02,...]
# Desain koreo fiktif hijau-putih-hitam dari board-koreo.html: mosaik HA ☺ HA di tribun bawah utara, kain stiker Pak Haha di tribun atas, spanduk WANT TO SAY "HORE!" di balkon.
import bpy, sys, os, math, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
_a = sys.argv[sys.argv.index("--") + 1:]
OUT, RES, MODE = _a[0], int(_a[1]), _a[2]
WANT = set(_a[3].split(",")) if len(_a) > 3 and _a[3] else None
sys.argv = [sys.argv[0], "--", OUT, str(RES), "", MODE]
exec(compile(open(os.path.join(HERE, "stadion.py")).read().split("# ---------- daftar sudut kamera")[0], "stadion.py", "exec"))
rs = sc.render

# ---------- kursi (dihitung ulang persis seperti tier()) ----------
def seat_rows(d0, z0, rows, D, R, vom_rows=(), sp=.52):
    X, Ns, Z, RW, AXs = [], [], [], [], []
    for rr in range(rows):
        d, z = d0 + rr * D, z0 + rr * R
        P, N, AX, CO, rc = path(d + D * .45, sp=sp)
        keep = ~aisle_mask(AX, CO, rc)
        if rr in vom_rows: keep &= ~vom_mask(AX, CO)
        X.append(P[keep]); Ns.append(N[keep]); Z.append(np.full(keep.sum(), z)); RW.append(np.full(keep.sum(), rr)); AXs.append(AX[keep])
    return [np.concatenate(v) for v in (X, Ns, Z, RW, AXs)]
LP, LN, LZ, LRW, LAX = seat_rows(L_D0, L_Z0, L_ROWS, L_D, L_R, range(6, 14))
UP, UN, UZ, URW, UAX = seat_rows(U_D0, U_Z0, U_ROWS, U_D, U_R, sp=.55)
NORTH = (LAX == 0) & (LN[:, 1] > .5) & (np.abs(LP[:, 0]) <= 38.6)
P_, N_, Z_, R_ = LP[NORTH], LN[NORTH], LZ[NORTH], LRW[NORTH]
print("kursi mosaik:", len(P_), flush=True)

RED, WHT = np.array([.36, .0, .012]), np.array([.92, .92, .9])
def star(px, py, Ro, ri):
    ang = np.arctan2(py, px); a = np.mod(ang - math.pi / 2, 2 * math.pi / 5) - math.pi / 5
    return np.hypot(px, py) <= ri + (Ro - ri) * np.abs(a) / (math.pi / 5)
import json
KD = os.environ.get("KOREO_ASSETS", os.path.join(HERE, "..", "assets", "koreo"))   # folder kain.png, spanduk.png, mosaik.json
MJ = json.load(open(os.path.join(KD, "mosaik.json"))); MXS = np.array(MJ["xs"]); MG = MJ["grid"]
GRN, BLK = np.array([.012, .34, .07]), np.array([.012, .012, .012])
CMAP = {"w": WHT, "g": GRN, "k": BLK, None: np.array([.25, .25, .27])}
def mosaic(x, rr):           # peta kursi HA ☺ HA dari board-koreo.html (satu kursi = satu kotak)
    idx = np.abs(x[:, None] - MXS[None, :]).argmin(1)
    return np.array([CMAP[MG[int(r)][int(i)]] for r, i in zip(rr, idx)])
def load_img(name):
    im = bpy.data.images.load(os.path.join(KD, name)); w, h = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]        # baris atas dulu
    rgb = px[..., :3]; rgb = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    return np.concatenate([rgb, px[..., 3:]], -1)
KAIN_IMG, SPAN_IMG = load_img("kain.png"), load_img("spanduk.png")
def sample(img, u, v):
    h, w = img.shape[:2]
    return img[np.clip((v * h).astype(int), 0, h - 1), np.clip((u * w).astype(int), 0, w - 1)]
def emblem(px, py):          # kain: latar putih, lingkaran merah, bintang putih, pita merah di tepi
    r = np.hypot(px, py)
    red = (r < 8.0) & ~star(px, py, 6.2, 2.6)
    red |= (r > 8.8) & (r < 9.5)
    red |= np.abs(px) > 27.0
    return np.where(red[:, None], RED, WHT)
CARD = mosaic(P_[:, 0], R_)

SKIN = np.array([.55, .38, .27]); PANTS = (.09, .09, .11)
PAL = np.array([[.55, .02, .03], [.8, .8, .78], [.08, .08, .09], [.55, .02, .03], [.75, .74, .72], [.12, .14, .25]])
def shirts(k, seed): return PAL[(hsh(np.arange(k) + seed) * len(PAL)).astype(int) % len(PAL)]
def person(m, P, N, Z, pose='stand', seed=0, card=None, cm=None, shirt=None):
    k = len(P)
    if not k: return
    T3, N3 = t3(N), n3(N)
    sh = shirts(k, seed) if shirt is None else np.broadcast_to(np.asarray(shirt, float).reshape(-1, 3), (k, 3)).copy()
    if pose == 'stand':
        B0 = to3(P - N * .28, Z); m.boxes(B0, T3, N3, .32, .22, .8, PANTS); tz, th = .8, .58
    elif pose == 'kneel':
        B0 = to3(P, Z); m.boxes(B0, T3, N3, .34, .5, .28, PANTS); tz, th = .28, .5
    else:
        B0 = to3(P - N * .02, Z + .42); m.boxes(to3(P - N * .32, Z + .2), T3, N3, .34, .42, .22, PANTS); tz, th = 0., .55
    m.boxes(B0 + [0, 0, tz], T3, N3, .42, .26, th, sh)
    hz = tz + th; m.boxes(B0 + [0, 0, hz], T3, N3, .22, .22, .24, SKIN)
    if card is not None:
        Cc = B0 - N3 * .2 + np.array([0, 0, hz + .32])
        cm.boxes(Cc, T3, N3, .5, .015, .42, card)
        for sg in (-1, 1): m.bars(B0 + T3 * .2 * sg + [0, 0, hz - .04], Cc + T3 * .2 * sg + [0, 0, .05], .09, sh)

KO = {}
MB = mat_attr("Baju", rough=.85, vary=.1, nscale=4, spec=.3)
MK = mat_attr("Kain", rough=.85, vary=.08, nscale=6, spec=.25)
def make(name, m, mat):
    if not m.V: return
    KO[name] = m.obj(name, mat)

# kertas datar di kursi (dibungkus plastik)
def flat(cm, sel):
    cm.boxes(to3(P_[sel] + N_[sel] * .155, Z_[sel] + .43), t3(N_[sel]), n3(N_[sel]), .47, .014, .5, CARD[sel])   # berdiri menutup sandaran, menghadap lapangan
m = Mesh(); flat(m, np.ones(len(P_), bool)); make("KertasDatar", m, MS)
m = Mesh(); flat(m, R_ < 14); make("KertasSebagian", m, MS)
# kertas berserakan di lantai (pagi)
h2, h3, h4 = hsh(np.arange(len(P_)) * 3 + 1), hsh(np.arange(len(P_)) * 5 + 2), hsh(np.arange(len(P_)) * 7 + 3)
sel = h2 < .7; ang = (h4[sel] - .5) * 1.8; Tn, Nn = t3(N_[sel]), n3(N_[sel])
Tr = Tn * np.cos(ang)[:, None] + Nn * np.sin(ang)[:, None]; Nr = -Tn * np.sin(ang)[:, None] + Nn * np.cos(ang)[:, None]
m = Mesh(); m.boxes(to3(P_[sel] - N_[sel] * (.05 + .3 * h2[sel, None]) + t3(N_[sel])[:, :2] * ((h3[sel, None] - .5) * .5), Z_[sel] + .012), Tr, Nr, .44, .40, .01, CARD[sel])
make("KertasLantai", m, MS)

# penonton tribun mosaik
HOLE = int(np.argmin(np.hypot(P_[:, 0] - 1.0, (R_ - 11) * 3.0)))
for name, pose, cards, hole in (("PenontonAngkat", 'stand', True, False), ("PenontonBerdiri", 'stand', False, False),
                                ("PenontonDudukBolong", 'seat', True, True), ("PenontonDuduk", 'seat', True, False)):
    sel = np.ones(len(P_), bool)
    if hole: sel[HOLE] = False
    m, cm = Mesh(), Mesh()
    person(m, P_[sel], N_[sel], Z_[sel], pose, seed=11, card=CARD[sel] if cards else None, cm=cm)
    if hole:   # yang pindah: berdiri di tangga terdekat, kertasnya ikut pindah
        hp = P_[HOLE:HOLE + 1].copy(); hp[0, 0] = 3.5
        person(m, hp, N_[HOLE:HOLE + 1], Z_[HOLE:HOLE + 1], 'stand', seed=3, card=CARD[HOLE:HOLE + 1], cm=cm, shirt=(.8, .8, .78))
    make(name, m, MB)
    if cm.V: make(name + "Kertas", cm, MS)
# penonton di tribun lain (duduk, 65 %)
AP = np.concatenate([LP[~NORTH], UP]); AN = np.concatenate([LN[~NORTH], UN]); AZ = np.concatenate([LZ[~NORTH], UZ])
dens = hsh(np.arange(len(AP)) * 13 + 5) < .65
m = Mesh(); person(m, AP[dens], AN[dens], AZ[dens], 'seat', seed=29); make("PenontonLain", m, MB)

# kain raksasa di tribun atas utara
D_TOP, D_BOT = U_TOP_D - .5, U_D0 + .3
zc = lambda d: U_Z0 + (d - U_D0) / U_D * U_R + 1.9
LTOT = math.hypot(D_TOP - D_BOT, zc(D_TOP) - zc(D_BOT))
def cloth(m, f, nx=360, ny=108):
    xs = np.linspace(-30, 30, nx + 1); ss = np.linspace(0, f, max(2, int(ny * f) + 1))
    X, S = np.meshgrid(xs, ss)
    D = D_TOP - S * (D_TOP - D_BOT); V = np.stack([X, B + D, zc(D)], -1)
    Q = np.stack([V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]], 2).reshape(-1, 4, 3)
    cx, cs = (X[:-1, :-1] + X[1:, 1:]) / 2, (S[:-1, :-1] + S[1:, 1:]) / 2
    m.quads(Q, sample(KAIN_IMG, (cx.ravel() + 30) / 60, cs.ravel())[:, :3])
m = Mesh(); cloth(m, 1.0); make("Kain", m, MK)
YR, ZR = B + U_TOP_D - 1.0, U_LAST_Z + 1.3
m = Mesh(); a_ = np.linspace(0, 2 * math.pi, 15)[:-1]
m.bars(np.column_stack([np.full(14, -30.), YR + np.cos(a_) * .8, ZR + np.sin(a_) * .8]),
       np.column_stack([np.full(14, 30.), YR + np.cos(a_) * .8, ZR + np.sin(a_) * .8]), .42, np.where((np.arange(14) % 4 == 0)[:, None], GRN, WHT))
make("Gulungan", m, MK)
RX = np.arange(-28, 29, 4.0); RYB, RZB = B + U_D0 + 4 * U_D + .4, U_Z0 + 4 * U_R
m = Mesh(); m.bars(np.column_stack([RX, np.full(len(RX), YR - .7), np.full(len(RX), ZR)]),
                   np.column_stack([RX, np.full(len(RX), RYB - .3), np.full(len(RX), RZB + 1.25)]), .06, (.75, .6, .35))
make("Tali", m, MK)
m = Mesh()
person(m, np.column_stack([RX, np.full(len(RX), RYB)]), np.tile([[0, 1.]], (len(RX), 1)), np.full(len(RX), RZB), 'stand', seed=41)
TX = np.arange(-24, 25, 8.0)
person(m, np.column_stack([TX, np.full(len(TX), B + U_D0 + 16 * U_D + .4)]), np.tile([[0, 1.]], (len(TX), 1)), np.full(len(TX), U_Z0 + 16 * U_R), 'stand', seed=43)
make("KruTali", m, MB)
# kru pemasang (malam sebelum laga)
CX = np.array([-24., -12., 0., 12., 24.]); crow = 14
cp = np.column_stack([CX, np.full(5, B + L_D0 + crow * L_D + .4)]); cn = np.tile([[0, 1.]], (5, 1)); cz = np.full(5, L_Z0 + crow * L_R)
m, cm = Mesh(), Mesh(); person(m, cp, cn, cz, 'stand', seed=7)
cm.boxes(to3(cp - cn * .7, cz + 1.0), t3(cn), n3(cn), .46, .32, .22, (.88, .88, .86)); make("KruPasang", m, MB); make("KruPasangKertas", cm, MS)
# spanduk balkon (WANT TO SAY "HORE!") dari board, 42 × 3,6 m di depan fasia
m = Mesh(); xs_, zs_ = np.linspace(-21, 21, 701), np.linspace(15.4, 11.8, 61); X, Z = np.meshgrid(xs_, zs_)
V = np.stack([X, np.full(X.shape, B + U_D0 - .25), Z], -1); Q = np.stack([V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]], 2).reshape(-1, 4, 3)
uu, vv = (((X[:-1, :-1] + X[1:, 1:]) / 2 + 21) / 42).ravel(), ((15.4 - (Z[:-1, :-1] + Z[1:, 1:]) / 2) / 3.6).ravel()
sp = sample(SPAN_IMG, uu, vv); keep = sp[:, 3] > .5
m.quads(Q[keep], sp[keep, :3])
make("Spanduk", m, MK)
# korlap dengan toa di depan tribun
m = Mesh(); KY = B + 4.0
m.boxes(np.array([[0, KY, 0]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), 1.4, 1.4, 1.0, (.15, .15, .17))
person(m, np.array([[0, KY]]), np.array([[0, -1.]]), np.array([1.0]), 'stand', shirt=(.06, .06, .07))
m.boxes(np.array([[.12, KY + .45, 2.45]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), .2, .42, .2, (.9, .9, .88))
m.boxes(np.array([[.12, KY + .7, 2.37]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), .42, .08, .36, (.9, .9, .88))
m.bars(np.array([[.2, KY + .25, 2.1]]), np.array([[.14, KY + .45, 2.5]]), .09, (.06, .06, .07))
make("Korlap", m, MB)

# ---------- gudang (jauh dari stadion) ----------
WX, WY = 700., 0.
X3, Y3 = np.array([[1., 0, 0]]), np.array([[0, 1., 0]])
def bx(m, c, w, d, h, col): m.boxes(np.array([c], float), X3, Y3, w, d, h, col)
wh, ws, wc = Mesh(), Mesh(), Mesh()
WALL = (.5, .52, .55)
bx(wh, (WX, WY, -.1), 46, 32, .1, (.07, .07, .075))
bx(wh, (WX, WY + 16, 0), 46, .4, 8, WALL); bx(wh, (WX, WY - 16, 0), 46, .4, 8, WALL); bx(wh, (WX + 23, WY, 0), .4, 32, 8, WALL)
for yc, L in ((-9.5, 13), (9.5, 13)): bx(wh, (WX - 23, WY + yc, 0), .4, L, 8, WALL)
bx(wh, (WX - 23, WY, 5), .4, 6, 3, WALL)
for y in np.arange(-15.5, 16, 1.0):
    if abs(y) < 3.2: bx(wh, (WX - 23.25, WY + y, 5), .12, .12, 3, (.44, .46, .49))
    else: bx(wh, (WX - 23.25, WY + y, 0), .12, .12, 8, (.44, .46, .49))
for z in np.arange(0, 5, .25): bx(wh, (WX - 23.05, WY, z), .08, 6, .22, (.3, .32, .34))
bx(wc, (WX - 23.2, WY, .5), .1, .2, .24, (.85, .65, .22))                                     # gembok
wc.bars(np.array([[WX - 23.22, WY - .35, .95], [WX - 23.22, WY + .35, .95]]), np.array([[WX - 23.22, WY - .05, .7], [WX - 23.22, WY + .05, .7]]), .04, (.7, .7, .72))
bx(emit, (WX - 23.35, WY, 5.6), .2, 1.2, .15, (6, 4.5, 2.5))
# kain di lantai, sebagian sudah dicat
CF, cx0, cx1, cy0, cy1 = .6, WX - 10, WX + 14, WY - 7, WY + 7
xs, ys = np.linspace(cx0, cx1, 97), np.linspace(cy0, cy1, 57); X, Y = np.meshgrid(xs, ys)
V = np.stack([X, Y, np.full(X.shape, .015)], -1); Q = np.stack([V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]], 2).reshape(-1, 4, 3)
mx, my = ((X[:-1, :-1] + X[1:, 1:]) / 2).ravel(), ((Y[:-1, :-1] + Y[1:, 1:]) / 2).ravel()
col = sample(KAIN_IMG, (my - cy0) / 14, (mx - cx0) / 24)[:, :3].copy()
col[mx > cx0 + CF * 24] = (.82, .81, .78); ws.quads(Q, col)
for xx in np.arange(cx0 + 3, cx1, 3): ws.bars(np.array([[xx, cy0, .03]]), np.array([[xx, cy1, .03]]), .03, (.6, .58, .55))
ex = cx0 + CF * 24
kp = np.array([[ex + .7, WY - 5], [ex + .7, WY - 1.5], [ex + .7, WY + 2], [ex + .7, WY + 5.2], [ex - 4, WY - 7.8], [ex - 9, WY + 7.8], [ex - 13, WY - 7.8]])
kn = np.array([[1., 0], [1, 0], [1, 0], [1, 0], [0, -1], [0, 1], [0, -1]])
person(wh, kp, kn, np.zeros(len(kp)), 'kneel', seed=17)
for k_, (yb, c) in enumerate(((-4.2, GRN), (-.8, WHT), (2.8, GRN), (6, BLK))): bx(wc, (ex + .1, WY + yb, 0), .32, .32, .36, c)
# meja sketsa
TXc, TYc = WX - 15, WY + 9
bx(wh, (TXc, TYc, .85), 3, 1.8, .06, (.06, .035, .02))
for dx in (-1.35, 1.35):
    for dy in (-.75, .75): bx(wh, (TXc + dx, TYc + dy, 0), .08, .08, .85, (.3, .2, .12))
bx(ws, (TXc, TYc, .91), 1.2, .85, .005, (.93, .92, .88))
NC = len(MXS); gx, gy = np.meshgrid(np.arange(NC), np.arange(L_ROWS))
scol = np.array([CMAP[MG[int(r)][int(i)]] for r, i in zip(gy.ravel(), gx.ravel())]); scol = .92 * scol + .08 * np.array([.93, .92, .88])
ws.boxes(np.column_stack([TXc - .5 + (gx.ravel() + .5) / NC * 1.0, TYc - .3 + (gy.ravel() + .5) / L_ROWS * .6, np.full(gx.size, .915)]),
         np.tile(X3, (gx.size, 1)), np.tile(Y3, (gx.size, 1)), 1.0 / NC * .86, .6 / L_ROWS * .86, .002, scol)
wc.bars(np.array([[TXc + .45, TYc - .38, .925]]), np.array([[TXc + .7, TYc - .12, .94]]), .02, (.9, .7, .1))
# kardus iuran + rim kertas
BXc, BYc = WX - 15, WY - 8
for c, w, d, h in (((BXc, BYc, 0), .6, .45, .02), ((BXc - .29, BYc, 0), .02, .45, .4), ((BXc + .29, BYc, 0), .02, .45, .4),
                   ((BXc, BYc - .215, 0), .6, .02, .4), ((BXc, BYc + .215, 0), .6, .02, .4)): bx(wh, c, w, d, h, (.5, .36, .2))
hc = hsh(np.arange(90) * 3 + 9), hsh(np.arange(90) * 5 + 4), hsh(np.arange(90) * 11 + 1)
coins = Mesh(); coins.boxes(np.column_stack([BXc + (hc[0] - .5) * .5, BYc + (hc[1] - .5) * .36, .02 + hc[2] * .12]),
                            np.tile(X3, (90, 1)), np.tile(Y3, (90, 1)), .028, .028, .006, (.85, .62, .2))
for k_ in range(3):
    for z in range(9): bx(ws, (BXc + .55 + k_ * .34, BYc + (k_ % 2) * .05, z * .062), .3, .21, .06, (.92, .92, .9) if z % 2 else (.86, .88, .9))
wh.obj("Gudang", MA); ws.obj("GudangKain", MK); wc.obj("GudangBenda", MB); coins.obj("Koin", MR)

if MODE == 'malam':
    lamp('AREA', "GudangLampu", (WX, WY, 11), (WX, WY, 0), 2500, (1, .93, .82), size=34, shadow=True)
    lamp('SPOT', "SorotKain", (WX + 2, WY, 14), (WX + 2, WY, 0), 14000, (1, .95, .88), size=.5, spot=(math.radians(70), .35))
    lamp('SPOT', "LampuMeja", (TXc, TYc, 3), (TXc, TYc, .9), 45, (1, .9, .75), size=.2, spot=(math.radians(34), .3))
    lamp('SPOT', "LampuKardus", (BXc, BYc - .5, 2.4), (BXc, BYc, .1), 200, (1, .9, .75), size=.2, spot=(math.radians(55), .5))
    lamp('SPOT', "LampuPintu", (WX - 23.8, WY, 6.2), (WX - 27, WY, 0), 4000, (1, .8, .55), size=.3, spot=(math.radians(80), .6))

# ---------- kamera per scene ----------
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 3000
S05 = int(np.argmin(np.hypot(P_[:, 0] - 7.0, (R_ - 12) * 5.0))); c5 = Vector((*P_[S05], Z_[S05]))
MATCH = {"PenontonLain", "Spanduk"}
SC = {
 "s01": ("malam", {"PenontonAngkat", "PenontonAngkatKertas", "Kain", "Korlap"} | MATCH, (6, -10, 8), (0, 62, 15), 20),
 "s02": ("malam", set(), (TXc, TYc, 3.4), "down", 30),
 "s03": ("malam", set(), (-28, 14, 14), (6, 62, 9), 22),
 "s04": ("malam", {"KertasDatar"}, (12, 22, 20), (-2, 58, 6), 26),
 "s05": ("malam", {"KertasDatar"}, tuple(c5 + Vector((1.4, -2.6, 2.0))), tuple(c5 + Vector((0, 0, .45))), 24),
 "s06": ("malam", set(), (BXc - 1.6, BYc - 1.8, 1.9), (BXc + .2, BYc, .25), 30),
 "s07": ("malam", set(), (WX + 2, WY, 26), "down", 26),
 "s08": ("malam", set(), (WX - 34, WY + 4, 1.7), (WX - 22, WY, 3.0), 28),
 "s09": ("malam", {"KertasSebagian", "KruPasang", "KruPasangKertas"}, (36, 60.75, 9.1), (-30, 55, 5), 28),
 "s10": ("malam", {"PenontonDudukBolong", "PenontonDudukBolongKertas", "Gulungan"} | MATCH, (8, 18, 13), (0, 56, 8), 32),
 "s11": ("malam", {"PenontonDuduk", "PenontonDudukKertas", "Gulungan"} | MATCH, (8, 18, 13), (0, 56, 8), 32),
 "s12": ("malam", {"KertasDatar", "Gulungan", "Tali", "KruTali"}, (34, 71.5, 23.5), (-6, 80, 20.5), 22),
 "s13": ("malam", {"PenontonBerdiri", "Gulungan", "Tali", "Korlap"} | MATCH, (2.8, B + 1.2, 2.2), (-.3, B + 6, 3.4), 24),
 "s14": ("malam", {"PenontonAngkat", "PenontonAngkatKertas", "Kain", "Korlap"} | MATCH, (0, -50, 3), (0, 60, 16), 24),
 "s15": ("siang", {"KertasLantai"}, (2, 49.0, 11.5), (-1, 55.5, 3.2), 22),
 "s16": ("malam", {"PenontonAngkat", "PenontonAngkatKertas", "Kain"} | MATCH, (110, -170, 85), (0, 40, 8), 30),
}
def proj(p):
    v = world_to_camera_view(sc, cam, Vector(p)); return [round(v.x * 1080), round((1 - v.y) * 1920)]
for name, (md, show, loc, tgt, lens) in SC.items():
    if md != MODE or (WANT and name not in WANT): continue
    for k, o in KO.items(): o.hide_render = k not in show
    cam.location = loc; cd.lens = lens
    if tgt == "down": cam.rotation_euler = (0, 0, math.pi / 2)
    else: aim(cam, tgt)
    bpy.context.view_layer.update()
    if name == "s05": print("PROJ s05 kursi", proj(c5 + Vector((0, 0, .45))), flush=True)
    if name in ("s10", "s11"): print("PROJ", name, "bolong", proj((*P_[HOLE], Z_[HOLE] + 1.5)), flush=True)
    if name == "s13": print("PROJ s13 toa", proj((.12, KY + .7, 2.55)), flush=True)
    rs.filepath = os.path.join(OUT, name + ".png"); t = time.time(); bpy.ops.render.render(write_still=True)
    print(f"{name} {time.time() - t:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
