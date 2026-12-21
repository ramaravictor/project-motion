# Properti video Persik Kediri, semua di dalam/sekitar Stadion Brawijaya:
#   gerbang 1950 (luar tribun timur), podium + trofi generik (titik tengah), papan skor (ujung utara),
#   peta Asia hologram (melayang di atas lapangan), macan putih low-poly orisinal.
# Mandiri : Blender -b --factory-startup --python props.py -- <out> [RES%] [shot,..]
# Pustaka : set PROPS_LIB = True lalu exec(...) setelah kit.py + brawijaya.py (fungsi trophy(), tiger() dipakai lift.py)
import bpy, sys, os, math, time, numpy as np
STANDALONE_P = 'PROPS_LIB' not in globals()
if STANDALONE_P:
    HERE = os.path.dirname(os.path.abspath(__file__))
    exec(open(os.path.join(HERE, 'kit.py')).read())
    T0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = argv[0] if argv else "/tmp/props"
    RES = int(argv[1]) if len(argv) > 1 else 50
    ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
    os.makedirs(OUT, exist_ok=True)
    clear()
    BRAWIJAYA_LIB = True
    exec(open(os.path.join(HERE, 'brawijaya.py')).read())

GOLD_C = np.array(lin('#F2C14E')); PUR = np.array(lin('#8E2BFF')); PUR_D = np.array(lin('#2A0B55'))
FONT = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
def font_of(o):
    if os.path.exists(FONT): o.data.font = bpy.data.fonts.load(FONT, check_existing=True)
    return o

def lathe(m, prof, n, col, c=(0, 0, 0)):
    a = np.linspace(0, 2 * math.pi, n + 1); ca, sa = np.cos(a), np.sin(a); c = np.asarray(c, float)
    for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
        k = np.arange(n)
        P = lambda r, z, kk: np.column_stack([c[0] + r * ca[kk], c[1] + r * sa[kk], np.full(len(kk), c[2] + z)])
        m.quads(np.stack([P(r0, z0, k), P(r0, z0, k + 1), P(r1, z1, k + 1), P(r1, z1, k)], 1), col)


LOGO_DIR = os.path.join(os.path.dirname(HERE), 'assets', 'logo')
def img_plane(name, path, loc, size, rot, strength=1.3):
    img = bpy.data.images.load(path, check_existing=True)
    m = bpy.data.materials.new(name + "M"); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.extension = 'CLIP'
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = strength
    nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    for k, v in (("surface_render_method", 'DITHERED'), ("blend_method", 'HASHED')):
        try: setattr(m, k, v)
        except Exception: pass
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object
    o.name = name; o.scale = (size, size, 1); o.data.materials.append(m); return o

MAT_GOLD = mat_attr("Emas", rough=.2, metal=.95, vary=.05, nscale=3, spec=.7)
MAT_HOLO = mat_attr("Holo", emit_=True)
GROUPS = {}
def group(name):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); GROUPS[name] = e; return e
def attach(objs, parent):
    for o in objs: o.parent = parent
def hide_group(name, h):
    for o in [GROUPS[name]] + list(GROUPS[name].children_recursive): o.hide_render = h

# ---------- trofi generik (bukan replika trofi resmi) ----------
TROPHY_PROF = [(0, 0), (.55, 0), (.55, .22), (.42, .28), (.3, .5), (.12, .62), (.1, 1.1), (.18, 1.25), (.5, 1.42),
               (.62, 1.9), (.66, 2.38), (.6, 2.42), (.54, 1.96), (.0, 1.55)]
def trophy(name, loc, s=1.0):
    m = Mesh(); prof = [(r * s, z * s) for r, z in TROPHY_PROF]
    lathe(m, prof, 28, GOLD_C, loc)
    x, y, z = loc
    for sx in (-1, 1):                                  # dua gagang
        pts = [(x + sx * (.6 + .32 * math.sin(t)) * s, y, z + (1.55 + .7 * t / math.pi) * s) for t in np.linspace(0, math.pi, 8)]
        for p, q in zip(pts[:-1], pts[1:]): m.bars([p], [q], .09 * s, GOLD_C)
    return m.obj(name, MAT_GOLD)

