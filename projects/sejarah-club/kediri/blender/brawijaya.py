# Stadion Brawijaya Kediri (prosedural, malam). Ciri dari sumber: oval klasik 1983 dengan lintasan atletik,
# hanya tribun barat (utama/VIP) beratap kanopi lurus, tribun timur/utara/selatan terbuka (undakan beton dicat ungu),
# kursi tunggal ungu di tribun utama (2026), 4 tiang lampu di sudut, kota di sekeliling.
# Sumbu: lapangan memanjang di X, tribun utama beratap di +Y. Pusat lapangan = (0,0,0).
#   Mandiri : Blender -b --factory-startup --python brawijaya.py -- <out> [RES%] [kamera,..]
#   Pustaka : set BRAWIJAYA_LIB = True lalu exec(open(brawijaya.py).read()) setelah kit.py + clear()
import bpy, sys, os, math, time, random, numpy as np
STANDALONE = 'BRAWIJAYA_LIB' not in globals()
if STANDALONE:
    HERE = os.path.dirname(os.path.abspath(__file__))
    exec(open(os.path.join(HERE, 'kit.py')).read())
    T0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = argv[0] if argv else "/tmp/brawijaya"
    RES = int(argv[1]) if len(argv) > 1 else 50
    ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
    os.makedirs(OUT, exist_ok=True)
    clear()

# ---------- geometri dasar: lintasan 400 m (lurus 84,4 m, jari-jari dalam 36,5 m) ----------
S_, R0 = 42.2, 36.5
TRACK_W = 7.3
NS, NA = 140, 90
def oval(d, sp=None):
    R = R0 + d
    if sp: ns, na = max(2, int(2 * S_ / sp)), max(2, int(math.pi * R / sp))
    else: ns, na = NS, NA
    Ps, Ns_, Sg = [], [], []
    for seg, (k, kind) in enumerate([(ns, 'L'), (na, 'A'), (ns, 'L'), (na, 'A')]):
        u = np.arange(k) / k
        if seg == 0: P = np.column_stack([S_ - 2 * S_ * u, np.full(k, R)]); N = np.tile([0., 1.], (k, 1))
        elif seg == 2: P = np.column_stack([-S_ + 2 * S_ * u, np.full(k, -R)]); N = np.tile([0., -1.], (k, 1))
        else:
            cx, a0 = (-S_, math.pi / 2) if seg == 1 else (S_, 1.5 * math.pi)
            a = a0 + u * math.pi; N = np.column_stack([np.cos(a), np.sin(a)]); P = np.array([cx, 0.]) + N * R
        Ps.append(P); Ns_.append(N); Sg.append(np.full(k, seg))
    return np.concatenate(Ps), np.concatenate(Ns_), np.concatenate(Sg)
def to3(P, z): return np.column_stack([P, np.broadcast_to(np.asarray(z, float), (len(P),))])
def ostrip(m, d0, z0, d1, z1, col, skip_main=False):
    P0, _, S0 = oval(d0); P1 = oval(d1)[0]; n = len(P0); i = np.arange(n); j = (i + 1) % n
    Q = np.stack([to3(P0[i], z0), to3(P0[j], z0), to3(P1[j], z1), to3(P1[i], z1)], 1)
    col = np.broadcast_to(np.asarray(col, float).reshape(-1, 3), (n, 3))
    if skip_main: keep = S0[i] != 0; Q, col = Q[keep], col[keep]
    m.quads(Q, col)

PU, PU_D, PU_L = [np.array(lin(h)) for h in ('#4A148C', '#2A0B55', '#8E2BFF')]
CONC, CONC_D = (.36, .35, .38), (.24, .23, .26)
CLAY, WHITE_L = lin('#9C4A34'), (.85, .85, .85)

ground, track, grass, lines_, terr, seats, roof, steel, emitm, city, trees, crowd = [Mesh() for _ in range(12)]

# ---------- tanah, lintasan, lapangan ----------
ground.box((0, 0, -1.0), (900, 900, .92), (.05, .05, .055))
ostrip(track, 0, -.04, TRACK_W, -.04, CLAY)
for k in range(7): ostrip(lines_, k * TRACK_W / 6 - .03, -.035, k * TRACK_W / 6 + .03, -.035, WHITE_L)
ostrip(track, TRACK_W, -.045, 9.8, -.045, (.16, .15, .17))                 # apron beton
grass.box((0, 0, -.5), (2 * (S_ + R0) + 2, 2 * R0 + 2, .44), lin('#2F5A2A'))
for q in range(15):                                                         # garis potong rumput
    x0 = -52.5 + q * 7
    grass.quads([[[x0, -34, -.055], [x0 + 7, -34, -.055], [x0 + 7, 34, -.055], [x0, 34, -.055]]], lin('#3A6B31') if q % 2 else lin('#2C5527'))
