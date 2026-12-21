# Animasi 3D Persita Tangerang: 19 shot, semua bergerak (kamera + objek), tanpa teks HTML.
# Dunia baru (ilustrasi): GBK sore 2002, tepi Sungai Cisadane 1940, tangga kasta, stadion final 2019 bergaya Bali,
# stadion Kelapa Dua hari ini (atap lengkung berderet, acuan foto Indomilk Arena 2023).
#   Blender -b --factory-startup --python persita.py -- <out> [RES%] [id,..|all] [langkah, 0 = 3 frame kunci] [fps]
# Keluaran: <out>/<id>/fNNNN.jpg + pins.json (titik 3D -> piksel 1080x1920) + durasi.json
import bpy, sys, os, math, time, json, numpy as np
from mathutils import Vector, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'kit.py')).read())
TS0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/persita"
RES = int(argv[1]) if len(argv) > 1 else 40
ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] not in ('', 'all') else None
FSTEP = int(argv[3]) if len(argv) > 3 else 1
FPS = float(argv[4]) if len(argv) > 4 else 12.0
clear()
for c_ in list(bpy.data.collections): bpy.data.collections.remove(c_)

# ---------- alat umum ----------
def c01(x): return min(1.0, max(0.0, x))
def ramp(u, a, b): return c01((u - a) / (b - a))
def eio(x): x = c01(x); return x * x * (3 - 2 * x)
def eout(x): x = c01(x); return 1 - (1 - x) ** 3
def ein(x): x = c01(x); return x ** 3
def lerp(a, b, k): return tuple(np.array(a, float) * (1 - k) + np.array(b, float) * k)
def shake(t, a): return np.array([math.sin(t * 37.1) + .5 * math.sin(t * 71.3), math.sin(t * 29.7 + 1) + .5 * math.sin(t * 63.1), .6 * math.sin(t * 41.9 + 2)]) * a
FONT = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf')
FSERIF = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Georgia Bold.ttf')
def txt(name, body, size, mat, loc, rot=(math.pi / 2, 0, 0), font=None, align='CENTER', parent=None, extrude=.04):
    o = text3d(name, body, size, extrude, mat, loc, rot); o.data.font = font or FONT; o.data.align_x = align
    if parent: o.parent = parent
    return o
def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc; o.parent = parent; return o
def smooth(o):
    try: o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.update()
    except Exception as e: print('smooth', e)
def ball(name, r, col, loc):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=24, ring_count=12, location=loc)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(mat_solid(name, col, .5)); smooth(o); return o
def frot(dx, dy): return (math.pi / 2, 0, math.atan2(dx, -dy))   # teks menghadap arah (dx, dy)
def obox(m, c0, ax, ay, az, sx, sy, sz, col):   # kotak miring: alas di c0, tinggi sepanjang az
    c0 = np.asarray(c0, float); ax, ay, az = [np.asarray(v, float) for v in (ax, ay, az)]
    m.box8((c0 + SG[:, 0:1] * ax * sx / 2 + SG[:, 1:2] * ay * sy / 2 + SG[:, 2:3] * az * sz)[None], col)
def nrm(v): v = np.asarray(v, float); return v / np.linalg.norm(v)

DYN = {}
def dyn(name, mat, f):
    m = Mesh(); f(m, 0.0); o = m.obj(name, mat); DYN[name] = (o, f); return o
def upd(name, t, col=False):
    o, f = DYN[name]; m = Mesh(); f(m, t)
    o.data.vertices.foreach_set('co', np.concatenate(m.V).astype(np.float32).ravel())
    if col:
        C = np.concatenate(m.C).astype(np.float32)
        o.data.attributes['c'].data.foreach_set('color', np.hstack([C, np.ones((len(C), 1), np.float32)]).ravel())
    o.data.update()

def person(m, b, yaw, sw=0.0, jump=0.0, arms=0.0, shirt=(.8, .8, .8), shorts=(.1, .1, .1), skin=(.42, .28, .18), h=1.75):
    s = h / 1.75; b = np.asarray(b, float) + np.array([0, 0, jump])
    f = np.array([math.cos(yaw), math.sin(yaw), 0.]); r = np.array([math.sin(yaw), -math.cos(yaw), 0.])
    hip = b + Z3 * .9 * s
    for side in (1, -1):
        a = sw * side; hp = hip + r * side * .1 * s
        kn = hp + (f * math.sin(a) - Z3 * math.cos(a)) * .45 * s
        ft = kn + (f * math.sin(a * .5) - Z3 * math.cos(a * .5)) * .45 * s
        m.bars([hp], [kn], .16 * s, shorts); m.bars([kn], [ft], .12 * s, skin)
    m.boxes([hip], [r], [f], .38 * s, .22 * s, .58 * s, shirt)
    for side in (1, -1):
        sh = hip + Z3 * .54 * s + r * side * .24 * s; a = -sw * side
        d = (f * math.sin(a) - Z3 * math.cos(a)) * (1 - arms) + (Z3 + r * side * .3) * arms; d = d / np.linalg.norm(d)
        m.bars([sh], [sh + d * .6 * s], .1 * s, shirt)
    hd = hip + Z3 * .62 * s
    m.boxes([hd], [r], [f], .2 * s, .22 * s, .25 * s, skin); m.boxes([hd + Z3 * .22 * s], [r], [f], .22 * s, .24 * s, .06 * s, (.05, .04, .03))

def ring(A, B, N, n=2.0):   # superelips; n=2 elips. Titik berjarak sama + tangen + normal keluar
    th = np.linspace(0, 2 * np.pi, 8001); c, s = np.cos(th), np.sin(th)
    x = A * np.sign(c) * np.abs(c) ** (2 / n); y = B * np.sign(s) * np.abs(s) ** (2 / n)
    L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))]); q = np.linspace(0, L[-1], N, endpoint=False)
    P = np.stack([np.interp(q, L, x), np.interp(q, L, y), np.zeros(N)], 1)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    return P, T, np.stack([T[:, 1], -T[:, 0], 0 * T[:, 0]], 1)
def perim(a, b): return math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))

COLS = {}
def end_world(name, before):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); COLS[name] = c
    for o in list(bpy.data.objects):
        if o not in before:
            for uc in list(o.users_collection): uc.objects.unlink(o)
            c.objects.link(o)
def show(name):
    for k, c in COLS.items(): c.hide_render = (k != name)
def hide(objs, h):
    for o in objs: o.hide_render = h

# ---------- warna & material ----------
PURPLE = np.array(lin('#5B2A8C')); PURL = lin('#8A4FD0'); GOLD = lin('#E8B04A'); WHITE = lin('#F2EFE8')
MATT = mat_attr("Warna", rough=.7)
MCON = mat_attr("Beton", rough=.88, vary=.22, bump=.15, nscale=2.0)
MGRASS = mat_attr("Rumput", rough=.9, vary=.16, bump=.3, nscale=6.0)
MBAJU = mat_attr("Baju", rough=.85)
MWATER = mat_attr("Air", rough=.06, spec=.85, bump=.22, nscale=.5)
MWOOD = mat_attr("Kayu", rough=.8, vary=.35, bump=.2, nscale=3.0)
MLEAF = mat_attr("Daun", rough=.75, vary=.3, nscale=1.5)
MSTONE = mat_attr("Batu", rough=.82, vary=.2, bump=.25, nscale=1.2)
MROOF = mat_attr("Atap", rough=.55, vary=.1, nscale=1.0)
MTXT = mat_emit("TeksPutih", (1, 1, 1), 4); MGOLDE = mat_emit("TeksEmas", lin('#FFB52E'), 7)
MDARK = mat_solid("Gelap", (.02, .02, .025), .6); MHAND = mat_solid("Jarum", lin('#B0121C'), .4)
MFACE = mat_emit("MukaJam", (1, .98, .94), 2.2); MPAPER = mat_solid("Kertas", lin('#efe6cf'), .85)
MINK = mat_solid("Tinta", lin('#B0141C'), .7); MCARVE = mat_solid("Ukir", lin('#2a1a0e'), .9)
MSIL = mat_solid("Bayang", (.006, .005, .005), .95); MTRIM = mat_solid("Lis", lin('#C9A24A'), .35, metal=.8)
MPUR_E = mat_emit("UnguNyala", lin('#9B5CFF'), 4)

def crowd_cols(n, purple, seed):
    h = hsh(np.arange(n) * 3.3 + seed)
    P3 = np.array([lin('#5B2A8C'), lin('#6E36A8'), lin('#47206F')])
    pc = np.where((h < .8)[:, None], P3[(h * 37).astype(int) % 3], np.where((h < .93)[:, None], np.array(lin('#EDEAE4')), np.array(lin('#1c1c1e'))))
    N5 = np.array([lin('#EDEAE4'), lin('#9fb7d6'), lin('#8a8d93'), lin('#2a2b2e'), lin('#c9b48a')])
    return np.where(purple[:, None], pc, N5[(h * 53).astype(int) % 5])
CROWDS = {}
def make_crowd(name, P, T, N, purple, seed):
    n = len(P); h = hsh(np.arange(n) * 4.1 + seed)
    st = {'stand': 0., 'cp': 0., 'cn': 0., 'wave': 0., 'wph': 0., 'P': P, 'T': T, 'N': N, 'C': crowd_cols(n, purple, seed),
          'SK': np.where((h < .5)[:, None], np.array(lin('#8A5A3C')), np.array(lin('#6B4430'))), 'PH': hsh(np.arange(n) * 5.1 + seed) * 6.28,
          'pur': purple.astype(float), 'ang': np.arctan2(P[:, 1], P[:, 0])}
    def f(m, t):
        s = st
        lift = s['stand'] * .32 + (s['cp'] * s['pur'] + s['cn'] * (1 - s['pur'])) * np.maximum(0, np.sin(t * 9 + s['PH'])) * .32
        if s['wave']:
            d = np.angle(np.exp(1j * (s['ang'] - s['wph']))); lift = lift + s['wave'] * .7 * np.exp(-d * d / .05)
        B = s['P'] + np.outer(lift, [0, 0, 1.])
        m.boxes(B, s['T'], s['N'], .44, .3, .6, s['C']); m.boxes(B + [0, 0, .6], s['T'], s['N'], .2, .22, .22, s['SK'])
    CROWDS[name] = st; dyn(name, MBAJU, f); return st
def set_crowd(name, t, **kw):
    CROWDS[name].update(kw); upd(name, t)

PLS = {}
def players(name, n):
    PLS[name] = [((0, 0, -50), 0., 0., 0., 0., (.8, .8, .8), (.1, .1, .1), 1.75)] * n
    def f(m, t):
        for (p, yaw, sw, jp, ar, sh, so, h) in PLS[name]: person(m, p, yaw, sw=sw, jump=jp, arms=ar, shirt=sh, shorts=so, h=h)
    return dyn(name, MBAJU, f)
KIT_P = (tuple(PURPLE), tuple(PURPLE * .8)); KIT_N = (tuple(lin('#ECEAE4')), tuple(lin('#3a3b40')))
def squad(t, n=14, seed=0, spread=(45, 28), over=None, kneel=()):
    L = []
    for i in range(n):
        team = i < n // 2
        x = -spread[0] + 2 * spread[0] * hsh(i * 3.1 + seed) + 3 * math.sin(t * .6 + i); y = -spread[1] + 2 * spread[1] * hsh(i * 5.7 + seed) + 2 * math.cos(t * .5 + i * 1.3)
        yaw = (0 if team else math.pi) + .5 * math.sin(i * 2.1 + t * .3); kit = KIT_P if team else KIT_N
        h = 1.75; jp = 0.
        if i in kneel: h, jp = 1.15, 0.
        L.append(((x, y, 0), yaw, .55 * math.sin(t * 9 + i) * (i not in kneel), jp, 0., kit[0], kit[1], h))
    if over:
        for i, v in over.items(): L[i] = v
    return L
