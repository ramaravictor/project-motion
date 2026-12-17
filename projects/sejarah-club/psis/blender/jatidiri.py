# Stadion Jatidiri Semarang (prosedural). Ciri dari foto assets/foto/jatidiri*.jpg:
#   mangkuk oval penuh 2 tingkat dengan lintasan atletik merah, kursi blok merah & biru (aksen kuning di ujung),
#   kanopi rangka baja gelap mengelilingi seluruh tribun, deret lampu LED di bibir atap, dinding pembatas putih.
# Sumbu: lapangan memanjang di X, pusat lapangan (0,0,0).
#   Mandiri : Blender -b --factory-startup --python jatidiri.py -- <out> [RES%] [kamera,..] [senja|malam]
#   Pustaka : set JATI_LIB = True lalu exec(...) setelah kit.py + clear(); panggil mood('senja'|'malam')
import bpy, sys, os, math, time, random, numpy as np
STANDALONE = 'JATI_LIB' not in globals()
if STANDALONE:
    HERE = os.path.dirname(os.path.abspath(__file__))
    exec(open(os.path.join(HERE, 'kit.py')).read())
    T0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = argv[0] if argv else "/tmp/jatidiri"
    RES = int(argv[1]) if len(argv) > 1 else 50
    ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
    MOOD = argv[3] if len(argv) > 3 else 'senja'
    os.makedirs(OUT, exist_ok=True)
    clear()

S_, R0, TRACK_W = 42.2, 36.5, 7.3
NS, NA = 140, 90
def oval(d, sp=None):
    R = R0 + d
    if sp: ns, na = max(2, int(2 * S_ / sp)), max(2, int(math.pi * R / sp))
    else: ns, na = NS, NA
    Ps, Ns_, Sg = [], [], []
    for seg, k in enumerate([ns, na, ns, na]):
        u = np.arange(k) / k
        if seg == 0: P = np.column_stack([S_ - 2 * S_ * u, np.full(k, R)]); N = np.tile([0., 1.], (k, 1))
        elif seg == 2: P = np.column_stack([-S_ + 2 * S_ * u, np.full(k, -R)]); N = np.tile([0., -1.], (k, 1))
        else:
            cx, a0 = (-S_, math.pi / 2) if seg == 1 else (S_, 1.5 * math.pi)
            a = a0 + u * math.pi; N = np.column_stack([np.cos(a), np.sin(a)]); P = np.array([cx, 0.]) + N * R
        Ps.append(P); Ns_.append(N); Sg.append(np.full(k, seg))
    return np.concatenate(Ps), np.concatenate(Ns_), np.concatenate(Sg)
def to3(P, z): return np.column_stack([P, np.broadcast_to(np.asarray(z, float), (len(P),))])
def ostrip(m, d0, z0, d1, z1, col):
    P0 = oval(d0)[0]; P1 = oval(d1)[0]; n = len(P0); i = np.arange(n); j = (i + 1) % n
    m.quads(np.stack([to3(P0[i], z0), to3(P0[j], z0), to3(P1[j], z1), to3(P1[i], z1)], 1), col)

RED_S, BLUE_S, YEL_S = np.array(lin('#B3262A')), np.array(lin('#1F4FB0')), np.array(lin('#E0B12A'))
CONC, CONC_D, WHITE_W = (.42, .41, .43), (.26, .25, .28), (.78, .78, .8)
CLAY, WHITE_L = lin('#9E3A2E'), (.85, .85, .85)
ground, track, grass, lines_, terr, seats, roof, steel, emitm, city, trees, crowd, flags = [Mesh() for _ in range(13)]

