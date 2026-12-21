# Peta 3D Jawa + Madura (prosedural, low-poly, malam) untuk babak "Pelita Jaya pindah-pindah" (s01-s08).
# Garis pantai disederhanakan dari koordinat bujur/lintang asli; selat Madura sedikit dilebarkan (ilustrasi).
# Satuan: 1 derajat = 40 unit. x = (bujur-110)*40, y = (lintang+7)*40.
#   Mandiri : Blender -b --factory-startup --python peta.py -- <out> [RES%] [kamera,..]
#   Pustaka : set PETA_LIB = True lalu exec(...) setelah kit.py + clear()
import bpy, sys, os, math, time, numpy as np
STANDALONE = 'PETA_LIB' not in globals()
if STANDALONE:
    HERE = os.path.dirname(os.path.abspath(__file__))
    exec(open(os.path.join(HERE, 'kit.py')).read())
    T0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = argv[0] if argv else "/tmp/peta"
    RES = int(argv[1]) if len(argv) > 1 else 40
    ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
    os.makedirs(OUT, exist_ok=True)
    clear()

def P(lon, lat, z=0.0): return ((lon - 110) * 40, (lat + 7) * 40, z)

JAWA = [(105.2,-6.75),(105.8,-6.0),(106.5,-6.0),(106.9,-6.1),(107.6,-6.1),(108.3,-6.25),(108.6,-6.7),(109.1,-6.85),
        (109.7,-6.9),(110.4,-6.95),(110.9,-6.4),(111.1,-6.7),(111.6,-6.75),(112.2,-6.9),(112.55,-6.88),(112.68,-7.15),
        (112.8,-7.25),(113.3,-7.65),(113.9,-7.7),(114.4,-7.75),(114.6,-8.3),(114.3,-8.7),(113.5,-8.35),(112.7,-8.4),
        (111.6,-8.3),(110.7,-8.15),(110.0,-7.95),(109.3,-7.75),(108.6,-7.75),(107.8,-7.7),(107.0,-7.45),(106.4,-7.3),(105.5,-6.85)]
MADURA = [(112.72,-6.92),(113.0,-6.88),(113.5,-6.88),(113.9,-6.9),(114.12,-7.0),(114.0,-7.12),(113.5,-7.2),(113.0,-7.15),(112.78,-7.1)]
LAND_Z = 1.2

