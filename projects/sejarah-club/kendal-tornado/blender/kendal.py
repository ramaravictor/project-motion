# Kendal Tornado (Kisah Klub #19): dunia 3D + 20 shot animasi.
# Jalankan: Blender -b --factory-startup --python kendal.py -- <out> [RES%] [ids|all] [step; 0 = 3 frame kunci] [fps]
import bpy, sys, os, math, time, json, numpy as np
from mathutils import Vector, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'kit.py')).read())
TS0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/private/tmp/kendal"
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
def pop(x):   # 0 -> 1 dengan lewat sedikit (kenyal)
    x = c01(x); return 0.0 if x <= 0 else (1.0 if x >= 1 else 1 - math.cos(x * 4.2) * math.exp(-x * 4.5))
FONT = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf')
def txt(name, body, size, mat, loc, rot=(math.pi / 2, 0, 0), align='CENTER', parent=None, extrude=.04):
    o = text3d(name, body, size, extrude, mat, loc, rot); o.data.font = FONT; o.data.align_x = align
    if parent: o.parent = parent
    return o
def frot(dx, dy): return (math.pi / 2, 0, math.atan2(dx, -dy))   # teks tegak menghadap arah (dx, dy)
def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc; o.parent = parent; return o
def smooth(o):
    try: o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.update()
    except Exception as e: print('smooth', e)
def ball(name, r, mat, loc):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=24, ring_count=12, location=loc)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(mat); smooth(o); return o
def prim(kind, name, mat, loc, **kw):
    getattr(bpy.ops.mesh, 'primitive_' + kind + '_add')(location=loc, **kw)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(mat); return o
def emit_strength(m, s):
    next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = s
def wpos(o, off=(0, 0, 0)): return tuple(np.array(o.matrix_world.translation) + off)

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

FAR = ((0, 0, -90), 0., 0., 0., 0., (.8, .8, .8), (.1, .1, .1), 1.75)
PLS = {}
def players(name, n):
    PLS[name] = [FAR] * n
    def f(m, t):
        for (p, yaw, sw, jp, ar, sh, so, h) in PLS[name]: person(m, p, yaw, sw=sw, jump=jp, arms=ar, shirt=sh, shorts=so, h=h)
    return dyn(name, MBAJU, f)
def setpl(name, L, t):
    n = len(PLS[name]); PLS[name] = (list(L) + [FAR] * n)[:n]; upd(name, t, col=True)

COLS = {}
def end_world(name, before):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); COLS[name] = c
    for o in list(bpy.data.objects):
        if o not in before:
            for uc in list(o.users_collection): uc.objects.unlink(o)
            c.objects.link(o)
    print(f"dunia {name} siap {time.time() - TS0:.1f} dtk", flush=True)

def trees(m, X, Y, s=1.0, seed=0):
    X, Y = np.asarray(X, float), np.asarray(Y, float); k = len(X); h = hsh(np.arange(k) * 7.7 + seed)
    H = (5 + 6 * h) * s; R = (2.2 + 2.0 * hsh(np.arange(k) * 3.9 + seed)) * s
    m.bars(np.stack([X, Y, np.zeros(k)], 1), np.stack([X, Y, H * .7], 1), .35 * s, lin('#5a4128'))
    G3 = np.array([lin('#2f5a26'), lin('#3f6e2d'), lin('#284d22')]); col = G3[(h * 31).astype(int) % 3]
    for j, (dz, f_) in enumerate(((.55, 1.0), (.85, .72))):
        a = h * 6.28 + j; T = np.stack([np.cos(a), np.sin(a), 0 * a], 1); N = np.stack([-np.sin(a), np.cos(a), 0 * a], 1)
        m.boxes(np.stack([X, Y, H * dz], 1), T, N, 2 * R * f_, 2 * R * f_ * .9, R * 1.1 * f_, col)
def hips(m, X, Y, W, D, Z, Hr, col):   # atap limas (W >= D); W == D -> piramida
    X, Y, W, D, Z, Hr = [np.atleast_1d(np.asarray(v, float)) for v in (X, Y, W, D, Z, Hr)]
    k = max(len(X), len(W)); X, Y, W, D, Z, Hr = [np.broadcast_to(v, (k,)) for v in (X, Y, W, D, Z, Hr)]
    hw, hd = W / 2 + .35, D / 2 + .35; r = hw - hd
    A = np.stack([X - hw, Y - hd, Z], 1); B = np.stack([X + hw, Y - hd, Z], 1); C = np.stack([X + hw, Y + hd, Z], 1); E = np.stack([X - hw, Y + hd, Z], 1)
    R1 = np.stack([X - r, Y, Z + Hr], 1); R2 = np.stack([X + r, Y, Z + Hr], 1)
    col = np.asarray(col, float)
    m.quads(np.concatenate([np.stack([A, B, R2, R1], 1), np.stack([C, E, R1, R2], 1), np.stack([E, A, R1, R1], 1), np.stack([B, C, R2, R2], 1)]),
            np.tile(col, (4, 1)) if col.ndim > 1 else col)
def palm(m, x, y, h, seed):
    lean = (hsh(seed * 3.3) - .5) * .5; a0 = hsh(seed * 7.1) * 6.28
    P = [np.array([x, y, 0.])]
    for k in range(1, 6):
        q = k / 5; P.append(np.array([x + math.cos(a0) * lean * h * q * q, y + math.sin(a0) * lean * h * q * q, h * q]))
    m.bars(P[:-1], P[1:], .38, lin('#7a6248'))
    top = P[-1]
    for j in range(9):
        a = j / 9 * 6.283 + seed; d = np.array([math.cos(a), math.sin(a), 0.]); sd = np.array([-math.sin(a), math.cos(a), 0.])
        p1 = top + d * 2.0 + Z3 * .4; p2 = top + d * 3.9 - Z3 * 1.3
        col = lin('#3f7a2c') if j % 2 else lin('#2f6524')
        m.quads(np.array([[top - sd * .15, top + sd * .15, p1 + sd * .55, p1 - sd * .55], [p1 - sd * .55, p1 + sd * .55, p2 + sd * .08, p2 - sd * .08]]), col)
WALLS = np.array([lin(c) for c in ('#ece6d8', '#d9d0bd', '#c8bfab', '#e3d9c2', '#bfb6a6', '#d7c9a7')])
ROOFS = np.array([lin(c) for c in ('#9b4a2b', '#b3603b', '#7c3b25', '#8c5236', '#5e5a55', '#6f6a62')])
def kampung(mw, mr, X, Y, seed=0):
    X, Y = np.asarray(X, float), np.asarray(Y, float); k = len(X); h = hsh(np.arange(k) * 2.3 + seed)
    W = 6 + 5 * h; D = W * (.55 + .4 * hsh(np.arange(k) * 6.1 + seed)); H = np.where(h < .82, 3.0, 6.2)
    mw.boxes(np.stack([X, Y, np.zeros(k)], 1), [1, 0, 0], [0, 1, 0], W, D, H, WALLS[(h * 29).astype(int) % 6])
    hips(mr, X, Y, W, D, H, 1.6 + .6 * h, ROOFS[(h * 41).astype(int) % 6])

# lapangan bola, gawang, jaring
def pitch(m, L=105., W=68., margin=2.0, z0=0.0):
    m.box((0, 0, z0 - .004), (L + 2 * margin, W + 2 * margin, .02), lin('#3f8236'))
    n = 18; bw = L / n
    for i in range(n): m.box((-L / 2 + bw * (i + .5), 0, z0), (bw, W, .02), lin('#3d7d35') if i % 2 else lin('#4a8f3e'))
    LW = (.95, .95, .92); z = z0 + .03; hl, hw = L / 2, W / 2
    P = [[-hl, -hw, z], [-hl, hw, z], [hl, hw, z], [hl, -hw, z], [0, -hw, z]]; Q = [[hl, -hw, z], [hl, hw, z], [hl, -hw, z], [-hl, -hw, z], [0, hw, z]]
    for sx in (-1, 1):
        P += [[sx * hl, -20.16, z], [sx * (hl - 16.5), -20.16, z], [sx * (hl - 16.5), 20.16, z], [sx * hl, -9.16, z], [sx * (hl - 5.5), -9.16, z], [sx * (hl - 5.5), 9.16, z]]
        Q += [[sx * (hl - 16.5), -20.16, z], [sx * (hl - 16.5), 20.16, z], [sx * hl, 20.16, z], [sx * (hl - 5.5), -9.16, z], [sx * (hl - 5.5), 9.16, z], [sx * hl, 9.16, z]]
    m.bars(P, Q, .12, LW)
    a = np.linspace(0, 2 * np.pi, 49); C = np.stack([9.15 * np.cos(a), 9.15 * np.sin(a), np.full(49, z)], 1); m.bars(C[:-1], C[1:], .12, LW)
def goal_frame(m, sx, gx, w=3.66, h=2.44, d=2.0, col=(1, 1, 1), th=.12):
    x, xb = sx * gx, sx * (gx + d)
    P = [[x, -w, 0], [x, w, 0], [x, -w, h], [xb, -w, 0], [xb, w, 0], [x, -w, h], [x, w, h]]
    Q = [[x, -w, h], [x, w, h], [x, w, h], [xb, -w, h], [xb, w, h], [xb, -w, h], [xb, w, h]]
    m.bars(P, Q, th, col)
def net_f(name, sx, gx):
    NB = {'b': 0.0, 'y': 0.0}
    def f(m, t):
        b = NB['b']; ys = np.linspace(-3.66, 3.66, 13); zs = np.linspace(0, 2.44, 7); Yg, Zg = np.meshgrid(ys, zs)
        bul = b * np.exp(-((Yg - NB['y']) / 2.2) ** 2) * np.sin(np.pi * Zg / 2.44) * 1.1
        P = np.stack([sx * (gx + 2.0 + bul), Yg, Zg], -1)
        m.bars(P[:, :-1].reshape(-1, 3), P[:, 1:].reshape(-1, 3), .035, (.92, .92, .92))
        m.bars(P[:-1, :].reshape(-1, 3), P[1:, :].reshape(-1, 3), .035, (.92, .92, .92))
        m.bars(np.stack([np.full(13, sx * gx), ys, np.full(13, 2.44)], 1), P[-1], .035, (.92, .92, .92))
    dyn(name, MATT, f); return NB

# ---------- material ----------
OR = lin('#FF6600'); ORL = lin('#FF9A3C'); WHITE = lin('#F2EFE8')
MATT = mat_attr("Warna", rough=.7)
MCON = mat_attr("Beton", rough=.88, vary=.22, bump=.15, nscale=2.0)
MGRASS = mat_attr("Rumput", rough=.9, vary=.16, bump=.3, nscale=6.0)
MBAJU = mat_attr("Baju", rough=.85)
MWATER = mat_attr("Air", rough=.07, spec=.8, bump=.18, nscale=.6)
MWOOD = mat_attr("Kayu", rough=.8, vary=.35, bump=.2, nscale=3.0)
MDIRT = mat_attr("Tanah", rough=.95, vary=.3, bump=.4, nscale=2.5)
MSAND = mat_attr("Pasir", rough=.95, vary=.18, bump=.3, nscale=4.0)
MSTEEL = mat_attr("Baja", rough=.35, metal=.8)
MSENG = mat_attr("Seng", rough=.3, metal=.85, vary=.1, nscale=.4)
MTARP = mat_attr("Terpal", rough=.55)
MGLOW = mat_attr("Nyala", emit_=True); emit_strength(MGLOW, 3.0)
MTXT = mat_emit("TeksPutih", (1, 1, 1), 3); MTXTO = mat_emit("TeksOranye", OR, 6); MTXTR = mat_emit("TeksMerah", lin('#ff3b30'), 6)
MINK = mat_solid("TintaGelap", lin('#1d1712'), .7); MGOLD = mat_solid("Emas", lin('#E8B04A'), .25, metal=1.0)
MWHITE = mat_solid("Putih", lin('#eeeae2'), .5); MBLACK = mat_solid("Hitam", (.02, .02, .025), .5)

# ---------- langit, matahari, kabut ----------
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
def day(): light(58, 200, sun=4.5, skys=.34, fill=3e3)

# ======================================================= awan cumulus (latar langit dunia luar)
MCLOUD = mat_solid("Awan", (1, 1, 1), .95); CLOUDS = []
for i in range(34):
    a = hsh(i * 3.7) * 6.283; r = 380 + 420 * hsh(i * 1.9); cx, cy, cz = r * math.cos(a), r * math.sin(a), 150 + 110 * hsh(i * 5.3)
    for j in range(5):
        rr = (16 + 18 * hsh(i * 7 + j)) * (1.2 if j == 0 else 1.0)
        o = prim('uv_sphere', f"Awan{i}_{j}", MCLOUD, (cx + (j - 2) * rr * .9 + 6 * hsh(i + j * 2), cy + 10 * (hsh(i * 2 + j) - .5), cz + (rr * .35 if j in (1, 2) else 0)), radius=rr, segments=16, ring_count=8)
        o.scale = (1, 1, .55); smooth(o); CLOUDS.append(o)
# ======================================================= benang merah (dipakai banyak dunia)
# pusaran angin oranye kecil: partikel memanjang berputar, tinggi satuan 1 (diskalakan per shot)
NT = 1000; IT = np.arange(NT); DUST = IT >= 780
TF = np.where(DUST, hsh(IT * 1.3) * .07, hsh(IT * 1.7) ** .85); TA = hsh(IT * 3.1) * 6.283
TS = .028 + .03 * hsh(IT * 5.3); TR0 = .16 + .32 * hsh(IT * 2.9)
_h = hsh(IT * 9.1)
TCOL = np.where(DUST[:, None], np.array(lin('#7a3a1c')) * .8,
                np.where((_h < .55)[:, None], np.array(OR) * 1.2, np.where((_h < .85)[:, None], np.array(ORL), np.array(lin('#ffe2c2')))))