def kit(i, n=14): return KIT_P if i < n // 2 else KIT_N

def net_f(name, sx, gx):
    NB = {'b': 0.0}
    def f(m, t):
        b = NB['b']; ys = np.linspace(-3.66, 3.66, 13); zs = np.linspace(0, 2.44, 7); Yg, Zg = np.meshgrid(ys, zs)
        bul = b * np.sin(np.pi * (Yg + 3.66) / 7.32) * np.sin(np.pi * Zg / 2.44) * 1.1
        P = np.stack([sx * (gx + 2.0 + bul), Yg, Zg], -1)
        m.bars(P[:, :-1].reshape(-1, 3), P[:, 1:].reshape(-1, 3), .035, (.92, .92, .92))
        m.bars(P[:-1, :].reshape(-1, 3), P[1:, :].reshape(-1, 3), .035, (.92, .92, .92))
        m.bars(np.stack([np.full(13, sx * gx), ys, np.full(13, 2.44)], 1), P[-1], .035, (.92, .92, .92))
    dyn(name, MATT, f); return NB
def goal_frame(m, sx, gx):
    x, xb = sx * gx, sx * (gx + 2.0)
    P = [[x, -3.66, 0], [x, 3.66, 0], [x, -3.66, 2.44], [xb, -3.66, 0], [xb, 3.66, 0], [x, -3.66, 2.44], [x, 3.66, 2.44]]
    Q = [[x, -3.66, 2.44], [x, 3.66, 2.44], [x, 3.66, 2.44], [xb, -3.66, 2.44], [xb, 3.66, 2.44], [xb, -3.66, 2.44], [xb, 3.66, 2.44]]
    m.bars(P, Q, .12, (1, 1, 1))
def pitch(m, L=105., W=68., n=18):
    m.box((0, 0, -.004), (L + 8, W + 8, .02), lin('#3f8236'))
    bw = L / n
    for i in range(n): m.box((-L / 2 + bw * (i + .5), 0, 0), (bw, W, .02), lin('#3d7d35') if i % 2 else lin('#4a8f3e'))
    LW = (.95, .95, .92); z = .03; hl, hw = L / 2, W / 2
    P = [[-hl, -hw, z], [-hl, hw, z], [hl, hw, z], [hl, -hw, z], [0, -hw, z]]; Q = [[hl, -hw, z], [hl, hw, z], [hl, -hw, z], [-hl, -hw, z], [0, hw, z]]
    for sx in (-1, 1):
        P += [[sx * hl, -20.16, z], [sx * (hl - 16.5), -20.16, z], [sx * (hl - 16.5), 20.16, z], [sx * hl, -9.16, z], [sx * (hl - 5.5), -9.16, z], [sx * (hl - 5.5), 9.16, z]]
        Q += [[sx * (hl - 16.5), -20.16, z], [sx * (hl - 16.5), 20.16, z], [sx * hl, 20.16, z], [sx * (hl - 5.5), -9.16, z], [sx * (hl - 5.5), 9.16, z], [sx * hl, 9.16, z]]
    m.bars(P, Q, .12, LW)
    a = np.linspace(0, 2 * np.pi, 49); C = np.stack([9.15 * np.cos(a), 9.15 * np.sin(a), np.full(49, z)], 1); m.bars(C[:-1], C[1:], .12, LW)
def trees(m, X, Y, s=1.0, seed=0):
    X, Y = np.asarray(X, float), np.asarray(Y, float); k = len(X); h = hsh(np.arange(k) * 7.7 + seed)
    H = (5 + 6 * h) * s; R = (2.2 + 2.0 * hsh(np.arange(k) * 3.9 + seed)) * s
    m.bars(np.stack([X, Y, np.zeros(k)], 1), np.stack([X, Y, H * .7], 1), .35 * s, lin('#5a4128'))
    G3 = np.array([lin('#2f5a26'), lin('#3f6e2d'), lin('#284d22')]); col = G3[(h * 31).astype(int) % 3]
    for j, (dz, f_) in enumerate(((.55, 1.0), (.85, .72))):
        a = h * 6.28 + j; T = np.stack([np.cos(a), np.sin(a), 0 * a], 1); N = np.stack([-np.sin(a), np.cos(a), 0 * a], 1)
        m.boxes(np.stack([X, Y, H * dz], 1), T, N, 2 * R * f_, 2 * R * f_ * .9, R * 1.1 * f_, col)
def hips(m, X, Y, W, D, Z, Hr, col):   # atap limas (W >= D)
    hw, hd = W / 2 + .35, D / 2 + .35; r = hw - hd
    A = np.stack([X - hw, Y - hd, Z], 1); B = np.stack([X + hw, Y - hd, Z], 1); C = np.stack([X + hw, Y + hd, Z], 1); E = np.stack([X - hw, Y + hd, Z], 1)
    R1 = np.stack([X - r, Y, Z + Hr], 1); R2 = np.stack([X + r, Y, Z + Hr], 1)
    m.quads(np.concatenate([np.stack([A, B, R2, R1], 1), np.stack([C, E, R1, R2], 1), np.stack([E, A, R1, R1], 1), np.stack([B, C, R2, R2], 1)]), np.tile(col, (4, 1)))
WALLS = np.array([lin(c) for c in ('#ece6d8', '#d9d0bd', '#c8bfab', '#e3d9c2', '#bfb6a6', '#d7c9a7')])
ROOFS = np.array([lin(c) for c in ('#9b4a2b', '#b3603b', '#7c3b25', '#8c5236', '#5e5a55', '#6f6a62')])
def kampung(mw, mr, X, Y, seed=0):
    k = len(X); h = hsh(np.arange(k) * 2.3 + seed); W = 6 + 5 * h; D = W * (.55 + .4 * hsh(np.arange(k) * 6.1 + seed)); H = np.where(h < .82, 3.0, 6.2)
    mw.boxes(np.stack([X, Y, np.zeros(k)], 1), [1, 0, 0], [0, 1, 0], W, D, H, WALLS[(h * 29).astype(int) % 6])
    hips(mr, X, Y, W, D, H, 1.6 + .6 * h, ROOFS[(h * 41).astype(int) % 6])
def clock(name, parent, loc, R):
    piv = empty(name, loc, parent); a = np.linspace(0, 2 * np.pi, 49); parts = [piv]
    mf = Mesh(); mf.quads(np.array([[[0, 0, 0], [R * math.sin(a[i]), 0, R * math.cos(a[i])], [R * math.sin(a[i + 1]), 0, R * math.cos(a[i + 1])], [0, 0, 0]] for i in range(48)]), (1, 1, 1))
    o = mf.obj(name + "Muka", MFACE); o.parent = piv; parts.append(o)
    mk = Mesh()
    for j in range(18):
        th = 2 * np.pi * j / 18; r1 = R * (.78 if j % 3 == 0 else .87)
        mk.bars([[r1 * math.sin(th), -.08, r1 * math.cos(th)]], [[R * .95 * math.sin(th), -.08, R * .95 * math.cos(th)]], R * (.05 if j % 3 == 0 else .03), (.05, .05, .06))
    C = np.stack([R * np.sin(a), np.full(49, -.06), R * np.cos(a)], 1); mk.bars(C[:-1], C[1:], R * .06, (.05, .05, .06))
    o = mk.obj(name + "Tanda", MDARK); o.parent = piv; parts.append(o)
    for mm in (15, 30, 45, 60, 75, 90):
        th = 2 * np.pi * mm / 90; parts.append(txt(f"{name}{mm}", str(mm), R * .17, MDARK, (R * .6 * math.sin(th), -.1, R * .6 * math.cos(th) - R * .07), parent=piv))
    hp = empty(name + "Poros", (0, -.18, 0), piv); parts.append(hp)
    mh = Mesh(); mh.bars([[0, 0, -R * .12]], [[0, 0, R * .8]], R * .07, (1, 1, 1)); mh.box((0, 0, -R * .05), (R * .14, R * .1, R * .1), (1, 1, 1))
    o = mh.obj(name + "Jarum", MHAND); o.parent = hp; parts.append(o)
    return hp, parts
def set_clock(hp, minute): hp.rotation_euler = (0, 2 * math.pi * minute / 90, 0)

# ---------- langit, matahari, kabut (dipakai semua dunia) ----------
WSKY = bpy.data.worlds.new("Langit"); WSKY.use_nodes = True; wn = WSKY.node_tree
BG = next(n for n in wn.nodes if n.type == "BACKGROUND")
SKY = wn.nodes.new("ShaderNodeTexSky")
for t_ in [i.identifier for i in SKY.bl_rna.properties["sky_type"].enum_items]:
    if t_ not in ('PREETHAM', 'HOSEK_WILKIE'): SKY.sky_type = t_; break
for k_, v_ in (("sun_disc", False), ("altitude", 100.0), ("air_density", 1.3), ("dust_density", 2.0)):
    try: setattr(SKY, k_, v_)
    except Exception: pass
wn.links.new(SKY.outputs[0], BG.inputs["Color"]); sc.world = WSKY
SUN = lamp('SUN', "Matahari", (0, 0, 200), None, 4.0); SUN.data.angle = math.radians(1.5)
FILL = lamp('AREA', "Isi", (0, 0, 160), (0, 0, 0), 4e3, (.82, .86, 1.0), size=320, shadow=False)
HZ = haze(.0005, (.85, .88, 1.0), size=(2600, 2600, 170), loc=(0, 0, 70))
HZV = next(n for n in HZ.data.materials[0].node_tree.nodes if n.type == 'PRINCIPLED_VOLUME')
def light(el, az, sun=4.0, scol=(1, .95, .88), skys=.32, fill=4e3, hz=.0005, hcol=(.85, .88, 1.0)):
    e, a = math.radians(el), math.radians(az)
    for k_, v_ in (("sun_elevation", e), ("sun_rotation", a)):
        try: setattr(SKY, k_, v_)
        except Exception: pass
    BG.inputs["Strength"].default_value = skys
    SUN.rotation_euler = (math.pi / 2 - e, 0, a + math.pi / 2); SUN.data.energy = sun; SUN.data.color = scol
    FILL.data.energy = fill; HZV.inputs["Density"].default_value = hz; HZV.inputs["Color"].default_value = (*hcol, 1)

# ======================================================= GBK sore 2002 (ilustrasi)
b0 = set(bpy.data.objects)
A0, B0, NR, DR, HR = 64.0, 48.0, 34, .9, .46
ms = Mesh(); CP, CT, CN = [], [], []
for k in range(NR):
    a_, b_ = A0 + k * DR, B0 + k * DR; per = perim(a_, b_)
    ns = int(per / 2.6); P, T, N = ring(a_ + DR / 2, b_ + DR / 2, ns)
    shd = .64 + .07 * (k % 2); ms.boxes(P, T, N, per / ns + .06, DR, 1.0 + k * HR, (shd * .96, shd * .93, shd * .87))
    nk = int(per / .66); P, T, N = ring(a_ + DR * .55, b_ + DR * .55, nk)
    keep = hsh(np.arange(nk) * 1.37 + k * 91.1) < .8
    CP.append(P[keep] + [0, 0, 1.0 + k * HR]); CT.append(T[keep]); CN.append(-N[keep])