def ln(p, q, th=.12): lines_.bars([[p[0], p[1], -.05]], [[q[0], q[1], -.05]], th, WHITE_L)
for a, b in [((-52.5, -34), (52.5, -34)), ((52.5, -34), (52.5, 34)), ((52.5, 34), (-52.5, 34)), ((-52.5, 34), (-52.5, -34)), ((0, -34), (0, 34))]: ln(a, b)
for sx in (-1, 1):
    for a, b in [((52.5, -20.16), (36, -20.16)), ((36, -20.16), (36, 20.16)), ((36, 20.16), (52.5, 20.16)),
                 ((52.5, -9.16), (47, -9.16)), ((47, -9.16), (47, 9.16)), ((47, 9.16), (52.5, 9.16))]:
        ln((a[0] * sx, a[1]), (b[0] * sx, b[1]))
ang = np.linspace(0, 2 * math.pi, 49)
for k in range(48): ln((9.15 * math.cos(ang[k]), 9.15 * math.sin(ang[k])), (9.15 * math.cos(ang[k + 1]), 9.15 * math.sin(ang[k + 1])), .1)
for sx in (-1, 1):                                                          # gawang
    steel.bars([[52.5 * sx, -3.66, 0]], [[52.5 * sx, -3.66, 2.44]], .12, (1, 1, 1)); steel.bars([[52.5 * sx, 3.66, 0]], [[52.5 * sx, 3.66, 2.44]], .12, (1, 1, 1))
    steel.bars([[52.5 * sx, -3.66, 2.44]], [[52.5 * sx, 3.66, 2.44]], .12, (1, 1, 1))

# ---------- tribun terbuka (timur, utara, selatan): undakan beton dicat ungu ----------
T_D0, T_Z0, T_ROWS, T_D, T_R = 9.8, 1.2, 16, .8, .42
ostrip(terr, T_D0, 0, T_D0, T_Z0, PU_D, skip_main=True)                     # dinding depan
for r in range(T_ROWS):
    d, z = T_D0 + r * T_D, T_Z0 + r * T_R
    ostrip(terr, d, z, d + T_D, z, CONC if r % 2 else (.3, .29, .32), skip_main=True)
    if r: ostrip(terr, d, z - T_R, d, z, PU if r % 2 else PU_D, skip_main=True)
T_TOP_D, T_TOP_Z = T_D0 + T_ROWS * T_D, T_Z0 + (T_ROWS - 1) * T_R
ostrip(terr, T_TOP_D, T_TOP_Z, T_TOP_D, T_TOP_Z + 1.1, CONC_D, skip_main=True)   # tembok belakang
ostrip(terr, T_TOP_D, -.05, T_TOP_D, T_TOP_Z, CONC_D, skip_main=True)
ostrip(emitm, T_D0 - .06, .2, T_D0 - .06, 1.0, PU_L * 1.0, skip_main=True)  # papan LED ungu
# tangga terang tiap 14 m
P, N, Sg = oval(T_D0, sp=14)
for p, nrm, sg in zip(P, N, Sg):
    if sg == 0: continue
    t = np.array([-nrm[1], nrm[0], 0]); n3 = np.array([nrm[0], nrm[1], 0])
    for r in range(T_ROWS):
        terr.boxes([[p[0] + nrm[0] * (r * T_D + .4), p[1] + nrm[1] * (r * T_D + .4), T_Z0 + r * T_R - T_R / 2]], t, n3, 1.2, T_D, T_R / 2 + .02, (.55, .54, .56))