TW = {'w': 1.0, 'spin': 1.0}
def torn_f(m, t):
    w = TW['w']; z = TF; ang = TA + t * (4.5 + 7 * (1 - z)) * TW['spin'] * np.where(DUST, .6, 1)
    r = np.where(DUST, TR0 * (1 + .3 * np.sin(t * 2 + IT)), (.045 + .33 * z ** 1.5) * (1 + .13 * np.sin(t * 3 + IT)))
    sway = .09 * np.sin(z * 4 - t * 2.2) * z
    P = np.stack([r * np.cos(ang) + sway, r * np.sin(ang), z * (.35 + .65 * w)], 1)
    T = np.stack([-np.sin(ang), np.cos(ang), 0 * ang], 1); N = np.stack([np.cos(ang), np.sin(ang), 0 * ang], 1)
    s = TS * max(w, 0.0)
    m.boxes(P, T, N, s * 3.4, s * .45, s * .45, TCOL)
TORN = dyn("Pusaran", MGLOW, torn_f)
def torn(loc, H, t, w=1.0, spin=1.0):
    TW['w'] = w; TW['spin'] = spin; TORN.hide_render = w <= .01
    TORN.location = loc; TORN.scale = (H, H, H); upd("Pusaran", t)

# kardus pindahan "TORNADO FC"
BOXE = empty("Kardus")
mk = Mesh(); KCOL = lin('#b98a52')
mk.box((0, 0, 0), (1.0, .72, .7), KCOL); mk.box((0, 0, .7), (1.02, .16, .012), lin('#d8c49a'))
mk.box((0, 0, .7), (.012, .74, .012), lin('#8c6538'))
o = mk.obj("KardusBadan", MWOOD); o.parent = BOXE; BOXP = [o]
for side, rz in ((-1, 0.), (1, math.pi)):
    BOXP.append(txt(f"KardusTeks{side}", "TORNADO FC", .17, MINK, (0, side * .365, .4), rot=(math.pi / 2, 0, rz), parent=BOXE, extrude=.004))
def box_at(loc, s=1.0, rz=0.0, rx=0.0):
    BOXE.location = loc; BOXE.scale = (s, s, s); BOXE.rotation_euler = (rx, 0, rz)
    for p in BOXP: p.hide_render = False

MBALLW = mat_solid("BolaPutih", (.92, .92, .92), .4); MBALLO = mat_emit("BolaOranye", OR, 2.5)
BALLW = ball("Bola", .11, MBALLW, (0, 0, -50)); BALLO = ball("BolaOr", 1.0, MBALLO, (0, 0, -50))
SHARED = [TORN, BALLW, BALLO] + BOXP
def go(name):
    for k, c in COLS.items(): c.hide_render = (k != name)
    for o in SHARED: o.hide_render = True
    for o in CLOUDS: o.hide_render = name in ('pi', 'tg', 'mp')
    BALLW.scale = (1, 1, 1); BALLO.scale = (1, 1, 1)