# ---------- tanah, lintasan, lapangan ----------
ground.box((0, 0, -1.0), (1000, 1000, .92), (.06, .06, .065))
ostrip(track, 0, -.04, TRACK_W, -.04, CLAY)
for k in range(9): ostrip(lines_, k * TRACK_W / 8 - .03, -.035, k * TRACK_W / 8 + .03, -.035, WHITE_L)
ostrip(track, TRACK_W, -.045, 9.6, -.045, lin('#3A8FB0'))                       # tepi lintasan biru muda
grass.box((0, 0, -.5), (2 * (S_ + R0) + 2, 2 * R0 + 2, .44), lin('#2F5A2A'))
for q in range(15):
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
for sx in (-1, 1):
    for y in (-3.66, 3.66): steel.bars([[52.5 * sx, y, 0]], [[52.5 * sx, y, 2.44]], .12, (1, 1, 1))
    steel.bars([[52.5 * sx, -3.66, 2.44]], [[52.5 * sx, 3.66, 2.44]], .12, (1, 1, 1))
for i, x in enumerate(np.arange(-45, 45, 10)):                                  # papan LED tepi: biru PSIS bergantian, redup
    for y in (-35.2, 35.2):
        emitm.quads([[[x, y, .2], [x + 9, y, .2], [x + 9, y, 1.0], [x, y, 1.0]]], (.05, .16, .55) if (i + (y > 0)) % 2 else (.35, .38, .45))
        terr.box((x + 4.5, y + (.08 if y < 0 else -.08), .15), (9.1, .12, .9), (.05, .05, .06))   # rangka belakang

# ---------- tribun 2 tingkat, kursi blok merah/biru (kuning di ujung barat) ----------
def seat_col(seg, a, tier):
    # a = sudut keliling 0..1 (indeks titik / n); blok warna seperti foto
    if seg in (1,) and tier == 1: return YEL_S
    blk = int(a * 26) % 2
    return BLUE_S if (blk ^ tier) else RED_S
TIERS = [(10.0, 1.0, 18, .8, .42), (26.6, 10.2, 16, .82, .5)]   # (d0, z0, baris, kedalaman, tinggi)
TIER_TOP = []
for ti, (d0, z0, rows, D, Rr) in enumerate(TIERS):
    ostrip(terr, d0, z0 - (.0 if ti == 0 else 1.4), d0, z0, WHITE_W)          # dinding pembatas putih
    for r in range(rows):
        d, z = d0 + r * D, z0 + r * Rr
        ostrip(terr, d, z, d + D, z, CONC if r % 2 else (.36, .35, .37))
        if r: ostrip(terr, d, z - Rr, d, z, CONC_D)
        P, N, Sg = oval(d + D * .5, sp=.56); k = len(P); a = np.arange(k) / k
        aisle = (np.arange(k) % 22) < 2                                    # tangga tiap ±12 m
        col = np.array([seat_col(Sg[i], a[i], ti) for i in range(k)]) * (.88 + .24 * hsh(np.arange(k) + r * 311))[:, None]
        keep = ~aisle; C = to3(P[keep], z); n3 = np.column_stack([N[keep], np.zeros(keep.sum())]); t3 = np.column_stack([-n3[:, 1], n3[:, 0], np.zeros(len(n3))])
        seats.boxes(C, t3, n3, .44, .4, .38, col[keep])
        seats.boxes(C + n3 * .2, t3, n3, .44, .06, .72, col[keep] * .8)
    TIER_TOP.append((d0 + rows * D, z0 + rows * Rr))
# concourse di antara tingkat
ostrip(terr, TIER_TOP[0][0], TIER_TOP[0][1], TIERS[1][0], TIER_TOP[0][1], (.5, .5, .52))
ostrip(terr, TIER_TOP[0][0], TIER_TOP[0][1], TIER_TOP[0][0], TIERS[1][1] - 1.4, WHITE_W)
BACK_D, BACK_Z = TIER_TOP[1]
ostrip(terr, BACK_D, -.1, BACK_D, BACK_Z + 2.5, CONC_D)                        # dinding luar
ostrip(terr, BACK_D + .3, -.1, BACK_D + .3, BACK_Z + 2.5, (.55, .55, .58))