# ---------- tribun utama (barat, +Y): kursi ungu + kanopi lurus ----------
M_Y0, M_Z0, M_ROWS, M_D, M_R = R0 + T_D0, 1.5, 22, .85, .5
terr.box((0, M_Y0 - .1, -.05), (2 * S_, .3, M_Z0 + .05), PU_D)
xs = np.arange(-S_ + .8, S_ - .8, .55)
for r in range(M_ROWS):
    y, z = M_Y0 + r * M_D, M_Z0 + r * M_R
    terr.box((0, y + M_D / 2, z - M_R), (2 * S_, M_D, M_R), CONC if r % 2 else (.3, .29, .32))
    keep = np.abs(((xs + S_) % 12) - 6) > .7                               # lorong tangga tiap 12 m
    xx = xs[keep]; k = len(xx)
    col = np.array(PU)[None] * (.9 + .2 * hsh(np.arange(k) + r * 311))[:, None]
    C = np.column_stack([xx, np.full(k, y + .45), np.full(k, z)])
    seats.boxes(C, [1, 0, 0], [0, 1, 0], .46, .42, .4, col)
    seats.boxes(C + [0, .2, 0], [1, 0, 0], [0, 1, 0], .46, .06, .78, col * .8)
M_BACK = M_Y0 + M_ROWS * M_D; M_TOPZ = M_Z0 + M_ROWS * M_R
terr.box((0, M_BACK + .3, -.05), (2 * S_ + 1, .6, M_TOPZ + 3.5), CONC_D)    # dinding belakang
for sx in (-1, 1): terr.box((sx * (S_ + .3), M_Y0 + (M_BACK - M_Y0) / 2, -.05), (.6, M_BACK - M_Y0 + 1, M_TOPZ + 2), CONC_D)
RZ_B, RZ_F, RY_F = M_TOPZ + 7.0, M_TOPZ + 5.0, M_Y0 - 2.0                    # kanopi miring ke depan
roof.quads([[[-S_ - 2, RY_F, RZ_F], [S_ + 2, RY_F, RZ_F], [S_ + 2, M_BACK + 1, RZ_B], [-S_ - 2, M_BACK + 1, RZ_B]]], (.78, .79, .82))
for x in np.arange(-S_, S_ + .1, 7.0):
    steel.bars([[x, M_BACK + .6, M_TOPZ + 3]], [[x, M_BACK + .6, RZ_B]], .35, (.5, .5, .55))
    steel.bars([[x, M_BACK + .6, RZ_B]], [[x, RY_F, RZ_F - .15]], .3, (.5, .5, .55))
    steel.bars([[x, M_BACK + .6, M_TOPZ + 3.4]], [[x, M_Y0 + 6, RZ_F + .3]], .2, (.5, .5, .55))
emitm.quads([[[-S_, M_Y0 - .27, .3], [S_, M_Y0 - .27, .3], [S_, M_Y0 - .27, 1.2], [-S_, M_Y0 - .27, 1.2]]], PU_L)
for x in np.arange(-S_ + 3, S_, 7.0):                                     # lampu bawah kanopi
    emitm.box((x, RY_F + 3, RZ_F - .35), (1.2, .4, .12), (2.2, 2.2, 2.4))