ztop = 1.0 + NR * HR
P, T, N = ring(A0 + NR * DR + .6, B0 + NR * DR + .6, 520); ms.boxes(P, T, N, perim(A0 + NR * DR, B0 + NR * DR) / 520 + .1, 1.2, ztop + 2.6, lin('#b9b2a2'))
ms.obj("TribunGBK", MCON)
CP = np.concatenate(CP); CT = np.concatenate(CT); CN = np.concatenate(CN)
GPUR = np.cos(np.arctan2(CP[:, 1] / B0, CP[:, 0] / A0)) < .45
make_crowd("PenontonGBK", CP, CT, CN, GPUR, 1.0)
# atap cincin
NRF = 420; Pi_, _, _ = ring(A0 + 14, B0 + 14, NRF); Po_, _, _ = ring(A0 + 44, B0 + 44, NRF); zi, zo = 30.0, 32.5
mr = Mesh(); mr.quads(np.stack([Pi_ + [0, 0, zi], np.roll(Pi_, -1, 0) + [0, 0, zi], np.roll(Po_, -1, 0) + [0, 0, zo], Po_ + [0, 0, zo]], 1), lin('#ebe9e3'))
idx = np.arange(0, NRF, 5); mr.bars(Pi_[idx] + [0, 0, zi - .45], Po_[idx] + [0, 0, zo - .45], .7, lin('#b9b6ae'))
mr.bars(Pi_ + [0, 0, zi - .3], np.roll(Pi_, -1, 0) + [0, 0, zi - .3], 1.0, lin('#d4d1c9'))
mr.obj("AtapGBK", MROOF)
mfa = Mesh(); Pf, Tf, Nf = ring(A0 + 41, B0 + 41, NRF); jj = np.arange(0, NRF, 2)
mfa.bars(Pf[jj], Pf[jj] + [0, 0, zo - .2], 1.3, lin('#d6d2c8'))
for zb in (6.0, 12.5, 19.0): mfa.bars(Pf + [0, 0, zb], np.roll(Pf, -1, 0) + [0, 0, zb], .8, lin('#c9c4b8'))
P, T, N = ring(A0 + 39, B0 + 39, 300); mfa.boxes(P, T, N, perim(A0 + 39, B0 + 39) / 300 + .1, .8, ztop + 3, lin('#a8a196'))
mfa.obj("FasadGBK", MCON)
# lintasan atletik + lapangan
mt = Mesh(); Pt, _, _ = ring(A0, B0, 320); mt.quads(np.stack([Pt, np.roll(Pt, -1, 0), np.zeros_like(Pt), np.zeros_like(Pt)], 1) + [0, 0, .005], lin('#8a3f30'))
for j in range(1, 7):
    Pl, _, _ = ring(A0 - 1.25 * j, B0 - 1.25 * j, 320); mt.bars(Pl + [0, 0, .012], np.roll(Pl, -1, 0) + [0, 0, .012], .06, (.9, .88, .84))
pitch(mt); goal_frame(mt, 1, 52.5); goal_frame(mt, -1, 52.5); mt.obj("LapanganGBK", MGRASS)
NET_E = net_f("JaringTimur", 1, 52.5); NET_W = net_f("JaringBarat", -1, 52.5)
# luar: plaza, jalan, pohon, gedung jauh
mg = Mesh(); mg.box((0, 0, -.08), (5000, 5000, .07), lin('#68714f'))
Pz, _, _ = ring(A0 + 70, B0 + 70, 300); mg.quads(np.stack([Pz, np.roll(Pz, -1, 0), np.zeros_like(Pz), np.zeros_like(Pz)], 1) + [0, 0, -.004], lin('#a9a49a'))
mg.box((0, -520, -.02), (18, 720, .03), lin('#38383a')); mg.boxes(np.stack([np.zeros(60), -880 + 12 * np.arange(60), np.full(60, .012)], 1), [1, 0, 0], [0, 1, 0], .25, 4, .01, (.95, .9, .7))
mg.obj("TanahGBK", MCON)
mtr = Mesh(); th_ = np.linspace(0, 2 * np.pi, 160, endpoint=False); rr = 1 + .25 * hsh(np.arange(160))
X = (A0 + 78 + 20 * rr) * np.cos(th_); Y = (B0 + 78 + 20 * rr) * np.sin(th_); ok = ~((np.abs(X) < 16) & (Y < 0))
trees(mtr, X[ok], Y[ok], 1.3)
Yr = np.arange(-860, -150, 22.0); trees(mtr, np.concatenate([np.full(len(Yr), -15), np.full(len(Yr), 15)]), np.concatenate([Yr, Yr + 9]), 1.1, 5)
mtr.obj("PohonGBK", MLEAF)
mtw = Mesh(); k_ = 26; hx = hsh(np.arange(k_) * 1.9)
mtw.boxes(np.stack([-700 + 1400 * hx, 520 + 500 * hsh(np.arange(k_) * 3.7), np.zeros(k_)], 1), [1, 0, 0], [0, 1, 0], 28 + 20 * hx, 28, 50 + 130 * hsh(np.arange(k_) * 5.3),
          np.array([lin('#8e9aa6'), lin('#a7b0b8'), lin('#6f7f8f')])[(hx * 17).astype(int) % 3])
mtw.obj("GedungJauh", mat_attr("Kaca", rough=.3, spec=.8, vary=.15, nscale=.05))
# papan skor + jam (ujung timur, menghadap barat)
BX = A0 + 27; BRDG = empty("PapanGBK", (BX, 0, 0)); BRDG.rotation_euler = (0, 0, -math.pi / 2)
mb = Mesh(); mb.box((0, 0, 17.5), (36, 1.0, 11), (.03, .03, .035)); mb.box((-24, 0, 17.5), (11, 1.0, 11), (.03, .03, .035))
mb.bars([[-24, .3, 6], [-14, .3, 6], [14, .3, 6]], [[-24, .3, 17.5], [-14, .3, 17.5], [14, .3, 17.5]], .7, (.25, .25, .27))
o = mb.obj("PanelGBK", MATT); o.parent = BRDG
txt("TimKiriGBK", "PERSITA", 2.4, MTXT, (-10, -.6, 25.6), parent=BRDG); txt("TimKananGBK", "PETROKIMIA", 2.4, MTXT, (10, -.6, 25.6), parent=BRDG)
SCORE_G = txt("SkorGBK", "0 - 0", 6.0, MGOLDE, (0, -.6, 18.8), parent=BRDG)
GHAND, GCLK = clock("JamGBK", BRDG, (-24, -.6, 23), 4.6)
# alas trofi kosong di tepi lintasan
mpd = Mesh(); mpd.box((0, -41.5, 0), (1.6, 1.6, 1.15), lin('#2a2433')); mpd.box((0, -41.5, 1.15), (1.9, 1.9, .12), GOLD)
mpd.obj("AlasGBK", MATT)
SPOT_G = lamp('SPOT', 'SorotAlasGBK', (0, -41.5, 24), (0, -41.5, 0), 0, (1, .9, .75), size=.3, spot=(math.radians(13), .3))
BALL = ball("Bola", .2, (1, 1, 1), (0, 0, .2))
GBALL = ball("BolaEmas", .24, GOLD, (0, 0, -50)); GBALL.data.materials[0] = MGOLDE
GBL = lamp('POINT', 'CahayaBolaEmas', (0, 0, 0), None, 0, (1, .72, .3), size=.3, shadow=False); GBL.parent = GBALL
players("PemainGBK", 14)
# bus ungu + bendera
BUS = empty("Bus", (0, -520, 0))
mbs = Mesh(); mbs.box((0, 0, .5), (2.5, 11, 2.6), tuple(PURPLE)); mbs.box((0, 0, 1.75), (2.56, 10.2, .85), (.04, .05, .07))
mbs.box((0, 5.46, .9), (2.3, .1, 1.7), (.05, .06, .08)); mbs.box((0, 0, 3.1), (2.3, 10, .12), (.85, .85, .88))
for yy in (-3.6, 3.6):
    for xx in (-1.15, 1.15): mbs.box((xx, yy, 0), (.4, 1.0, 1.0), (.03, .03, .03))
o = mbs.obj("BadanBus", MATT); o.parent = BUS
BUSF = {'p': np.array([0, -520, 0.])}
def busflag_f(m, t):
    p = BUSF['p']
    for j, yy in enumerate((-3.0, .5, 4.0)):
        for sx in (-1, 1):
            b = p + [sx * 1.3, yy, 2.0]; top = b + [sx * .9, 0, 1.1]; m.bars([b], [top], .05, (.8, .8, .8))
            seg = 5; P_ = [top + [sx * .1 * i, -.32 * i, .12 * math.sin(t * 12 + i * 1.3 + j)] for i in range(seg + 1)]
            m.quads(np.array([[P_[i], P_[i + 1], P_[i + 1] - [0, 0, .7], P_[i] - [0, 0, .7]] for i in range(seg)]), tuple(PURL))
dyn("BenderaBus", MATT, busflag_f)
end_world('gbk', b0)

# ======================================================= Tepi Sungai Cisadane (ilustrasi)
b1 = set(bpy.data.objects)
mc = Mesh(); mc.box((0, -300, -.05), (1400, 580, .05), lin('#6f7a45')); mc.box((0, 365, -.05), (1400, 590, .05), lin('#6a7642'))
mc.quads(np.array([[[-700, -10, 0], [700, -10, 0], [700, -2, -1.2], [-700, -2, -1.2]], [[-700, 62, -1.2], [700, 62, -1.2], [700, 70, 0], [-700, 70, 0]]]), lin('#6b5a3e'))
mc.box((0, 30, -1.4), (1400, 68, .1), lin('#3a3226'))
mc.box((0, -39, 0), (64, 46, .03), lin('#a88a5c'))   # lapangan tanah y -62..-16
for sx in (-1, 1):
    mc.bars([[sx * 26, -42, 0], [sx * 26, -36, 0], [sx * 26, -42, 2.1]], [[sx * 26, -42, 2.1], [sx * 26, -36, 2.1], [sx * 26, -36, 2.1]], .14, lin('#c8b46a'))
mc.box((2, -16.5, 0), (2.4, .55, .45), lin('#7a5636'))   # bangku kayu
mc.obj("TanahCisadane", MCON)
WX = np.linspace(-340, 340, 86); WY = np.linspace(-4, 66, 15); WGX, WGY = np.meshgrid(WX, WY)
def water_f(m, t):
    Z = -.55 + .05 * np.sin(WGX * .12 + t * 1.4) + .04 * np.sin(WGY * .3 - t * 1.1 + WGX * .05)
    P = np.stack([WGX, WGY, Z], -1); m.quads(np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2).reshape(-1, 4, 3), lin('#3c5e57'))
dyn("AirCisadane", MWATER, water_f)
mbb = Mesh(); mlf = Mesh()
def bamboo(cx, cy, seed):
    for i in range(11):
        h = hsh(seed * 13.1 + i * 2.7); a = h * 6.28; base = np.array([cx + 1.4 * math.cos(a) * hsh(i + seed), cy + 1.4 * math.sin(a) * hsh(i * 3 + seed), 0])
        top = base + [3.5 * math.cos(a) * (.4 + h), 3.5 * math.sin(a) * (.4 + h), 8 + 5 * hsh(i * 7 + seed)]
        mid = base + (top - base) * .55 + [0, 0, .6]
        mbb.bars([base, mid], [mid, top], .13, lin('#9aa24e') if i % 3 else lin('#7c8a3c'))
        for j in range(4):
            q = base + (top - base) * (.55 + .13 * j); r_ = hsh(i * 11 + j + seed) * 6.28
            mlf.boxes([q], [math.cos(r_), math.sin(r_), 0], [-math.sin(r_), math.cos(r_), 0], 2.4, 1.1, .5, lin('#4f7a2c') if j % 2 else lin('#3d6624'))