# ---------- macan putih low-poly orisinal (bukan maskot Mapu) ----------
def tiger(name):
    root = group(name); body, eye = Mesh(), Mesh()
    W, S, N = (.9, .88, .84), (.05, .03, .08), (.15, .05, .08)
    body.box((0, 0, .8), (2.2, .95, .85), W); body.box((.85, 0, .72), (.7, 1.0, 1.02), W)
    body.box((1.45, 0, 1.33), (.75, .8, .7), W); body.box((1.9, 0, 1.36), (.32, .52, .34), W)
    body.box((2.07, 0, 1.58), (.05, .2, .1), N)
    for sy in (-1, 1): body.box((1.3, sy * .29, 2.02), (.18, .14, .24), W); body.box((1.31, sy * .29, 2.06), (.1, .15, .12), S)
    for lx in (-.75, .75):
        for ly in (-.3, .3):
            body.box((lx, ly, 0), (.28, .28, .85), W); body.box((lx + .06, ly, 0), (.38, .33, .14), W)
            body.box((lx, ly, .45), (.3, .3, .07), S)
    for p, q in [((-1.1, 0, 1.25), (-1.65, 0, 1.8)), ((-1.65, 0, 1.8), (-2.1, 0, 1.75))]: body.bars([p], [q], .16, W)
    body.bars([(-1.88, 0, 1.79)], [(-2.1, 0, 1.75)], .18, S)
    for xi in np.linspace(-.9, .55, 6): body.box((xi, 0, .77), (.09, .99, .9), S)
    for xi in (1.22, 1.42, 1.62): body.box((xi, 0, 1.98), (.06, .5, .07), S)
    for xi in (.7, 1.0): body.box((xi, 0, .7), (.08, 1.04, 1.06), S)
    for sy in (-1, 1): eye.box((1.835, sy * .2, 1.77), (.05, .13, .08), (6, 4.2, 1.2))
    o1 = body.obj(name + "_Badan", mat_attr("Bulu", rough=.7, vary=.06, nscale=6, spec=.3))
    o2 = eye.obj(name + "_Mata", MAT_HOLO)
    attach([o1, o2], root); return root

