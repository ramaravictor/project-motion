# Dunia "lift kasta": menara baja 3 lantai (Kasta 3 di bawah, Kasta 1 di atas), blok PERSIK di poros tengah.
# Dipakai shot 1, 2, 5, 7, 11-16. Teks label lantai TIDAK dirender di sini (ditempel di HTML lewat proyeksi PROJ).
#   Blender -b --factory-startup --python lift.py -- <out> [RES%] [shot,shot,...]
import bpy, sys, os, math, time, numpy as np
if 'LIFT_LIB' not in globals():
    HERE = os.path.dirname(os.path.abspath(__file__))
    exec(open(os.path.join(HERE, 'kit.py')).read())

STANDALONE_L = 'LIFT_LIB' not in globals()   # pustaka: set LIFT_LIB = True setelah kit.py + brawijaya.py
if STANDALONE_L:
    T0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = argv[0] if argv else "/tmp/lift"
    RES = int(argv[1]) if len(argv) > 1 else 50
    ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
    os.makedirs(OUT, exist_ok=True)
    clear()
    BRAWIJAYA_LIB = True
    exec(open(os.path.join(HERE, 'brawijaya.py')).read())

PURPLE, PURPLE_LIT, GOLD, RED, WHITE = lin('#8A2BE2'), lin('#9D3BFF'), lin('#F2C14E'), lin('#E8432E'), (1, 1, 1)
FZ = [0.0, 9.0, 18.0]          # lantai: indeks 0 = Kasta 3 (dasar), 2 = Kasta 1 (puncak)
HW = 7.0                       # setengah lebar menara
TOPZ = 26.5

# ---------- struktur baja ----------
steel, slab, rail = Mesh(), Mesh(), Mesh()
corners = [(-HW, -HW), (HW, -HW), (HW, HW), (-HW, HW)]
for x, y in corners:
    steel.bars([x, y, -.8], [x, y, TOPZ], .55, (.32, .33, .38))
for z in FZ + [TOPZ]:          # balok keliling tiap lantai
    for i in range(4):
        (x0, y0), (x1, y1) = corners[i], corners[(i + 1) % 4]
        steel.bars([x0, y0, z - .25], [x1, y1, z - .25], .4, (.3, .31, .36))
for k in range(len(FZ)):       # bracing silang antar lantai
    z0 = FZ[k]; z1 = FZ[k + 1] if k + 1 < len(FZ) else TOPZ
    for i in range(4):
        (x0, y0), (x1, y1) = corners[i], corners[(i + 1) % 4]
        steel.bars([x0, y0, z0], [x1, y1, z1 - .4], .16, (.26, .27, .31)); steel.bars([x1, y1, z0], [x0, y0, z1 - .4], .16, (.26, .27, .31))
for z in FZ:                   # pelat lantai berlubang poros di tengah (4 potong di sekeliling lubang 4×4)
    for c, s in [((0, -4.75, z - .45), (14, 4.5, .4)), ((0, 4.75, z - .45), (14, 4.5, .4)),
                 ((-4.75, 0, z - .45), (4.5, 5, .4)), ((4.75, 0, z - .45), (4.5, 5, .4))]:
        slab.box(c, s, (.09, .08, .11))
for x in (-2.1, 2.1):          # rel pemandu poros
    rail.bars([x, 0, -.8], [x, 0, TOPZ], .22, (.55, .56, .6))
MSTEEL = mat_attr("Baja", rough=.32, metal=.8, vary=.1, nscale=2)
MSLAB = mat_attr("Pelat", rough=.4, vary=.25, bump=.1, nscale=.7, spec=.6)
steel.obj("Menara", MSTEEL); slab.obj("Lantai", MSLAB); rail.obj("Rel", MSTEEL)

# ---------- atap (bisa dijebol di shot 2) ----------
roof = Mesh(); roof.box((0, 0, TOPZ), (14.6, 14.6, .5), (.12, .11, .14))
MROOF = mat_attr("Atap", rough=.45, vary=.2, nscale=1)
ROOF = roof.obj("AtapLift", MROOF)

# ---------- lampu lantai: list neon di tepi pelat + papan nama depan + lampu titik ----------
FLOOR_M, FLOOR_L = [], []
for k, z in enumerate(FZ):
    m = mat_emit(f"Neon{k}", PURPLE_LIT, 0.0); FLOOR_M.append(m)
    n = Mesh()
    for i in range(4):
        (x0, y0), (x1, y1) = corners[i], corners[(i + 1) % 4]
        n.bars([x0 * .99, y0 * .99, z - .02], [x1 * .99, y1 * .99, z - .02], .12, (1, 1, 1))
    n.box((0, -HW - .05, z + 6.3), (7.5, .12, 1.3), (1, 1, 1))   # papan nama di atas tiap lantai (sisi depan -Y)
    n.obj(f"NeonLantai{k}", m)
    L = lamp('POINT', f"LampuLantai{k}", (0, 0, z + 4.5), None, 0, PURPLE_LIT, size=1.5, shadow=True); FLOOR_L.append(L)
# muka papan nama: pelat gelap di depan neon (supaya label HTML terbaca di atas cahaya bingkai)
sign = Mesh()
for z in FZ: sign.box((0, -HW - .14, z + 6.42), (7.1, .06, 1.06), (.02, .015, .03))
sign.obj("PapanNama", mat_solid("PapanGelap", (.02, .015, .03), rough=.3))