for i, x in enumerate(np.arange(-300, 300, 11.0)):
    if not (-40 < x < 40): bamboo(x + 3 * hsh(i), -13 - 2 * hsh(i * 2), i)
for i, x in enumerate(np.arange(-300, 300, 8.0)): bamboo(x + 3 * hsh(i * 5), 74 + 3 * hsh(i * 4), 300 + i)
mbb.obj("Bambu", MWOOD); mlf.obj("DaunBambu", MLEAF)
mtc = Mesh(); rx = np.arange(-300, 300, 9.0); trees(mtc, rx, 92 + 18 * hsh(rx), 1.2, 7); trees(mtc, rx[::2], -80 - 30 * hsh(rx[::2] * 3), 1.1, 9); mtc.obj("PohonCisadane", MLEAF)
mkw, mkr = Mesh(), Mesh(); gx_, gy_ = np.meshgrid(np.arange(-170, 170, 12.0), np.arange(-95, -260, -12.0)); gx_, gy_ = gx_.ravel(), gy_.ravel()
okk = hsh(gx_ * .7 + gy_ * 1.3) < .72; kampung(mkw, mkr, gx_[okk] + 2 * hsh(gx_[okk]), gy_[okk], 3); mkw.obj("RumahCisadane", MCON); mkr.obj("GentengCisadane", MROOF)
# dermaga + papan tanggal
md = Mesh(); md.boxes(np.stack([np.full(10, 24.0), -12 + 2.2 * np.arange(10), np.full(10, .35)], 1), [1, 0, 0], [0, 1, 0], 3.0, 2.0, .18, lin('#8a6a46'))
md.bars([[22.6, y_, -1.3] for y_ in (-12, -6, 0, 6.5)] + [[25.4, y_, -1.3] for y_ in (-12, -6, 0, 6.5)], [[22.6, y_, .4] for y_ in (-12, -6, 0, 6.5)] + [[25.4, y_, .4] for y_ in (-12, -6, 0, 6.5)], .22, lin('#5a4128'))
md.bars([[24, 8.2, -1.3]], [[24, 8.2, 3.6]], .32, lin('#5a4128')); md.obj("Dermaga", MWOOD)
SIGN = empty("PapanTanggal", (24, 7.7, 2.6)); SIGN.rotation_euler = (0, 0, math.atan2(-10, -8.5))
ms_ = Mesh(); ms_.box((0, 0, -.55), (2.6, .14, 1.1), lin('#b08a5a')); o = ms_.obj("PapanKayu", MWOOD); o.parent = SIGN
txt("Tanggal1940", "19 APRIL 1940", .42, MCARVE, (0, -.09, 0), parent=SIGN, font=FSERIF, extrude=.02)
# perahu
BOATS = []
for i, (x0, y0) in enumerate(((-40, 30), (60, 46))):
    e = empty(f"Perahu{i}", (x0, y0, -.5)); mbo = Mesh(); mbo.box((0, 0, 0), (6.5, 1.1, .45), lin('#6e4a2c')); mbo.box((3.0, 0, .2), (.9, .8, .5), lin('#6e4a2c')); mbo.box((-3.0, 0, .2), (.9, .8, .5), lin('#6e4a2c'))
    person(mbo, (.8, 0, .1), 0, shirt=lin('#d8cbb0'), shorts=lin('#3a3226'), h=1.5); mbo.bars([[1.2, .5, 1.2]], [[2.6, 1.3, -.3]], .07, lin('#5a4128'))
    o = mbo.obj(f"BadanPerahu{i}", MWOOD); o.parent = e; BOATS.append(e)
GETEK = empty("Getek", (-8, 50, -.5)); mgk = Mesh(); mgk.boxes(np.stack([np.linspace(-2.5, 2.5, 9), np.zeros(9), np.zeros(9)], 1), [0, 1, 0], [1, 0, 0], 7, .5, .3, lin('#b9a263'))
mgk.bars([[-2.4, -3, .3], [2.4, -3, .3], [-2.4, 3, .3], [2.4, 3, .3]], [[-2.4, -3, 2.6], [2.4, -3, 2.6], [-2.4, 3, 2.6], [2.4, 3, 2.6]], .12, lin('#5a4128'))
mgk.box((0, 0, 2.6), (5.2, 6.4, .15), lin('#6b5e4a')); person(mgk, (0, -1, .3), 0, shirt=lin('#e8e2d2'), h=1.6); o = mgk.obj("BadanGetek", MWOOD); o.parent = GETEK
# anak-anak + bola + surat bercap
players("Anak", 8); BALLC = ball("BolaKampung", .14, lin('#6b4a2a'), (0, -38, .14))
LET = empty("Surat", (8, -25, 9)); mlt = Mesh(); mlt.box((0, 0, 0), (.62, .015, .82), (1, 1, 1)); o = mlt.obj("Kertas", MPAPER); o.parent = LET
txt("CapPSSI", "PSSI", .16, MINK, (.1, -.02, .3), (math.pi / 2, 0, .18), parent=LET, extrude=.003); txt("Cap1953", "1953", .12, MINK, (.1, -.02, .14), (math.pi / 2, 0, .18), parent=LET, extrude=.003)
mst_ = Mesh(); a = np.linspace(0, 2 * np.pi, 25); C = np.stack([.1 + .16 * np.cos(a), np.full(25, -.02), .24 + .16 * np.sin(a)], 1); mst_.bars(C[:-1], C[1:], .018, (1, 1, 1))
for j in range(6): mst_.bars([[-.24, -.02, .62 - .07 * j]], [[.0 if j % 2 else .2, -.02, .62 - .07 * j]], .012, (.25, .22, .2))
o = mst_.obj("CapLingkar", MINK); o.parent = LET
# jemuran jersey (merah putih -> ungu)
mj = Mesh(); mj.bars([[-15, -14, 0], [15, -14, 0], [-15, -14, 2.35]], [[-15, -14, 2.5], [15, -14, 2.5], [15, -14, 2.35]], .1, lin('#6e5236')); mj.obj("TiangJemuran", MWOOD)
JX = np.linspace(-12, 12, 7); JS = {'u': 0.0}; J0 = [lin('#C8102E') if i % 2 == 0 else lin('#F2EFE8') for i in range(7)]
def jersey_f(m, t):
    u = JS['u']
    for i, x in enumerate(JX):
        ph = .28 * math.sin(t * 2.6 + i * .9) + .16 * math.sin(t * 4.1 + i * 1.7) + .22
        dv = np.array([0, math.sin(ph), -math.cos(ph)]); nv = np.array([0, math.cos(ph), math.sin(ph)]); xv = np.array([1., 0, 0])
        k = eio(ramp(u, .2 + .08 * i, .38 + .08 * i)); col = tuple(np.array(J0[i]) * (1 - k) + PURPLE * k)
        top = np.array([x, -14, 2.33]); obox(m, top, xv, nv, dv, .9, .06, .95, col)
        for s in (-1, 1):
            sd = nrm(s * xv + 1.3 * dv); ax = nrm(np.cross(nv, sd)); obox(m, top + xv * s * .42 + dv * .03, ax, nv, sd, .3, .05, .5, col)
        obox(m, top + [-.12, 0, -.02], xv, nv, Z3, .05, .08, .14, (.75, .62, .4)); obox(m, top + [.12, 0, -.02], xv, nv, Z3, .05, .08, .14, (.75, .62, .4))
dyn("Jemuran", MBAJU, jersey_f)
# legenda: siluet pendekar & buaya (wayang bayangan)
def ngon(name, pts, mat, th=.12):
    V = [(x, -th / 2, z) for x, z in pts] + [(x, th / 2, z) for x, z in pts]; n = len(pts)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], [list(range(n)), list(range(2 * n - 1, n - 1, -1))]); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat); return o
PEND = empty("Pendekar", (-8, 40, -.5)); o = ngon("SiluetPendekar", [(x * 2.3, z * 2.3) for x, z in [(-.6, 0), (-.25, 0), (0, 1.1), (.2, 0), (.6, 0), (.35, 1.5), (.42, 2.55), (.5, 2.85), (.28, 3.05), (.3, 3.45), (.05, 3.75), (-.28, 3.62), (-.32, 3.12), (-.48, 2.95), (-.68, 2.25), (-.52, 2.15), (-.4, 2.55), (-.35, 1.5)]], MSIL); o.parent = PEND
ARM = empty("LenganPendekar", (1.0, 0, 6.3), PEND); o = ngon("SiluetGolok", [(0, -.12), (2.6, -.05), (3.6, .35), (2.6, .2), (0, .12)], MSIL); o.parent = ARM
CROC = empty("Buaya", (8, 44, -.5)); o = ngon("SiluetBuaya", [(-1.2, 1.25), (.2, .55), (1.5, .75), (3.2, 1.15), (5, 1.45), (7, 1.55), (9, 1.3), (11, .95), (13, .5), (15, .12), (13, .05), (11, .1), (8, -.3), (2, -.3), (.3, .2), (-1.0, .35)], MSIL); o.parent = CROC
PUP = [PEND, CROC] + [o for o in bpy.data.objects if o.name.startswith("Siluet")]
end_world('cis', b1)

# ======================================================= Tangga kasta (ilustrasi)
b2 = set(bpy.data.objects)
SY, SZ, TOPZ = 12.0, 4.0, 16.0
mst = Mesh(); mtm = Mesh(); LAB = ('KASTA TERTINGGI', 'KASTA KEDUA', 'KASTA KETIGA', 'KASTA KEEMPAT', '')
MLAB = []
for i in range(5):
    y1, y0, z = -SY * i, -SY * (i + 1), TOPZ - SZ * i
    mst.box((0, (y0 + y1) / 2, -40), (46, SY, z + 40), lin('#ddd7ca') if i % 2 == 0 else lin('#d2ccbe'))
    mtm.bars([[-23, y0, z + .05]], [[23, y0, z + .05]], .35, GOLD)
    if LAB[i]:
        mst.box((0, y1 - 1.2, z), (17, .5, 3.0), lin('#2a2433')); m_ = mat_emit(f"Label{i}", lin('#f4efe6'), .5); MLAB.append(m_)
        txt(f"Label{i}", LAB[i], 1.5, m_, (0, y1 - 1.5, z + 1.55))
mst.obj("Tangga", MSTONE); mtm.obj("LisTangga", MTRIM)
mpl = Mesh(); MPL = {}
for yr, x in (('2009', -12), ('2014', 12)):
    mpl.box((x, -SY - .15, TOPZ - 3.4), (5.2, .3, 2.6), lin('#2a2433')); MPL[yr] = mat_emit(f"Plat{yr}", lin('#B07CFF'), .3)
    txt(f"Plat{yr}", yr, 1.7, MPL[yr], (x, -SY - .34, TOPZ - 2.1))
mpl.obj("PlatTahun", MATT)
mcl = Mesh(); k_ = 60; hx = hsh(np.arange(k_) * 2.9)
mcl.boxes(np.stack([-400 + 800 * hx, -500 + 700 * hsh(np.arange(k_) * 4.3), -60 + 40 * hsh(np.arange(k_) * 6.1)], 1), [1, 0, 0], [0, 1, 0], 30 + 50 * hx, 20 + 30 * hx, 8 + 10 * hx, (1, 1, 1))
mcl.obj("Awan", mat_attr("AwanM", rough=1.0, vary=.15, nscale=.05))
TBALL = ball("BolaUngu", .9, tuple(PURPLE), (-12, -5, TOPZ + .9))
end_world('tangga', b2)