def nrm(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def lerp1(a, b, k): return a + (b - a) * k
MTXTD = mat_emit("TeksRedup", lin('#8d96a0'), 2.0)

# ======================================================= 1. Stadion Sriwedari, Solo (mengikuti foto Commons 2022 & 2026)
b0 = set(bpy.data.objects)
RIN, LST, NS, NA = 36.5, 42.2, 36, 56
def oval(off):
    R = RIN + off; P, T = [], []
    for i in range(NS): P.append((-LST + 2 * LST * i / NS, -R)); T.append((1, 0))
    for i in range(NA):
        th = -math.pi / 2 + math.pi * i / NA; P.append((LST + R * math.cos(th), R * math.sin(th))); T.append((-math.sin(th), math.cos(th)))
    for i in range(NS): P.append((LST - 2 * LST * i / NS, R)); T.append((-1, 0))
    for i in range(NA):
        th = math.pi / 2 + math.pi * i / NA; P.append((-LST + R * math.cos(th), R * math.sin(th))); T.append((-math.sin(th), math.cos(th)))
    P = np.array([[a, b, 0.] for a, b in P]); T = np.array([[a, b, 0.] for a, b in T])
    return P, T, np.stack([T[:, 1], -T[:, 0], 0 * T[:, 0]], 1)
def segs(off):
    P = oval(off)[0]; Q = np.roll(P, -1, 0); M = (P + Q) / 2; D = Q - P; L = np.linalg.norm(D, axis=1); D = D / L[:, None]
    return M, D, np.stack([D[:, 1], -D[:, 0], 0 * L], 1), L
def strip(m, o0, o1, z, col):
    P0 = oval(o0)[0]; P1 = oval(o1)[0]; P0[:, 2] = z; P1[:, 2] = z
    m.quads(np.stack([P0, np.roll(P0, -1, 0), np.roll(P1, -1, 0), P1], 1), col)
NALL = 2 * NS + 2 * NA; ALL = np.arange(NALL); OPEN = np.setdiff1d(ALL, np.arange(NS + NA, 2 * NS + NA))
def ringbox(m, off, d, z0, h, col, idx=ALL):
    M, D, N, L = segs(off + d / 2); M = M[idx].copy(); M[:, 2] = z0
    m.boxes(M, D[idx], N[idx], L[idx] * 1.04, d, h, col)

mg = Mesh(); mg.box((0, 0, -.3), (900, 900, .3), lin('#55633d')); strip(mg, 30, 35, .02, lin('#4b4c4e')); mg.obj("SwTanah", MATT)
mi = Mesh(); P0 = oval(0)[0]; P0[:, 2] = .012; Cc = np.zeros_like(P0); Cc[:, 2] = .012
mi.quads(np.stack([Cc, P0, np.roll(P0, -1, 0), Cc], 1), lin('#3e7834')); pitch(mi, margin=2.0, z0=.02)
goal_frame(mi, 1, 52.5); goal_frame(mi, -1, 52.5); mi.obj("SwRumput", MGRASS)
MTRACK = mat_attr("Lintasan", rough=.85, vary=.15, bump=.2, nscale=3.0)
mt = Mesh(); strip(mt, 0, 9.8, .02, lin('#a5462f'))
for k in range(9):
    P = oval(min(1.22 * k, 9.76))[0]; P[:, 2] = .03; mt.bars(P, np.roll(P, -1, 0), .06, (.9, .88, .84))
mt.obj("SwLintasan", MTRACK)
mc = Mesh(); strip(mc, 9.8, 12.0, .015, lin('#8d8a84'))
ringbox(mc, 11.0, .3, 0, 1.2, lin('#d6d1c6'))
for k in range(12):
    ringbox(mc, 12 + k * .85, .85, 0, 1.3 + k * .45, lin('#625f5b') if k % 2 else lin('#6d6a65'), OPEN)
SY0 = RIN + 12
for k in range(20): mc.box((0, SY0 + k * .85 + .425, 0), (2 * LST, .85, 1.3 + k * .5), lin('#7b7873') if k % 2 else lin('#85827c'))
for sx in (-1, 1): mc.box((sx * (LST + .5), SY0 + 8.5, 0), (1.0, 17, 12), lin('#3b3a38'))
mc.box((0, SY0 + 17.6, 0), (2 * LST + 2, 1.0, 14.5), lin('#3b3a38'))
mc.obj("SwTribun", MCON)
mr = Mesh(); ZF, ZB, YF, YB = 17.0, 15.5, SY0 - 1.5, SY0 + 18.5
mr.quads(np.array([[[-LST - 1, YF, ZF], [LST + 1, YF, ZF], [LST + 1, YB, ZB], [-LST - 1, YB, ZB]]]), lin('#c9ccd0'))
mr.obj("SwAtap", MSENG)
ms = Mesh()
for x in np.linspace(-LST, LST, 9):
    ms.bars([(x, SY0 + 17.6, 0)], [(x, SY0 + 17.6, ZB)], .5, lin('#9aa0a6'))
    ms.bars([(x, SY0 + 17.6, 12.5), (x, SY0 + 17.6, ZB - .3)], [(x, YF + .3, ZF - .4), (x, YF + .3, ZF - .3)], .3, lin('#9aa0a6'))
ms.box((0, YF, ZF - .8), (2 * LST + 2, .3, .8), lin('#e9e6e0'))
# lampu sorot: 4 tiang rangka
MFLOOD = mat_emit("Sorot", (1, .97, .9), .3)
mp = Mesh(); FLP = [(78, 56), (-78, 56), (78, -56), (-78, -56)]; SPOTS = []
for (x, y) in FLP:
    d = nrm((-x, -y, 0)); s_ = np.array([-d[1], d[0], 0.]); base = np.array([x, y, 0.]); H = 40.0
    legs = [base + (a * s_ + b * d) * 2.2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    tops = [base + (a * s_ + b * d) * .7 + Z3 * H for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    ms.bars(legs, tops, .28, lin('#aeb3b8'))
    for j in range(10):
        f0, f1 = j / 10, (j + 1) / 10
        for q in range(4):
            ms.bars([legs[q] * (1 - f0) + tops[q] * f0], [legs[(q + 1) % 4] * (1 - f1) + tops[(q + 1) % 4] * f1], .12, lin('#aeb3b8'))
    c = base + Z3 * (H + 2.6) + d * .5
    ms.boxes([c - Z3 * 2.6], [s_], [d], 9, .6, 5.2, lin('#3a3d41'))
    pts = [c + s_ * a + Z3 * (b - .45) + d * .35 for a in np.linspace(-3.6, 3.6, 6) for b in np.linspace(-1.8, 1.8, 4)]
    mp.boxes(pts, s_, d, 1.2, .2, .9, (1, 1, 1))
    SPOTS.append(lamp('SPOT', f"SwSpot{len(SPOTS)}", tuple(c + Z3 * 2), (0, 0, 0), 0.0, (1, .95, .86), size=1.0, spot=(math.radians(75), .4), shadow=False))
ms.obj("SwBaja", MSTEEL); mp.obj("SwLampu", MFLOOD)
# bangunan di luar stadion: pendapa di belakang tribun utama, masjid bertajuk + menara, gedung kantor
mw = Mesh(); mrf = Mesh()
mw.box((0, 84, 0), (36, 14, 6), lin('#e8e4da')); hips(mrf, 0, 84, 36, 14, 6, 6.5, lin('#3d3a38'))
MX, MY = 88, -98
mw.box((MX, MY, 0), (30, 30, 6), lin('#ece8df'))
for (w_, z_, hr) in ((36, 6, 4.5), (24, 10.5, 4.0), (13, 14.5, 4.5)):
    if z_ > 6: mw.box((MX, MY, z_ - 2.5), (w_ - 6, w_ - 6, 2.5), lin('#ece8df'))
    hips(mrf, MX, MY, w_, w_, z_, hr, lin('#4a4f55'))
mw.box((-112, 112, 0), (30, 20, 34), lin('#dfe1e3'))
for z_ in range(3, 33, 4): mw.box((-112, 101.9, z_), (28, .3, 1.8), lin('#3c5566'))
hips(mrf, -112, 112, 30, 20, 34, 4, lin('#41403e'))
mw.obj("SwGedung", MCON); mrf.obj("SwGenteng", MATT)
MIN = [prim('cylinder', "Menara", MWHITE, (112, -80, 25), vertices=8, radius=2.6, depth=50),
       prim('cylinder', "MenaraBalkon", MWHITE, (112, -80, 38), vertices=8, radius=3.7, depth=1.0),
       prim('cylinder', "MenaraAtas", MWHITE, (112, -80, 54), vertices=8, radius=1.7, depth=8),
       prim('cone', "MenaraKubah", MWHITE, (112, -80, 60.5), vertices=8, radius1=2.5, radius2=0.1, depth=5)]
# pohon rapat di sekeliling
EXC = [(0, 84, 24), (MX, MY, 30), (112, -80, 8), (-112, 112, 26), (108, 0, 16)] + [(x, y, 6) for x, y in FLP]
TX, TY = [], []
for j, off in enumerate((38, 44, 51, 59, 68)):
    M_ = segs(off)[0][j % 3::3]
    for i, p in enumerate(M_):
        x = p[0] + (hsh(i * 3.7 + j) - .5) * 5; y = p[1] + (hsh(i * 5.1 + j) - .5) * 5
        if all((x - a) ** 2 + (y - b) ** 2 > r * r for a, b, r in EXC): TX.append(x); TY.append(y)
mtr = Mesh(); trees(mtr, TX, TY, 1.3, seed=3); mtr.obj("SwPohon", MATT)

# layar raksasa di belakang tribun timur (konten: halaman A = 14 laga, halaman B = klasemen)
SCR = empty("Layar", (108, 0, 0)); SCR.rotation_euler = (0, 0, -math.pi / 2)
ml = Mesh(); ml.box((0, .8, 6), (34, 1.4, 31), lin('#0b0d10'))
for sx in (-1, 1): ml.box((sx * 9, .8, 0), (1.2, 1.2, 6), lin('#55595e'))
ml.box((0, .05, 6), (34.4, .1, .3), lin('#2c3138')); ml.box((0, .05, 36.7), (34.4, .1, .3), lin('#2c3138'))
o = ml.obj("LayarPanel", MATT); o.parent = SCR
def st(name, body, size, mat, x, z, align='CENTER', parent=None, y=-.03):
    return txt(name, body, size, mat, (x, y, z), parent=parent or SCR, align=align, extrude=.02)
MSQM = mat_emit("KotakM", OR, 2.2); MSQS = mat_emit("KotakS", lin('#8b939c'), 1.4); MSLOT = mat_emit("Slot", lin('#1f252c'), 1.0)
PA = [st("LyA14", "14 LAGA", 3.6, MTXT, 0, 32.2), st("LyA0", "0 KALAH", 3.0, MTXTO, 0, 9.4)]
X5 = [-9.6, -4.8, 0, 4.8, 9.6]; ZR = [25.6, 20.6, 15.6]; SQ = []
msl = Mesh()
for i in range(15):
    x, z = X5[i % 5], ZR[i // 5]; msl.box((x, .02, z - 2.0), (4.0, .05, 4.0), (1, 1, 1))
    if i < 14:
        e = empty(f"Sq{i}", (x, -.06, z), SCR); mq = Mesh(); mq.box((0, 0, -1.8), (3.6, .12, 3.6), (1, 1, 1))
        o = mq.obj(f"SqB{i}", MSQM if i < 9 else MSQS); o.parent = e
        PA += [o, txt(f"SqT{i}", "M" if i < 9 else "S", 2.4, MBLACK, (0, -.1, 0), parent=e, extrude=.02)]; SQ.append(e)
    else:
        PA.append(st("SqK", "K", 2.4, MTXTD, x, z))
o = msl.obj("LySlot", MSLOT); o.parent = SCR; PA.append(o)
MROWK = mat_emit("BarisKendal", OR, 2.4); MROWD = mat_emit("BarisLain", lin('#1d232a'), 1.0); MROWP = mat_emit("BarisPersis", lin('#1d232a'), 1.0)
MTXTP = mat_emit("TeksPersis", (1, 1, 1), 3)
PB = [st("LyBH", "GRUP TIMUR", 2.6, MTXT, 0, 33.6), st("LyBS", "CHAMPIONSHIP 2026/27", 1.3, MTXTD, 0, 31.3)]
ZS = [27.4 - j * 2.75 for j in range(8)]
for j in range(8): PB.append(st(f"LyR{j}", str(j + 1), 1.6, MTXTD, -11.9, ZS[j]))
TEAMS = [('KENDAL TORNADO', 31), ('BARITO PUTERA', 27), ('RANS NUSANTARA', 25), ('PERSELA', 24), ('PERSIPURA', 23), ('DE RED', 20), ('DELTRAS', 17), ('PERSIS', 13)]
ROW = []
for j, (nm, p) in enumerate(TEAMS):
    e = empty(f"Row{j}", (0, -.04, ZS[j]), SCR); mb = Mesh(); mb.box((1.2, 0, -1.15), (23.4, .08, 2.3), (1, 1, 1))
    ob = mb.obj(f"RowBar{j}", MROWK if j == 0 else (MROWP if j == 7 else MROWD)); ob.parent = e
    tm = MTXTP if j == 7 else MTXT
    PB += [ob, txt(f"RowN{j}", nm, 1.6, tm, (-10.0, -.08, 0), parent=e, align='LEFT', extrude=.02)]
    tp = txt(f"RowP{j}", str(p), 1.6, tm, (12.4, -.08, 0), parent=e, align='RIGHT', extrude=.02); PB.append(tp)
    if j == 0: P31 = tp
    ROW.append(e)
P32 = txt("RowP0b", "32", 1.6, MTXT, (12.4, -.08, 0), parent=ROW[0], align='RIGHT', extrude=.02)
MIN1 = txt("Minus1", "-1", 2.4, MTXTR, (9.3, -.14, 2.3), parent=ROW[0], extrude=.02)
RIB = empty("Pita", (14.1, -.04, ZS[0]), SCR); mq = Mesh(); mq.box((0, 0, -2.75), (.6, .1, 2.75), (1, 1, 1))
RIBO = mq.obj("PitaBadan", MTXTO); RIBO.parent = RIB
PLUS6 = st("Plus6", "+4", 1.8, MTXTO, 15.6, (ZS[0] + ZS[1]) / 2)
PB_EXTRA = [P32, MIN1, RIBO, PLUS6]

# deret kotak hasil raksasa di lapangan (shot 15)
TBX = [-40 + i * 4.6 for i in range(9)] + [3.4 + j * 4.6 for j in range(5)]; KX, TBY = 30.5, -12.0
TB, TBO = [], []
for i, x in enumerate(TBX):
    e = empty(f"Tb{i}", (x, TBY, 0)); mq = Mesh(); mq.box((0, 0, 0), (4, 4, 4), (1, 1, 1))
    o = mq.obj(f"TbB{i}", MSQM if i < 9 else MSQS); o.parent = e
    TBO += [o, txt(f"TbT{i}", "M" if i < 9 else "S", 2.6, MBLACK, (0, -2.06, 2.0), parent=e, extrude=.05)]; TB.append(e)
mq = Mesh(); cE = [(KX + a * 2, TBY + b * 2, z) for a in (-1, 1) for b in (-1, 1) for z in (0, 4)]
E_ = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
mq.bars([cE[a] for a, b in E_], [cE[b] for a, b in E_], .14, (.85, .85, .85)); TBO.append(mq.obj("TbKRangka", MATT))
TBO.append(txt("TbKT", "K", 2.6, MTXTD, (KX, TBY - 2.06, 2.0), extrude=.05))
TBL = [txt("TbL9", "9", 5.0, MTXTO, (-21.6, TBY, 8.6)), txt("TbL5", "5", 5.0, MTXT, (12.6, TBY, 8.6)), txt("TbL0", "0", 5.0, MTXTO, (KX, TBY, 8.6)),
       txt("TbW9", "MENANG", 1.4, MTXT, (-21.6, TBY, 5.9)), txt("TbW5", "SERI", 1.4, MTXT, (12.6, TBY, 5.9)), txt("TbW0", "KALAH", 1.4, MTXT, (KX, TBY, 5.9))]
TBL_E = [empty(f"TbLe{i}", o.location[:], None) for i, o in enumerate(TBL)]
for o, e in zip(TBL, TBL_E): o.parent = e; o.location = (0, 0, 0)
TBO += TBL

# spanduk oranye di dinding tribun selatan (shot 14)
BAN = empty("Spanduk", (-15, -(RIN + 11) + .2, .05)); mq = Mesh(); mq.box((15, 0, 0), (30, .06, 1.1), (1, 1, 1))
o = mq.obj("SpandukKain", mat_emit("SpandukOr", OR, 1.6)); o.parent = BAN
BANO = [o, txt("SpandukTeks", "KENDAL TORNADO", .8, MTXT, (15, .06, .55), rot=frot(0, 1), parent=BAN, extrude=.01)]
KD_SW = (-20.0, -46.9, 0.0)
end_world('sw', b0)

def sw_state(t, page='B', tally=0., rows=1., crack=0., rib=0., dim=0., pitch_tally=None, banner=0., night=0.):
    for o in PA: o.hide_render = page != 'A'
    for o in PB + PB_EXTRA: o.hide_render = page != 'B'
    for i, e in enumerate(SQ):
        a = .045 * i; k = pop(ramp(tally, a / .7, (a + .08) / .7)) if tally > 0 else 0.0
        e.scale = (max(k, .001),) * 3
    for j, e in enumerate(ROW):
        a = .1 + (7 - j) * .085; k = pop(ramp(rows, a, a + .14)) if rows < 1 else 1.0
        e.scale = (1, 1, max(k, .001))
    P32.hide_render = page != 'B' or crack >= .5 or crack <= 0 and False
    if page == 'B':
        P32.hide_render = not (0 < crack < .5); P31.hide_render = (0 < crack < .5)
        MIN1.hide_render = crack < .45; MIN1.scale = (pop(ramp(crack, .45, .6)),) * 3
        RIB.scale = (1, 1, max(eout(rib), .001)); RIBO.hide_render = rib <= 0
        PLUS6.hide_render = rib < .8; PLUS6.scale = (pop(ramp(rib, .8, 1.0)),) * 3
    g = lerp((1, 1, 1), (.35, .37, .4), dim); set_emit(MTXTP, g, 3)
    set_emit(MROWK, OR, 2.4 + 6 * max(0, 1 - abs(rows - .98) * 12) if rows < 1 else 2.4)
    if pitch_tally is None:
        for o in TBO: o.hide_render = True
    else:
        for o in TBO: o.hide_render = False
        for i, e in enumerate(TB):
            a = .08 + i * .045; e.scale = (1, 1, max(pop(ramp(pitch_tally, a, a + .1)), .001))
        for i, e in enumerate(TBL_E):
            a = (.5, .74, .82)[i % 3]; e.scale = (max(pop(ramp(pitch_tally, a, a + .1)), .001),) * 3
    BAN.scale = (max(eout(banner), .001), 1, 1)
    for o in BANO: o.hide_render = banner <= 0
    emit_strength(MFLOOD, .3 + 40 * night)
    for s_ in SPOTS: s_.data.energy = 1.6e5 * night

# ======================================================= 2. Lapangan kampung Pekanbaru (tanah merah, rumah panggung Melayu)
b0 = set(bpy.data.objects)
mg = Mesh(); mg.box((0, 0, -.3), (700, 700, .3), lin('#6b7a3c')); mg.obj("PkRumput", MGRASS)
md = Mesh(); md.box((0, 0, -.25), (64, 42, .27), lin('#a4552f'))
for i in range(60):
    x = (hsh(i * 3.3) - .5) * 60; y = (hsh(i * 7.7) - .5) * 38
    md.box((x, y, -.24), (1.5 + 3 * hsh(i * 1.9), 1 + 2 * hsh(i * 2.7), .25), lin('#8e4526') if i % 2 else lin('#b5643a'))
md.obj("PkTanah", MDIRT)
mb = Mesh()
for sx in (-1, 1): goal_frame(mb, sx, 28.5, w=2.6, h=2.0, d=1.2, col=lin('#c9a865'), th=.16)
WOODS = [lin(c) for c in ('#8a5a35', '#7a4a2a', '#9b6b40', '#6e4a2e')]
def rumah(mw, mr, x, y, s, seed, front=-1):
    W, D, fz, wh = 10 * s, 7 * s, 2.2, 3.0; wc = WOODS[seed % 4]; tr = lin('#e3b23c') if seed % 2 else lin('#3f8a4a')
    for i in np.linspace(-W / 2 + .3, W / 2 - .3, 4):
        for j in np.linspace(-D / 2 + .3, D / 2 - .3, 3): mw.bars([(x + i, y + j, 0)], [(x + i, y + j, fz)], .28, lin('#4a3220'))
    mw.box((x, y, fz - .2), (W + .6, D + .6, .2), lin('#5c3d24')); mw.box((x, y, fz), (W, D, wh), wc)
    fy = y + front * (D / 2 + .02)
    for i in (-W / 3, W / 3):
        mw.box((x + i, fy, fz + 1.0), (1.4, .1, 1.3), lin('#1b130d')); mw.box((x + i, fy + front * .03, fz + 2.35), (1.8, .1, .16), tr)
    mw.box((x, fy, fz), (1.2, .1, 2.2), lin('#2b1d12'))
    for k in range(6):
        q = k / 6; mw.box((x, fy + front * (1.8 * q + .3), fz * (1 - q) - .15), (1.4, .32, .12), lin('#5c3d24'))
    ez = fz + wh; rz = ez + 3.0 * s; ox, oy = W / 2 + .9, D / 2 + 1.1
    xs = np.linspace(-ox, ox, 11); up = (xs / ox) ** 4
    zr = rz + .9 * s * up; ze = ez - .35 + .5 * up
    rc = lin('#5a2e1a') if seed % 3 else lin('#8f979e')
    for side in (-1, 1):
        A = np.stack([x + xs[:-1], np.full(10, y + side * oy), ze[:-1]], 1); B = np.stack([x + xs[1:], np.full(10, y + side * oy), ze[1:]], 1)
        C = np.stack([x + xs[1:], np.full(10, y), zr[1:]], 1); E = np.stack([x + xs[:-1], np.full(10, y), zr[:-1]], 1)
        mr.quads(np.stack([A, B, C, E], 1), rc)
    for sx in (-1, 1):
        xe = x + sx * W / 2
        mw.quads(np.array([[(xe, y - D / 2, ez), (xe, y + D / 2, ez), (xe, y, rz), (xe, y, rz)]]), wc)
        ze_ = zr[-1] if sx > 0 else zr[0]; xr = x + sx * (ox + .1)
        mw.bars([(xr, y - .25, ze_ - .2), (xr, y + .25, ze_ - .2)], [(xr + sx * .5, y + .55, ze_ + 1.4), (xr + sx * .5, y - .55, ze_ + 1.4)], .16, tr)
mw = Mesh(); mr = Mesh(); RUMAH = [(-30, 34, 1.0), (-14, 36, .9), (3, 33, 1.1), (19, 37, .95), (35, 34, 1.0), (-22, 52, .9), (8, 54, 1.0), (28, 55, .9)]
for i, (x, y, s) in enumerate(RUMAH): rumah(mw, mr, x, y, s, i)
rumah(mw, mr, -48, -6, 1.0, 9, front=1); rumah(mw, mr, -50, 14, .9, 10, front=1)
mw.obj("PkRumah", MWOOD); mr.obj("PkAtap", MSENG)
mf = Mesh(); FY = -23.0
for x in np.arange(-31, 32, 3.0): mf.bars([(x, FY, 0)], [(x, FY, 1.3)], .14, lin('#6e4a2e'))
for z in (.45, 1.05): mf.bars([(-31, FY, z)], [(31, FY, z)], .08, lin('#8a5a35'))
mf.obj("PkPagar", MWOOD)
SIGN = empty("PkPapan", (12, 27, 0))
mq = Mesh(); mq.box((0, 0, .9), (7.4, .14, 1.7), lin('#d9b27a')); mq.box((0, -.02, .9), (7.6, .1, .12), lin('#6e4a2e')); mq.box((0, -.02, 2.5), (7.6, .1, .12), lin('#6e4a2e'))
for sx in (-1, 1): mq.box((sx * 3.2, .1, 0), (.18, .18, 2.6), lin('#5c3d24'))
o = mq.obj("PkPapanKayu", MWOOD); o.parent = SIGN
SIGNO = [o, txt("PkPapanT1", "TORNADO FC", .8, MINK, (0, -.1, 1.95), parent=SIGN, extrude=.02), txt("PkPapanT2", "PEKANBARU", .5, MINK, (0, -.1, 1.25), parent=SIGN, extrude=.02)]
mp = Mesh(); k = 0
for i in range(70):
    a = hsh(i * 4.4) * 6.283; r = 48 + 80 * hsh(i * 2.2); x, y = r * math.cos(a), r * math.sin(a)
    if any((x - a_) ** 2 + (y - b_) ** 2 < 70 for a_, b_, _ in RUMAH) or (abs(x) < 36 and y < -20 and y > -70): continue
    palm(mp, x, y, 8 + 5 * hsh(i * 1.3), i)
for i in range(40): palm(mp, -40 + i * 2.1 + 3 * hsh(i), -90 - 8 * hsh(i * 3), 9 + 4 * hsh(i * 7), 100 + i)
mp.obj("PkSawit", MLEAF if 'MLEAF' in globals() else MATT)
mt = Mesh(); trees(mt, [-60, 62, 58, -66, 70], [40, 30, -30, -40, 60], 1.2, 5); mt.obj("PkPohon", MATT)
players("PkAnak", 7)
end_world('pk', b0)

# ======================================================= 3. Meja piala Liga 3 Riau 2019 (ruang gelap)
b0 = set(bpy.data.objects)
mq = Mesh(); mq.box((0, 0, -.1), (40, 40, .1), lin('#2e1f14')); mq.box((0, 6, 0), (40, .3, 14), lin('#24180f'))
mq.box((0, 0, .72), (3.2, 1.6, .08), lin('#8a5a32'))
for sx in (-1, 1):
    for sy in (-1, 1): mq.box((sx * 1.45, sy * .65, 0), (.12, .12, .72), lin('#6e4a2e'))
mq.obj("PiRuang", MWOOD)
TROPHY = empty("Piala", (0, 0, .8))
tp = [prim('cube', "PialaAlas", MBLACK, (0, 0, .09), size=.5), prim('cylinder', "PialaKaki", MGOLD, (0, 0, .32), radius=.05, depth=.3, vertices=24),
      prim('cylinder', "PialaLeher", MGOLD, (0, 0, .2), radius=.16, depth=.06, vertices=24),
      prim('cone', "PialaCawan", MGOLD, (0, 0, .64), radius1=.07, radius2=.27, depth=.38, vertices=32),
      prim('torus', "PialaTelingaA", MGOLD, (.28, 0, .66), major_radius=.11, minor_radius=.022, rotation=(math.pi / 2, 0, 0)),
      prim('torus', "PialaTelingaB", MGOLD, (-.28, 0, .66), major_radius=.11, minor_radius=.022, rotation=(math.pi / 2, 0, 0))]
tp[0].scale = (1, 1, .36)
for o in tp: o.parent = TROPHY; smooth(o) if o.type == 'MESH' else None
MY19 = mat_emit("Teks2019", OR, 0.0); MLIGA = mat_emit("TeksLiga", (1, 1, 1), 0.0)
txt("Pi2019", "2019", 2.4, MY19, (0, 5.8, 4.2)); txt("PiLiga", "LIGA 3 RIAU", .9, MLIGA, (0, 5.8, 2.5))
CONF = {'on': 99.0}; NC = 320; IC = np.arange(NC)
CC = np.where((hsh(IC * 3.1) < .5)[:, None], np.array(OR), np.where((hsh(IC * 3.1) < .8)[:, None], np.array(WHITE), np.array(lin('#E8B04A'))))
def conf_f(m, t):
    dt = t - CONF['on']
    hid = dt <= 0; dt = max(dt, 0.0)
    h = hsh(IC * 1.7); x = (hsh(IC * 2.3) - .5) * 5 + .3 * np.sin(dt * 2 + IC); y = (hsh(IC * 5.9) - .5) * 3
    z = 4.5 + h * 2.5 - dt * (1.1 + .6 * hsh(IC * 4.1)); z = np.maximum(z, .02 + .8 * (np.abs(x) < 1.6) * (np.abs(y) < .8))
    z = z - 60 * hid
    a = dt * 6 + IC; T = np.stack([np.cos(a), np.sin(a), .4 * np.sin(a * .7)], 1); T /= np.linalg.norm(T, axis=1, keepdims=True)
    m.boxes(np.stack([x, y, z], 1), T, [0, 0, 1], .09, .05, .012, CC)
dyn("PiKonfeti", MATT, conf_f)
PI_SPOT = lamp('SPOT', "PiSpot", (0, -1.5, 6), (0, 0, 1), 900, (1, .9, .75), size=.4, spot=(math.radians(28), .5))
lamp('AREA', "PiIsi", (0, -6, 3), (0, 0, 1), 160, (1, .85, .7), size=6, shadow=False)
end_world('pi', b0)

# ======================================================= 4. Lapangan laga (gol 3-0 PSGC, 0-6 di kandang PSBS)
b0 = set(bpy.data.objects)
mg = Mesh(); mg.box((0, 0, -.3), (500, 500, .3), lin('#4f6a35')); mg.obj("LgTanah", MATT)
mi = Mesh(); pitch(mi, margin=4.0); goal_frame(mi, 1, 52.5); goal_frame(mi, -1, 52.5); mi.obj("LgRumput", MGRASS)
LG_NET = net_f("LgJaring", 1, 52.5)
ms = Mesh()
for sy in (-1, 1):
    for k in range(10): ms.box((0, sy * (41 + k * .9), 0), (110, .9, .5 + k * .45), lin('#6f6c67') if k % 2 else lin('#7b7873'))
    ms.box((0, sy * 36.5, 0), (100, .25, 1.0), lin('#14181c')); ms.box((0, sy * 36.37 * 1.0, .45), (100, .02, .25), OR)
ms.obj("LgTribun", MCON)
mc = Mesh(); k = 0
for sy in (-1, 1):
    for r in range(10):
        n = 90; xs = np.linspace(-53, 53, n) + (hsh(np.arange(n) * 1.3 + r) - .5) * .8
        keep = hsh(np.arange(n) * 2.9 + r * 7 + sy) < .62
        h = hsh(np.arange(n) * 5.1 + r * 3 + sy); col = np.where((h < .5)[:, None], np.array(OR), np.where((h < .75)[:, None], np.array(WHITE), np.array(lin('#2b3038'))))
        P = np.stack([xs, np.full(n, sy * (41 + r * .9)), np.full(n, .5 + r * .45)], 1)[keep]
        mc.boxes(P, [1, 0, 0], [0, 1, 0], .45, .3, .62, col[keep]); mc.boxes(P + [0, 0, .62], [1, 0, 0], [0, 1, 0], .22, .22, .22, lin('#7a4e34'))
mc.obj("LgPenonton", MBAJU)
mb = Mesh(); mb.box((-63, 0, 0), (.6, .6, 12), lin('#5c3d24')); mb.box((-63, 0, 4.2), (.5, 17, 6.6), lin('#6e4a2e')); mb.box((-62.72, 0, 4.5), (.05, 16, 6.0), lin('#15130f'))
mb.obj("LgPapanSkor", MWOOD)
def lgt(name, body, size, mat, y, z): return txt(name, body, size, mat, (-62.65, y, z), rot=frot(1, 0), extrude=.03)
SCORES = {}
for s_ in ('0 - 0', '1 - 0', '2 - 0', '3 - 0', '0 - 1', '0 - 2', '0 - 3', '0 - 4', '0 - 5', '0 - 6'): SCORES[s_] = lgt("Skor" + s_, s_, 3.4, MTXTO, 0, 6.2)
LGN = {'psgc': [lgt("LgNa", "TORNADO FC", 1.1, MTXT, -4.6, 9.2), lgt("LgNb", "PSGC", 1.1, MTXT, 4.6, 9.2)],
       'psbs': [lgt("LgNc", "PSBS", 1.1, MTXT, -4.6, 9.2), lgt("LgNd", "KENDAL TORNADO", 1.1, MTXT, 4.6, 9.2)]}
mt = Mesh(); trees(mt, np.linspace(-150, 150, 26), np.full(26, 75.0), 1.4, 9); trees(mt, np.linspace(-150, 150, 26), np.full(26, -75.0), 1.4, 11); mt.obj("LgPohon", MATT)
players("LgPl", 10)
end_world('lg', b0)
def lg_score(which, s):
    for k, o in SCORES.items(): o.hide_render = k != s
    for k, L in LGN.items():
        for o in L: o.hide_render = k != which

# ======================================================= 5. Tangga kasta (gelap)
b0 = set(bpy.data.objects)
mq = Mesh(); mq.box((0, 10, -.1), (400, 400, .1), lin('#0d1115'))
for i in range(3): mq.box((0, i * 7 + (21 - i * 7) / 2, 0), (26, 21 - i * 7, 3 * (i + 1)), lin('#1c242c') if i % 2 else lin('#222b34'))
mq.obj("TgTangga", MCON)
MSTEP = [mat_emit(f"Anak{i}", OR, .3) for i in range(3)]
STEPLAB = []
for i, lab in enumerate(("KASTA KETIGA", "KASTA KEDUA", "SUPER LEAGUE")):
    me_ = Mesh(); me_.box((0, i * 7 - .02, 3 * (i + 1) - .18), (26.1, .1, .18), (1, 1, 1)); me_.obj(f"TgTepi{i}", MSTEP[i])
    STEPLAB.append(txt(f"TgLabel{i}", lab, 1.5, MSTEP[i], (0, i * 7 - .08, 3 * i + 1.45), extrude=.02))
TG_SPOT = lamp('SPOT', "TgSpot", (0, -14, 22), (0, 8, 5), 2.6e4, (1, .93, .85), size=2, spot=(math.radians(55), .6))
lamp('AREA', "TgIsi", (0, -30, 10), (0, 10, 4), 2e3, (.6, .7, 1.0), size=30, shadow=False)
end_world('tg', b0)
def tg_step(i, k):   # anak tangga i menyala sebesar k
    set_emit(MSTEP[i], OR, .3 + 9 * k)

# ======================================================= 6. Peta Sumatra - Jawa (low-poly, 1 derajat = 20 m)
b0 = set(bpy.data.objects)
def MP(lon, lat): return ((lon - 108) * 20, (lat + 3) * 20)
def chaikin(P, n=2):
    P = np.asarray(P, float)
    for _ in range(n):
        Q = np.roll(P, -1, 0); P = np.stack([.75 * P + .25 * Q, .25 * P + .75 * Q], 1).reshape(-1, 2)
    return P
MLAND = mat_attr("Daratan", rough=.9, vary=.25, bump=.1, nscale=.06)
def land(m, ll, h, top, side):
    P = chaikin([MP(a, b) for a, b in ll])
    if np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) < 0: P = P[::-1]
    c = P.mean(0); Q = np.roll(P, -1, 0); k = len(P)
    T = lambda A, z: np.column_stack([A, np.full(len(A), z)])
    C = np.tile([c[0], c[1], h], (k, 1))
    m.quads(np.stack([C, T(P, h), T(Q, h), T(Q, h)], 1), top)
    m.quads(np.stack([T(P, -.5), T(Q, -.5), T(Q, h), T(P, h)], 1), side)
SUMATRA = [(95.3, 5.6), (97.5, 5.25), (98.7, 3.8), (100.0, 2.6), (101.3, 2.0), (102.5, 1.6), (103.5, 1.0), (103.8, 0.0), (104.4, -1.0), (105.0, -1.7), (105.9, -3.0),
           (105.9, -5.8), (104.6, -5.9), (103.4, -4.9), (102.0, -3.5), (100.8, -2.0), (100.0, -.8), (99.0, .8), (98.3, 1.9), (97.5, 2.6), (96.3, 3.8), (95.3, 4.9)]
JAWA = [(105.2, -6.7), (106.0, -5.95), (106.8, -6.05), (107.6, -6.1), (108.3, -6.3), (109.0, -6.8), (110.0, -6.9), (110.45, -6.94), (110.7, -6.6), (110.95, -6.4), (111.1, -6.6),
        (111.5, -6.65), (112.6, -6.9), (113.5, -7.6), (114.4, -7.7), (114.4, -8.7), (113.0, -8.3), (111.0, -8.25), (110.0, -8.1), (109.0, -7.75), (108.0, -7.8), (106.5, -7.4), (105.4, -6.9)]
BORNEO = [(108.9, 1.6), (109.0, 0.0), (109.7, -1.2), (110.2, -2.9), (111.6, -3.0), (113.0, -3.3), (114.6, -3.8), (116.0, -3.4), (116.6, -1.5), (117.3, .5), (118.0, 1.8),
          (117.2, 4.3), (115.0, 5.0), (113.0, 3.2), (111.3, 2.4), (109.6, 2.0)]
MALAYA = [(100.3, 6.4), (101.0, 4.5), (102.5, 2.3), (103.5, 1.3), (104.2, 1.4), (103.4, 3.5), (103.4, 5.4), (102.1, 6.2)]
ml = Mesh()
for poly, col in ((SUMATRA, '#5f8a46'), (JAWA, '#6c9452'), (BORNEO, '#557e3f'), (MALAYA, '#5a8443')): land(ml, poly, 1.6, lin(col), lin('#cdb98a'))
ml.obj("MpDarat", MLAND)
ms = Mesh(); ms.box((0, 0, -2), (2400, 2400, 2.0), lin('#1f5f8a')); ms.obj("MpLaut", MWATER)
CITY = {'pku': MP(101.45, .51), 'kdl': MP(110.2, -6.92), 'smg': MP(110.42, -6.99), 'solo': MP(110.82, -7.57)}
mp_ = Mesh()
for k, (x, y) in CITY.items():
    s_ = 1.0 if k == 'pku' else .45
    mp_.bars([(x, y, 1.6)], [(x, y, 1.6 + 5 * s_)], .9 * s_, OR); mp_.box((x, y, 1.6 + 5 * s_), (2 * s_, 2 * s_, 1.4 * s_), ORL)
mp_.obj("MpPin", MGLOW)
def flat(name, body, size, mat, x, y, rz=0.0, align='CENTER'): return txt(name, body, size, mat, (x, y, 1.75), rot=(0, 0, rz), align=align, extrude=.1)
MAPL_BIG = [flat("MpPku", "PEKANBARU", 5.0, MTXT, CITY['pku'][0] + 4, CITY['pku'][1] + 3, align='LEFT'),
            flat("MpKdlB", "KENDAL", 5.0, MTXT, CITY['kdl'][0] - 4, CITY['kdl'][1] + 5, align='RIGHT')]
MAPL_SM = [flat("MpKdl", "KENDAL", 1.3, MTXT, CITY['kdl'][0] - 1.2, CITY['kdl'][1] + 1.0, align='RIGHT'),
           flat("MpSmg", "SEMARANG", 1.3, MTXT, CITY['smg'][0] + 1.3, CITY['smg'][1] + .6, align='LEFT'),
           flat("MpSolo", "SOLO", 1.5, MTXT, CITY['solo'][0] + 1.4, CITY['solo'][1] - .6, align='LEFT')]
MTXTL = mat_emit("TeksPeta", lin('#e9f2f4'), 1.2)
flat("MpSum", "SUMATRA", 12, MTXTL, MP(102.2, -1.4)[0], MP(102.2, -1.4)[1], rz=-.78)
flat("MpJawa", "JAWA", 9, MTXTL, MP(107.6, -7.05)[0], MP(107.6, -7.05)[1], rz=-.1)
flat("MpLautJ", "LAUT JAWA", 7, MTXTL, MP(111.2, -5.0)[0], MP(111.2, -5.0)[1], rz=.05)
for o in [o for o in bpy.data.objects if o.name.startswith("MpLautJ")]: o.location.z = .2
def pathA(s):
    P0 = np.array([*CITY['pku'], 2.]); P2 = np.array([*CITY['kdl'], 2.]); P1 = (P0 + P2) / 2 + np.array([30, 12, 0])
    p = (1 - s) ** 2 * P0 + 2 * s * (1 - s) * P1 + s * s * P2; p[2] += 34 * 4 * s * (1 - s); return p
def hop(a, b, hz):
    def f(s): P0 = np.array([*CITY[a], 1.8]); P2 = np.array([*CITY[b], 1.8]); p = P0 * (1 - s) + P2 * s; p[2] += hz * 4 * s * (1 - s); return p
    return f
pathB, pathC = hop('kdl', 'smg', 2.5), hop('smg', 'solo', 4.0)
TRL = {'a': 0., 'b': 0., 'c': 0.}
def trail_f(m, t):
    for key, fn, n, th in (('a', pathA, 90, 1.0), ('b', pathB, 12, .4), ('c', pathC, 16, .4)):
        f = TRL[key]; S = np.linspace(0, 1, n + 1) * max(f, 1e-3); P = np.array([fn(s) for s in S])
        if f <= 0: P = P - np.array([0, 0, 300.])
        m.bars(P[:-1], P[1:], th, np.array(OR) * 1.6)
dyn("MpJejak", MGLOW, trail_f)
FOUR = empty("MpEmpat", (CITY['solo'][0] + 6, CITY['solo'][1] - 2, 1.6))
FOURO = [txt("MpEmpatT", "4", 5.5, MTXTO, (0, 0, 0), parent=FOUR, extrude=.3), txt("MpEmpatS", "PERINGKAT", 1.0, MTXT, (0, 0, -.8), parent=FOUR, extrude=.05)]
for o in FOURO: o.data.align_y = 'BOTTOM'
FOURO[1].data.align_y = 'TOP'
end_world('mp', b0)

# ======================================================= 7. Pantai Kendal (Pantura)
b0 = set(bpy.data.objects)
def zsand(y): return -.012 * np.asarray(y, float)
xs = np.linspace(-220, 220, 23); ys = np.linspace(-140, 24, 18); X, Y = np.meshgrid(xs, ys)
V = np.stack([X, Y, zsand(Y) + .04 * np.sin(X * .3) * np.sin(Y * .2)], -1)
Q = np.stack([V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]], 2).reshape(-1, 4, 3); yc = Q[:, :, 1].mean(1)
mq = Mesh(); mq.quads(Q, np.where((yc > -12)[:, None], np.array(lin('#a8946f')), np.array(lin('#d6c193')))); mq.obj("BcPasir", MSAND)
SXv = np.linspace(-240, 240, 49); SYv = np.concatenate([np.linspace(-6, 40, 24), np.linspace(44, 600, 16)]); SXg, SYg = np.meshgrid(SXv, SYv)
def sea_f(m, t):
    amp = .05 + .1 * np.exp(-np.maximum(SYg, 0) / 14)
    Z = amp * np.sin(.42 * SYg - 1.7 * t + .04 * SXg) + .03 * np.sin(.9 * SYg + .27 * SXg - 2.6 * t) - .03
    V = np.stack([SXg, SYg, Z], -1); Q = np.stack([V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]], 2).reshape(-1, 4, 3)
    yc = Q[:, :, 1].mean(1); zc = Q[:, :, 2].mean(1); k = np.clip(yc / 70, 0, 1)[:, None]
    base = np.array(lin('#3f9aa0')) * (1 - k) + np.array(lin('#1c4d70')) * k
    foam = ((yc < 7) & (zc > .07)) | (yc < .3)
    m.quads(Q, np.where(foam[:, None], np.array(lin('#e6eeec')), base))
dyn("BcLaut", MWATER, sea_f)
BOATS = []
def jukung(name, loc, rz, L, hull, trim):
    e = empty(name, loc); e.rotation_euler = (0, 0, rz); m = Mesh()
    m.box((0, 0, -.3), (L, .9, .6), hull); m.box((0, 0, .3), (L * .96, 1.0, .1), trim)
    for sx in (-1, 1): m.bars([(sx * L * .48, 0, 0)], [(sx * (L * .5 + .9), 0, .95)], .55, hull)
    for sy in (-1, 1): m.bars([(-L * .38, sy * 2.4, .05)], [(L * .38, sy * 2.4, .05)], .22, lin('#c9b58a'))
    for x in (-L * .2, L * .2): m.bars([(x, -2.6, .35)], [(x, 2.6, .35)], .14, lin('#c9b58a'))
    m.bars([(0, 0, .3)], [(0, 0, 4.4)], .13, lin('#5c3d24'))
    o = m.obj(name + "Badan", MWOOD); o.parent = e; BOATS.append(e); return e
B1 = jukung("Perahu1", (9, 12, 0), .15, 7.5, lin('#2f62a8'), lin('#e3c13c'))
jukung("Perahu2", (-22, 20, 0), -.3, 8, lin('#3f8a4a'), lin('#d9433a')); jukung("Perahu3", (34, 30, 0), .4, 7, lin('#c44a2f'), lin('#f2efe8'))
jukung("Perahu4", (-12, -4, .02), 1.25, 7, lin('#2a7fa0'), lin('#f2efe8'))
for i, (x, y, rz, hc, tc) in enumerate(((22, 46, .2, '#2fa84f', '#f2c400'), (-36, 52, -.4, '#d9433a', '#2b5fa8'), (48, 64, .6, '#f2c400', '#2fa84f'),
                                      (-6, 70, .1, '#2b5fa8', '#d9433a'), (62, 38, -.2, '#8a4fd0', '#f2efe8'), (-54, 30, .3, '#e07a2f', '#2b5fa8'))):
    jukung(f"PerahuW{i}", (x, y, 0), rz, 7 + 2 * hsh(i), lin(hc), lin(tc))
def flag_f(m, t):
    xs = np.linspace(0, 1.8, 8); zs_ = np.linspace(3.2, 4.3, 5); Xg, Zg = np.meshgrid(xs, zs_)
    Yg = .28 * np.sin(Xg * 3.2 - t * 9) * Xg / 1.8
    V = np.stack([-Xg - .05, Yg, Zg], -1); Q = np.stack([V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]], 2).reshape(-1, 4, 3)
    m.quads(Q, np.array(OR) * 1.0)