# ---------- kanopi rangka keliling + lampu LED di bibir ----------
RF_D, RF_Z, RB_Z = TIERS[1][0] - 6.0, BACK_Z + 8.0, BACK_Z + 6.0
ostrip(roof, RF_D, RF_Z, BACK_D + 1, RB_Z, (.08, .09, .12))
ostrip(roof, RF_D, RF_Z - .02, RF_D + 1.2, RF_Z - .02, (.85, .86, .9))         # fascia putih
P, N, Sg = oval(RF_D, sp=6.0); Pb = oval(BACK_D + .6, sp=6.0)[0]
for p, pb in zip(P, Pb):
    steel.bars([[pb[0], pb[1], BACK_Z]], [[pb[0], pb[1], RB_Z]], .45, (.75, .76, .8))
    steel.bars([[pb[0], pb[1], RB_Z - .2]], [[p[0], p[1], RF_Z - .3]], .35, (.2, .21, .25))
    steel.bars([[pb[0], pb[1], BACK_Z + 1]], [[(p[0] + pb[0]) / 2, (p[1] + pb[1]) / 2, RF_Z - .9]], .2, (.2, .21, .25))
LEDP, LEDN, _ = oval(RF_D + .4, sp=2.2)
LED_Q = []
for p, n in zip(LEDP, LEDN):
    tv = np.array([n[1], -n[0]]) * .9
    LED_Q.append([[*(p - tv), RF_Z - .5], [*(p + tv), RF_Z - .5], [*(p + tv), RF_Z - .9], [*(p - tv), RF_Z - .9]])
ledm = Mesh(); ledm.quads(np.array(LED_Q), (1, 1, 1))
FLOODS = []
for i, (p, n) in enumerate(zip(*oval(RF_D + .4, sp=24)[:2])):
    FLOODS.append(lamp('SPOT', f"LED{i}", (p[0], p[1], RF_Z - 1.0), (p[0] * .25, p[1] * .25, 0), 1.6e5, (1, .97, .92), size=1.2,
                       spot=(math.radians(55), .6), shadow=i % 4 == 0))

# ---------- kota Semarang di sekeliling ----------
rng = random.Random(16)
win = []
for i in range(300):
    while True:
        x, y = rng.uniform(-340, 340), rng.uniform(-340, 340)
        w_, d_, h_ = rng.uniform(8, 22), rng.uniform(8, 18), rng.choice([4, 4, 7, 7, 10, 14, 18, 28])
        if math.hypot(x / 1.25, y) > 120: break
    c = rng.uniform(.16, .3); city.box((x, y, -.1), (w_, d_, h_), (c, c * .97, c * 1.02))
    for fl in np.arange(2.0, h_ - 1, 3.2):
        if hsh(i * 131 + fl * 7) < .5: continue
        fy = y - d_ / 2 - .05
        win.append([[x - 1.5, fy, fl], [x + 1.5, fy, fl], [x + 1.5, fy, fl + 1.3], [x - 1.5, fy, fl + 1.3]])
WINM = Mesh(); WINM.quads(np.array(win), (2.4, 1.7, 1.0))
for i in range(300):
    a = rng.uniform(0, 2 * math.pi); rr = rng.uniform(100, 118)
    x, y = math.cos(a) * rr * 1.2, math.sin(a) * rr
    s = rng.uniform(3, 6); g = rng.uniform(.6, 1.0)
    trees.box((x, y, -.1), (.4, .4, 2.5), (.12, .08, .05)); trees.box((x, y, 2.2), (s, s, s * .8), (.05 * g, .14 * g, .05 * g))