if STANDALONE_P or 'PROPS_BUILD' in globals():
    # ---------- gerbang 1950 di luar tribun timur (koridor jalan tanpa gedung) ----------
    g = group("Gerbang"); gm, gs = Mesh(), Mesh()
    GY = -94.0
    for sx in (-1, 1):
        gm.box((sx * 7, GY, 0), (1.6, 1.6, 9.0), (.5, .44, .36)); gm.box((sx * 7, GY, 9.0), (2.0, 2.0, .6), (.42, .36, .3))
        gs.bars([(sx * 12, GY, 0)], [(sx * 12, GY, 11)], .14, (.6, .6, .62))
        gs.quads([[(sx * 12, GY, 10.9), (sx * 12 + sx * 3.2, GY, 10.6), (sx * 12 + sx * 3.2, GY, 8.9), (sx * 12, GY, 9.2)]], PUR_D * 1.6)
    gm.box((0, GY, 9.6), (16.5, 1.4, 1.5), (.46, .4, .33))
    for k in range(5): gm.box((-4 + k * 2, GY, 0), (.18, .18, 6.5), (.2, .2, .22))      # pagar besi
    gm.box((0, GY, 6.5), (8.4, .3, .25), (.2, .2, .22))
    o1 = gm.obj("Gerbang_Batu", mat_attr("BatuTua", rough=.9, vary=.4, bump=.4, nscale=1.3, spec=.25))
    o2 = gs.obj("Gerbang_Bendera", mat_attr("Kain", rough=.8, vary=.1, nscale=2))
    t1950 = font_of(text3d("Tahun1950", "1950", 3.6, .5, mat_emit("EmasNyala", tuple(GOLD_C), 2.5), (0, GY - 6, 2.2)))
    attach([o1, o2, t1950], g)
    lamp('AREA', "IsiGerbang", (0, GY - 14, 6), (0, GY, 4), 3000, (1, .8, .55), size=10, shadow=False)
    lamp('SPOT', "SorotGerbang", (0, GY - 22, 14), (0, GY, 4), 9e4, (1, .85, .6), size=1, spot=(math.radians(40), .5))

    # ---------- podium trofi di titik tengah ----------
    p = group("Podium"); pm, pr = Mesh(), Mesh()
    lathe(pm, [(0, 0), (2.6, 0), (2.6, .6), (2.2, .72), (2.2, 1.0), (0, 1.0)], 40, PUR_D * 1.2)
    lathe(pr, [(2.62, .28), (2.62, .42)], 40, PUR * 3)
    o1 = pm.obj("Podium_Badan", mat_attr("PodiumM", rough=.3, vary=.1, nscale=2, coat=.5))
    o2 = pr.obj("Podium_Cincin", MAT_HOLO)
    tr1 = trophy("Trofi2003", (-1.0, 0, 1.0)); tr2 = trophy("Trofi2006", (1.0, 0, 1.0))
    attach([o1, o2, tr1, tr2], p)
    lamp('SPOT', "SorotTrofi", (0, -4, 12), (0, 0, 2), 6000, (1, .9, .75), size=.6, spot=(math.radians(30), .4))
    lamp('AREA', "RimTrofi", (0, 6, 4), (0, 0, 2), 800, tuple(PUR), size=4, shadow=False)

    # ---------- papan skor di ujung utara (+X) ----------
    s_ = group("PapanSkor"); sm, se = Mesh(), Mesh()
    SX0 = 106.0
    for yy in (-9, 9): sm.box((SX0 + .3, yy, 0), (.9, .9, 12), (.25, .25, .28))
    sm.box((SX0, 0, 11.5), (1.4, 25, 11), (.05, .05, .06))
    se.quads([[(SX0 - .72, 12, 11.2), (SX0 - .72, -12, 11.2), (SX0 - .72, -12, 22), (SX0 - .72, 12, 22)]], PUR_D * .6)
    o1 = sm.obj("Skor_Rangka", mat_attr("SkorM", rough=.5)); o2 = se.obj("Skor_Layar", MAT_HOLO)
    MT = mat_emit("SkorTeks", (1, 1, 1), 2.2); MG = mat_emit("SkorEmas", tuple(GOLD_C), 3.0)
    RS = (math.pi / 2, 0, -math.pi / 2)            # menghadap -X; arah baca +X lokal = -Y dunia (kiri→kanan dari lapangan)
    sk1 = font_of(text3d("Skor_Angka", "1 - 0", 3.4, .05, MG, (SX0 - .8, 0, 19.3), rot=RS))
    lg1 = img_plane("Logo_Persik", os.path.join(LOGO_DIR, 'persik-logo.png'), (SX0 - .8, 7.4, 15.4), 4.6, RS)
    lg2 = img_plane("Logo_PSIS", os.path.join(LOGO_DIR, 'psis-logo.png'), (SX0 - .8, -7.4, 15.4), 4.6, RS)
    sk2 = font_of(text3d("Skor_Tim1", "PERSIK", 1.05, .05, MT, (SX0 - .8, 7.4, 12.4), rot=RS))
    sk3 = font_of(text3d("Skor_Tim2", "PSIS", 1.05, .05, MT, (SX0 - .8, -7.4, 12.4), rot=RS))
    attach([o1, o2, sk1, sk2, sk3, lg1, lg2], s_)

    # ---------- peta Asia hologram di atas lapangan ----------
    a = group("PetaAsia"); am, aa = Mesh(), Mesh()
    POLYS = {
        'daratan': [(60, 25), (66, 25), (72, 21), (77, 8), (80, 15), (88, 22), (92, 21), (98, 16), (98, 8), (103, 1), (104, 10), (109, 12),
                    (108, 21), (117, 23), (122, 30), (122, 40), (126, 37), (129, 35), (130, 43), (141, 47), (141, 53), (150, 55), (60, 55)],
        'sumatra': [(95, 5.5), (98, 4), (104, -2), (106, -6), (102, -4), (97, 1)],
        'jawa': [(105.5, -6), (114.5, -7.3), (114.5, -8.9), (106, -7.4)],
        'kalimantan': [(109, 1), (111, -3), (116, -4), (118, 1), (119, 5), (116, 7), (113, 3)],
        'sulawesi': [(119, -5.5), (120, 0), (124.5, 1.2), (122, -1), (123, -5)],
        'papua': [(131, -1), (141, -2.5), (150, -10), (141, -9), (137, -5)],
        'jepang': [(130, 31), (135, 34), (140, 35), (142, 39), (141, 42), (145, 44), (140, 45), (139, 41), (136, 36), (131, 34)],
        'filipina': [(120, 18), (122, 18), (124, 13), (126, 7), (122, 7), (120, 14)],
    }
    def inside(x, y, poly):
        c = False; n = len(poly)
        for i in range(n):
            (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0: c = not c
        return c
    MZ, MSC, STEP = 24.0, .55, 1.4
    def mp(lon, lat, z=MZ): return ((lon - 105) * MSC, (lat - 20) * MSC, z)
    idx = 0
    for lon in np.arange(60, 151, STEP):
        for lat in np.arange(-11, 56, STEP):
            hit = [k for k, pl in POLYS.items() if inside(lon, lat, pl)]
            if not hit: continue
            idn = hit[0] in ('sumatra', 'jawa', 'kalimantan', 'sulawesi', 'papua')
            h = .25 + .9 * hsh(idx); idx += 1
            col = PUR * (2.2 if idn else .9) * (.7 + .5 * hsh(idx * 7))
            am.box(mp(lon, lat), (STEP * MSC * .86, STEP * MSC * .86, h * .5), col)
    KX, KY, _ = mp(112.0, -7.8)
    am.bars([(KX, KY, MZ)], [(KX, KY, MZ + 3.2)], .3, (6, 5, 7)); am.box((KX, KY, MZ + 3.2), (.9, .9, .9), (8, 7, 9))
    RX, RY, RZ = mp(110, 33, MZ + 9)                                   # cincin "panggung Asia" di atas peta
    ring = np.linspace(0, 2 * math.pi, 41)
    for t0, t1 in zip(ring[:-1], ring[1:]):
        aa.bars([(RX + 6 * math.cos(t0), RY + 3 * math.sin(t0), RZ)], [(RX + 6 * math.cos(t1), RY + 3 * math.sin(t1), RZ)], .22, PUR * 4)
    ENDS = [(RX - 4.2, RY - 2.1, RZ), (RX + 4.2, RY - 2.1, RZ)]
    for e, side in zip(ENDS, (-1, 1)):                                 # dua garis cahaya: 2004 & 2007
        P0 = np.array([KX, KY, MZ + 3.6]); P2 = np.array(e); C = (P0 + P2) / 2 + [side * 6, 0, 8]
        pts = [(1 - u) ** 2 * P0 + 2 * (1 - u) * u * C + u * u * P2 for u in np.linspace(0, 1, 24)]
        for p0, p1 in zip(pts[:-1], pts[1:]): aa.bars([p0], [p1], .28, (5, 3.4, 8))
        aa.bars([e], [np.array(e) + [0, 0, 2.6]], .18, GOLD_C * 4); aa.box(np.array(e) + [0, 0, 2.6], (.8, .8, .8), GOLD_C * 5)
    o1 = am.obj("Asia_Ubin", MAT_HOLO); o2 = aa.obj("Asia_Garis", MAT_HOLO); attach([o1, o2], a)
    MAPPIN = {'kediri': (KX, KY, MZ + 3.6), 'p2004': tuple(np.array(ENDS[0]) + [0, 0, 3.4]), 'p2007': tuple(np.array(ENDS[1]) + [0, 0, 3.4])}

    # ---------- macan ----------
    m_ = tiger("Macan")
    lamp('SPOT', "SorotMacan", (2, -6, 8), (0, 0, 1), 3500, (1, .95, .9), size=.5, spot=(math.radians(35), .45))

if STANDALONE_P:
    setup_render(RES, 48, 'PNG')
    cam, cd = camera()
    print(f"bangun {time.time() - T0:.1f} dtk", flush=True)
    SHOTS = [  # (nama, lokasi, target, lensa, grup yang tampil, kuat lampu stadion)
        ("p04-gerbang", (0, -126, 2.4), (0, -94, 5.5), 24, {"Gerbang"}, .4),
        ("p08-trofi",   (5.5, -6.5, 3.0), (0, 0, 2.2), 30, {"Podium"}, .45),
        ("p09-skor",    (66, -10, 6), (105, 0, 16.5), 34, {"PapanSkor"}, .6),
        ("p10-asia",    (0, -42, 54), (0, 2, 24), 26, {"PetaAsia"}, .2),
        ("p14-macan",   (4.2, -5.2, 1.1), (.6, 0, 1.1), 28, {"Macan"}, .3),
    ]
    for name, loc, tgt, lens, show, fl in SHOTS:
        if ONLY and name not in ONLY and name[:3] not in ONLY: continue
        t = time.time(); cam.location, cd.lens = loc, lens; aim(cam, tgt)
        for gname in GROUPS: hide_group(gname, gname not in show)
        floods(fl)
        sc.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)
        if name == "p10-asia": print(f"PROJ {name} " + str({k: project(cam, v) for k, v in MAPPIN.items()}), flush=True)
        if name == "p08-trofi": print(f"PROJ {name} " + str({'t2003': project(cam, (-1, 0, .9)), 't2006': project(cam, (1, 0, .9))}), flush=True)
        print(f"{name} {time.time() - t:.1f} dtk", flush=True)
    print(f"total {time.time() - T0:.1f} dtk")