# ---------- 4 tiang lampu sudut ----------
TOWERS = [(sx * 90.0, sy * 52.0) for sx in (-1, 1) for sy in (-1, 1)]
TOW_H = 42.0
FLOODS = []
for ti, (tx, ty) in enumerate(TOWERS):
    legs_b = [(tx + a * 1.6, ty + b * 1.6) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    legs_t = [(tx + a * .6, ty + b * .6) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for (bx, by), (ux, uy) in zip(legs_b, legs_t): steel.bars([[bx, by, -.1]], [[ux, uy, TOW_H]], .28, (.42, .43, .47))
    for h in np.arange(0, TOW_H, 4.2):
        f = h / TOW_H
        pts = [(b[0] + (u[0] - b[0]) * f, b[1] + (u[1] - b[1]) * f) for b, u in zip(legs_b, legs_t)]
        f2 = min(1, (h + 4.2) / TOW_H); pts2 = [(b[0] + (u[0] - b[0]) * f2, b[1] + (u[1] - b[1]) * f2) for b, u in zip(legs_b, legs_t)]
        for i in range(4):
            steel.bars([[*pts[i], h]], [[*pts[(i + 1) % 4], h]], .12, (.4, .41, .45))
            steel.bars([[*pts[i], h]], [[*pts2[(i + 1) % 4], min(TOW_H, h + 4.2)]], .08, (.4, .41, .45))
    dvec = np.array([-tx, -ty, 0.]); dvec /= np.linalg.norm(dvec); tvec = np.array([-dvec[1], dvec[0], 0.])
    hc = np.array([tx, ty, TOW_H]) + dvec * 1.0
    steel.boxes([hc - dvec * .3], tvec, dvec, 9.0, .5, 5.0, (.2, .2, .22))
    for gx in np.linspace(-3.8, 3.8, 6):
        for gz in np.linspace(.5, 4.4, 4):
            emitm.boxes([hc + tvec * gx + [0, 0, gz] + dvec * .02], tvec, dvec, 1.1, .1, .8, (3, 3, 3.2))
    for k, tgt in enumerate([(0, 0, 0), (tx * .35, ty * .1, 0), (tx * .05, ty * .45, 0)]):
        FLOODS.append(lamp('SPOT', f"Lampu{ti}_{k}", tuple(hc + [0, 0, 2.5] + dvec * 1.5), tgt, 6.5e5, (1, .97, .92), size=1.0,
                           spot=(math.radians(48), .5), shadow=k == 0))

# ---------- kota Kediri di sekeliling ----------
rng = random.Random(7)
win = []
for i in range(320):
    while True:
        x, y = rng.uniform(-300, 300), rng.uniform(-300, 300)
        w_, d_, h_ = rng.uniform(8, 22), rng.uniform(8, 18), rng.choice([4, 4, 7, 7, 10, 14, 18, 24])
        rr = math.hypot(x / 1.25, y)
        road = abs(y + 8) < 6 + d_ / 2                                     # Jl. Ahmad Yani (cek tepi gedung, bukan titik tengah)
        gate = abs(x) < 16 + w_ / 2 and y < 0                              # koridor gerbang + pandangan kamera
        if rr > 92 and not road and not gate: break
    c = rng.uniform(.18, .34); city.box((x, y, -.1), (w_, d_, h_), (c, c * .97, c * 1.02))
    for fl in np.arange(2.0, h_ - 1, 3.2):                                   # jendela menyala menghadap stadion
        n = np.array([-x, -y]); n /= np.linalg.norm(n)
        side = 0 if abs(n[0]) > abs(n[1]) else 1
        for k in range(int((d_ if side == 0 else w_) / 3.2)):
            if hsh(i * 131 + fl * 7 + k) < .55: continue
            off = -((d_ if side == 0 else w_) / 2) + 1.6 + k * 3.2
            if side == 0:
                fx = x + np.sign(n[0]) * (w_ / 2 + .05)
                win.append([[fx, y + off - .7, fl], [fx, y + off + .7, fl], [fx, y + off + .7, fl + 1.3], [fx, y + off - .7, fl + 1.3]])
            else:
                fy = y + np.sign(n[1]) * (d_ / 2 + .05)
                win.append([[x + off - .7, fy, fl], [x + off + .7, fy, fl], [x + off + .7, fy, fl + 1.3], [x + off - .7, fy, fl + 1.3]])
if win: emitm.quads(np.array(win), (2.4, 1.7, 1.0))
for i in range(260):                                                       # pohon di cincin taman
    a = rng.uniform(0, 2 * math.pi); rr = rng.uniform(74, 90)
    x, y = math.cos(a) * rr * 1.2, math.sin(a) * rr
    if abs(x) > 84 and abs(y) > 44: continue
    s = rng.uniform(3, 5.5); g = rng.uniform(.6, 1.0)
    trees.box((x, y, -.1), (.4, .4, 2.5), (.12, .08, .05)); trees.box((x, y, 2.2), (s, s, s * .8), (.05 * g, .14 * g, .05 * g))
for y0, x0, w_, l_ in [(-8, 0, 12, 620), (0, -2, 620, 10)]:                  # Jl. Ahmad Yani + jalan lain
    pass
ground.box((0, -8, -.09), (620, 12, .03), (.03, .03, .035))

# ---------- penonton (disembunyikan kecuali shot tribun penuh) ----------
def people(C, n3, k, seed):
    h = hsh(np.arange(k) + seed); keep = h > .12; C, n3 = C[keep], n3[keep]; h = h[keep]; k = len(C)
    pal = np.array([PU, PU_L, (.85, .85, .85), (.03, .03, .04), PU_D])
    col = pal[(hsh(np.arange(k) * 3 + seed) * 5).astype(int) % 5]
    t3 = np.column_stack([-n3[:, 1], n3[:, 0], np.zeros(k)])
    crowd.boxes(C, t3, n3, .44, .3, 1.0 + .15 * h, col)
    crowd.boxes(C + [0, 0, 1.08], t3, n3, .22, .22, .24, (.42, .3, .22))
for r in range(T_ROWS):
    P, N, Sg = oval(T_D0 + r * T_D + T_D * .55, sp=.62); keep = Sg != 0
    P, N = P[keep], N[keep]
    people(to3(P, T_Z0 + r * T_R), np.column_stack([-N, np.zeros(len(N))]), len(P), r * 977)
for r in range(M_ROWS):
    k = len(xs); C = np.column_stack([xs, np.full(k, M_Y0 + r * M_D + .35), np.full(k, M_Z0 + r * M_R + .3)])
    people(C, np.tile([0, -1., 0], (k, 1)), k, 5000 + r * 131)

# ---------- material & objek ----------
OBJ = {}
OBJ['tanah'] = ground.obj("BW_Tanah", mat_attr("BW_Aspal", rough=.85, vary=.3, nscale=.08, spec=.3))
OBJ['lintasan'] = track.obj("BW_Lintasan", mat_attr("BW_Tanah merah", rough=.95, vary=.25, bump=.3, nscale=2.0, spec=.2))
OBJ['rumput'] = grass.obj("BW_Rumput", mat_attr("BW_Rumput", rough=.92, vary=.25, bump=.35, nscale=1.6, spec=.2))
OBJ['garis'] = lines_.obj("BW_Garis", mat_attr("BW_Kapur", rough=.8))
OBJ['tribun'] = terr.obj("BW_Tribun", mat_attr("BW_Beton", rough=.88, vary=.3, bump=.25, nscale=.9, spec=.3))
OBJ['kursi'] = seats.obj("BW_Kursi", mat_attr("BW_Plastik", rough=.36, vary=.08, nscale=3, spec=.55, coat=.15))
OBJ['atap'] = roof.obj("BW_Atap", mat_attr("BW_Seng", rough=.4, metal=.6, vary=.1, nscale=.5))
OBJ['baja'] = steel.obj("BW_Baja", mat_attr("BW_BajaM", rough=.35, metal=.75, vary=.06, nscale=2))
OBJ['cahaya'] = emitm.obj("BW_Cahaya", mat_attr("BW_Lampu", emit_=True))
OBJ['kota'] = city.obj("BW_Kota", mat_attr("BW_Gedung", rough=.75, vary=.2, nscale=.05, spec=.35))
OBJ['pohon'] = trees.obj("BW_Pohon", mat_attr("BW_Daun", rough=.9, vary=.3, bump=.2, nscale=.6, spec=.2))
OBJ['penonton'] = crowd.obj("BW_Penonton", mat_attr("BW_Baju", rough=.8, vary=.15, nscale=4, spec=.3))
OBJ['penonton'].hide_render = True

world(lin('#0A0818'), 1.0)
lamp('SUN', "BW_Bulan", (0, 0, 200), None, .06, (.6, .62, 1.0)).rotation_euler = (math.radians(55), 0, math.radians(130))
lamp('AREA', "BW_Isi", (0, 0, 90), (0, 0, 0), 9.0e4, (.82, .8, 1.0), size=160, shadow=False)
haze(.00035, (.85, .82, 1.0), size=(700, 700, 90), loc=(0, 0, 44))
def floods(f):
    for L in FLOODS: L.data.energy = 6.5e5 * f
    for m in OBJ['cahaya'].data.materials: pass

if STANDALONE:
    setup_render(RES, 48, 'PNG')
    cam, cd = camera()
    print(f"bangun {time.time() - T0:.1f} dtk", flush=True)
    CAMS = [
        ("b01-drone",         (150, -175, 115), (0, 8, 0), 26),
        ("b02-tribun-utama",  (0, -28, 7), (0, 60, 10), 22),
        ("b03-dari-timur",    (-24, -55, 13), (10, 14, 2), 18),
        ("b04-lintasan",      (-62, -40.5, 1.3), (40, -39, 1.6), 30),
        ("b05-tiang-lampu",   (58, -30, 1.6), (90, -52, 40), 16),
        ("b06-penuh",         (30, -20, 30), (-10, 40, 8), 20),
    ]
    for name, loc, tgt, lens in CAMS:
        if ONLY and name not in ONLY and name[:3] not in ONLY: continue
        t = time.time(); cam.location, cd.lens = loc, lens; aim(cam, tgt)
        OBJ['penonton'].hide_render = name != "b06-penuh"
        sc.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)
        print(f"{name} {time.time() - t:.1f} dtk", flush=True)
    print(f"total {time.time() - T0:.1f} dtk")