# ---------- penonton biru (s18) ----------
pal = np.array([BLUE_S, lin('#2E6FE0'), (.85, .85, .9), (.03, .03, .05), lin('#0E2A66')])
for ti, (d0, z0, rows, D, Rr) in enumerate(TIERS):
    for r in range(rows):
        P, N, Sg = oval(d0 + r * D + D * .55, sp=.6); k = len(P); h = hsh(np.arange(k) + r * 977 + ti * 31)
        keep = h > .1; C = to3(P[keep], z0 + r * Rr); n3 = np.column_stack([-N[keep], np.zeros(keep.sum())]); kk = len(C)
        t3 = np.column_stack([-n3[:, 1], n3[:, 0], np.zeros(kk)])
        col = pal[(hsh(np.arange(kk) * 3 + r) * 5).astype(int) % 5]
        crowd.boxes(C, t3, n3, .44, .3, 1.0 + .15 * h[keep], col); crowd.boxes(C + [0, 0, 1.08], t3, n3, .22, .22, .24, (.42, .3, .22))
        if r % 3 == 1 and ti == 0:
            fk = keep & (np.arange(k) % 9 == 0)
            for p, nn in zip(P[fk], N[fk]):
                b0 = [p[0], p[1], z0 + r * Rr + 1.2]; flags.bars([b0], [[b0[0], b0[1], b0[2] + 2.6]], .05, (.8, .8, .8))
                tt = np.array([-nn[1], nn[0], 0]); flags.quads([[np.add(b0, [0, 0, 1.6]), np.add(b0, [0, 0, 2.6]), np.add(b0, tt * 1.6 + [0, 0, 2.5]), np.add(b0, tt * 1.6 + [0, 0, 1.5])]], lin('#1F4FB0'))

OBJ = {}
OBJ['tanah'] = ground.obj("JD_Tanah", mat_attr("JD_Aspal", rough=.85, vary=.3, nscale=.08, spec=.3))
OBJ['lintasan'] = track.obj("JD_Lintasan", mat_attr("JD_Tartan", rough=.9, vary=.25, bump=.3, nscale=2.0, spec=.25))
OBJ['rumput'] = grass.obj("JD_Rumput", mat_attr("JD_Rumput", rough=.92, vary=.25, bump=.35, nscale=1.6, spec=.2))
OBJ['garis'] = lines_.obj("JD_Garis", mat_attr("JD_Kapur", rough=.8))
OBJ['tribun'] = terr.obj("JD_Tribun", mat_attr("JD_Beton", rough=.88, vary=.3, bump=.25, nscale=.9, spec=.3))
OBJ['kursi'] = seats.obj("JD_Kursi", mat_attr("JD_Plastik", rough=.36, vary=.08, nscale=3, spec=.55, coat=.15))
OBJ['atap'] = roof.obj("JD_Atap", mat_attr("JD_Seng", rough=.45, metal=.5, vary=.1, nscale=.5))
OBJ['baja'] = steel.obj("JD_Baja", mat_attr("JD_BajaM", rough=.35, metal=.7, vary=.06, nscale=2))
OBJ['cahaya'] = emitm.obj("JD_Papan", mat_attr("JD_PapanL", emit_=True))
LED_MAT = mat_emit("JD_LED", (1, .97, .9), 0.0)
OBJ['led'] = ledm.obj("JD_LEDAtap", LED_MAT)
OBJ['kota'] = city.obj("JD_Kota", mat_attr("JD_Gedung", rough=.75, vary=.2, nscale=.05, spec=.35))
WIN_MAT = mat_emit("JD_Jendela", (1, .75, .45), 0.0)
OBJ['jendela'] = WINM.obj("JD_Jendela", WIN_MAT)
OBJ['pohon'] = trees.obj("JD_Pohon", mat_attr("JD_Daun", rough=.9, vary=.3, bump=.2, nscale=.6, spec=.2))
OBJ['penonton'] = crowd.obj("JD_Penonton", mat_attr("JD_Baju", rough=.8, vary=.15, nscale=4, spec=.3))
OBJ['bendera'] = flags.obj("JD_Bendera", mat_attr("JD_Kain", rough=.7, spec=.3))
OBJ['penonton'].hide_render = OBJ['bendera'].hide_render = True

SUN = lamp('SUN', "JD_Matahari", (0, 0, 200), None, 2.0, (1, .62, .38))
SUN.rotation_euler = (math.radians(82), 0, math.radians(-120))
FILL = lamp('AREA', "JD_Isi", (0, 0, 120), (0, 0, 0), 4e4, (.9, .8, .75), size=200, shadow=False)
HAZE = haze(.0006, (1, .85, .7), size=(800, 800, 100), loc=(0, 0, 50))
HAZE_M = HAZE.data.materials[0]; HAZE_V = next(n for n in HAZE_M.node_tree.nodes if n.type == "PRINCIPLED_VOLUME")