# ---------- blok PERSIK ----------
blok = bpy.data.objects.new("Blok", None); sc.collection.objects.link(blok)
bm = Mesh(); bm.box((0, 0, 0), (3.4, 3.4, 2.4), (1, 1, 1))
MB = mat_solid("BlokUngu", PURPLE, rough=.28, coat=.6, spec=.6)
cube = bm.obj("BlokBadan", MB); cube.parent = blok
eg = Mesh(); h, w = 2.4, 1.72
for a, b in [((-w, -w), (w, -w)), ((w, -w), (w, w)), ((w, w), (-w, w)), ((-w, w), (-w, -w))]:
    for z in (0, h): eg.bars([a[0], a[1], z], [b[0], b[1], z], .09, (1, 1, 1))
for x, y in [(-w, -w), (w, -w), (w, w), (-w, w)]: eg.bars([x, y, 0], [x, y, h], .09, (1, 1, 1))
MW = mat_emit("TepiPutih", WHITE, 1.4)
eo = eg.obj("BlokTepi", MW); eo.parent = blok
tx = text3d("BlokTeks", "PERSIK", .78, .04, MW, (0, -1.74, 1.2)); tx.parent = blok
tx.data.font = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Arial Black.ttf') if os.path.exists('/System/Library/Fonts/Supplemental/Arial Black.ttf') else tx.data.font
tt = text3d("BlokTeksAtas", "PERSIK", .78, .04, MW, (0, 0, 2.42), rot=(0, 0, 0)); tt.parent = blok; tt.data.font = tx.data.font
BLOCK_LAMP = lamp('POINT', "LampuBlok", (0, -2.5, 1.2), None, 120, PURPLE_LIT, size=.5, shadow=False); BLOCK_LAMP.parent = blok

# ---------- sorot ungu dari rumput ke menara (dunia, kabut, kota dari brawijaya.py) ----------
SPOTS = [lamp('SPOT', f"Sorot{i}", (x, y, .2), (0, 0, 22), 2.2e4, PURPLE_LIT, size=.3, spot=(math.radians(14), .4), shadow=False)
         for i, (x, y) in enumerate([(-16, -18), (16, -18), (-18, 14), (18, 14)])]
lamp('AREA', "IsiLift", (0, -20, 45), (0, 0, 10), 1500, (.75, .7, 1.0), size=40, shadow=False)

# ---------- keadaan per shot ----------
def floors(cols):
    """cols[k] = (warna, kuat) untuk lantai k (0 = dasar)."""
    for k, (col, s) in enumerate(cols):
        set_emit(FLOOR_M[k], col, s * 1.6); FLOOR_L[k].data.color = col; FLOOR_L[k].data.energy = s * 2500
OFF = ((0, 0, 0), 0); P_ON = (PURPLE_LIT, 1.0); P_DIM = (PURPLE_LIT, .25); R_ON = (RED, .9); R_DIM = (RED, .3)

# (nama, kamera lokasi, target, lensa, posisi blok z, lantai [dasar, tengah, puncak], sorot ungu?, warna sorot)
SHOTS = [
    ("s01-naik",        (3.2, -4.4, .2), (0, 0, 22), 15, 6.0,  [P_ON, P_DIM, OFF], 1.0, PURPLE_LIT),
    ("s05-tertahan",    (30, -36, 4), (0, 0, 2.5), 55, 0.0,     [P_DIM, OFF, OFF], .25, PURPLE_LIT),
    ("s07-tiga-lantai", (20, -26, 15), (0, 0, 11), 22, 18.0,   [P_ON, P_ON, P_ON], 1.0, PURPLE_LIT),
    ("s11-padam",       (5.6, -5.6, 19.6), (0, 0, 18.8), 17, 18.0, [OFF, OFF, R_ON], .2, RED),
    ("s12-jatuh",       (1.2, -2.0, 34), (0, 0, 8), 30, 11.5,     [R_DIM, OFF, OFF], .3, RED),
    ("s16-puncak",      (15, -11, 23), (0, 0, 19), 22, 18.0,   [P_ON, P_ON, P_ON], 1.2, PURPLE_LIT),
]
if STANDALONE_L:
    setup_render(RES, 48, 'PNG')
    cam, cd = camera()
    print(f"bangun {time.time() - T0:.1f} dtk", flush=True)
    for name, loc, tgt, lens, bz, fl, sp, spc in SHOTS:
        if ONLY and name not in ONLY and name[:3] not in ONLY: continue
        t = time.time()
        cam.location, cd.lens = loc, lens; aim(cam, tgt)
        blok.location = (0, 0, bz); floors(fl)
        ROOF.hide_render = name not in ('s01-naik',)
        BLOCK_LAMP.data.color = spc
        for s in SPOTS: s.data.energy = 2.2e4 * sp; s.data.color = spc
        floods(.15 if spc == RED else .6)
        sc.frame_set(1)
        sc.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)
        pins = {f"lantai{k}": project(cam, (0, -HW - .2, z + 6.42)) for k, z in enumerate(FZ)}
        pins["blok"] = project(cam, (0, -1.8, bz + 1.2))
        print(f"PROJ {name} {pins}", flush=True)
        print(f"{name} {time.time() - t:.1f} dtk", flush=True)
    print(f"total {time.time() - T0:.1f} dtk")