def prism(name, pts, z1, top, side, mat):
    xy = np.array([P(lo, la)[:2] for lo, la in pts])
    if np.sum(xy[:, 0] * np.roll(xy[:, 1], -1) - np.roll(xy[:, 0], -1) * xy[:, 1]) < 0: xy = xy[::-1]
    n = len(xy); V = [(x, y, -0.3) for x, y in xy] + [(x, y, z1) for x, y in xy]
    F = [tuple(range(n, 2 * n)), tuple(range(n - 1, -1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    C = [top, top] + [side] * n
    a = me.attributes.new('c', 'FLOAT_COLOR', 'FACE'); a.data.foreach_set('color', np.hstack([np.array(C), np.ones((len(C), 1))]).ravel())
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat); return o

def mat_land(name):
    m = mat_attr(name, rough=.85, vary=.35, bump=.5, nscale=.06, spec=.25); return m

LAND_M = mat_land("PT_Tanah")
OBJ = {}
OBJ['jawa'] = prism("PT_Jawa", JAWA, LAND_Z, lin('#3E6A38'), lin('#7A6A50'), LAND_M)
OBJ['madura'] = prism("PT_Madura", MADURA, LAND_Z * .9, lin('#4E7A40'), lin('#8A7854'), LAND_M)

# garis pantai bercahaya (biar pulau terbaca di malam hari)
COAST_M = mat_emit("PT_Pantai", lin('#7FD8FF'), 2.5)
for nm, pts, zz in (("jawa", JAWA, LAND_Z), ("madura", MADURA, LAND_Z * .9)):
    cu = bpy.data.curves.new(f"PT_Pantai_{nm}", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .22
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
    for p, (lo, la) in zip(sp.points, pts): p.co = (*P(lo, la, zz + .02), 1)
    o = bpy.data.objects.new(f"PT_Pantai_{nm}", cu); sc.collection.objects.link(o); cu.materials.append(COAST_M)

# laut
sea_me = bpy.data.meshes.new("PT_Laut"); sea_me.from_pydata([(-700, -500, 0), (700, -500, 0), (700, 500, 0), (-700, 500, 0)], [], [(0, 1, 2, 3)])
SEA = bpy.data.objects.new("PT_Laut", sea_me); sc.collection.objects.link(SEA)
sm = bpy.data.materials.new("PT_Laut"); sm.use_nodes = True; nt = sm.node_tree
b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (*lin('#061424'), 1); b.inputs["Roughness"].default_value = .22
tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .4; nz.inputs["Detail"].default_value = 6
bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = .25
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
sea_me.materials.append(sm)

# gunung (posisi gunung api asli)
GUNUNG = [(106.98,-6.79,5),(108.4,-6.89,5.5),(109.21,-7.24,6.5),(110.07,-7.38,5),(110.44,-7.54,5.5),(111.19,-7.63,5.5),
          (112.59,-7.76,5.5),(112.92,-8.1,7),(114.04,-8.12,5.5)]
MT_M = mat_solid("PT_Gunung", lin('#3A3A2E'), rough=.9, spec=.2)
for i, (lo, la, h) in enumerate(GUNUNG):
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=h * 1.3, radius2=.6, depth=h, location=P(lo, la, LAND_Z + h / 2))
    o = bpy.context.active_object; o.name = f"PT_Gunung{i}"; o.rotation_euler[2] = i * .7; o.data.materials.append(MT_M)

# kota: stadion mini + cahaya yang bisa diredupkan
KOTA = {'jakarta': (106.85,-6.2), 'solo': (110.82,-7.57), 'cilegon': (106.05,-6.02), 'purwakarta': (107.44,-6.56),
        'bandung': (107.6,-6.92), 'karawang': (107.3,-6.3), 'bekasi': (107.0,-6.24), 'surabaya': (112.75,-7.26),
        'pamekasan': (113.48,-7.16), 'bangkalan': (112.85,-7.05)}
GOLD = lin('#FFC94A')
KOTA_M, KOTA_L = {}, {}
std = Mesh()
for k, (lo, la) in KOTA.items():
    x, y, _ = P(lo, la); z = LAND_Z * (.9 if k in ('pamekasan', 'bangkalan') else 1)
    a = np.linspace(0, 2 * math.pi, 18, endpoint=False)
    C = np.column_stack([x + np.cos(a) * 1.5, y + np.sin(a) * 1.1, np.full(18, z)]); N = np.column_stack([np.cos(a), np.sin(a), np.zeros(18)])
    T = np.column_stack([-np.sin(a), np.cos(a), np.zeros(18)])
    std.boxes(C, T, N, .62, .4, .55, (.55, .53, .5))
    std.box((x, y, z), (2.4, 1.6, .05), lin('#2F6A2A'))
    m = mat_emit(f"PT_Lampu_{k}", GOLD, 6.0); KOTA_M[k] = m
    lm = Mesh(); lm.quads(np.stack([np.column_stack([x + np.cos(a) * 1.75, y + np.sin(a) * 1.3, np.full(18, z + .62)]),
                                    np.column_stack([x + np.cos(a + .3) * 1.75, y + np.sin(a + .3) * 1.3, np.full(18, z + .62)]),
                                    np.column_stack([x + np.cos(a + .3) * 1.75, y + np.sin(a + .3) * 1.3, np.full(18, z + .78)]),
                                    np.column_stack([x + np.cos(a) * 1.75, y + np.sin(a) * 1.3, np.full(18, z + .78)])], 1), (1, 1, 1))
    lm.obj(f"PT_LampuKota_{k}", m)
    KOTA_L[k] = lamp('POINT', f"PT_Sinar_{k}", (x, y, z + 2.5), None, 700, (1, .82, .5), size=1.0, shadow=False)
OBJ['stadion'] = std.obj("PT_Stadion", mat_attr("PT_Beton", rough=.8, spec=.3))
def kota(k, f):
    """f 0..1 terang kota k (1 = menyala, 0.15 = ditinggal/redup)."""
    set_emit(KOTA_M[k], GOLD, 6.0 * f); KOTA_L[k].data.energy = 700 * f

BR_A, BR_B = np.array(P(112.79, -7.25, 1.6)), np.array(P(112.795, -7.09, 1.6))
# rute (urutan pindah rumah) sebagai busur
RUTE = ['jakarta', 'solo', 'cilegon', 'purwakarta', 'bandung', 'karawang', 'bandung', 'bekasi', 'surabaya', 'pamekasan']
def arc(a, b, n=40):
    A, B = np.array(P(*KOTA[a], LAND_Z + .9)), np.array(P(*KOTA[b], LAND_Z + .9)); d = np.linalg.norm(B - A)
    u = np.linspace(0, 1, n)[:, None]; pts = A + (B - A) * u; pts[:, 2] += np.sin(u[:, 0] * math.pi) * min(6, 1.0 + d * .1); return pts
SEG = [arc(RUTE[i], RUTE[i + 1]) for i in range(len(RUTE) - 1)]
B2 = BR_B + [0, 0, .9]; A2 = BR_A + [0, 0, .9]
_pm = np.array(P(*KOTA['pamekasan'], LAND_Z * .9 + .9)); _u = np.linspace(0, 1, 40)[:, None]
_land = B2 + (_pm - B2) * _u; _land[:, 2] += np.sin(_u[:, 0] * math.pi) * 3.0
SEG[8] = np.vstack([np.array(P(*KOTA['surabaya'], LAND_Z + .9)), A2 + (B2 - A2) * np.linspace(0, 1, 12)[:, None], _land[1:]])
ROUTE_M = mat_emit("PT_Rute", lin('#FF5A1F'), 8.0)
ROUTES = []
for i, pts in enumerate(SEG):
    cu = bpy.data.curves.new(f"PT_Rute{i}", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .18; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new(f"PT_Rute{i}", cu); sc.collection.objects.link(o); cu.materials.append(ROUTE_M); ROUTES.append(o)
def rute(i, f):
    """tampilkan segmen i sampai fraksi f (0..1)."""
    ROUTES[i].data.bevel_factor_start, ROUTES[i].data.bevel_factor_end = 0.0, max(0.0, min(1.0, f))
    ROUTES[i].hide_render = f <= 0

# jembatan Suramadu (cable-stayed, ilustrasi)
br = Mesh(); dv = BR_B - BR_A; L = np.linalg.norm(dv); ux = dv / L; vx = np.array([-ux[1], ux[0], 0])
br.boxes([BR_A + dv / 2 - [0, 0, .15]], [ux], [vx], L + 1.2, .9, .2, (.78, .78, .8))
for s in np.linspace(.08, .92, 9): br.bars([BR_A + dv * s - [0, 0, .1]], [BR_A + dv * s - [0, 0, 1.8]], .25, (.6, .6, .62))
for s in (.4, .6):
    base = BR_A + dv * s
    for sgn in (-1, 1): br.bars([base + vx * .4 * sgn - [0, 0, 1.8]], [base + vx * .25 * sgn + [0, 0, 3.6]], .22, (.85, .85, .88))
    br.bars([base - vx * .3 + [0, 0, 3.0]], [base + vx * .3 + [0, 0, 3.0]], .18, (.85, .85, .88))
    for k in range(1, 6):
        for d in (-1, 1):
            q = base + dv * d * k * .035
            for sgn in (-1, 1): br.bars([base + vx * .3 * sgn + [0, 0, 3.4]], [q + vx * .4 * sgn + [0, 0, .05]], .04, (.9, .9, .92))
OBJ['suramadu'] = br.obj("PT_Suramadu", mat_attr("PT_Baja", rough=.4, metal=.5))
BR_LM = Mesh()
for s in np.linspace(0, 1, 16):
    p = BR_A + dv * s
    for sgn in (-1, 1): BR_LM.box(p + vx * .48 * sgn, (.12, .12, .25), (1, 1, 1))
BR_MAT = mat_emit("PT_LampuJembatan", (1, .85, .6), 5.0); BR_LM.obj("PT_LampuJembatan", BR_MAT)

# token klub
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=.8, location=P(*KOTA['jakarta'], LAND_Z + 2.2))
TOKEN = bpy.context.active_object; TOKEN.name = "PT_Token"
TOKEN_M = mat_emit("PT_TokenM", lin('#FF7A2E'), 14.0); TOKEN.data.materials.append(TOKEN_M)
TOKEN_L = lamp('POINT', "PT_TokenSinar", TOKEN.location, None, 1500, (1, .55, .3), size=.8, shadow=False)
def token(p):
    TOKEN.location = p; TOKEN_L.location = p

# langit malam, bulan, kabut
def sky(top, hor, strength=1.0):
    w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    g = next((n for n in nt.nodes if n.type == "VALTORGB"), None)
    if g is None:
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); g = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], g.inputs["Fac"]); nt.links.new(g.outputs["Color"], bg.inputs["Color"])
        g.color_ramp.elements[0].position = .49; g.color_ramp.elements[1].position = .9
        g.color_ramp.elements.new(.6); g.color_ramp.interpolation = 'EASE'
    E = g.color_ramp.elements; mid = tuple(h * .55 + t * .45 for h, t in zip(hor, top))
    E[0].color = (*hor, 1); E[1].color = (*mid, 1); E[2].color = (*top, 1); bg.inputs["Strength"].default_value = strength