def sky(top, hor, strength=1.0):
    w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    g = next((n for n in nt.nodes if n.type == "VALTORGB"), None)
    if g is None:
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); g = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], g.inputs["Fac"]); nt.links.new(g.outputs["Color"], bg.inputs["Color"])
        g.color_ramp.elements[0].position = .49; g.color_ramp.elements[1].position = .9
        g.color_ramp.elements.new(.6); g.color_ramp.interpolation = 'EASE'
    E = g.color_ramp.elements
    mid = tuple(h * .55 + t * .45 for h, t in zip(hor, top))
    E[0].color = (*hor, 1); E[1].color = (*mid, 1); E[2].color = (*top, 1); bg.inputs["Strength"].default_value = strength

def lights(f):
    """f 0..1: lampu LED atap + spot. Untuk transisi senja → malam."""
    for L in FLOODS: L.data.energy = 1.6e5 * f
    set_emit(LED_MAT, (1, .97, .9), 14 * f)

def mood(m, led=None):
    if m == 'senja':
        sky(lin('#2A2340'), lin('#E08A4C'), 1.4); SUN.data.energy = 2.2; SUN.data.color = (1, .62, .38)
        FILL.data.energy = 3e4; FILL.data.color = (.95, .78, .7); HAZE_V.inputs["Density"].default_value = .0009
        HAZE_V.inputs["Color"].default_value = (1, .82, .66, 1); set_emit(WIN_MAT, (1, .75, .45), .6)
        lights(0 if led is None else led)
    else:
        sky(lin('#050913'), lin('#14213D'), 1.0); SUN.data.energy = .05; SUN.data.color = (.6, .65, 1)
        FILL.data.energy = 6e3; FILL.data.color = (.7, .75, 1.0); HAZE_V.inputs["Density"].default_value = .0005
        HAZE_V.inputs["Color"].default_value = (.85, .88, 1, 1); set_emit(WIN_MAT, (1, .75, .45), 3.0)
        lights(1 if led is None else led)

CAMS = [  # (nama, lokasi, target, lensa)
    ("j01-drone",        (150, -190, 120), (0, 10, 0), 26),
    ("j02-kota",         (-260, -300, 60), (0, 0, 10), 40),
    ("j03-tribun-bawah", (8, -42, 1.6), (-10, 40, 14), 18),
    ("j04-pojok",        (-50, -36, 1.7), (20, 10, 4), 22),
    ("j05-topdown",      (0, -2, 150), (0, 0, 0), 24),
    ("j06-lorong",       (60, 0, 1.8), (-20, 0, 3), 20),
    ("j07-tengah-dongak",(0, 0, 1.4), (0, 40, 22), 14),
    ("j08-baris-tele",   (-30, -52.5, 4.6), (30, -48, 5.4), 45),
    ("j09-bibir-atas",   (-20, 78, 26), (20, -10, 8), 20),
    ("j10-lapangan-wide",(0, -12, 3), (0, 50, 14), 16),
]
def floods(f): lights(f)

if STANDALONE:
    setup_render(RES, 48, 'JPEG')
    cam, cd = camera(); mood(MOOD)
    print(f"bangun {time.time() - T0:.1f} dtk", flush=True)
    for name, loc, tgt, lens in CAMS:
        if ONLY and name not in ONLY and name[:3] not in ONLY: continue
        t = time.time(); cam.location, cd.lens = loc, lens; aim(cam, tgt)
        sc.render.filepath = os.path.join(OUT, f"{name}-{MOOD}.jpg"); bpy.ops.render.render(write_still=True)
        print(f"{name} {time.time() - t:.1f} dtk", flush=True)
    print(f"total {time.time() - T0:.1f} dtk")