FLAG = dyn("BcBendera", mat_attr("Kain", rough=.7), flag_f); FLAG.parent = B1
MCRAB = mat_solid("Rajungan", lin('#2f6fb5'), .32, coat=.4)
CRAB = empty("Rajungan", (0, -8, .18))
bpy.ops.mesh.primitive_uv_sphere_add(radius=.2, segments=32, ring_count=16, location=(0, 0, 0)); o = bpy.context.active_object; o.name = "RjBadan"
o.data.materials.append(MCRAB); o.scale = (1.3, .78, .34); smooth(o); o.parent = CRAB
for sx in (-1, 1):
    for nm, r, mat, loc in (("Mata", .03, MWHITE, (sx * .06, -.14, .075)), ("Pupil", .017, MBLACK, (sx * .06, -.165, .08))):
        e_ = ball(f"Rj{nm}{sx}", r, mat, (0, 0, 0)); e_.parent = CRAB; e_.location = loc
    e_ = prim('cylinder', f"RjTangkai{sx}", MCRAB, (0, 0, 0), radius=.01, depth=.06, vertices=8); e_.parent = CRAB; e_.location = (sx * .06, -.13, .045)
CR = {'ph': 0.0, 'wave': 0.0}
def crab_f(m, t):
    ph = CR['ph']; LC = lin('#3f82c8'); TIP = lin('#e2683a')
    for side in (-1, 1):
        for i, yy in enumerate((-.06, .0, .06, .12)):
            a = ph + i * 1.3 + (side > 0) * 3.14; lift = .04 * max(0, math.sin(a)); sw_ = .03 * math.cos(a)
            p0 = np.array([side * .2, yy, 0.]); p1 = np.array([side * .36, yy * 1.4 + sw_, .1 + lift]); p2 = np.array([side * .5, yy * 1.7 + sw_ * 1.5, -.08 + lift])
            m.bars([p0, p1], [p1, p2], .028, LC)
        p0 = np.array([side * .14, .14, 0.]); p1 = np.array([side * .26, .24, .03]); m.bars([p0], [p1], .03, LC)
        m.boxes([p1], [1, 0, 0], [0, 1, 0], .1, .07, .015, LC)
        m.bars([[side * .24, -.01, .01]], [[side * .4, -.03, .03]], .03, LC)
        up = CR['wave'] * (side > 0) * (.6 + .4 * math.sin(t * 7))
        s0 = np.array([side * .14, -.12, .02]); s1 = s0 + np.array([side * .16, -.1, .06 + .25 * up]); s2 = s1 + np.array([-side * .05, -.17, .05 + .3 * up])
        m.bars([s0, s1], [s1, s2], .05, LC)
        op = .25 + .2 * math.sin(t * 9) * (up > 0); d = nrm(s2 - s1)
        m.bars([s2, s2], [s2 + d * .13 + np.array([side * op * .1, 0, .02]), s2 + d * .13 - np.array([side * op * .1, 0, 0])], .035, TIP)