sky(lin('#03060E'), lin('#122440'), 1.0)
MOON = lamp('SUN', "PT_Bulan", (0, 0, 300), None, 1.4, (.62, .72, 1)); MOON.rotation_euler = (math.radians(55), 0, math.radians(-150))
FILL = lamp('AREA', "PT_Isi", (0, -40, 220), (0, 0, 0), 2.4e5, (.6, .7, 1), size=700, shadow=False)
HAZE = haze(.0012, (.75, .82, 1), size=(900, 500, 50), loc=(0, -10, 25))

def u2(v): return tuple(float(x) for x in v)
J, BD, SL = P(*KOTA['jakarta']), P(*KOTA['bandung']), P(*KOTA['solo'])
PM, BRM = P(*KOTA['pamekasan']), u2((BR_A + BR_B) / 2)
CAMS = [  # (nama, lokasi, target atau ('euler', rot), lensa)
    ("m01-drone",     (-300, -170, 150), (10, -8, 0), 28),
    ("m02-jakarta",   (J[0] + 6, J[1] - 26, 18), (J[0], J[1], 1.5), 35),
    ("m03-rute-atas", (-118, 2, 120), ('euler', (0, 0, -math.pi / 2)), 30),
    ("m04-suramadu",  (BRM[0] - 11, BRM[1] - 2.5, 4.5), (BRM[0], BRM[1], 2.0), 26),
    ("m05-madura",    (PM[0] - 40, PM[1] - 48, 30), (PM[0], PM[1], 1), 35),
]
def place(cam, cd, loc, tgt, lens):
    cam.location, cd.lens = loc, lens
    if isinstance(tgt, tuple) and tgt and tgt[0] == 'euler': cam.rotation_euler = tgt[1]
    else: aim(cam, tgt)

if STANDALONE:
    setup_render(RES, 32, 'JPEG')
    cam, cd = camera()
    for k in KOTA: kota(k, 1.0)
    for i in range(len(ROUTES)): rute(i, 1.0)
    token(P(*KOTA['jakarta'], LAND_Z + 2.4))
    print(f"bangun {time.time() - T0:.1f} dtk", flush=True)
    for name, loc, tgt, lens in CAMS:
        if ONLY and name not in ONLY and name[:3] not in ONLY: continue
        t = time.time(); place(cam, cd, loc, tgt, lens)
        if name.startswith('m04'): token(u2(BR_A + (BR_B - BR_A) * .55 + [0, 0, 1.2]))
        sc.render.filepath = os.path.join(OUT, f"{name}.jpg"); bpy.ops.render.render(write_still=True)
        print(f"{name} {time.time() - t:.1f} dtk", flush=True)
    print(f"total {time.time() - T0:.1f} dtk")