# ======================================================= Stadion final 2019 bergaya Bali (ilustrasi)
b3 = set(bpy.data.objects)
mgi = Mesh(); mgi.box((0, 0, -.08), (3000, 3000, .07), lin('#5f7048')); pitch(mgi, 100, 64, 16); goal_frame(mgi, 1, 50); goal_frame(mgi, -1, 50); mgi.obj("LapanganGia", MGRASS)
msg = Mesh(); GP, GT, GN = [], [], []
for s in (-1, 1):
    for k in range(16):
        y, z = s * (38 + k * .85), .6 + k * .45
        msg.boxes(np.stack([np.arange(-48, 48, 4.0) + 2, np.full(24, y), np.zeros(24)], 1), [1, 0, 0], [0, 1, 0], 4.05, .86, z, lin('#c9c2b2') if k % 2 else lin('#bdb6a6'))
        xs = np.arange(-47, 47, .7); keep = hsh(xs * 3.1 + k * 7 + s) < .78
        GP.append(np.stack([xs[keep], np.full(keep.sum(), y), np.full(keep.sum(), z)], 1)); GT.append(np.tile([1., 0, 0], (keep.sum(), 1))); GN.append(np.tile([0, -s * 1., 0], (keep.sum(), 1)))
msg.quads(np.array([[[-50, 40, 13.5], [50, 40, 13.5], [50, 54, 15.5], [-50, 54, 15.5]]]), lin('#8c3a26'))
msg.bars([[x, 40.5, 0] for x in range(-48, 49, 8)], [[x, 40.5, 13.5] for x in range(-48, 49, 8)], .5, lin('#e8e2d4'))
msg.obj("TribunGia", MCON)
GP = np.concatenate(GP); make_crowd("PenontonGia", GP, np.concatenate(GT), np.concatenate(GN), hsh(np.arange(len(GP)) * 1.7) < .35, 3.0)
mcb = Mesh()
for s in (-1, 1):
    for l in range(8):
        wl, dl = 7.2 - .7 * l, 4.2 - .3 * l; z = l * 1.8
        mcb.box((-64, s * (1.6 + wl / 2), z), (dl, wl, 1.8), lin('#9a4b2e') if l % 2 == 0 else lin('#6b6a66'))
    mcb.box((-64, s * 2.4, 14.4), (1.2, 1.6, 2.4), lin('#6b6a66'))
    mcb.box((-64, s * 28, 0), (1.2, 46, 3.2), lin('#9a4b2e'))
mcb.obj("CandiBentar", MSTONE)
mpm = Mesh()
for i, (px, py) in enumerate([(-70, -14), (-70, 14), (-58, -30), (-58, 30), (66, -26), (66, 26), (20, -70), (-20, -70), (0, 72), (40, 70)]):
    lean = np.array([math.cos(i * 1.7), math.sin(i * 1.7), 0]) * .25; P_ = [np.array([px, py, 0.])]
    for j in range(6): P_.append(P_[-1] + lean + [0, 0, 2.2])
    mpm.bars(P_[:-1], P_[1:], .5, lin('#7a6248')); top = P_[-1]
    for f_ in range(9):
        a = f_ * 2 * math.pi / 9 + i; d = np.array([math.cos(a), math.sin(a), 0])
        mpm.bars([top, top + d * 2.5 + [0, 0, .5]], [top + d * 2.5 + [0, 0, .5], top + d * 4.6 - [0, 0, 1.4]], .35, lin('#3e6b28'))
trees(mpm, np.arange(-300, 300, 14.0), 100 + 20 * hsh(np.arange(-300, 300, 14.0)), 1.2, 11)
mpm.obj("PalemGia", MLEAF)
SBG = empty("PapanGia", (64, 0, 0)); SBG.rotation_euler = (0, 0, -math.pi / 2)
mbg = Mesh(); mbg.box((0, 0, 7), (22, 1.0, 8.5), (.03, .03, .035)); mbg.box((15, 0, 7), (7.4, 1.0, 8.5), (.03, .03, .035))
mbg.bars([[-8, .3, 0], [8, .3, 0], [15, .3, 0]], [[-8, .3, 7], [8, .3, 7], [15, .3, 7]], .6, (.25, .25, .27)); o = mbg.obj("PanelGia", MATT); o.parent = SBG
txt("JudulGia", "FINAL LIGA 2 · 2019", .9, MTXT, (0, -.6, 14.3), parent=SBG); txt("TimKiriGia", "PERSITA", 1.9, MTXT, (-6, -.6, 12.0), parent=SBG); txt("TimKananGia", "PERSIK", 1.9, MTXT, (6, -.6, 12.0), parent=SBG)
SCORE_B = txt("SkorGia", "", 3.8, MGOLDE, (0, -.6, 7.8), parent=SBG)
BHAND, BCLK = clock("JamGia", SBG, (15, -.6, 11.25), 3.3)
players("PemainGia", 10)
end_world('gia', b3)

# ======================================================= Stadion Kelapa Dua hari ini (ilustrasi; acuan foto Indomilk Arena 2023)
b4 = set(bpy.data.objects)
mk_ = Mesh(); mk_.box((0, 0, -.08), (4000, 4000, .07), lin('#66704f')); pitch(mk_); goal_frame(mk_, 1, 52.5); goal_frame(mk_, -1, 52.5)
mk_.box((0, 0, -.006), (118, 82, .02), lin('#9b4232'))
mk_.obj("LapanganKD", MGRASS)
msk = Mesh(); mse = Mesh(); KP, KT, KN, KPR = [], [], [], []
for k in range(22):
    y, z = -(41 + k * .85), .8 + k * .45
    msk.boxes(np.stack([np.arange(-56, 56, 4.0) + 2, np.full(28, y), np.zeros(28)], 1), [1, 0, 0], [0, 1, 0], 4.05, .86, z, lin('#c8c2b6') if k % 2 else lin('#bcb5a8'))
    xs = np.arange(-55.5, 55.5, .55)
    xs = xs[~(((xs + 56) % 14) < 1.1) & ~((np.abs(xs) < 2.3) & (k < 7))]   # tangga beige + terowongan tengah (foto Indomilk)
    sc_ = np.where((hsh(xs * 1.1 + k) < .5)[:, None], np.array(lin('#5f9fdc')), np.array(lin('#6eaee6')))
    mse.boxes(np.stack([xs, np.full(len(xs), y + .1), np.full(len(xs), z)], 1), [1, 0, 0], [0, 1, 0], .42, .4, .38, sc_)
    keep = hsh(xs * 2.7 + k * 3) < .42
    KP.append(np.stack([xs[keep], np.full(keep.sum(), y + .1), np.full(keep.sum(), z + .3)], 1)); KT.append(np.tile([1., 0, 0], (keep.sum(), 1))); KN.append(np.tile([0, 1., 0], (keep.sum(), 1)))
for (cx, cy, w, d, nrow, ax) in ((0, 41, 112, 1, 12, 'y'), (61, 0, 1, 70, 9, 'x'), (-61, 0, 1, 70, 9, 'x')):
    for k in range(nrow):
        if ax == 'y': c = np.stack([np.arange(-56, 56, 4.0) + 2, np.full(28, cy + k * .85), np.zeros(28)], 1); msk.boxes(c, [1, 0, 0], [0, 1, 0], 4.05, .86, .6 + k * .45, lin('#c8c2b6'))
        else: s = np.sign(cx); yy = np.arange(-34, 34, 4.0) + 2; c = np.stack([np.full(len(yy), cx + s * k * .85), yy, np.zeros(len(yy))], 1); msk.boxes(c, [0, 1, 0], [1, 0, 0], 4.05, .86, .6 + k * .45, lin('#c8c2b6'))
msk.obj("TribunKD", MCON); mse.obj("KursiKD", mat_attr("Plastik", rough=.36, coat=.2))
make_crowd("PenontonKD", np.concatenate(KP), np.concatenate(KT), np.concatenate(KN), np.ones(sum(len(p) for p in KP), bool), 5.0)
# tribun utama ala Indomilk Arena: terowongan tengah, pagar depan putih, dinding belakang
msk.box((0, -43.2, 1.6), (3.8, 4.6, 3.2), lin('#1b1916')); msk.box((0, -40.9, 3.35), (5.0, .5, .5), lin('#e2d9c4'))
msk.box((0, -40.45, .6), (112, .3, 1.2), lin('#ebe8e1')); msk.box((0, -40.3, 1.05), (112, .05, .14), lin('#5b2d8c'))
msk.box((0, -61.4, 5.5), (114, .4, 11), lin('#8c8a86'))
XA = 62.
def arch(x): return 12 + 13 * (1 - (np.asarray(x, float) / XA) ** 2)   # satu lengkung besar, tinggi di tengah, turun di ujung
# atap: membran bergelombang (19 alur) di atas satu lengkung, sedikit menurun ke depan
mar = Mesh(); NXA, NYA = 266, 6; ax_ = np.linspace(-XA, XA, NXA + 1); ay_ = np.linspace(-62, -34, NYA + 1)
AX, AY = np.meshgrid(ax_, ay_, indexing='ij')
AZ = arch(AX) + 1.1 * np.abs(np.sin(np.pi * 19 * (AX + XA) / (2 * XA))) - 2.0 * ((AY + 62) / 28) ** 2
P_ = np.stack([AX, AY, AZ], -1)
mar.quads(np.stack([P_[:-1, :-1], P_[1:, :-1], P_[1:, 1:], P_[:-1, 1:]], 1).reshape(-1, 4, 3), lin('#4d3648'))
mar.obj("AtapLengkung", mat_attr("AtapMembran", rough=.55, metal=.25))
# rangka baja ruang di bawah membran
mtr = Mesh(); tx = np.linspace(-XA, XA, 39); zl = arch(tx) - 3.2; zt = arch(tx) - 1.9
for yb in (-35., -61.):
    lo = np.stack([tx, np.full(39, yb), zl], 1); mtr.bars(lo[:-1], lo[1:], .28, lin('#2a2d33'))
    hi = np.stack([tx, np.full(39, yb + .6), zt + (0 if yb > -40 else 2.0)], 1); mtr.bars(hi[:-1], hi[1:], .24, lin('#2a2d33'))
    mtr.bars(lo[:-1], hi[1:], .16, lin('#2a2d33')); mtr.bars(lo[1:], hi[:-1], .16, lin('#2a2d33'))
mtr.bars(np.stack([tx, np.full(39, -35.), zl], 1), np.stack([tx, np.full(39, -61.), zl], 1), .2, lin('#2a2d33'))
mtr.obj("RangkaAtap", mat_attr("Baja", rough=.4, metal=.75))
# pilar ungu bergaris putih di belakang tribun (10 buah) + gantri kamera tengah
mpi = Mesh()
for xp in np.linspace(-54, 54, 10):
    hp = float(arch(xp)) - .3; mpi.box((xp, -60.4, hp / 2), (2.3, 1.7, hp), lin('#6a3aa8'))
    for s in (-1, 1): mpi.box((xp + s * 1.2, -60.4, hp / 2), (.22, 1.75, hp), lin('#eceae6'))
mpi.box((0, -59.6, 12.2), (9, 2.6, 2.2), lin('#d9d6cf')); mpi.box((0, -58.4, 13.4), (9, .1, .9), lin('#3a3a3c'))
mpi.obj("PilarUngu", mat_attr("BetonCat", rough=.7))
# lampu sorot di bibir rangka depan + list LED ungu di bibir atap
mled = Mesh(); fe = np.stack([tx, np.full(39, -34.3), arch(tx) - 1.9], 1); mled.bars(fe[:-1], fe[1:], .35, (1, 1, 1))
MLED = mat_emit("LedUngu", lin('#9B5CFF'), .2); mled.obj("LedAtap", MLED)
mfl = Mesh(); MFL = mat_emit("LampuMenara", (1, .97, .9), .3)
mfh = Mesh()
for xl in np.arange(-54, 55, 6.0): mfh.box((xl, -35.6, float(arch(xl)) - 3.8), (1.6, .6, .8), (1, 1, 1))
# dugout transparan + papan LED hitam keliling lapangan
mdg = Mesh()
for xd in (-13, 13):
    mdg.box((xd, -37.8, 2.3), (7, 2.4, .12), (1, 1, 1)); mdg.box((xd, -38.9, 1.2), (7, .12, 2.3), (1, 1, 1))
    for s in (-1, 1): mdg.box((xd + s * 3.5, -37.8, 1.2), (.1, 2.4, 2.3), (1, 1, 1))