o = dyn("RjKaki", MATT, crab_f); o.parent = CRAB
NETB = {'lift': 0.0}
def net2_f(m, t):
    xs = np.linspace(-3, 3, 13); zs_ = np.linspace(0, 1.4, 6); Xg, Zg = np.meshgrid(xs, zs_)
    L = NETB['lift']; Zw = Zg * (.5 + .5 * L) + .2 + 1.2 * L - .25 * (1 - (Xg / 3) ** 2) * (1 - L * .5)
    Yg = .08 * np.sin(Xg * 2 + t * 2)
    P = np.stack([Xg, Yg - 4.0, Zw], -1)
    m.bars(P[:, :-1].reshape(-1, 3), P[:, 1:].reshape(-1, 3), .025, lin('#d9d2b8')); m.bars(P[:-1, :].reshape(-1, 3), P[1:, :].reshape(-1, 3), .025, lin('#d9d2b8'))
dyn("BcJaring", MATT, net2_f)
mq = Mesh()
for x in (-3.3, 3.3): mq.bars([(x, -4, 0)], [(x, -4, 3.2)], .1, lin('#5c3d24'))
mq.obj("BcTiang", MWOOD)
mt = Mesh()
for i in range(26): palm(mt, -160 + i * 12 + 5 * hsh(i), -60 - 25 * hsh(i * 3.1), 8 + 4 * hsh(i * 5.3), 300 + i)
mt.obj("BcKelapa", MATT)
end_world('bc', b0)

# ======================================================= 8. Stadion Utama Kebondalem, Kendal (mengikuti foto udara Commons 2025) + renovasi
b0 = set(bpy.data.objects)
ARC = np.concatenate([np.arange(NS, NS + NA), np.arange(2 * NS + NA, NALL)]); TOP = np.arange(NS + NA, 2 * NS + NA)
mg = Mesh(); mg.box((0, 0, -.3), (900, 900, .3), lin('#5f6b3e')); strip(mg, 30, 35, .02, lin('#55565a'))
mg.box((0, -100, 0), (70, 44, .03), lin('#5c5d60')); mg.obj("KbTanah", MATT)
mi = Mesh(); P0 = oval(0)[0]; P0[:, 2] = .012; Cc = np.zeros_like(P0); Cc[:, 2] = .012
mi.quads(np.stack([Cc, P0, np.roll(P0, -1, 0), Cc], 1), lin('#6f7d3c')); pitch(mi, margin=2.0, z0=.02)
goal_frame(mi, 1, 52.5); goal_frame(mi, -1, 52.5); mi.obj("KbRumput", MGRASS)
mt = Mesh(); strip(mt, 0, 9.8, .02, lin('#82392e'))
for k in range(9):
    P = oval(min(1.22 * k, 9.76))[0]; P[:, 2] = .03; mt.bars(P, np.roll(P, -1, 0), .06, (.86, .84, .8))