mdg.obj("Dugout", mat_attr("Akrilik", rough=.15))
mds = Mesh()
for xd in (-13, 13): mds.boxes(np.stack([np.linspace(xd - 3, xd + 3, 10), np.full(10, -38.4), np.zeros(10)], 1), [1, 0, 0], [0, 1, 0], .5, .5, .9, lin('#3e6fb8'))
mds.obj("KursiDugout", mat_attr("PlastikDugout", rough=.4))
mlb = Mesh(); mlb.box((0, 36.8, .5), (100, .3, 1.0), (1, 1, 1))
for s in (-1, 1): mlb.box((s * 56.5, 0, .5), (.3, 60, 1.0), (1, 1, 1))
mlb.obj("PapanLED", mat_emit("LedPapan", (.05, .07, .16), 1.2))
for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)): mfl.bars([[sx * 66, sy * 50, 0]], [[sx * 66, sy * 50, 34]], .9, (.6, .6, .62))
mfl.obj("MenaraKD", MATT)
for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)): mfh.box((sx * 66, sy * 50, 34), (5, 1.2, 3), (1, 1, 1))
mfh.obj("KepalaLampuKD", MFL)
# layar klasemen (ujung timur, menghadap barat)
SCR = empty("LayarKD", (68, 0, 0)); SCR.rotation_euler = (0, 0, -math.pi / 2)
msc = Mesh(); msc.box((0, 0, 4.5), (28, 1.2, 17.5), (.02, .02, .025)); msc.bars([[-10, .4, 0], [10, .4, 0]], [[-10, .4, 4.5], [10, .4, 4.5]], .9, (.25, .25, .27))
o = msc.obj("RangkaLayar", MATT); o.parent = SCR
HDR_K = txt("JudulKlasemen", "KLASEMEN AKHIR 2025/26", 1.25, MTXT, (0, -.7, 20.2), parent=SCR)
ROWS_KD = [(8, 'BALI UNITED', '51'), (9, 'AREMA', '48'), (10, 'PERSITA', '45'), (11, 'PSIM', '45'), (12, 'PERSIK', '39')]
ROWK = {}; ROWOBJ = [HDR_K]
for i, (rk, nm, pt) in enumerate(ROWS_KD):
    rw = empty(f"Baris{rk}", (0, -.7, 17.2 - 2.75 * i), SCR); mrw = Mesh(); mrw.box((0, .02, -1.1), (26, .1, 2.3), (1, 1, 1))
    o = mrw.obj(f"PanelBaris{rk}", MPUR_E if nm == 'PERSITA' else mat_emit(f"PanelGelap{rk}", (.06, .06, .08), 1.0)); o.parent = rw
    t1 = txt(f"Rank{rk}", str(rk), 1.35, MTXT, (-11.6, -.1, -.45), parent=rw); t2 = txt(f"Nama{rk}", nm, 1.35, MTXT, (-9.6, -.1, -.45), align='LEFT', parent=rw)
    t3 = txt(f"Poin{rk}", pt, 1.35, MGOLDE if nm != 'PERSITA' else MTXT, (11.6, -.1, -.45), align='RIGHT', parent=rw)
    ROWK[nm] = (rw, t3); ROWOBJ += [rw, o, t1, t2, t3]
# klasemen musim berjalan 2026/27 per 18 Des 2026 (Template Super League 2026–27, mengutip I.League)
ROWS_NOW = [(1, 'DEWA UNITED', '33'), (2, 'PERSIJA', '32'), (3, 'PERSITA', '31'), (4, 'BALI UNITED', '26'), (5, 'PERSIB', '25')]
ROWN = {}; ROWNOBJ = []
for i, (rk, nm, pt) in enumerate(ROWS_NOW):
    rw = empty(f"BarisNow{rk}", (0, -.7, 17.2 - 2.75 * i), SCR); mrw = Mesh(); mrw.box((0, .02, -1.1), (26, .1, 2.3), (1, 1, 1))
    mp = mat_emit(f"PanelNow{rk}", lin('#9B5CFF') if nm == 'PERSITA' else (.06, .06, .08), 4 if nm == 'PERSITA' else 1.0)
    o = mrw.obj(f"PanelNow{rk}", mp); o.parent = rw
    t1 = txt(f"RankNow{rk}", str(rk), 1.35, MTXT, (-11.6, -.1, -.45), parent=rw); t2 = txt(f"NamaNow{rk}", nm, 1.35, MTXT, (-9.6, -.1, -.45), align='LEFT', parent=rw)
    t3 = txt(f"PoinNow{rk}", pt, 1.35, MGOLDE if nm != 'PERSITA' else MTXT, (11.6, -.1, -.45), align='RIGHT', parent=rw)
    ROWN[nm] = (rw, t3, mp); ROWNOBJ += [rw, o, t1, t2, t3]
def reset_rows():
    for i, (rk, nm, pt) in enumerate(ROWS_NOW):
        rw, tp, mp = ROWN[nm]; rw.location = (0, -.7, 17.2 - 2.75 * i); rw.scale = (1, 1, 1); tp.data.body = pt
        set_emit(mp, lin('#9B5CFF') if nm == 'PERSITA' else (.06, .06, .08), 4 if nm == 'PERSITA' else 1.0)
    rw, tp = ROWK['PERSITA']; rw.location.x = 0; rw.scale = (1, 1, 1); tp.data.body = '45'
KHAND, KCLK = clock("JamKD", SCR, (0, -.75, 12.5), 6.2)
# alas trofi kosong + dua plakat final + debu
mpk = Mesh(); mpk.box((0, 0, 0), (1.5, 1.5, 1.3), lin('#2a2433')); mpk.box((0, 0, 1.3), (1.8, 1.8, .12), GOLD)
for x, yr in ((-4.2, '2002'), (4.2, '2019')): mpk.bars([[x, 1.4, 0]], [[x, 1.4, 1.9]], .12, (.2, .2, .22)); mpk.box((x, 1.5, 1.4), (2.4, .12, 1.4), lin('#1d1824'))
mpk.obj("AlasKD", MATT)
for x, yr, sk in ((-4.2, '2002', '1 – 2'), (4.2, '2019', '2 – 3')):   # plakat menghadap utara: tribun utama jadi latar
    txt(f"Plakat{yr}", yr, .55, MPUR_E, (x, 1.58, 2.25), rot=frot(0, 1), extrude=.01); txt(f"PlakatSkor{yr}", sk, .32, MTXT, (x, 1.58, 1.72), rot=frot(0, 1), extrude=.01)
SPOT_K = lamp('SPOT', 'SorotAlasKD', (0, 0, 30), (0, 0, 0), 0, (1, .92, .8), size=.4, spot=(math.radians(10), .3))
DUST = {'on': 0.}
DPH = hsh(np.arange(160) * 2.1) * 6.28; DR0 = 1.6 * np.sqrt(hsh(np.arange(160) * 4.7)); DZ = 6 * hsh(np.arange(160) * 8.3)
def dust_f(m, t):
    a = DPH + t * .15; z = (DZ + t * .25) % 6
    m.boxes(np.stack([DR0 * np.cos(a), DR0 * np.sin(a), z * DUST['on'] + 1.5 - 200 * (1 - DUST['on'])], 1), [1, 0, 0], [0, 1, 0], .03, .03, .03, (1, .95, .85))
dyn("DebuKD", mat_emit("DebuNyala", (1, .95, .85), 3), dust_f)
# lingkungan: kampung, pohon, jalan, Sungai Cisadane di utara
mkw, mkr = Mesh(), Mesh(); gx_, gy_ = np.meshgrid(np.arange(-900, 900, 13.0), np.arange(-900, 900, 13.0)); gx_, gy_ = gx_.ravel(), gy_.ravel()
okk = ((gx_ / 150) ** 2 + (gy_ / 120) ** 2 > 1) & ~((gy_ > 270) & (gy_ < 350)) & (hsh(gx_ * .37 + gy_ * 1.91) < .62) & (np.abs(gx_ % 117) > 9) & (np.abs(gy_ % 143) > 9)
kampung(mkw, mkr, gx_[okk], gy_[okk], 6); mkw.obj("RumahKD", MCON); mkr.obj("GentengKD", MROOF)
mtk = Mesh(); tx_, ty_ = gx_[~okk & ((gx_ / 150) ** 2 + (gy_ / 120) ** 2 > 1.1) & (hsh(gx_ * 2.1 + gy_) < .3)], gy_[~okk & ((gx_ / 150) ** 2 + (gy_ / 120) ** 2 > 1.1) & (hsh(gx_ * 2.1 + gy_) < .3)]
trees(mtk, tx_, ty_, 1.0, 13); mtk.obj("PohonKD", MLEAF)
mrv = Mesh(); mrv.box((0, 310, -.3), (4000, 64, .25), (1, 1, 1)); mrv.obj("SungaiKD", MWATER)
mrd = Mesh(); mrd.box((0, -130, -.03), (2400, 14, .04), lin('#3a3a3c')); mrd.box((-160, 0, -.03), (14, 2400, .04), lin('#3a3a3c')); mrd.obj("JalanKD", MATT)
end_world('kd', b4)

# ======================================================= shot
WORDS = [7, 11, 7, 8, 11, 10, 9, 9, 9, 7, 6, 10, 6, 12, 8, 9, 10, 6, 9]
SHOTS = [(f"s{i + 1:02d}", round(max(2.6, w / 2.5) + .7, 2)) for i, w in enumerate(WORDS)]
def gbk(t, minute=1, score='0 - 0', el=16, stand=0., cp=0., cn=0., wave=0., wph=0., spot=0.):
    show('gbk'); light(el, 200, sun=4.4 * c01(el / 10), scol=(1, .8, .58), skys=.3, fill=2.5e3, hz=.0006, hcol=(1, .86, .7))
    set_clock(GHAND, minute); SCORE_G.data.body = score; SPOT_G.data.energy = spot
    set_crowd("PenontonGBK", t, stand=stand, cp=cp, cn=cn, wave=wave, wph=wph)
    GBALL.location = (0, 0, -50); GBL.data.energy = 0; NET_E['b'] = NET_W['b'] = 0
def pl(name, L, t): PLS[name] = L; upd(name, t)
def _old01(u, t):   # hook lama (gol menit 1), tidak dipakai
    g = u > .62; gbk(t, 1, '1 - 0' if g else '0 - 0', stand=.6 * g, cp=1.0 * g)
    k = ramp(u, .44, .62); BALL.location = lerp((40, -8, .2), (53.2, 1.5, 1.3), eout(k)) if u < .62 else (53.6, 1.5, max(.2, 1.3 - 3 * (u - .62)))
    NET_E['b'] = math.sin(math.pi * ramp(u, .6, .82)); upd("JaringTimur", t)
    pl("PemainGBK", squad(t, over={0: ((36 + 4 * eio(ramp(u, .2, .45)), -9, 0), .3, .7 * math.sin(t * 10), .3 * math.sin(math.pi * ramp(u, .62, .9)), .9 * g, *KIT_P, 1.75), 13: ((51, -.5 + 2.5 * eio(ramp(u, .45, .6)), 0), math.pi, 0, 0, 0, (1, .55, .1), (.1, .1, .1), 1.8)}), t)
    k = eio(u); return lerp((-60, -330, 210), (28, -26, 7), k), lerp((0, 0, 0), (52, 0, 4), k), 24 + 6 * k
def _old02(u, t):   # hook lama (jam ke 93), tidak dipakai
    m_ = 1 + 92 * eio(ramp(u, .05, .55)); gbk(t, m_, '1 - 1' if u < .62 else '1 - 2', stand=.4, cp=.3 * (u < .6))
    k = ramp(u, .6, .82); GBALL.location = lerp((84, 6, 18), (84, 36, 27), k) if 0 < k < 1 else (0, 0, -50); GBL.data.energy = 3e3 * (0 < k < 1)
    hit = math.exp(-max(0, u - .6) * 8) * (u > .6)
    loc = np.array(lerp((74, 18.5, 22.5), (77.5, 20.5, 23), eio(u))) + shake(t, .02 + .05 * ramp(u, .05, .55) + .25 * hit)
    return tuple(loc), (89.4, 22, 23), 55
def _old03(u, t):   # hook lama (bola emas), tidak dipakai
    gbk(t, 93, '1 - 2', el=9 - 5 * eio(u), stand=.2, spot=1.2e5 * eio(ramp(u, .3, .7)))
    GBALL.location = (-53.7, .8, .3 + .03 * math.sin(t * 3)); GBALL.rotation_euler = (0, 0, t * .8); GBL.data.energy = 900
    NET_W['b'] = .55; upd("JaringBarat", t); pl("PemainGBK", squad(t, seed=4, kneel=(0, 1, 2, 3)), t)
    k = eio(u); return lerp((-50.5, -1.6, .55), (-9, -34, 3.2), k), lerp((-53.7, .8, .35), (0, -41.5, 1.1), eio(ramp(u, 0, .6))), 34 - 6 * k
def cis(t, el, az, sun, scol, skys, fill, hz, hcol, puppets=False):
    show('cis'); light(el, az, sun, scol, skys, fill, hz, hcol); upd("AirCisadane", t); hide(PUP, not puppets)
    BOATS[0].location = (-40 + 2.0 * t, 30, -.5 + .04 * math.sin(t * 2)); BOATS[1].location = (60 - 1.5 * t, 46, -.5 + .04 * math.sin(t * 1.7 + 1))
    GETEK.location = (-8, 50 - 1.2 * t, -.5); LET.location = (0, 0, -50)
    pl("Anak", [((-10 + 9 * math.sin(t * .9 + i * .8) + 3 * i, -36 + 8 * math.cos(t * .7 + i * 1.9), 0), t * .9 + i, .6 * math.sin(t * 10 + i), 0, 0,
                 tuple(np.array([lin('#e8e2d2'), lin('#C8102E'), lin('#d8cbb0')][i % 3])), lin('#3a3226'), 1.3) for i in range(8)], t)
    JS['u'] = 0; upd("Jemuran", t, col=True)
def s04(u, t):
    cis(t, 10, 60, 3.0, (1, .86, .7), .35, 2.5e3, .0035, (1, .95, .9))
    k = eio(u); return lerp((-70, 34, 1.6), (13, 17.5, 2.2), k), lerp((0, 22, 1.2), (24, 7.7, 2.5), eio(ramp(u, .2, 1))), 26 + 8 * k
def s05(u, t):
    cis(t, 22, 60, 3.6, (1, .9, .78), .35, 3e3, .0016, (1, .96, .92))
    BALLC.location = (-6 + 14 * math.sin(t * .9), -36 + 5 * math.cos(t * 1.3), .14 + .4 * abs(math.sin(t * 3)))
    k = eout(ramp(u, .1, .85)); LET.location = lerp((7, -24, 9), (2, -16.5, .47), k) + np.array([1.2 * math.sin(t * 3.1) * (1 - k), .8 * math.cos(t * 2.3) * (1 - k), 0])
    LET.rotation_euler = (-math.pi / 2 * k + .6 * math.sin(t * 4) * (1 - k), .4 * math.sin(t * 3) * (1 - k), .3 + .5 * (1 - k))
    k = eio(u); return lerp((-1, 10, .5), (-1.5, -6, 6.5), k), lerp((0, -8, 1.5), (2, -20, .5), k), 26
def s06(u, t):
    cis(t, 4, 90, 6.0, (1, .55, .3), .45, 700, .0012, (1, .7, .45), puppets=True)
    PEND.location = (-8 + 1.5 * eio(u), 40, -.5 + .1 * math.sin(t * 2)); ARM.rotation_euler = (0, -.6 + .9 * math.sin(t * 1.6), 0)
    CROC.location = (6 - 1.5 * eio(u), 43, -.6 + .25 * math.sin(t * 1.8)); CROC.rotation_euler = (0, .06 * math.sin(t * 1.8), .12 * math.sin(t * .9))
    a = math.radians(-115 + 45 * eio(u)); return (2 + 36 * math.cos(a), 42 + 36 * math.sin(a), .8 + .6 * eio(u)), (0, 41, 4.5), 30
def s07(u, t):
    cis(t, 35, 120, 4.0, (1, .95, .88), .33, 3.5e3, .0008, (.9, .93, 1)); JS['u'] = u; upd("Jemuran", t, col=True)
    k = eio(u); return lerp((-15, -21.5, 2.0), (13, -21, 2.3), k), lerp((-11, -14, 1.9), (15, -14, 1.8), k), 30
def s08(u, t):
    gbk(t, 0, '', stand=.1); by = -540 + 240 * u; BUS.location = (0, by, 0); BUSF['p'] = np.array([0, by, 0.]); upd("BenderaBus", t)
    k = eio(u); return lerp((5, by - 18, 6.5), (6, by - 14, 11), k), lerp((0, by + 10, 3), (0, 0, 24), eio(ramp(u, .15, 1))), 26
def s09(u, t):
    gbk(t, 0, '0 - 0', stand=.2, wave=1.0, wph=-2.2 + 3.0 * u + t * .5, cp=.25)
    a = math.radians(-105 + 55 * eio(u)); r = 1.0; loc = ((A0 + 30) * math.cos(a) * r, (B0 + 30) * math.sin(a) * r, 19.5)
    pl("PemainGBK", squad(t), t); return loc, (8 * math.cos(a), 4 * math.sin(a), 0), 20
def s10(u, t):
    g = u > .6; gbk(t, 1, '1 - 0' if g else '0 - 0', stand=.5 * g, cp=1.0 * g)
    k = ramp(u, .08, .6); bp = np.array(lerp((22, -7, .2), (53.3, -.8, .9), eio(k))) if u < .6 else np.array((53.7, -.8, max(.2, .9 - 3 * (u - .6))))
    BALL.location = tuple(bp); NET_E['b'] = math.sin(math.pi * ramp(u, .57, .8)); upd("JaringTimur", t)
    sx = 18 + 22 * eio(ramp(u, 0, .45))
    pl("PemainGBK", squad(t, seed=2, over={0: ((sx, -7.5, 0), .1, .9 * math.sin(t * 11), .35 * math.sin(math.pi * ramp(u, .6, .85)), .9 * g, *KIT_P, 1.78), 13: ((51.2, -1 - 2 * eio(ramp(u, .4, .58)), 0), math.pi, 0, 0, 0, (1, .55, .1), (.1, .1, .1), 1.8)}), t)
    cam = bp + np.array([-7.5, -3.4, .25]) if u < .6 else np.array(lerp(bp + [-7.5, -3.4, .25], (40, -12, 2.2), eio(ramp(u, .6, 1))))
    cam[2] = max(cam[2], .45); return tuple(cam), tuple(bp + [3, 1, .2]), 24
def s11(u, t):
    g = u > .55; gbk(t, 73, '1 - 1' if g else '1 - 0', el=11, stand=.3, cn=.6 * g)
    k = ramp(u, .15, .55); BALL.location = lerp((-36, 5, .2), (-53, .4, 1.1), eout(k)) if u < .55 else (-53.8, .4, max(.2, 1.1 - 3 * (u - .55)))
    NET_W['b'] = math.sin(math.pi * ramp(u, .52, .76)); upd("JaringBarat", t)
    pl("PemainGBK", squad(t, seed=3, over={6: ((-51.3, 1.5 - 2.8 * eio(ramp(u, .3, .52)), 0), 0, 0, 0, .6, (.1, .1, .1), (.1, .1, .1), 1.8), 8: ((-34 - 3 * eio(ramp(u, 0, .2)), 5.5, 0), math.pi, .8 * math.sin(t * 10), 0, .9 * g, *KIT_N, 1.75)}), t)
    return lerp((-61.5, 2.5, 1.5), (-60.5, 1.5, 1.9), eio(u)), (0, 0, 2.5), 30, .2
def s12(u, t):
    g = u > .62; gbk(t, 93, '1 - 2' if g else '1 - 1', el=7, stand=.6 * (1 - g) + .9 * g, cn=.8 * g)
    k = eio(ramp(u, .08, .62)); bp = np.array(lerp((-40.3, 5.6, .25), (-53.1, -1, 1.6), k)); bp[2] += 1.2 * math.sin(math.pi * k)
    if g: bp = np.array((-53.9, -1, max(.25, 1.6 - 2.5 * (u - .62))))
    GBALL.location = tuple(bp); GBL.data.energy = 2.5e3; GBALL.rotation_euler = (t * 3, 0, 0)
    NET_W['b'] = math.sin(math.pi * ramp(u, .6, .85)) * .9 + .3 * g; upd("JaringBarat", t)
    pl("PemainGBK", squad(t * .4, seed=5, kneel=(0, 1, 2) if g else (), over={8: ((-41.2, 6, 0), math.pi * 1.1, .5 * (1 - ramp(u, 0, .15)), 0, .9 * g, *KIT_N, 1.75), 6: ((-51.6, 1.2 - 1.8 * k, 0), 0, 0, -.4 * k, .7, (.1, .1, .1), (.1, .1, .1), 1.8)}), t * .4)
    if u < .62: cam, tg = bp + np.array([4, -4.5, .5]), bp
    else: kk = eio(ramp(u, .62, 1)); cam = np.array(lerp((-49, -4, 1.6), (-44, -10, 2.5), kk)); tg = np.array(lerp((-53.9, -1, .8), (-95, 5, 14), kk))
    return tuple(cam), tuple(tg), 30
def tangga(t, glow=None):
    show('tangga'); light(48, 230, 4.5, (1, .96, .9), .35, 5e3, .0012, (.9, .93, 1))
    for i, m_ in enumerate(MLAB): set_emit(m_, lin('#f4efe6'), .5 + (6 if glow == i else 0))
def drop(p0, p1, k):   # gelinding lalu jatuh dari tepi y = -SY
    y = p0[1] + (p1[1] - p0[1]) * k; x = p0[0] + (p1[0] - p0[0]) * k
    z = p0[2] if y > -SY else p0[2] - (p0[2] - p1[2]) * min(1, ((-SY - y) / (-SY - p1[1])) ** 2)
    return (x, y, z)