mt.obj("KbLintasan", MTRACK)
mc = Mesh(); strip(mc, 9.8, 12.0, .015, lin('#8d8a84')); ringbox(mc, 11.0, .3, 0, 1.1, lin('#d8d2c4'))
for k in range(8): ringbox(mc, 12 + k * .85, .85, 0, 1.0 + k * .42, lin('#7d7a74') if k % 2 else lin('#8a8780'), ARC)
ringbox(mc, 12 + 8 * .85, .5, 0, 4.9, lin('#d9cfb2'), ARC)
for k in range(14): ringbox(mc, 12 + k * .85, .85, 0, 1.1 + k * .48, lin('#777470') if k % 2 else lin('#84817b'), TOP)
ringbox(mc, 12 + 14 * .85, .6, 0, 8.6, lin('#d9cfb2'), TOP)
SYM = -(RIN + 12)
for k in range(16): mc.box((0, SYM - k * .85 - .425, 0), (2 * LST, .85, 1.2 + k * .5), lin('#8e8a82') if k % 2 else lin('#9a968d'))
mc.box((0, SYM - 16.5, 0), (2 * LST + 8, 6, 11), lin('#e7dab4'))
for sx in (-1, 1): mc.box((sx * 24, SYM - 19.6, 0), (20, .4, 3.2), lin('#e3c56a'))
mc.box((0, SYM - 17, 0), (13, 9, 19), lin('#ece2c4')); mc.box((0, SYM - 21.6, 7), (6, .3, 6), lin('#3e5566'))
mc.obj("KbTribun", MCON)
mr = Mesh()
mr.quads(np.array([[[-LST - 2, SYM + 1.5, 15.5], [LST + 2, SYM + 1.5, 15.5], [LST + 2, SYM - 13.5, 17.6], [-LST - 2, SYM - 13.5, 17.6]]]), lin('#4a5868'))
for sx in (-1, 1): hips(mr, sx * 24, SYM - 16.5, 22, 6, 11, 3.0, lin('#556574'))
hips(mr, 0, SYM - 17, 13, 9, 19, 4.6, lin('#4a5868')); mr.obj("KbAtap", MSENG)
ms = Mesh()
for x in np.linspace(-LST, LST, 10): ms.bars([(x, SYM - 13.5, 0)], [(x, SYM - 13.5, 17.6)], .45, lin('#c9c4b8'))
for x in np.linspace(-LST, LST, 10): ms.bars([(x, SYM - 13.5, 15)], [(x, SYM + 1.3, 15.3)], .3, lin('#c9c4b8'))
def mast(m, x, y, H=36):
    d = nrm((-x, -y, 0)); s_ = np.array([-d[1], d[0], 0.]); b = np.array([x, y, 0.])
    legs = [b + (a * s_ + c * d) * 1.8 for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; tops = [b + (a * s_ + c * d) * .6 + Z3 * H for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.bars(legs, tops, .26, lin('#aeb3b8'))
    for j in range(9):
        f0, f1 = j / 9, (j + 1) / 9
        for q in range(4): m.bars([legs[q] * (1 - f0) + tops[q] * f0], [legs[(q + 1) % 4] * (1 - f1) + tops[(q + 1) % 4] * f1], .1, lin('#aeb3b8'))
    m.boxes([b + Z3 * H + d * .4], [s_], [d], 7, .6, 4.2, lin('#3a3d41'))
for x, y in ((-(LST + RIN + 14), 20), (LST + RIN + 14, -20)): mast(ms, x, y)
# pagar & gerbang terkunci di plaza depan tribun utama
GY = -92.0
for x in np.arange(-40, 40.1, 2.5):
    if abs(x) > 6.5: ms.bars([(x, GY, 0)], [(x, GY, 2.4)], .1, lin('#2f4a3a'))
for z in (.3, 2.3): ms.bars([(-40, GY, z)], [(-6.6, GY, z)], .08, lin('#2f4a3a')); ms.bars([(6.6, GY, z)], [(40, GY, z)], .08, lin('#2f4a3a'))
bx = np.arange(-6.3, 6.35, .3)
ms.bars(np.stack([bx, np.full(len(bx), GY), np.full(len(bx), .1)], 1), np.stack([bx, np.full(len(bx), GY), np.full(len(bx), 2.7)], 1), .06, lin('#2f4a3a'))
for z in (.35, 1.4, 2.55): ms.bars([(-6.5, GY, z)], [(6.5, GY, z)], .1, lin('#2f4a3a'))
ms.bars([(-.4, GY - .1, 1.25), (.4, GY - .1, 1.25)], [(.4, GY - .1, 1.45), (-.4, GY - .1, 1.45)], .05, lin('#b7bcc2'))
ms.box((0, GY - .16, 1.05), (.26, .1, .3), lin('#c9a24a'))
for sx in (-1, 1): ms.box((sx * 7.2, GY, 0), (1.3, 1.3, 4.6), lin('#c9c2b4'))
ms.box((0, GY, 4.6), (16, .4, 1.5), lin('#204a36'))
# perancah di tribun seberang (renovasi)
YS = RIN + 12.3
for x in np.arange(-30, 11, 2.0):
    for y in (YS, YS + 1.1): ms.bars([(x, y, 0)], [(x, y, 12.5)], .07, lin('#a7adb3'))
for z in np.arange(2, 12.6, 2.0):
    for y in (YS, YS + 1.1): ms.bars([(-30, y, z)], [(10, y, z)], .06, lin('#a7adb3'))
    for x in np.arange(-30, 11, 4.0): ms.bars([(x, YS, z)], [(x, YS + 1.1, z)], .05, lin('#a7adb3'))
for i, x in enumerate(np.arange(-30, 10, 2.0)):
    z0 = 2 * (i % 6); ms.bars([(x, YS, z0)], [(x + 2, YS, z0 + 2)], .05, lin('#a7adb3'))
for z in (4, 8): ms.box((-10, YS + .55, z), (40, 1.1, .08), lin('#8a6a42'))
ms.obj("KbBaja", MSTEEL)
txt("KbNama", "STADION UTAMA KEBONDALEM", .64, MTXT, (0, GY - .22, 5.35), extrude=.02)
mtp = Mesh()
for x in np.arange(-20, 20.1, 8.0): mtp.bars([(x, GY + 6, 0)], [(x, GY + 6, 1.35)], .09, lin('#d8d4cc'))
for x in np.arange(-20, 20, 1.2): mtp.box((x + .6, GY + 6, .95), (1.2, .04, .3), lin('#f2c400') if int((x + 20) / 1.2) % 2 else lin('#1c1c1c'))
mtp.obj("KbPita", MATT)
for i, x in enumerate(np.arange(-17, 18, 7.0)):
    mt2 = Mesh(); mt2.box((x, GY + 5.95, .97), (3.0, .03, .26), lin('#f2c400')); mt2.obj(f"KbPitaDasar{i}", MATT)
    txt(f"KbRenov{i}", "RENOVASI", .24, MINK, (x, GY + 5.92, 1.1), extrude=.01)
# puing di lintasan
mpg = Mesh()
for i in range(40):
    x = -34 + 50 * hsh(i * 2.1); y = RIN + 2 + 6 * hsh(i * 4.3)
    mpg.box((x, y, 0), (.5 + 1.4 * hsh(i * 1.1), .5 + 1.2 * hsh(i * 6.3), .2 + .6 * hsh(i * 7.9)), lin('#9a9690') if i % 3 else lin('#b09878'))
mpg.obj("KbPuing", MDIRT)
TARPS = [((-30, -21), lin('#2b5fa8')), ((-19, -10), lin('#3f7d4a')), ((-8, 1), lin('#2b5fa8'))]
def tarp_f(m, t):
    for j, ((x0, x1), col) in enumerate(TARPS):
        xs = np.linspace(x0, x1, 9); zs_ = np.linspace(12, 3, 7); Xg, Zg = np.meshgrid(xs, zs_); q = (12 - Zg) / 9
        Yg = YS - .25 - .55 * q * (.6 + .4 * np.sin(Xg * .7 - t * 3.2 + j * 2)) - .1 * np.sin(Zg * 1.5 + t * 2.1)
        V = np.stack([Xg, Yg, Zg], -1); Q = np.stack([V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]], 2).reshape(-1, 4, 3)
        m.quads(Q, col)
dyn("KbTerpal", MTARP, tarp_f)
EX = {'b': .6, 's': -1.6}
EXC_E = empty("Ekskavator", (16, RIN + 4.5, 0)); EXC_E.rotation_euler = (0, 0, .2)
def exc_f(m, t):
    Y_ = lin('#e3b21c'); D_ = lin('#26282b')
    for sx in (-1, 1): m.box((sx * 1.3, 0, 0), (.8, 4.4, .9), D_)
    m.box((0, -.3, .9), (2.6, 3.2, 1.2), Y_); m.box((-.7, .7, 2.1), (1.1, 1.3, 1.4), lin('#1c2a33')); m.box((0, -1.6, 2.1), (2.4, .6, .8), Y_)
    b, s = EX['b'], EX['s']; p0 = np.array([.4, 1.2, 2.0]); p1 = p0 + 5 * np.array([0, math.cos(b), math.sin(b)]); p2 = p1 + 3.5 * np.array([0, math.cos(b + s), math.sin(b + s)])
    m.bars([p0, p1], [p1, p2], .5, Y_); m.boxes([p2 - Z3 * .5], [1, 0, 0], [0, 1, 0], 1.1, .9, .8, D_); m.box(p2 - Z3 * .45, (.85, .8, .6), lin('#9c9890'))
o = dyn("KbEkskavator", MATT, exc_f); o.parent = EXC_E
# cemara kerucut di pulau taman plaza + bundaran (seperti foto)
def cypress(m, X, Y, s=1.0, seed=0):
    for i, (x, y) in enumerate(zip(X, Y)):
        h = (9 + 4 * hsh(i * 3.3 + seed)) * s; m.bars([(x, y, 0)], [(x, y, 1.5)], .3, lin('#4a3524'))
        for j in range(6):
            q = j / 6; w = (2.2 * (1 - q) + .3) * s
            m.box((x, y, 1.2 + q * h * .9), (w, w, h / 6 + .2), lin('#24451f') if j % 2 else lin('#2c5226'))
mcy = Mesh()
CX = []; CY = []
for side in (-1, 1):
    for k in range(7): CX.append(side * (12 + k * 4.0)); CY.append(-84 - k * 1.2)
    for k in range(5): CX.append(side * (16 + k * 4.5)); CY.append(-112 + k * 1.5)
cypress(mcy, CX, CY, 1.0, 3)
mcy.box((44, -104, 0), (1, 1, .01), (0, 0, 0))
a = np.linspace(0, 2 * np.pi, 33); RB = np.stack([44 + 9 * np.cos(a), -104 + 9 * np.sin(a), np.full(33, .05)], 1); CB = np.array([44., -104., .05])
mcy.quads(np.stack([np.tile(CB, (32, 1)), RB[:-1], RB[1:], RB[1:]], 1), lin('#4f7a34'))
RB2 = RB.copy(); RB2[:, :2] = CB[:2] + (RB[:, :2] - CB[:2]) * .35; RB2[:, 2] = .07
mcy.quads(np.stack([np.tile(CB + [0, 0, .02], (32, 1)), RB2[:-1], RB2[1:], RB2[1:]], 1), lin('#8a6a4a'))
mcy.obj("KbCemara", MATT)
TX, TY = [], []
for j, off in enumerate((40, 47, 55, 64)):
    M_ = segs(off)[0][j % 3::3]
    for i, p in enumerate(M_):
        x = p[0] + (hsh(i * 3.7 + j) - .5) * 5; y = p[1] + (hsh(i * 5.1 + j) - .5) * 5
        if y > -RIN - 30 and not (abs(x) > LST + RIN + 8 and abs(y) < 30): TX.append(x); TY.append(y)
mtr = Mesh(); trees(mtr, TX, TY, 1.2, 21); mtr.obj("KbPohon", MATT)
end_world('kb', b0)

# ======================================================= cahaya per dunia
def dark():
    BG.inputs["Strength"].default_value = 0.0; SUN.data.energy = 0.0; FILL.data.energy = 0.0; HZV.inputs["Density"].default_value = 0.0
def dusk(k=1.0): light(lerp1(30, 3, k), 250, sun=lerp1(4.0, 2.4, k), scol=lerp((1, .95, .88), (1, .55, .3), k), skys=lerp1(.32, .22, k), fill=lerp1(3e3, 500, k), hz=.0011, hcol=lerp((.85, .88, 1.), (1, .72, .5), k))
WORDS = [6, 12, 7, 9, 11, 9, 13, 8, 10, 8, 6, 5, 12, 8, 8, 7, 9, 7, 7, 9]
TIMING = json.load(open(os.path.join(HERE, '..', 'timing.json')))
SHOTS = [(sid, round(b - a, 2)) for sid, a, b in TIMING['SHOTS']]
DUR = dict(SHOTS)
KIT_K = (tuple(OR), tuple(np.array(OR) * .85)); KIT_O = (tuple(lin('#d9dde3')), tuple(lin('#2b3550'))); KIT_GK = (tuple(lin('#2fa84f')), tuple(lin('#1d1d1d')))
def run(p, yaw, t, i, kit, h=1.75, sp=1.0): return ((p[0], p[1], 0), yaw, .6 * sp * math.sin(t * 10 + i), 0., 0., kit[0], kit[1], h)

# ---------- shot ----------
def s01(u, t):
    go('sw'); day(); sw_state(t, page='A', tally=ramp(u, .28, 1.0))
    k = eio(ramp(u, 0, .78))
    return lerp((-70, -150, 110), (60, -3, 21), k), lerp((20, 0, 0), (108, 0, 21), eio(ramp(u, 0, .6))), lerp1(24, 30, k)
def s02(u, t):
    go('sw'); day(); sw_state(t, page='B', rows=ramp(u, 0, .68), dim=ramp(u, .62, .88))
    k = eio(u); return lerp((72, 10, 9), (63, -3, 25), k), lerp((108, 0, 17), (108, -2, 23), k), 30
def s03(u, t):
    go('sw'); day(); sw_state(t, page='B')
    tl = np.array(lerp((30, 0, 0), (-120, 18, 0), eio(ramp(u, .12, 1)))); torn(tuple(tl), 16, t, w=eout(ramp(u, .02, .3)))
    a = t * 7; BALLW.hide_render = False; BALLW.scale = (4, 4, 4); BALLW.location = tuple(tl + np.array([3.2 * math.cos(a), 3.2 * math.sin(a), 6 + 2 * math.sin(t * 3)]))
    k = eout(u); return lerp((70, 2, 24), (-30, -78, 30), k), lerp((108, 0, 22), tuple(tl + np.array([0, 0, 6])), eio(ramp(u, 0, .55))), 26
KIDC = [lin(c) for c in ('#d9433a', '#f2efe8', '#3f8ad0', '#f2c400', '#2f9a5a', '#e07a2f', '#8a4fd0')]
def s04(u, t):
    go('pk'); light(72, 160, sun=5.0, skys=.36, hz=.0008, hcol=(1, .95, .85))
    torn((4, 2, 0), 11, t, w=1 - eout(ramp(u, .1, .55)))
    A, B = np.array([-7., -4, 0]), np.array([9., 3, 0]); ph = u * 2.2; g = int(ph); s = ph - g
    bp = A * (1 - s) + B * s if g % 2 == 0 else B * (1 - s) + A * s; bp[2] = .11 + 1.4 * 4 * s * (1 - s) * .5
    BALLW.hide_render = False; BALLW.location = tuple(bp)
    L = []
    for i in range(7):
        home = np.array([(-12 + 4 * i) + 2 * math.sin(t * .8 + i), -6 + 9 * hsh(i * 3.3) + 1.5 * math.cos(t + i), 0])
        q = home * .6 + bp * .4; d = bp - q; L.append(run(q, math.atan2(d[1], d[0]), t, i, (KIDC[i], (.12, .12, .14)), h=1.35))
    setpl('PkAnak', L, t)
    k = eio(u); return lerp((-22, -16, 1.1), (-14, -12, 1.3), k), lerp((2, 6, 1.6), (4, 6, 1.8), k), 22
def s05(u, t):
    go('pk'); light(72, 160, sun=5.0, skys=.36, hz=.0008, hcol=(1, .95, .85)); setpl('PkAnak', [], t)
    SIGN.location = (12, 27, -2.7 * (1 - pop(ramp(u, .18, .5))))
    if u > .5:
        box_at((17.5, 26.0, max(0.0, 6 * (1 - eout(ramp(u, .52, .76))))), 1.0, .3 + .4 * (1 - eout(ramp(u, .52, .76))))
    x = lerp1(-20, 5, eio(u)); return (x, 8, 2.4), (x + 7, 30, 3.4), 30
def s06(u, t):
    go('pi'); dark()
    k = .3 + .7 * pop(ramp(u, 0, .25)); TROPHY.scale = (k,) * 3; TROPHY.location = (0, 0, .8 + .32 * eout(ramp(u, .05, .35))); TROPHY.rotation_euler = (0, 0, t * .6)
    CONF['on'] = DUR.get('q06a', DUR.get('p06', 3.6)) * .36; upd('PiKonfeti', t)
    set_emit(MY19, OR, 9 * eout(ramp(u, .3, .5))); set_emit(MLIGA, (1, 1, 1), 3 * eout(ramp(u, .4, .6)))
    a = lerp1(-1.85, -1.3, eio(u)); return (4.2 * math.cos(a), 4.2 * math.sin(a), 1.8), (0, 1.0, 1.5 + .4 * eio(u)), 30
def goal_seq(u, t, n, starts, tgts, which, fmt):
    g = min(n - 1, int(u * n)); p = u * n - g; S = np.array(starts[g]); G = np.array(tgts[g])
    pb = ramp(p, .15, .58)
    if p < .58: bp = S * (1 - pb) + G * pb; bp[2] = S[2] * (1 - pb) + G[2] * pb + 1.2 * 4 * pb * (1 - pb)
    else: q = ramp(p, .58, .9); bp = G + np.array([.5 * q, 0, -(G[2] - .12) * eout(q)])
    BALLW.hide_render = False; BALLW.scale = (1.4, 1.4, 1.4); BALLW.location = tuple(bp)
    LG_NET['b'] = 1.0 * math.exp(-((p - .64) / .12) ** 2) * (p > .5); LG_NET['y'] = G[1]; upd('LgJaring', t)
    c = g + (p > .62); lg_score(which, fmt(c))
    kd = np.array(S) + np.array([-1.0, -.4, 0]); dk = G - S
    gk = np.array([53.0, lerp1(0, G[1] * .8, eout(ramp(p, .3, .6))), 0])
    L = [((kd[0], kd[1], 0), math.atan2(dk[1], dk[0]), .9 * math.sin(min(p, .2) * 25), 0., 0., KIT_K[0], KIT_K[1], 1.75),
         ((gk[0], gk[1], 0), math.pi, 0., .25 * eout(ramp(p, .35, .55)) * (p < .8), .7 * ramp(p, .3, .5), KIT_GK[0], KIT_GK[1], 1.8),
         run((S[0] + 5, S[1] + 4, 0), math.pi, t, 2, KIT_O), run((S[0] + 7, S[1] - 5, 0), math.pi, t, 3, KIT_O),
         run((S[0] - 9, S[1] + 8, 0), 0, t, 4, KIT_K), run((S[0] - 12, S[1] - 9, 0), 0, t, 5, KIT_K),
         ((30 - 3 * c, -14, 0), 0., .3 * math.sin(t * 6), .5 * max(0, math.sin(t * 8)) * (p > .62), 1.0 * (p > .62), KIT_K[0], KIT_K[1], 1.75)]
    setpl('LgPl', L, t); return p
def s07(u, t):
    go('lg'); light(55, 200, sun=4.2, skys=.33, fill=3e3)
    goal_seq(u, t, 3, [(36, -6, .11), (34, 7, .11), (38, 1, .11)], [(53.6, -2.4, 1.7), (53.6, 2.8, .6), (53.6, -1.0, 2.0)], 'psgc', lambda c: f"{c} - 0")
    k = eio(u); return tuple(np.array(lerp((60.5, -3.5, 2.4), (60, 3.5, 2.6), k)) + .03 * np.array([math.sin(t * 5), 0, math.sin(t * 7)])), (-20, 0, 3.6), 30
def s16(u, t):
    go('lg'); light(50, 230, sun=4.0, skys=.33, fill=3e3)
    st_ = [(36, -5, .11), (40, 6, .11), (33, 0, .11), (38, -8, .11), (35, 4, .11), (41, -2, .11)]
    tg_ = [(53.6, -2.8, 1.8), (53.6, 2.5, .5), (53.6, 0, 2.1), (53.6, -3, .5), (53.6, 1.5, 1.9), (53.6, -1.5, .9)]
    goal_seq(u, t, 6, st_, tg_, 'psbs', lambda c: f"0 - {c}")
    torn((lerp1(42, 38, u), lerp1(-14, 14, eio(u)), 0), 8, t, w=.9)
    k = eio(u); return lerp((59, 6, 3.2), (58.5, -5, 2.3), k), (-20, 0, 3.6), 27
def s08(u, t):
    go('tg'); dark(); tg_step(0, .5); tg_step(1, eout(ramp(u, .58, .72))); tg_step(2, 0.0)
    k = ramp(u, .2, .6); y = lerp1(3.5, 10.5, eio(k)); z = lerp1(3.8, 6.8, k) + 4 * 4 * k * (1 - k)
    if u > .6: z = 6.8 + .9 * abs(math.sin((u - .6) * 16)) * math.exp(-(u - .6) * 9)
    BALLO.hide_render = False; BALLO.scale = (.8,) * 3; BALLO.location = (0, y, z)
    k2 = eio(u); return lerp((6, -15, 5), (3, -12, 10), k2), lerp((0, 4, 4), (0, 10, 7), k2), 30
def s18(u, t):
    go('tg'); dark(); tg_step(0, .5); tg_step(1, 1.0); tg_step(2, .22 + .18 * (.5 + .5 * math.sin(t * 4)))
    BALLO.hide_render = False; BALLO.scale = (.8,) * 3; BALLO.location = (0, 12.4, 6.8 + .3 * abs(math.sin(t * 3.2)))
    k = eio(u); return lerp((2, 4, 8), (1, -6, 15), k), lerp((0, 12.4, 7), (0, 14, 10), k), 32
def mapday(): light(62, 180, sun=4.0, skys=.3, fill=3e3, hz=.00015)
def maplab(big=True, small=True):
    for o in MAPL_BIG: o.hide_render = not big
    for o in MAPL_SM: o.hide_render = not small
    for o in FOURO: o.hide_render = True
def s09(u, t):
    go('mp'); mapday(); maplab(True, False)
    k = eio(ramp(u, .04, .94)); TRL.update(a=k, b=0., c=0.); upd('MpJejak', t)
    pa = pathA(k); torn(tuple(pa - np.array([0, 0, 1])), 14, t, w=1 - .7 * ramp(u, .9, 1))
    box_at(tuple(pa + np.array([0, 0, 7 + .8 * math.sin(t * 3)])), 4.0, t * 1.5)
    BALLO.hide_render = False; BALLO.scale = (1.3,) * 3; a = t * 6; BALLO.location = tuple(pa + np.array([4 * math.cos(a), 4 * math.sin(a), 10]))
    c = pathA(min(1, k + .06)); return (c[0] - 10, c[1] - 100, 150), (c[0], c[1] - 6, 0), 28
def s13(u, t):
    go('mp'); mapday(); maplab(False, True)
    TRL.update(a=1., b=eout(ramp(u, .1, .38)), c=eout(ramp(u, .45, .75))); upd('MpJejak', t)
    if u < .42: p = pathB(eio(ramp(u, .1, .38)))
    else: p = pathC(eio(ramp(u, .45, .75)))
    box_at(tuple(p + np.array([0, 0, .1])), 1.1, .4)
    for o in FOURO: o.hide_render = u < .76
    FOUR.scale = (max(pop(ramp(u, .76, .9)), .001),) * 3
    k = eio(u); return lerp((38, -122, 30), (47, -120, 28), k), lerp((48, -84, 0), (53, -87, 0), k), 38
def s20(u, t):
    go('mp'); dusk(1.0); HZV.inputs["Density"].default_value = .0003; maplab(True, False)
    TRL.update(a=1., b=1., c=1.); upd('MpJejak', t); emit_strength(MGLOW, 3 + 2 * math.sin(t * 3))
    k = eio(u); return lerp((56, -103, 10), (-20, -300, 360), k), lerp((56, -91, 0), (-40, -20, 0), k), 30
def beach(): light(38, 230, sun=4.0, skys=.34, hz=.0007, hcol=(.9, .92, 1.))
def beach_anim(t):
    upd('BcLaut', t, col=True); upd('BcBendera', t)
    for i, e in enumerate(BOATS[:3]): e.location.z = .06 * math.sin(t * 1.7 + i); e.rotation_euler.x = .03 * math.sin(t * 1.3 + i * 2)
def s10(u, t):
    go('bc'); beach(); beach_anim(t); NETB['lift'] = 0.; upd('BcJaring', t); CR['wave'] = 0; CRAB.location = (0, -30, -5)
    tl = lerp((-30, 40, 0), (2, -6, float(zsand(-6))), eio(ramp(u, 0, .5))); torn(tl, 9, t, w=1 - eout(ramp(u, .45, .8)))
    if u > .42: box_at((2, -6, float(zsand(-6)) + 5 * (1 - eout(ramp(u, .45, .66)))), 1.0, .5)
    k = eio(u); return lerp((-6, -15, .7), (-3, -14, .8), k), lerp((2, 4, 1.4), (3, 4, 1.6), k), 24
def s11(u, t):
    go('bc'); beach(); beach_anim(t); NETB['lift'] = eio(ramp(u, .3, .9)); upd('BcJaring', t)
    cx = lerp1(-1.0, .8, eio(ramp(u, 0, .7))); CR['ph'] = t * 9 * (u < .72); CR['wave'] = ramp(u, .45, .6)
    CRAB.location = (cx, -8, float(zsand(-8)) + .085); CRAB.rotation_euler = (0, 0, .15 * math.sin(t * 2)); upd('RjKaki', t)
    return (cx - .25, -9.2, .24), (cx, -8, .12), 30
def s12(u, t):
    go('kb'); light(48, 210, sun=3.4, skys=.38, hz=.0012, hcol=(.9, .9, .92))
    EX['b'] = .55 + .25 * math.sin(t * 1.3); EX['s'] = -1.6 + .3 * math.sin(t * 1.3 + 1); upd('KbEkskavator', t); upd('KbTerpal', t)
    k = eio(u); return lerp((0, -112, 2.0), (-4, -60, 34), k), lerp((0, -92, 3.6), (-8, RIN + 16, 6), eio(ramp(u, .1, .9))), 22
def s14(u, t):
    go('sw'); day(); sw_state(t, page='B', banner=ramp(u, .45, .85))
    box_at((KD_SW[0], KD_SW[1], 9 * (1 - eout(ramp(u, .12, .42)))), 2.4, .2)
    k = eio(u); return lerp((-110, 120, 80), (-90, 80, 50), k), lerp((-10, -30, 0), (-10, -46, 2), k), 24
def s15(u, t):
    go('sw'); day(); sw_state(t, page='B', pitch_tally=ramp(u, 0, .95))
    k = eio(u); return lerp((-52, -30, 3.2), (8, -34, 5.5), k), lerp((-20, -12, 3), (24, -12, 4), k), 24
def s17(u, t):
    go('sw'); day(); sw_state(t, page='B', crack=ramp(u, .15, .6), rib=ramp(u, .6, .95))
    k = eio(u); return lerp((50, 4, 22), (62, -4.5, 24.5), k), (108, -4.5, 24), 32
def s19(u, t):
    go('sw'); dusk(eio(u)); sw_state(t, page='B', banner=1., night=ramp(u, .3, .8))
    box_at(KD_SW, 1.0, .2); torn((0, 0, 0), 13, t, w=eout(ramp(u, .2, .5)), spin=.6)
    k = eio(u); return lerp((-21.5, -43.0, 1.0), (-34, -64, 26), k), lerp((-20, -46.9, .4), (0, 0, 13), eio(ramp(u, .05, .8))), lerp1(24, 26, k)

def sub(f, a, b): return lambda u, t: f(a + (b - a) * u, t)
def p02a(u, t):
    go('sw'); day(); sw_state(t, page='B', rows=ramp(u, 0, .9))
    k = eio(u); return lerp((72, 10, 9), (64, -2, 24), k), lerp((108, 0, 17), (108, -1, 28), k), 30
def p02b(u, t):
    go('sw'); day(); sw_state(t, page='B', dim=.5 * ramp(u, .15, .6))
    k = eio(u); return lerp((64, -2, 26), (70, -1, 16), k), lerp((108, -1, 26), (108, -1, 13.5), k), lerp1(30, 31, k)
def p05a(u, t):
    go('pk'); light(72, 160, sun=5.0, skys=.36, hz=.0008, hcol=(1, .95, .85)); setpl('PkAnak', [], t); SIGN.location = (12, 27, -2.7)
    k = eio(u); return lerp((-60, -70, 45), (-35, -45, 22), k), lerp((0, 20, 2), (0, 30, 3), k), 26
def p07a(u, t):
    go('lg'); light(55, 200, sun=4.2, skys=.33, fill=3e3); lg_score('psgc', '0 - 0'); LG_NET['b'] = 0; upd('LgJaring', t)
    BALLW.hide_render = False; BALLW.scale = (1.4,) * 3; BALLW.location = (0, 0, .15)
    L = [run(((-6 - 4 * i) if i < 5 else (6 + 4 * (i - 5)), -12 + 6 * (i % 5) + 1.2 * math.sin(t + i), 0), 0 if i < 5 else math.pi, t, i, KIT_K if i < 5 else KIT_O, sp=.4) for i in range(10)]
    setpl('LgPl', L, t)
    k = eio(u); return lerp((-90, -70, 40), (-75, -30, 18), k), lerp((-30, 0, 2), (-55, 0, 6), k), 26
def p09b(u, t):
    go('mp'); mapday(); maplab(True, False); TRL.update(a=1., b=0., c=0.); upd('MpJejak', t)
    pa = pathA(1.0); torn(tuple(pa - np.array([0, 0, 1])), 14 * (1 - .6 * u), t, w=1 - ramp(u, .5, .95))
    box_at(tuple(np.array([*CITY['kdl'], 1.6]) + np.array([0, 0, 6 * (1 - eout(ramp(u, 0, .5)))])), 4.0, .4)
    c = np.array([*CITY['kdl'], 0.]); k = eio(u); return tuple(c + lerp((-15, -90, 110), (-6, -40, 45), k)), tuple(c + np.array([0, 8, 0])), 30
def p10b(u, t):
    go('bc'); beach(); beach_anim(t); NETB['lift'] = 0.; upd('BcJaring', t); CRAB.location = (0, -30, -5)
    box_at((2, -6, float(zsand(-6))), 1.0, .5)
    k = eio(u); return lerp((0, -4, 1.6), (4, 0, 2.4), k), lerp((9, 12, 3), (12, 24, 3.6), k), 26
def p13b(u, t):
    go('mp'); mapday(); maplab(False, True); TRL.update(a=1., b=1., c=1.); upd('MpJejak', t)
    box_at(tuple(pathC(1.) + np.array([0, 0, .1])), 1.1, .4)
    for o in FOURO: o.hide_render = False
    FOUR.scale = (max(pop(ramp(u, 0, .4)), .001),) * 3
    c = np.array([*CITY['solo'], 0.]); k = eio(u); return tuple(c + lerp((2, -22, 16), (4, -16, 11), k)), tuple(c + np.array([5, -1, 1])), 32
def p14b(u, t):
    go('sw'); day(); sw_state(t, page='B', banner=1.); box_at(KD_SW, 2.4, .2)
    k = eio(u); return lerp((-10, -150, 70), (40, -140, 45), k), lerp((20, -20, 0), (70, -60, 20), k), 24
def p15b(u, t):
    go('sw'); day(); sw_state(t, page='B', pitch_tally=lerp1(.8, 1.0, u))
    k = eio(u); return lerp((KX - 3, TBY - 14, 3.5), (KX - 1, TBY - 10, 4.5), k), (KX, TBY, 4.5), 30
def p16b(u, t):
    go('lg'); light(50, 230, sun=4.0, skys=.33, fill=3e3); lg_score('psbs', '0 - 6'); LG_NET['b'] = 0; upd('LgJaring', t); setpl('LgPl', [], t)
    torn((lerp1(-52, -56, u), lerp1(-12, -9, u), 0), 8, t, w=.9)
    k = eio(u); return lerp((-40, -8, 6), (-43, -.5, 7), k), (-62.6, 0, 7.4), 28
def v2ru(u, t):
    # v2: dua kali runner-up. Bola oranye melompat ke anak tangga KASTA KEDUA, mentok, jatuh lagi; dua kali.
    go('tg'); dark(); tg_step(0, .5); tg_step(2, 0.0)
    hop = lambda a, b: math.sin(math.pi * ramp(u, a, b))
    h = max(hop(.12, .42), .85 * hop(.52, .82))
    y = 3.5 + 3.2 * h; z = 3.8 + 3.6 * h
    near = max(1 - abs(u - .27) * 14, 1 - abs(u - .67) * 14, 0)
    tg_step(1, .06 + .35 * near)
    if u > .82: z = 3.8 + .5 * abs(math.sin((u - .82) * 18)) * math.exp(-(u - .82) * 10)
    BALLO.hide_render = False; BALLO.scale = (.8,) * 3; BALLO.location = (0, y, z)
    k = eio(u); return lerp((5, -13, 6), (4, -11, 8), k), lerp((0, 5, 5), (0, 7, 6), k), 30
def v2badai(u, t):
    # v2: "justru di situ badainya mulai" — pusaran tumbuh di tengah lapangan Sriwedari, siang
    go('sw'); day(); sw_state(t, page='B', banner=1.)
    torn((0, 0, 0), lerp1(4, 17, eout(ramp(u, .05, .8))), t, w=eout(ramp(u, 0, .3)), spin=1.2)
    k = eio(u); return lerp((-30, -40, 3), (-40, -52, 9), k), (0, 0, lerp1(5, 9, k)), 24
def p17a(u, t):
    go('sw'); day(); sw_state(t, page='B', crack=ramp(u, .1, .75))
    k = eio(u); return lerp((56, 4, 24), (64, -2, 26), k), (108, -2, 26), 32
def p17b(u, t):
    go('sw'); day(); sw_state(t, page='B', crack=1., rib=ramp(u, .05, .7))
    k = eio(u); return lerp((60, -3, 24), (62, -4.5, 24.5), k), (108, -4.5, 24), 32
STATE = {'p01': s01, 'p02a': p02a, 'p02b': p02b, 'p03': s03, 'p04': s04, 'p05a': p05a, 'p05b': s05, 'p06': s06,
         'p07a': p07a, 'p07b': s07, 'p08': s08, 'p09a': sub(s09, 0, .62), 'p09b': p09b, 'p10a': s10, 'p10b': p10b, 'p11': s11,
         'p12': s12, 'p13a': sub(s13, 0, .76), 'p13b': p13b, 'p14a': s14, 'p14b': p14b, 'p15a': sub(s15, 0, .8), 'p15b': p15b,
         'p16a': sub(s16, .5, 1.0), 'p16b': p16b, 'p17a': p17a, 'p17b': p17b, 'p18': s18, 'p19': s19, 'p20': s20}
# v2 (script storytelling): 29 shot berawalan q, urutan paradoks → kilas balik → masalahnya/jadi → taruhan
STATE.update({'q01a': sub(s12, 0, .35), 'q01b': s14, 'q02': s01, 'q03': p02b, 'q04': s03, 'q05a': s04, 'q05b': s05,
              'q06a': s06, 'q06b': v2ru, 'q07a': s07, 'q07b': s08, 'q08a': sub(s09, 0, .62), 'q08b': p09b, 'q09a': p10b, 'q09b': s11,
              'q10': sub(s12, .3, 1.0), 'q11a': sub(s13, 0, .76), 'q11b': p13b, 'q12a': p14b, 'q12b': v2badai,
              'q13a': sub(s15, 0, .8), 'q13b': p15b, 'q14a': sub(s16, .5, 1.0), 'q14b': p16b, 'q15a': p17a, 'q15b': p17b,
              'q16': s18, 'q17': s19, 'q18': s20})
PINB_V2 = {'q01a': 's12', 'q01b': 's14', 'q02': 's01', 'q03': 's02', 'q04': 's03', 'q05b': 's05', 'q06a': 's06', 'q06b': 's08',
           'q07a': 's07', 'q07b': 's08', 'q08a': 's09', 'q08b': 's09', 'q09b': 's11', 'q10': 's12', 'q11a': 's13', 'q11b': 's13',
           'q12a': 's14', 'q12b': 's16', 'q13a': 's15', 'q13b': 's15', 'q14a': 's16', 'q14b': 's07', 'q15a': 's17', 'q15b': 's17',
           'q16': 's18', 'q17': 's19', 'q18': 's20'}
PINB = {'p01': 's01', 'p02a': 's02', 'p02b': 's02', 'p03': 's03', 'p05b': 's05', 'p06': 's06', 'p07a': 's07', 'p07b': 's07', 'p08': 's08',
        'p09a': 's09', 'p09b': 's09', 'p10a': 's10', 'p11': 's11', 'p12': 's12', 'p13a': 's13', 'p13b': 's13', 'p14a': 's14', 'p14b': 's14',
        'p15a': 's15', 'p15b': 's15', 'p16a': 's16', 'p16b': 's07', 'p17a': 's17', 'p17b': 's17', 'p18': 's18', 'p19': 's19', 'p20': 's20'}
PINB.update(PINB_V2)

def pins(sid):
    P = lambda p: project(cam, tuple(p))
    if sid == 's01': return {'layar': P((108, 0, 21))}
    if sid in ('s02', 's17'): return {'kendal': P(wpos(ROW[0])), 'kedua': P(wpos(ROW[1])), 'persis': P(wpos(ROW[7]))}
    if sid in ('s03', 's10', 's16'): return {'pusaran': P(wpos(TORN, (0, 0, 4)))}
    if sid == 's05': return {'papan': P(wpos(SIGN, (0, 0, 1.6))), 'kardus': P(wpos(BOXE, (0, 0, .5)))}
    if sid == 's06': return {'piala': P(wpos(TROPHY, (0, 0, .6)))}
    if sid == 's07': return {'skor': P((-62.6, 0, 7.6))}
    if sid in ('s08', 's18'): return {'bola': P(wpos(BALLO)), 'puncak': P((0, 13.9, 7.45))}
    if sid in ('s09', 's20'): return {'pekanbaru': P((*CITY['pku'], 6)), 'kendal': P((*CITY['kdl'], 3)), 'solo': P((*CITY['solo'], 3))}
    if sid == 's11': return {'rajungan': P(wpos(CRAB, (0, 0, .1)))}
    if sid == 's12': return {'gerbang': P((0, -92, 5.3)), 'tribun': P((-10, RIN + 16, 8))}
    if sid == 's13': return {'semarang': P((*CITY['smg'], 3)), 'solo': P((*CITY['solo'], 3))}
    if sid in ('s14', 's19'): return {'kardus': P(wpos(BOXE, (0, 0, 1))), 'menara': P((112, -80, 50))}
    if sid == 's15': return {'nol': P((KX, TBY, 8.6))}
    return {}

setup_render(RES, 32, 'JPEG'); sc.render.image_settings.quality = 88
cam, cd = camera(); cd.clip_start = .03; cd.clip_end = 5000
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
        bpy.context.view_layer.update(); P_.append(pins(PINB.get(sid, '')))
        if FSTEP == 0:
            if f not in KEY: continue
        elif f % FSTEP and f != n - 1: continue
        sc.render.filepath = os.path.join(od, f"f{f:04d}.jpg"); bpy.ops.render.render(write_still=True)
    json.dump({'n': n, 'fps': FPS, 'dur': dur, 'pins': P_}, open(os.path.join(od, 'pins.json'), 'w'))
    print(f"{sid} {n} frame {time.time() - ts:.1f} dtk", flush=True)
print(f"total {time.time() - TS0:.1f} dtk")