def s13(u, t):
    tangga(t); r = TOPZ + .9; r2 = TOPZ - SZ + .9
    if u < .1: p = (-12, -5, r)
    elif u < .32: p = drop((-12, -5, r), (-12, -16, r2), eio(ramp(u, .1, .32)))
    elif u < .42: p = (-12, -16, r2 + .5 * math.sin(math.pi * ramp(u, .32, .42)))
    elif u < .56: k = eio(ramp(u, .42, .56)); p = (-12, -16 + 10 * k, r2 + (r - r2) * k + 3.5 * math.sin(math.pi * k))
    elif u < .66: p = (-12 + 24 * eio(ramp(u, .56, .66)), -6, r)
    elif u < .86: p = drop((12, -6, r), (12, -16, r2), eio(ramp(u, .66, .86)))
    else: p = (12, -16, r2 + .4 * math.sin(math.pi * ramp(u, .86, .96)))
    TBALL.location = p; TBALL.rotation_euler = (-p[1] * .8, p[0] * .5, 0)
    set_emit(MPL['2009'], lin('#B07CFF'), .3 + 7 * ramp(u, .22, .3)); set_emit(MPL['2014'], lin('#B07CFF'), .3 + 7 * ramp(u, .78, .86))
    k = eio(u); return lerp((-26, -46, 30), (-4, -44, 17), k), lerp((-6, -10, 14), (0, -14, 13), k), 26
def s14(u, t):
    show('gia'); light(22, 200, 4.2, (1, .86, .66), .32, 3e3, .0007, (1, .9, .78))
    set_clock(BHAND, 80 + 10 * eio(ramp(u, 0, .5))); SCORE_B.data.body = '2 - 3' if u > .45 else ''
    set_crowd("PenontonGia", t, stand=.4, cn=.9 * (u > .45), cp=0)
    pl("PemainGia", squad(t, 10, seed=7, spread=(40, 25), kneel=(0, 1, 2) if u > .5 else ()), t)
    if u < .16: yaw = math.radians(180 - 180 * eio(ramp(u, .02, .16)))
    else: yaw = 0.0
    if u < .16: loc = (8, -20, 6); tg = (8 + 60 * math.cos(yaw), -20 + 60 * math.sin(yaw) * .3 + 20 * (1 - eio(ramp(u, .02, .16))), 6)
    else: k = eio(ramp(u, .16, 1)); loc = lerp((8, -20, 6), (44, -3.5, 10.5), k); tg = (64, 0, 11)
    return loc, tg, 28 + 12 * eio(ramp(u, .16, 1))
def s15(u, t):
    tangga(t, glow=0 if u > .6 else None); r = TOPZ + .9; r2 = TOPZ - SZ + .9
    if u < .3: p = (4, -16, r2 + 1.2 * abs(math.sin(math.pi * 2 * ramp(u, 0, .3))))
    elif u < .6: k = eio(ramp(u, .3, .6)); p = (4 - 4 * k, -16 + 10 * k, r2 + (r - r2) * k + 4 * math.sin(math.pi * k))
    else: p = (0, -6, r + .35 * math.sin(math.pi * ramp(u, .6, .72)))
    TBALL.location = p; TBALL.rotation_euler = (-p[1] * .8, 0, 0)
    set_emit(MPL['2009'], lin('#B07CFF'), .3); set_emit(MPL['2014'], lin('#B07CFF'), .3)
    k = eio(u); return lerp((12, -40, 13), (5, -32, 22), k), lerp((4, -16, 13), (0, -5, 17), k), 28
def kd(t, el=40, led=.2, rows='old', clockv=False, spot=0., dust=0., hz=.0006, sun=4.2, skys=.32, fill=4e3):
    show('kd'); light(el, 210, sun, (1, .9, .78) if el < 15 else (1, .95, .88), skys, fill, hz, (1, .88, .74) if el < 15 else (.85, .88, 1))
    reset_rows(); hide(ROWOBJ[1:], rows != 'old'); hide(ROWNOBJ, rows != 'now'); HDR_K.hide_render = not rows
    HDR_K.data.body = 'KLASEMEN 2026/27 · 18 DES' if rows == 'now' else 'KLASEMEN AKHIR 2025/26'; hide(KCLK, not clockv); set_emit(MLED, lin('#9B5CFF'), led); SPOT_K.data.energy = spot
    DUST['on'] = dust; upd("DebuKD", t); set_crowd("PenontonKD", t, stand=0, cp=0)
def s01(u, t):   # hook: drone masuk Kelapa Dua, baris Persita masuk ke peringkat 3, poin 0 -> 31
    kd(t, rows='now', led=.4 + 1.6 * ramp(u, .55, .8))
    rw, tp, mp = ROWN['PERSITA']; k = eout(ramp(u, .4, .62)); rw.location.x = -30 * (1 - k); rw.scale = (1, 1, .2 + .8 * k)
    tp.data.body = str(int(round(31 * eout(ramp(u, .5, .85)))))
    k = eio(u); return lerp((40, -300, 140), (24, 0, 12.5), k), lerp((0, 0, 0), (68, 0, 12.5), eio(ramp(u, 0, .75))), 24 + 6 * k
def s02(u, t):   # crane naik: Bali United & Persib menyala di bawah, lalu Persija & Dewa United di atas
    kd(t, rows='now', led=2.0)
    lo, hi = ramp(u, .05, .2) * (1 - ramp(u, .45, .55)), ramp(u, .55, .7)
    for nm, v in (('BALI UNITED', lo), ('PERSIB', lo), ('PERSIJA', hi), ('DEWA UNITED', hi)): set_emit(ROWN[nm][2], (.06 + .2 * v, .05 + .1 * v, .08 + .3 * v), 1 + 1.5 * v)
    k = eio(u); z = 7.5 + 9 * k; return (26, -3 + 6 * k, z), (68, 0, z + .3), 30
def s03(u, t):   # dari balik alas trofi kosong (layar klasemen di latar) memutar ke alas yang disorot
    k = eio(u); kd(t, el=40 - 30 * k, rows='now', led=2.0, spot=1.2e5 * ramp(u, .3, .8), dust=ramp(u, .3, .8), sun=4.2 - 2 * k, fill=4e3 - 3e3 * k)
    return lerp((-8, 0, 3.5), (-6.5, 6.5, 2.4), k), lerp((68, 0, 12.5), (0, 0, 1.4), eio(ramp(u, .1, .8))), 30 + 4 * k
def s16(u, t):   # musim lalu peringkat 10 (45 poin), lalu layar berganti ke 2026/27: Persita peringkat 3
    now = u > .55; kd(t, rows='now' if now else 'old', led=.2 + 1.8 * now)
    if not now:
        rw, tp = ROWK['PERSITA']; k = eout(ramp(u, .1, .3)); rw.location.x = 30 * (1 - k); rw.scale = (1, 1, .2 + .8 * k)
        tp.data.body = str(int(round(45 * eout(ramp(u, .2, .45)))))
    else:
        rw, tp, mp = ROWN['PERSITA']; k = eout(ramp(u, .55, .72)); rw.location.x = 30 * (1 - k); rw.scale = (1, 1, .2 + .8 * k)
    k1 = eio(ramp(u, 0, .55)); p = np.array(lerp((-190, -170, 85), (24, 0, 13), k1)) + np.array([6, 0, 0]) * eio(ramp(u, .55, 1))
    return tuple(p), lerp((0, 0, 0), (68, 0, 12.5), eio(ramp(u, 0, .5))), 24 + 6 * k1
def s17(u, t):
    kd(t, el=4, led=1.5, rows=False, spot=8e4, dust=1.0, hz=.002, sun=2.0, skys=.18, fill=250)
    a = math.radians(125 - 70 * eio(u)); return (9 * math.cos(a), 9 * math.sin(a), 2.2), (0, 0, 1.4), 32
def s18(u, t):
    kd(t, el=5, led=2.0, rows=False, clockv=True, spot=8e4 * (1 - .5 * u), dust=1.0 - u, hz=.0014, sun=2.2, skys=.2, fill=300)
    set_clock(KHAND, (t * 70) % 90)
    k = eio(u); return lerp((-2, 6, 1.6), (-30, -34, 30), k), lerp((0, 0, 1.4), (68, 0, 12.5), eio(ramp(u, .1, .8))), 26
def s19(u, t):
    kd(t, el=2, led=4.0, rows=False, clockv=True, hz=.0008, sun=1.0, skys=.12, fill=150); set_clock(KHAND, (t * 70 + 40) % 90)
    set_emit(MFL, (1, .97, .9), 6)
    k = eio(u); return lerp((-30, -34, 30), (-260, -620, 480), k), lerp((0, 0, 4), (0, 160, 0), k), 26 + 4 * k
STATE = {k: v for k, v in globals().items() if len(k) == 3 and k[0] == 's' and k[1:].isdigit()}

def wpos(o, off=(0, 0, 0)): return tuple(np.array(o.matrix_world.translation) + off)
def pins(sid):
    if sid in ('s01', 's02'): return {'persita': project(cam, wpos(ROWN['PERSITA'][0])), 'puncak': project(cam, wpos(ROWN['DEWA UNITED'][0]))}
    if sid == 's03': return {'alas': project(cam, (0, 0, 1.6)), 'layar': project(cam, wpos(HDR_K))}
    if sid in ('s10', 's11', 's12'): return {'jam': project(cam, wpos(GCLK[0])), 'skor': project(cam, wpos(SCORE_G))}
    if sid == 's04': return {'tiang': project(cam, wpos(SIGN))}
    if sid == 's05': return {'surat': project(cam, wpos(LET))}
    if sid == 's06': return {'pendekar': project(cam, wpos(PEND, (2, 0, 8)))}
    if sid == 's07': return {'jemuran': project(cam, (0, -14, 2.6))}
    if sid in ('s13',): return {'p2009': project(cam, (-12, -SY - .3, TOPZ - 1.2)), 'p2014': project(cam, (12, -SY - .3, TOPZ - 1.2))}
    if sid == 's15': return {'kasta': project(cam, (0, -1.5, TOPZ + 3.2))}
    if sid == 's14': return {'skor': project(cam, wpos(SCORE_B))}
    if sid == 's16': return {'persita': project(cam, wpos(ROWK['PERSITA'][0] if ROWN['PERSITA'][0].hide_render else ROWN['PERSITA'][0]))}
    if sid in ('s17', 's18'): return {'alas': project(cam, (0, 0, 1.6))}
    return {}

setup_render(RES, 24, 'JPEG'); sc.render.image_settings.quality = 88
cam, cd = camera(); cd.clip_start = .05; cd.clip_end = 5000
os.makedirs(OUT, exist_ok=True)
json.dump({k: d for k, d in SHOTS}, open(os.path.join(OUT, 'durasi.json'), 'w'))
print(f"bangun {time.time() - TS0:.1f} dtk", flush=True)
for sid, dur in SHOTS:
    if ONLY and sid not in ONLY: continue
    n = max(2, round(dur * FPS)); od = os.path.join(OUT, sid); os.makedirs(od, exist_ok=True); P_ = []; ts = time.time()
    KEY = {0, n // 2, n - 1}
    for f in range(n):
        u = f / (n - 1); t = f / FPS; r = STATE[sid](u, t); cam.location = r[0]; cd.lens = r[2]
        q = (Vector(r[1]) - cam.location).to_track_quat('-Z', 'Y')
        if len(r) > 3 and r[3]: q = q @ Quaternion((0, 0, 1), r[3])
        cam.rotation_euler = q.to_euler()
        bpy.context.view_layer.update(); P_.append(pins(sid))
        if FSTEP == 0:
            if f not in KEY: continue
        elif f % FSTEP and f != n - 1: continue
        sc.render.filepath = os.path.join(od, f"f{f:04d}.jpg"); bpy.ops.render.render(write_still=True)
    json.dump({'n': n, 'fps': FPS, 'dur': dur, 'pins': P_}, open(os.path.join(od, 'pins.json'), 'w'))
    print(f"{sid} {n} frame {time.time() - ts:.1f} dtk", flush=True)
print(f"total {time.time() - TS0:.1f} dtk")
