# Animasi 3D Persis Solo: 19 shot, semua bergerak (kamera + objek), tanpa teks HTML.
# Dunia (dibangun baru, ilustrasi): Manahan malam + kota, lapangan 1923, ruang rapat 1930, lemari trofi, tribun bendera.
# Tiap dunia satu collection; dinyalakan per shot. Tiap shot = fungsi sNN(u, t), u 0..1 sepanjang shot.
#   Blender -b --factory-startup --python persis.py -- <out> [RES%] [id,..|all] [langkah] [fps]
# Keluaran: <out>/<id>/f0000.jpg … + pins.json (titik 3D → piksel 1080×1920, untuk label HTML nanti) + durasi.json
import bpy, sys, os, math, time, json, numpy as np
from mathutils import Vector, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'kit.py')).read())
TS0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/persis"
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
def mat_emit_attr(name, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = 'c'
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); nt.links.new(at.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = strength
    return m
def set_strength(m, s):
    next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = s
def mat_glass(name):
    m = mat_solid(name, (.75, .82, .85), rough=.03, spec=.9)
    next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = .16
    for k, v in (("surface_render_method", 'BLENDED'), ("blend_method", 'BLEND')):
        try: setattr(m, k, v)
        except Exception: pass
    return m
def smooth(o):
    try: o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.update()
    except Exception as e: print('smooth', e)
def ball(name, r, col, loc):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=24, ring_count=12, location=loc)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(mat_solid(name, col, .5)); smooth(o); return o
def lathe(m, prof, c, seg=28, col=(1, .8, .3)):
    a = np.linspace(0, 2 * np.pi, seg + 1); ca, sa = np.cos(a), np.sin(a); Q = []
    for i in range(len(prof) - 1):
        (r0, z0), (r1, z1) = prof[i], prof[i + 1]
        for j in range(seg):
            Q.append([[r0 * ca[j], r0 * sa[j], z0], [r0 * ca[j + 1], r0 * sa[j + 1], z0], [r1 * ca[j + 1], r1 * sa[j + 1], z1], [r1 * ca[j], r1 * sa[j], z1]])
    m.quads(np.asarray(Q) + np.asarray(c, float), col)

# objek dinamis: topologi tetap, titik dihitung ulang tiap frame
DYN = {}
def dyn(name, mat, f):
    m = Mesh(); f(m, 0.0); o = m.obj(name, mat); DYN[name] = (o, f); return o
def upd(name, t):
    o, f = DYN[name]; m = Mesh(); f(m, t)
    o.data.vertices.foreach_set('co', np.concatenate(m.V).astype(np.float32).ravel()); o.data.update()

def person(m, b, yaw, sw=0.0, jump=0.0, arms=0.0, shirt=(.8, .8, .8), shorts=(.1, .1, .1), skin=(.42, .28, .18), h=1.75, hat=None):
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
    if hat is not None:
        m.boxes([hd + Z3 * .26 * s], [r], [f], .4 * s, .4 * s, .03 * s, hat); m.boxes([hd + Z3 * .27 * s], [r], [f], .23 * s, .25 * s, .11 * s, hat)

def ring(A, B, N, n=4.0):   # superelips (persegi membulat), titik berjarak sama + normal keluar
    th = np.linspace(0, 2 * np.pi, 8001); c, s = np.cos(th), np.sin(th)
    x = A * np.sign(c) * np.abs(c) ** (2 / n); y = B * np.sign(s) * np.abs(s) ** (2 / n)
    L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))]); q = np.linspace(0, L[-1], N, endpoint=False)
    P = np.stack([np.interp(q, L, x), np.interp(q, L, y), np.zeros(N)], 1)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    return P, T, np.stack([T[:, 1], -T[:, 0], 0 * T[:, 0]], 1)

COLS = {}
def end_world(name, before):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); COLS[name] = c
    for o in list(bpy.data.objects):
        if o not in before:
            for uc in list(o.users_collection): uc.objects.unlink(o)
            c.objects.link(o)
WPLAIN = bpy.data.worlds.new("Polos"); WPLAIN.use_nodes = True
def show(name, wcol, ws=1.0):
    for k, c in COLS.items(): c.hide_render = (k != name)
    if name == 'man': sc.world = WDAY          # Manahan siang: langit fisik
    else: sc.world = WPLAIN; world(wcol, ws)
def hide(objs, h):
    for o in objs: o.hide_render = h

RED, DRED, GOLD = np.array(lin('#C8102E')), np.array(lin('#6E0B12')), lin('#E8B04A')
MTXT = mat_emit("TeksPutih", (1, 1, 1), 5); MRED = mat_emit("TeksMerah", lin('#FF2E3C'), 9); MPTS = mat_emit("TeksPoin", GOLD, 5)

# ======================================================= MANAHAN (malam) + kota
b0 = set(bpy.data.objects)
A0, B0, NP, D, H, NR = 60.5, 42.0, 760, .85, .42, 30
P0, T0r, N0 = ring(A0, B0, NP)
mt = Mesh()
for k in range(NR):
    zi = 1.0 + k * H; a = P0 + N0 * (k * D); b = P0 + N0 * ((k + 1) * D); a1, b1 = np.roll(a, -1, 0), np.roll(b, -1, 0); Zk = np.array([0, 0, zi])
    mt.quads(np.stack([a + Zk, a1 + Zk, b1 + Zk, b + Zk], 1), lin('#5d5b58'))
    zp = np.array([0, 0, 0 if k == 0 else zi - H]); mt.quads(np.stack([a + zp, a1 + zp, a1 + Zk, a + Zk], 1), lin('#45433f'))
off = NR * D + .2; P1 = P0 + N0 * off; P1n = np.roll(P1, -1, 0); ztop = 1 + NR * H + 1.5
# fasad ala Manahan (foto referensi): kaki beton, layar emas berpola, pita merah di atas
Zf = lambda z: np.array([0, 0, z])
mt.quads(np.stack([P1, P1n, P1n + Zf(2.5), P1 + Zf(2.5)], 1), lin('#5b5a57'))
mt.quads(np.stack([P1 + Zf(2.5), P1n + Zf(2.5), P1n + Zf(11), P1 + Zf(11)], 1), lin('#b8944e'))
mt.quads(np.stack([P1 + Zf(11), P1n + Zf(11), P1n + Zf(ztop), P1 + Zf(ztop)], 1), lin('#C8102E'))
mt.quads(np.stack([P1 + Zf(2.3), P1n + Zf(2.3), P1n + Zf(2.9), P1 + Zf(2.9)], 1) + N0[:, None] * .05, lin('#C8102E'))
mt.obj("Tribun", mat_attr("Beton", rough=.85, vary=.25, bump=.15, nscale=3))
keep = (np.arange(NP) % 38) != 0
SP = np.concatenate([(P0 + N0 * ((k + .55) * D))[keep] + [0, 0, 1.0 + k * H] for k in range(NR)])
STa = np.concatenate([T0r[keep]] * NR); SNa = np.concatenate([N0[keep]] * NR); ns = len(SP)
SCOL = np.where((hsh(np.arange(ns)) < .15)[:, None], DRED, RED)
ms = Mesh(); ms.boxes(SP, STa, SNa, .44, .40, .42, SCOL); SEAT1 = ms.obj("Kursi", mat_attr("Kursi", rough=.4, spec=.6, coat=.3))
# kursi stadion lain (final 2021 di Pakansari, tandang ke Persita): warna netral ilustrasi, bukan warna asli
SCOL2 = np.where((hsh(np.arange(ns) * 1.3) < .55)[:, None], np.array(lin('#2F4A7A')), np.array(lin('#8C9098')))
ms2 = Mesh(); ms2.boxes(SP, STa, SNa, .44, .40, .42, SCOL2); SEAT2 = ms2.obj("KursiNetral", mat_attr("KursiN", rough=.4, spec=.6, coat=.3))
occ = hsh(np.arange(ns) * 1.7 + 3) < .7
CP, CT, CN = SP[occ], STa[occ], SNa[occ]; nc = len(CP); hc = hsh(np.arange(nc) * 2.3 + 1)
CC = np.where((hc < .62)[:, None], np.array(lin('#D0162B')), np.where((hc < .82)[:, None], np.array(lin('#151515')), np.where((hc < .93)[:, None], np.array(lin('#E8E4DC')), np.array(lin('#2B3E6B')))))
CSK = np.where((hsh(np.arange(nc) * 4.1) < .5)[:, None], np.array(lin('#8A5A3C')), np.array(lin('#6B4430')))
PH = hsh(np.arange(nc) * 5.1) * 6.28
CC2 = np.where((hc < .6)[:, None], np.array(lin('#5B2A86')), np.where((hc < .78)[:, None], np.array(lin('#E8E4DC')), np.where((hc < .9)[:, None], np.array(lin('#151515')), np.array(lin('#D0162B')))))
ST = {'stand': 0., 'cheer': 0., 'cc': CC}
def crowd_f(m, t):
    s, ch = ST['stand'], ST['cheer']; z = .42 + s * .3 + ch * np.abs(np.sin(t * 7.5 + PH)) * .28
    base = CP + np.outer(z, Z3) - CN * .05
    m.boxes(base, CT, CN, .4, .26, .52 + .2 * s, ST['cc']); m.boxes(base + Z3 * (.54 + .2 * s), CT, CN, .19, .21, .23, CSK)
CROWD = dyn("Penonton", mat_attr("Baju", rough=.8), crowd_f)
Pi, Po = P0 + N0 * 14, P0 + N0 * 27; Pin, Pon = np.roll(Pi, -1, 0), np.roll(Po, -1, 0)
mr = Mesh(); mr.quads(np.stack([Pi + [0, 0, 24], Pin + [0, 0, 24], Pon + [0, 0, 21], Po + [0, 0, 21]], 1), lin('#c9ccd1'))
mr.quads(np.stack([Pi + [0, 0, 22.8], Pin + [0, 0, 22.8], Pin + [0, 0, 24], Pi + [0, 0, 24]], 1), lin('#26282d'))
mr.obj("Atap", mat_attr("Atap", rough=.5, metal=.3))
j = np.arange(0, NP, 19); Pc = P0[j] + N0[j] * (NR * D + .1)
mk = Mesh(); mk.bars(Pc, Pc + [0, 0, 21], .6, lin('#2c2e33')); mk.bars(Pc + [0, 0, 21], P0[j] + N0[j] * 14 + [0, 0, 24], .45, lin('#3a3c42'))
mk.obj("Rangka", mat_attr("Baja", rough=.4, metal=.75))
j2 = np.arange(0, NP, 4); ml = Mesh(); ml.boxes(P0[j2] + N0[j2] * 14.4 + [0, 0, 22.5], T0r[j2], N0[j2], .9, .25, .18, (1, .92, .8))
MLR = mat_emit_attr("LampuAtap", 6.0); ml.obj("LampuAtap", MLR)
mp = Mesh(); bw = 105 / 18
for i in range(18): mp.box((-52.5 + bw * (i + .5), 0, -.02), (bw, 68, .02), lin('#2f6b2a') if i % 2 else lin('#3c7f34'))
mp.box((0, 0, -.06), (150, 110, .04), lin('#2a5e26')); mp.box((0, 0, -.4), (5000, 5000, .3), lin("#5f6650"))
mp.obj("Lapangan", mat_attr("Rumput", rough=.9, vary=.15, bump=.3, nscale=40))
mlz = Mesh(); LW = (.92, .92, .92)
def ln(p, q, m_=None, th=.12): (m_ or mlz).bars([p], [q], th, LW)
for sx in (-1, 1):
    ln((sx * 52.5, -34, 0), (sx * 52.5, 34, 0)); ln((sx * 36, -20.16, 0), (sx * 36, 20.16, 0)); ln((sx * 47, -9.16, 0), (sx * 47, 9.16, 0))
    for sy in (-1, 1): ln((sx * 52.5, sy * 20.16, 0), (sx * 36, sy * 20.16, 0)); ln((sx * 52.5, sy * 9.16, 0), (sx * 47, sy * 9.16, 0))
ln((-52.5, -34, 0), (52.5, -34, 0)); ln((-52.5, 34, 0), (52.5, 34, 0)); ln((0, -34, 0), (0, 34, 0))
cc = [(9.15 * math.cos(a), 9.15 * math.sin(a), 0) for a in np.linspace(0, 2 * np.pi, 49)]
for p, q in zip(cc[:-1], cc[1:]): ln(p, q)
for sx in (-1, 1):
    for sy in (-1, 1): mlz.bars([(sx * 52.5, sy * 3.66, 0)], [(sx * 52.5, sy * 3.66, 2.44)], .12, (1, 1, 1))
    mlz.bars([(sx * 52.5, -3.66, 2.44)], [(sx * 52.5, 3.66, 2.44)], .12, (1, 1, 1))
mlz.obj("Garis", mat_attr("Kapur", rough=.6))
TOW, MTH = [], []; mtw = Mesh()
for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
    bb = np.array([sx * 84, sy * 64, 0.]); dv = -np.array([sx, sy, 0]) / math.sqrt(2); Tt = np.array([-dv[1], dv[0], 0])
    for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)): mtw.bars([bb + [dx * 1.5, dy * 1.5, 0]], [bb + [dx * .5, dy * .5, 46]], .35, lin('#4a4c52'))
    mh = Mesh(); mh.boxes([bb + [0, 0, 45]], [Tt], [dv], 9, .6, 5, (1, 1, 1)); m_ = mat_emit(f"KepalaLampu{i}", (1, .96, .88), 12); mh.obj(f"KepalaLampu{i}", m_); MTH.append(m_)
    TOW.append([lamp('SPOT', f"Sorot{i}_{k}", tuple(bb + [0, 0, 47.5] + dv * 1.2 + Tt * (k - .5) * 3), (sx * (22 - 16 * k), sy * (12 + 8 * k), 0), 4.0e5, (1, .97, .92), size=1.0, spot=(math.radians(55), .4)) for k in range(2)])
mtw.obj("Menara", mat_attr("BajaMenara", rough=.5, metal=.6))
def towers(lv):
    for i, l in enumerate(lv):
        for L in TOW[i]: L.data.energy = 5.0e4 * l          # siang: sorot hanya aksen
        set_emit(MTH[i], (1, .96, .88), 12 * l + .02)
# langit siang (Nishita/terbaru) + matahari
WDAY = bpy.data.worlds.new("LangitSiang"); WDAY.use_nodes = True; wn = WDAY.node_tree
SKYBG = next(n for n in wn.nodes if n.type == "BACKGROUND")
SUN_EL, SUN_AZ = math.radians(38), math.radians(215)
sky = wn.nodes.new("ShaderNodeTexSky")
for t_ in [i.identifier for i in sky.bl_rna.properties["sky_type"].enum_items]:
    if t_ not in ('PREETHAM', 'HOSEK_WILKIE'): sky.sky_type = t_; break
for k_, v_ in (("sun_disc", False), ("sun_elevation", SUN_EL), ("sun_rotation", SUN_AZ), ("altitude", 200.0), ("air_density", 1.2), ("dust_density", 1.6)):
    try: setattr(sky, k_, v_)
    except Exception: pass
wn.links.new(sky.outputs[0], SKYBG.inputs["Color"]); SKYBG.inputs["Strength"].default_value = .32
SUN = lamp('SUN', "Matahari", (0, 0, 200), None, 4.6, (1, .95, .88)); SUN.data.angle = math.radians(1.2)
SUN.rotation_euler = (math.pi / 2 - SUN_EL, 0, SUN_AZ + math.pi / 2)
FILL = lamp('AREA', "IsiManahan", (0, 0, 90), (0, 0, 0), 6.0e3, (.82, .86, 1.0), size=160, shadow=False)
haze(.00045, (.78, .86, 1.0), size=(900, 900, 100), loc=(0, 0, 48))
# layar besar timur (menghadap -x)
SX = 73.6; ROT_E = (math.pi / 2, 0, -math.pi / 2)
m_ = Mesh(); m_.box((SX + .4, 0, 14.8), (1.0, 21, 9.6), (1, 1, 1)); m_.obj("LayarRangka", mat_solid("LayarR", (.03, .03, .035), .6))
m_ = Mesh(); m_.boxes([(SX - .15, 0, 15.3)], [(0, 1, 0)], [(1, 0, 0)], 20, .1, 8.6, (1, 1, 1)); MSCR = mat_emit("LayarIsi", (.02, .03, .08), 1.2); m_.obj("LayarIsi", MSCR)
SCR_A = txt("LayarA", "", 1.9, MTXT, (SX - .35, 0, 22.0), ROT_E)
SCR_B = txt("LayarB", "", 4.2, MPTS, (SX - .35, 0, 18.6), ROT_E)
SCR_C = txt("LayarC", "", 1.3, MTXT, (SX - .35, 0, 16.2), ROT_E)
# papan klasemen raksasa di tengah lapangan (menghadap -y)
BOARD = empty("Papan"); BOBJ = []
def bchild(o, parent=None): o.parent = parent or o.parent or BOARD; BOBJ.append(o); return o   # jangan timpa induk baris
# Data: klasemen akhir Super League 2025/26 (I.League, lewat template Wikipedia): 13–18, SG, poin
m_ = Mesh(); m_.box((0, .3, 0), (34, .6, 31.0), (1, 1, 1)); bchild(m_.obj("PapanRangka", mat_solid("PapanR", (.012, .012, .016), .5)))
bchild(txt("PapanJudul", "KLASEMEN AKHIR 2025/26", 1.7, MTXT, (0, -.06, 29.0)))
bchild(txt("KolSG", "SG", 1.1, MTXT, (8, -.06, 25.9))); bchild(txt("KolPoin", "POIN", 1.1, MTXT, (14, -.06, 25.9), align='RIGHT'))
SLOT = {13: 23.2, 14: 19.6, 15: 16.0, 16: 12.4, 17: 8.8, 18: 5.2}
for s_ in SLOT: bchild(txt(f"Slot{s_}", str(s_), 2.2, MTXT, (-14.6, -.06, SLOT[s_])))
MRZ = mat_emit("ZonaMerah", lin('#8E0A14'), 1.5); m_ = Mesh(); m_.box((1.6, -.04, 3.5), (30.4, .04, 10.7), (1, 1, 1)); bchild(m_.obj("ZonaMerah", MRZ))
m_ = Mesh(); m_.box((1.6, -.07, 14.15), (30.4, .04, .22), (1, 1, 1)); bchild(m_.obj("GarisDegradasi", mat_emit("GarisDeg", lin('#FF2E3C'), 6)))
def panel(name, w, mat, parent):
    m_ = Mesh(); m_.box((0, -.5, -1.4), (w, .5, 2.8), (1, 1, 1)); return bchild(m_.obj(name, mat), parent)
ROWS = {}; MROW = {}
TEAMS = (('persijap', 'Persijap', 13, '#2A2A30', .6, '-14', '36'), ('madura', 'Madura United', 14, '#2A2A30', .6, '-17', '35'),
         ('psm', 'PSM Makassar', 15, '#2A3246', 1.0, '-10', '34'), ('persis', 'Persis Solo', 16, '#C8102E', 1.3, '-20', '34'),
         ('semen', 'Semen Padang', 17, '#2A2228', .5, '-43', '20'), ('psbs', 'PSBS Biak', 18, '#2A2228', .5, '-64', '18'))
for key, nm, slot, col, st_, sg, pt in TEAMS:
    e = bchild(empty(f"Baris_{key}", (2, 0, SLOT[slot]))); ROWS[key] = e; MROW[key] = mat_emit(f"Baris_{key}", lin(col), st_)
    if key != 'persis':
        p_ = panel(f"Panel_{key}", 26, MROW[key], e); p_.location = (0, 0, 0)
        bchild(txt(f"Nama_{key}", nm, 1.9, MTXT, (-12, -.8, 0), align='LEFT', parent=e))
        bchild(txt(f"SG_{key}", sg, 1.9, MTXT, (6, -.8, 0), parent=e))
        o_ = bchild(txt(f"Poin_{key}", pt, 2.3, MPTS, (12, -.8, 0), align='RIGHT', parent=e))
        if key == 'psm': PTS_PSM = o_
PL = panel("PersisKiri", 16, MROW['persis'], ROWS['persis']); PL.location = (-5, 0, 0)
PR = panel("PersisKanan", 10, MROW['persis'], ROWS['persis']); PR.location = (8, 0, 0)
bchild(txt("Nama_persis", "Persis Solo", 1.9, MTXT, (-7, -.8, 0), align='LEFT', parent=PL))
bchild(txt("SG_persis", "-20", 1.9, MTXT, (-2, -.8, 0), parent=PR))
PTS_PER = bchild(txt("Poin_persis", "34", 2.3, MPTS, (4, -.8, 0), align='RIGHT', parent=PR))
STAMP = bchild(txt("Stempel", "DEGRADASI", 4.4, MRED, (0, -1.4, 7.0), (math.pi / 2, .12, 0), extrude=.15))
# kota + jalan + mobil
# Kota rendah ala Solo (ilustrasi dari foto udara Manahan): rumah 1–2 lantai beratap genteng, pohon rimbun,
# kompleks olahraga (velodrome, lapangan tenis, kolam, GOR), parkir, patung panahan. Tanpa gedung tinggi.
def cube_sphere(n=3):
    g = np.linspace(-1, 1, n); Q = []
    for ax in range(3):
        for s_ in (-1, 1):
            for a_ in range(n - 1):
                for b_ in range(n - 1):
                    pts = []
                    for p_, q_ in ((a_, b_), (a_ + 1, b_), (a_ + 1, b_ + 1), (a_, b_ + 1)):
                        v = [0., 0., 0.]; v[ax] = s_; v[(ax + 1) % 3] = g[p_]; v[(ax + 2) % 3] = g[q_]; pts.append(v)
                    Q.append(pts[::-1] if s_ < 0 else pts)
    Q = np.array(Q); return Q / np.linalg.norm(Q, axis=2, keepdims=True)
CSPH = cube_sphere()
inside = lambda x, y, A, B: (x / A) ** 2 + (y / B) ** 2 < 1
mhw = Mesh(); mrf = Mesh(); TP, TRr = [], []
WALLS = [lin(c) for c in ('#ece6d8', '#d9d0bd', '#c8bfab', '#e3d9c2', '#bfb6a6')]
ROOFS = [lin(c) for c in ('#9b4a2b', '#b3603b', '#7c3b25', '#8c5236', '#5e5a55', '#6f6a62')]
GS = 13.0; k_ = 0
for gx in np.arange(-1300, 1301, GS):
    for gy in np.arange(-1300, 1301, GS):
        k_ += 1; x, y = gx + (hsh(k_ * 1.7) - .5) * 3, gy + (hsh(k_ * 2.3) - .5) * 3
        if inside(x, y, 205, 185) or not inside(x, y, 1300, 1300): continue
        if int(round(gx / GS)) % 7 == 0 or int(round(gy / GS)) % 9 == 0: continue           # jalan kampung
        h_ = hsh(k_ * 3.1)
        if h_ < .16: TP.append((x, y)); TRr.append(3 + 3 * hsh(k_ * 5.3)); continue           # pohon di sela rumah
        if h_ < .24: continue
        w_, d_ = 7 + 4 * hsh(k_ * 4.1), 8 + 3.5 * hsh(k_ * 4.7); fl = 2 if hsh(k_ * 5.9) < .25 else 1; hh = 3.3 * fl
        if hsh(k_ * 7.1) < .5: w_, d_ = d_, w_
        mhw.box((x, y, 0), (w_, d_, hh), WALLS[int(hsh(k_ * 6.1) * 5)])
        c = np.array([x, y, hh]); T_, N_ = np.array([w_ / 2 + .5, 0, 0]), np.array([0, d_ / 2 + .5, 0]); R_ = np.array([0, 0, 1.6 + .6 * hsh(k_ * 8.3)])
        rc = ROOFS[int(hsh(k_ * 6.7) * 6)]
        mrf.quads([[c - T_ - N_, c + T_ - N_, c + T_ + R_, c - T_ + R_], [c + T_ + N_, c - T_ + N_, c - T_ + R_, c + T_ + R_],
                   [c - T_ - N_, c - T_ + R_, c - T_ + N_, c - T_ + N_], [c + T_ + N_, c + T_ + R_, c + T_ - N_, c + T_ - N_]], rc)
for j_, (x, y, fl) in enumerate(((-520, 330, 9), (480, 470, 7))):                              # dua blok menengah di cakrawala
    mhw.box((x, y, 0), (24, 18, 3.4 * fl), lin('#d9c9a0')); mrf.box((x, y, 3.4 * fl), (25, 19, .6), lin('#8a7a62'))
mhw.obj("Rumah", mat_attr("Dinding", rough=.85, vary=.15, nscale=2)); mrf.obj("Genteng", mat_attr("Genteng", rough=.7, vary=.25, bump=.2, nscale=4))
# kompleks: lantai taman, fasilitas olahraga
mcx = Mesh(); mcx.box((0, 0, -.12), (410, 370, .05), lin('#55703e'))
Pv, Tv, Nv = ring(42, 24, 160); Pvn, Nvn = np.roll(Pv, -1, 0), np.roll(Nv, -1, 0); OV = np.array([-150, 125, 0])   # velodrome
mcx.quads(np.stack([Pv + OV + Zf(.1), Pvn + OV + Zf(.1), Pvn + Nvn * 9 + OV + Zf(2.4), Pv + Nv * 9 + OV + Zf(2.4)], 1), lin('#5fa89a'))
mcx.quads(np.stack([Pv + OV + Zf(.08), Pvn + OV + Zf(.08), OV[None].repeat(len(Pv), 0) + Zf(.08), OV[None].repeat(len(Pv), 0) + Zf(.08)], 1), lin('#4f7a3a'))
for dx in (0, 20):                                                                                 # lapangan tenis
    mcx.box((150 + dx, -140, 0), (18, 36, .06), lin('#c2552f')); mcx.box((150 + dx, -140, .02), (11, 24, .06), lin('#3f8f52'))
mcx.box((175, -70, 0), (25, 50, .08), lin('#e8e4dc')); mcx.box((175, -70, .03), (21, 46, .08), lin('#2f8fc4'))   # kolam
mcx.box((140, 140, 0), (60, 34, 8), lin('#d8d6d0')); mcx.box((140, 140, 8), (62, 36, 2.5), lin('#b9bcc2'))         # GOR
mcx.box((-175, -40, 0), (30, 70, 6), lin('#cfc6b4')); mcx.box((-175, -40, 6), (32, 72, 2), lin('#7c3b25'))         # gedung pengelola
mcx.obj("Kompleks", mat_attr("Kompleks", rough=.8, vary=.1, nscale=3))
# parkir di plaza: garis putih + mobil diam
mpk = Mesh(); mcar = Mesh(); jj = np.arange(0, NP, 3)
for q in jj:
    seg = q // 60
    if hsh(seg * 3.7) < .45: continue
    base = P0[q] + N0[q] * 40; mpk.bars([base + Zf(.03)], [base + N0[q] * 6 + Zf(.03)], .14, (1, 1, 1))
    if hsh(q * 1.9) < .7:
        cc_ = [lin('#ECEAE4'), lin('#1b1b1d'), lin('#8d9096'), lin('#9c1c22'), lin('#C9CDD2')][int(hsh(q * 2.9) * 5)]
        mcar.boxes([base + N0[q] * 3 + T0r[q] * .9], [T0r[q]], [N0[q]], 1.8, 4.3, 1.45, cc_)
mpk.obj("GarisParkir", mat_attr("CatParkir", rough=.6)); mcar.obj("MobilParkir", mat_attr("CatMobilP", rough=.3, metal=.4, coat=.5))
# pohon: cincin rimbun di kompleks + tepi jalan + sela kampung
for k2 in range(1400):
    a = 2 * np.pi * hsh(k2 * 1.31); rr = .5 + .5 * hsh(k2 * 2.17)
    x, y = (125 + 80 * rr) * math.cos(a), (108 + 78 * rr) * math.sin(a)
    if abs(x) < 16 and y < 0: continue                                                            # poros masuk selatan (patung)
    if inside(x - OV[0], y - OV[1], 56, 38) or abs(x - 160) < 30 and abs(y + 140) < 25 or abs(x - 175) < 18 and abs(y + 70) < 30 \
       or abs(x - 140) < 36 and abs(y - 140) < 22 or abs(x + 175) < 20 and abs(y + 40) < 40: continue
    TP.append((x, y)); TRr.append(3.5 + 3.5 * hsh(k2 * 3.7))
TP, TRr = np.array(TP), np.array(TRr); NT = len(TP)
TG = [lin(c) for c in ('#2f5a24', '#3b6b2a', '#4a7a30', '#28501f', '#56823a')]
mtr = Mesh(); mtk = Mesh()
TC = np.stack([TP[:, 0], TP[:, 1], 2.2 + TRr * 1.1], 1)
Qc = CSPH[None] * (TRr[:, None, None, None] * np.array([1, 1, .82])) + TC[:, None, None, :]
for t_ in range(NT): mtr.quads(Qc[t_], TG[int(hsh(t_ * 4.9) * 5)])
mtk.bars(np.c_[TP, np.zeros(NT)], TC - Zf(1), .45, lin('#4a3626'))
mtr.obj("Pohon", mat_attr("Daun", rough=.9, vary=.35, bump=.5, nscale=1.5)); mtk.obj("Batang", mat_attr("Batang", rough=.9))
# patung panahan di poros selatan (ilustrasi sederhana, perunggu)
YS = float(P1[:, 1].min()) - 26; mst = Mesh(); BR = lin('#8a5a2e')
mst.box((0, YS, 0), (11, 11, .5), lin('#3d3b38')); mst.box((0, YS, .5), (8.5, 8.5, .6), lin('#3f6a2e'))
mst.boxes([(0, YS, 1.1)], [(1, 0, 0)], [(0, 1, 0)], 3.2, 3.2, 5.0, lin('#2c2c2e'))
for sx in (-1, 1): mst.bars([(sx * 1.62, YS, 2.0)], [(sx * 1.62, YS, 5.4)], .5, (.95, .95, .95))
mst.box((0, YS, 6.1), (5.5, 5.5, .5), lin('#6b5a44'))
for fx, fh in ((-.8, 2.9), (.9, 3.2)):
    b_ = np.array([fx, YS, 6.6]); mst.box(tuple(b_), (.7, .6, fh * .48), BR); mst.box(tuple(b_ + Zf(fh * .48)), (.9, .6, fh * .36), BR)
    mst.box(tuple(b_ + Zf(fh * .86)), (.45, .45, .45), BR); mst.bars([b_ + Zf(fh * .76)], [b_ + [0, -1.8, fh * .78]], .22, BR)
    mst.bars([b_ + [0, -1.9, fh * .4]], [b_ + [0, -1.6, fh * 1.15]], .12, BR)
mst.obj("PatungPanahan", mat_attr("Perunggu", rough=.35, metal=.85))
bchild_ = None
STXT = txt("NamaStadion", "STADION MANAHAN", 2.4, mat_emit("TeksStadion", lin('#E0202E'), 3), (0, float(P1[:, 1].min()) - .35, 12.9))
PR1, PR2 = P0 + N0 * 54, P0 + N0 * 63
mrd = Mesh(); mrd.quads(np.stack([PR1 + [0, 0, .02], np.roll(PR1, -1, 0) + [0, 0, .02], np.roll(PR2, -1, 0) + [0, 0, .02], PR2 + [0, 0, .02]], 1), lin('#3a3a3c'))
mrd.quads(np.stack([P1 + [0, 0, .01], P1n + [0, 0, .01], np.roll(PR1, -1, 0) + [0, 0, .01], PR1 + [0, 0, .01]], 1), lin('#8a877e'))
mrd.obj("Jalan", mat_attr("Aspal", rough=.9))
NCAR = 150; CS0 = hsh(np.arange(NCAR) * 3.3); CDIR = np.where(np.arange(NCAR) % 2, 1., -1.); CLN = np.where(CDIR > 0, 56.5, 60.5)
hcar = hsh(np.arange(NCAR) * 7.3)
CAR_COL = np.where((hcar < .35)[:, None], np.array(lin('#E8E6E0')), np.where((hcar < .6)[:, None], np.array(lin('#1a1a1c')), np.where((hcar < .8)[:, None], np.array(lin('#8a8d92')), np.array(lin('#9c1c22')))))
def cars_f(m, t):
    s = (CS0 + CDIR * .006 * t) % 1.0; fi = s * NP; i0 = np.floor(fi).astype(int) % NP; i1 = (i0 + 1) % NP; fr = (fi - np.floor(fi))[:, None]
    P = P0[i0] * (1 - fr) + P0[i1] * fr; Nn = N0[i0]; Tt = T0r[i0]
    m.boxes(P + Nn * CLN[:, None] + [0, 0, .5], Tt, Nn, 3.6, 1.6, .5, CAR_COL)
CARS = dyn("Mobil", mat_attr("CatMobil", rough=.3, metal=.4, coat=.5), cars_f)
# bola, gawang jaring, pemain final, kembang api, konfeti, debu
BALLF = ball("BolaFinal", .11, (.95, .95, .95), (0, 0, -50))
NET = {'b': 0.0}
def net_f(m, t):
    ys, zs = np.linspace(-3.66, 3.66, 17), np.linspace(0, 2.44, 9); Y, Zz = np.meshgrid(ys, zs, indexing='ij')
    X = 52.5 + 1.0 + 1.0 * (1 - Zz / 2.44) + .9 * NET['b'] * np.exp(-((Y - 1.2) ** 2 + (Zz - 1.4) ** 2) / .8)
    G = np.stack([X, Y, Zz], -1)
    m.bars(G[:-1].reshape(-1, 3), G[1:].reshape(-1, 3), .035, (1, 1, 1)); m.bars(G[:, :-1].reshape(-1, 3), G[:, 1:].reshape(-1, 3), .035, (1, 1, 1))
NETO = dyn("Jaring", mat_attr("Jaring", rough=.6), net_f)
NPF = 14; FS = {'sid': '', 'u': 0.}
PFC = [(lin('#C8102E'), lin('#F2F2F2')) for _ in range(8)] + [(lin('#1E2A52'), lin('#1E2A52')) for _ in range(6)]
def pf_pos(i, t):
    sid, u = FS['sid'], FS['u']; run = .55 * math.sin(t * 10 + i)
    if sid == 's13':
        if i == 0:
            p = lerp((35.5, -8.5, 0), (39.6, -5.4, 0), eio(ramp(u, 0, .2)))
            return p, math.atan2(5.4, 13), run * (u < .2), 0, 0
        if i < 8:
            st = [(44, 6), (42, -14), (46, -2), (40, 10), (30, 2), (33, -12), (28, 8)][i - 1]
            if u < .45: p = (st[0] + 3 * u, st[1] * (1 - .2 * u), 0); return p, 0, run, 0, 0
            k = ramp(u, .45, 1); p = lerp((st[0] + 1.35, st[1] * .91, 0), (46 + i * .6, -22 - i * .4, 0), eout(k))
            return p, -1.2, run * (k < .9), .45 * abs(math.sin(t * 6 + i)) * (k > .6), (k > .6) * 1.0
        if i == 8:   # kiper
            k = eio(ramp(u, .28, .42)); return (51.6, .9 * k, .5 * math.sin(math.pi * k)), math.pi, 0, 0, k
        st = [(48, 4), (47, -8), (45, 1), (41, -3), (49, -2)][i - 9]; return (st[0] - 1.5 * u, st[1], 0), math.pi, run * .6, 0, 0
    if sid == 's14' and i < 8:
        a = i * .785; return (16 + 2.2 * math.cos(a), 2.2 * math.sin(a), 0), a + math.pi, 0, .5 * abs(math.sin(t * 6.5 + i * .9)), 1.0
    return (0, 0, -60), 0, 0, 0, 0
def pf_f(m, t):
    for i in range(NPF): p, yaw, sw, jp, ar = pf_pos(i, t); person(m, p, yaw, sw, jp, ar, PFC[i][0], PFC[i][1], skin=lin('#7A4E33') if i % 3 else lin('#5E3B27'))
PFO = dyn("PemainFinal", mat_attr("KostumFinal", rough=.7), pf_f)
m_ = Mesh(); lathe(m_, [(0, 0), (.16, 0), (.16, .06), (.12, .07), (.12, .12), (.05, .15), (.035, .28), (.06, .33), (.15, .40), (.18, .52), (.19, .64), (.17, .66), (0, .66)], (0, 0, 0), col=(1, 1, 1))
TROF = m_.obj("TrofiFinal", mat_solid("EmasFinal", lin('#E0A93C'), .25, 1.0)); smooth(TROF); TROF.location = (0, 0, -50)
NB, NSP = 6, 150
_k = np.arange(NSP); _ph = hsh(_k * 3.1) * 2 * np.pi; _cz = hsh(_k * 7.3) * 2 - 1
FWD = np.stack([np.sqrt(1 - _cz ** 2) * np.cos(_ph), np.sqrt(1 - _cz ** 2) * np.sin(_ph), _cz], 1)
FWC = np.concatenate([np.tile(np.array(lin('#FF2A35') if b % 2 == 0 else lin('#FFC24A')), (NSP, 1)) for b in range(NB)])
FWB = []; FWL = [lamp('POINT', f"KembangL{b}", (0, 0, -100), None, 0, (1, .3, .25) if b % 2 == 0 else (1, .75, .3), size=2, shadow=False) for b in range(NB)]
def fw_f(m, t):
    P = np.tile(np.array([0., 0., -200.]), (NB * NSP, 1)); S = np.full(NB * NSP, .001)
    for b in range(min(NB, len(FWB))):
        tb, c = FWB[b]; tau = t - tb
        if 0 < tau < 2.4:
            v = 16 * (.8 + .4 * hsh(_k + b * 100.)); sl = slice(b * NSP, (b + 1) * NSP)
            P[sl] = np.asarray(c, float) + FWD * (v * tau * math.exp(-tau * .9))[:, None] - np.array([0, 0, 1.6 * tau * tau]); S[sl] = .55 * (1 - tau / 2.4) + .05
    m.boxes(P, (1, 0, 0), (0, 1, 0), S, S, S, FWC)
FWO = dyn("KembangApi", mat_emit_attr("KembangApi", 30.0), fw_f)
NCF = 700; CF0 = np.stack([hsh(np.arange(NCF) * 1.1) * 70 - 35, hsh(np.arange(NCF) * 2.2) * 50 - 25, 18 + 14 * hsh(np.arange(NCF) * 3.3)], 1)
CFC = np.where((hsh(np.arange(NCF) * 4.4) < .6)[:, None], RED, np.array([[.95, .95, .95]]))
CONF = {'t0': 999.}
def cf_f(m, t):
    tau = t - CONF['t0']; P = CF0 + np.stack([np.sin(t * 2 + np.arange(NCF)) * .6, np.cos(t * 1.7 + np.arange(NCF)) * .6, -np.full(NCF, 3.2 * max(tau, 0))], 1)
    if tau < 0: P = P - [0, 0, 300]
    m.boxes(P, (1, 0, 0), (0, 1, 0), .28, .2, .02, CFC)
CFO = dyn("Konfeti", mat_attr("Konfeti", rough=.5), cf_f)
DUSTM = mat_emit("DebuSorot", (1, .9, .7), 2.0); ND = 320; DU0 = np.stack([hsh(np.arange(ND) * 1.9) * 90 - 30, hsh(np.arange(ND) * 2.9) * 50 - 60, 2 + 24 * hsh(np.arange(ND) * 3.9)], 1)
def dust_f(m, t): m.boxes(DU0 + np.stack([np.sin(t * .5 + np.arange(ND)) * .8, np.cos(t * .4 + np.arange(ND)) * .8, np.sin(t * .3 + np.arange(ND) * .3) * .5], 1), (1, 0, 0), (0, 1, 0), .07, .07, .07, (1, 1, 1))
DUSTO = dyn("Debu", DUSTM, dust_f)
end_world('man', b0)

# ======================================================= LAPANGAN 1923 (sepia)
X1 = 3000.0; b0 = set(bpy.data.objects)
mg = Mesh()
for gx in range(30):
    for gy in range(20):
        x, y = X1 - 150 + gx * 10 + 5, -100 + gy * 10 + 5; h_ = hsh(gx * 31 + gy * 7)
        inp = abs(x - X1) < 52 and abs(y) < 34
        mg.box((x, y, -.05), (10, 10, .05), lin('#857a4a') if inp and h_ < .6 else (lin('#8f8150') if inp else (lin('#9c8458') if h_ < .5 else lin('#8a7450'))))
mg.obj("Tanah1923", mat_attr("Tanah", rough=.95, vary=.3, bump=.4, nscale=6))
mch = Mesh(); CH = lin('#d8ccb0')
for p, q in (((X1 - 50, -32, 0), (X1 + 50, -32, 0)), ((X1 - 50, 32, 0), (X1 + 50, 32, 0)), ((X1, -32, 0), (X1, 32, 0)), ((X1 - 50, -32, 0), (X1 - 50, 32, 0)), ((X1 + 50, -32, 0), (X1 + 50, 32, 0))): mch.bars([p], [q], .1, CH)
cc = [(X1 + 9 * math.cos(a), 9 * math.sin(a), 0) for a in np.linspace(0, 2 * np.pi, 41)]
for p, q in zip(cc[:-1], cc[1:]): mch.bars([p], [q], .1, CH)
mch.obj("Kapur1923", mat_attr("Kapur23", rough=.9))
mwd = Mesh(); WOOD = lin('#6b4a2a'); BAMB = lin('#b49a5c')
for sx in (-1, 1):
    for sy in (-1, 1): mwd.bars([(X1 + sx * 50, sy * 3.66, 0)], [(X1 + sx * 50, sy * 3.66, 2.44)], .14, WOOD)
    mwd.bars([(X1 + sx * 50, -3.66, 2.44)], [(X1 + sx * 50, 3.66, 2.44)], .14, WOOD)
for fy in (-36, 36):
    for x in np.arange(X1 - 58, X1 + 58.1, 2.2): mwd.bars([(x, fy, 0)], [(x, fy, 1.3)], .09, BAMB)
    for z in (.45, .95): mwd.bars([(X1 - 58, fy, z)], [(X1 + 58, fy, z)], .07, BAMB)
for i in range(26):
    tx, ty = X1 - 120 + i * 9.5 + 3 * hsh(i * 1.7), 55 + 30 * hsh(i * 2.3); th_ = 6 + 8 * hsh(i * 3.7)
    mwd.bars([(tx, ty, 0)], [(tx, ty, th_)], .5, lin('#4a3a28')); mwd.box((tx, ty, th_ - 1), (5 + 3 * hsh(i), 5 + 3 * hsh(i * 2), 5), lin('#5f5a3a'))
mwd.box((X1 - 18, -36.15, .7), (2.4, .08, .6), WOOD)
mwd.obj("Kayu1923", mat_attr("Kayu", rough=.8, vary=.3, bump=.2, nscale=8))
txt("VVB", "V.V.B.", .42, mat_solid("TintaKayu", lin('#24180c'), .7), (X1 - 18, -36.21, 1.0), font=FSERIF)
msp = Mesh(); CLO = [lin(h) for h in ('#e8dcc0', '#7a6a50', '#4a3f30', '#b0a080', '#5a4a3a', '#c8b48a', '#6b5a44', '#3a3228')]
for i in range(64):
    x = X1 - 52 + i * 1.6 + .5 * hsh(i * 1.3); y = -37.6 - 2.2 * hsh(i * 2.1)
    person(msp, (x, y, 0), math.pi / 2, shirt=CLO[i % 8], shorts=CLO[(i + 3) % 8], skin=lin('#8a6a4a'), h=1.6 + .25 * hsh(i * 3.3), hat=lin('#2e2418') if hsh(i * 4.4) < .7 else None)
msp.obj("Penonton1923", mat_attr("Baju1923", rough=.85))
BRD23 = empty("Papan1923", (X1 - 6, -12, 0)); m_ = Mesh()
for k in range(6): m_.box((0, 0, 1.0 + k * .44), (6.2, .14, .42), lin('#7a5532') if k % 2 else lin('#6b4a2a'))
m_.bars([(-2.6, .12, 0)], [(-2.6, .12, 3.8)], .22, WOOD); m_.bars([(2.6, .12, 0)], [(2.6, .12, 3.8)], .22, WOOD)
o = m_.obj("PapanKayu1923", mat_attr("Kayu23", rough=.85, vary=.35, bump=.3, nscale=5)); o.parent = BRD23
txt("Tahun1923", "1923", 1.9, mat_solid("Ukir", lin('#20150a'), .8), (0, -.1, 2.3), font=FSERIF, parent=BRD23, extrude=.06)
G23 = {'sid': '', 'u': 0.}
P23C = [(lin('#EDE6D6'), lin('#2a2420')) for _ in range(6)] + [(CLO[(i * 3) % 8], CLO[(i * 5 + 2) % 8]) for i in range(8)]
P23H = [1.72, 1.78, 1.7, 1.8, 1.75, 1.68, 1.55, 1.85, 1.62, 1.74, 1.5, 1.8, 1.66, 1.7]
P23HAT = [None] * 6 + [lin('#2e2418') if i % 2 == 0 else None for i in range(8)]
BL23 = {'p': (X1, 0, .11), 'kick': -1}
def p23_pos(i, t):
    sid, u = G23['sid'], G23['u']; run = .6 * math.sin(t * 9.5 + i * 1.3)
    if sid == 's04':
        if i < 6: return (X1 - 22 + i * 8 + 2 * math.sin(.6 * t + i), -4 + (i % 3) * 7, 0), 0.3 * i, .3 * math.sin(t * 5 + i), 0
        return (0, 0, -60), 0, 0, 0
    if sid == 's05':
        if i < 6: return (X1 - 30 + i * 2.6 + 5.2 * t, -27 + (i % 3) * 3.2 + .5 * math.sin(t + i), 0), 0.05, run, 0
        return (0, 0, -60), 0, 0, 0
    if sid == 's06':
        if i < 6: a = i * 1.05; st, en = (X1 - 6 + i * 3, -6 + i, 0), (X1 + 4 + 5.5 * math.cos(a), -16 + 4.5 * math.sin(a), 0)
        else: a = (i - 6) * .78 + .3; st, en = (X1 - 4 + (i - 6) * 2, -36.5, 0), (X1 + 4 + 3.4 * math.cos(a), -16 + 2.8 * math.sin(a), 0)
        k = eio(ramp(u, .02 + .04 * (i % 7), .6)); p = lerp(st, en, k); yaw = math.atan2(-16 - p[1], X1 + 4 - p[0])
        if i == 6 and u > .6: yaw = .4
        return p, yaw, run * (0 < k < 1) + (.9 * math.sin(math.pi * ramp(u, .6, .7)) if i == 6 else 0), 0
    return (0, 0, -60), 0, 0, 0
def p23_f(m, t):
    for i in range(14): p, yaw, sw, jp = p23_pos(i, t); person(m, p, yaw, sw, jp, 0, P23C[i][0], P23C[i][1], lin('#8a6a4a'), P23H[i], P23HAT[i])
P23O = dyn("Orang1923", mat_attr("Kostum1923", rough=.85), p23_f)
BALL23 = ball("Bola1923", .11, lin('#5a3a1e'), (X1, 0, .11))
NDU = 420; D23 = np.stack([X1 - 30 + 50 * hsh(np.arange(NDU) * 1.3), -75 + 70 * hsh(np.arange(NDU) * 2.1), 40 * hsh(np.arange(NDU) * 3.7) ** 1.5], 1)
def d23_f(m, t): m.boxes(D23 + np.stack([.6 * t + np.sin(t + np.arange(NDU)), .3 * np.cos(t * .7 + np.arange(NDU)), .2 * np.sin(t * .5 + np.arange(NDU))], 1), (1, 0, 0), (0, 1, 0), .07, .07, .07, (1, 1, 1))
D23O = dyn("Debu1923", mat_attr("Debu23", rough=1.0), d23_f)
lamp('SUN', "Matahari1923", (X1, 0, 100), None, 4.0, (1, .83, .6)).rotation_euler = (math.radians(62), 0, math.radians(-35))
haze(.0025, (1, .9, .75), size=(300, 200, 40), loc=(X1, 0, 20))
end_world('w23', b0)

# ======================================================= RUANG RAPAT 1930
X2 = 6000.0; b0 = set(bpy.data.objects)
mrm = Mesh()
for k in range(18): mrm.box((X2, -4.5 + k * .5 + .25, -.05), (14, .5, .05), lin('#5a3c22') if k % 2 else lin('#664429'))
for sx in (-1, 1):
    mrm.box((X2 + sx * 7, 0, 0), (.2, 9, 4.2), lin('#cbb994')); mrm.box((X2 + sx * 6.88, 0, 0), (.06, 9, 1.0), lin('#5a3f28'))
for sy in (-1, 1): mrm.box((X2, sy * 4.5, 0), (14, .2, 4.2), lin('#c4b18a')); mrm.box((X2, sy * 4.38, 0), (14, .06, 1.0), lin('#5a3f28'))
mrm.box((X2, 0, 0), (1.6, 8, .76), lin('#4a2e18'))
mrm.box((X2, 0, .72), (1.7, 8.1, .05), lin('#6b4426'))
mrm.box((X2 - 6.6, 2.8, 0), (.6, 2.4, 2.0), lin('#3e2614'))
mrm.obj("Ruang1930", mat_attr("KayuRuang", rough=.7, vary=.25, bump=.15, nscale=6))
mwin = Mesh()
for y in (-3, -1, 1, 3): mwin.box((X2 + 6.87, y, 1.2), (.04, 1.2, 2.0), (1, .9, .7))
mwin.obj("Jendela1930", mat_emit_attr("CahayaJendela", 3.0))
CHY = np.linspace(-3.0, 3.0, 5); CHAIRS = []
for side in (-1, 1):
    for y in CHY:
        m_ = Mesh(); m_.box((0, 0, .44), (.46, .46, .05), lin('#3e2614')); m_.box((-.21, 0, .44), (.05, .46, .55), lin('#3e2614'))
        for lx in (-.2, .2):
            for ly in (-.2, .2): m_.bars([(lx, ly, 0)], [(lx, ly, .44)], .04, lin('#2e1a0c'))
        o = m_.obj(f"Kursi1930_{len(CHAIRS)}", mat_attr("KursiKayu", rough=.6)); o.location = (X2 + side * 1.15, y, 0); o.rotation_euler = (0, 0, 0 if side < 0 else math.pi); o['home'] = side; CHAIRS.append(o)
PAPH = [(X2 + sx * .5, y) for sx in (-1, 1) for y in CHY]; PAP = {'sid': '', 'u': 0.}
def paper_f(m, t):
    sid, u = PAP['sid'], PAP['u']
    for i, (hx, hy) in enumerate(PAPH):
        x, y, z, yaw = hx, hy, .775, 0.
        if sid == 's07': k = eio(ramp(u, .1 + .06 * i, .45 + .05 * i)); x, y = lerp((X2, -3.7), (hx, hy), k); z = .775 + .004 * i * (1 - k) + .15 * math.sin(math.pi * k); yaw = 1.2 * (1 - k)
        if sid == 's08' and i != 4:
            tau = max(0., (u - .5) * 3); x = hx + (hx - X2) * .8 * tau; y = hy + .3 * math.sin(i) * tau; z = .775 + 1.4 * tau - .6 * tau * tau * (tau > 1.6); yaw = tau * (1.5 + i * .3)
        m.boxes([(x, y, z)], [(math.cos(yaw), math.sin(yaw), 0)], [(-math.sin(yaw), math.cos(yaw), 0)], .3, .21, .004, lin('#efe4c8'))
PAPO = dyn("Kertas1930", mat_attr("Kertas", rough=.9), paper_f)
INK = txt("TintaStempel", "19 · IV · 1930", .052, mat_solid("Tinta", lin('#9E1B1B'), .6), (X2 - .5, 3.0, .781), (0, 0, math.pi / 2), font=FSERIF, extrude=.0005)
STMP = empty("Stempel1930", (X2 - .5, 3.0, .78)); m_ = Mesh(); m_.box((0, 0, 0), (.12, .2, .05), lin('#2a1a0e')); m_.bars([(0, 0, .05)], [(0, 0, .22)], .035, lin('#6b4426')); m_.box((0, 0, .2), (.07, .07, .06), lin('#6b4426'))
o = m_.obj("StempelKayu", mat_attr("StempelM", rough=.5)); o.parent = STMP
PIV = empty("PivotLampu", (X2, 0, 4.3)); m_ = Mesh(); m_.bars([(0, 0, 0)], [(0, 0, -1.6)], .02, lin('#111111'))
lathe(m_, [(.02, -1.6), (.08, -1.62), (.3, -1.85), (.32, -1.86)], (0, 0, 0), col=lin('#2e4a32'))
o = m_.obj("LampuGantung", mat_attr("KapLampu", rough=.4, metal=.4)); o.parent = PIV
m_ = Mesh(); m_.box((0, 0, -1.8), (.1, .1, .1), (1, .85, .6)); o = m_.obj("Bohlam", mat_emit_attr("Bohlam", 25)); o.parent = PIV
o = lamp('POINT', "CahayaLampu", (0, 0, -1.82), None, 140, (1, .82, .55), size=.08); o.parent = PIV; o.location = (0, 0, -1.82)
lamp('AREA', "CahayaJendelaL", (X2 + 6.5, 0, 2.4), (X2, 0, .8), 1100, (1, .88, .68), size=6)
haze(.012, (1, .9, .75), size=(14, 9, 4.2), loc=(X2, 0, 2.1))
end_world('room', b0)

# ======================================================= LEMARI TROFI
X3 = 9000.0; b0 = set(bpy.data.objects)
mcb = Mesh(); WD = lin('#3b2414')
mcb.box((X3, 1.4, 0), (20, 1, 7), lin('#4a0d12'))
for k in range(-9, 10): mcb.box((X3 + k, .88, 0), (.08, .06, 7), lin('#3a0a0e'))
for k in range(12): mcb.box((X3, -6 + k * .6 + .3, -.05), (20, .6, .05), lin('#2a170c') if k % 2 else lin('#311b0e'))
mcb.box((X3, .1, 0), (7.6, .95, 1.1), WD); mcb.box((X3, .5, 1.1), (7.6, .12, 1.5), lin('#5a0f14'))
mcb.box((X3 - 3.75, .1, 1.1), (.12, .95, 1.5), WD); mcb.box((X3 + 3.75, .1, 1.1), (.12, .95, 1.5), WD); mcb.box((X3, .1, 2.6), (7.8, 1.0, .25), WD)
mcb.obj("Lemari", mat_attr("KayuLemari", rough=.45, vary=.2, bump=.1, nscale=8, coat=.4))
TROFS = []; TX = [X3 - 3 + i for i in range(7)]; MPL = []
for i, x in enumerate(TX):
    m_ = Mesh(); lathe(m_, [(0, 0), (.13, 0), (.13, .05), (.1, .06), (.1, .1), (.04, .12), (.03, .24), (.05, .28), (.13, .34), (.15, .44), (.16, .55), (.14, .57), (0, .57)], (0, 0, 0), col=(1, 1, 1))
    for sx in (-1, 1): m_.bars([(sx * .15, 0, .5)], [(sx * .25, 0, .45)], .025, (1, 1, 1)); m_.bars([(sx * .25, 0, .45)], [(sx * .11, 0, .34)], .025, (1, 1, 1))
    o = m_.obj(f"Trofi{i}", mat_solid(f"Emas{i}", lin('#E0A93C'), .22, 1.0)); smooth(o); o.location = (x, .1, .4); TROFS.append(o)
    m_ = Mesh(); m_.box((x, -.375, .78), (.5, .03, .16), lin('#1a0f08')); m_.obj(f"Plakat{i}", mat_solid(f"PlakatM{i}", lin('#1a0f08'), .4))
    MPL.append(mat_emit(f"TahunM{i}", GOLD, .3)); txt(f"Tahun{i}", ['1935', '1936', '1939', '1940', '1941', '1942', '1943'][i], .1, MPL[-1], (x, -.395, .86))
    lamp('SPOT', f"SorotTrofi{i}", (x, -.7, 3.1), (x, .1, 1.4), 0, (1, .88, .66), size=.1, spot=(math.radians(28), .5))
DOORS = []
for sx in (-1, 1):
    pv = empty(f"Engsel{sx}", (X3 + sx * 3.7, -.4, 1.1)); m_ = Mesh()
    m_.box((-sx * 1.85, 0, 0), (3.7, .03, 1.5), (1, 1, 1)); o = m_.obj(f"Kaca{sx}", mat_glass(f"Kaca{sx}")); o.parent = pv
    m_ = Mesh(); m_.bars([(0, 0, 0)], [(0, 0, 1.5)], .06, WD); m_.bars([(-sx * 3.7, 0, 0)], [(-sx * 3.7, 0, 1.5)], .06, WD); m_.bars([(0, 0, 1.5)], [(-sx * 3.7, 0, 1.5)], .06, WD); m_.bars([(0, 0, 0)], [(-sx * 3.7, 0, 0)], .06, WD)
    o = m_.obj(f"BingkaiPintu{sx}", mat_attr("KayuPintu", rough=.45)); o.parent = pv; DOORS.append((pv, sx))
SWEEP = lamp('SPOT', "SorotSapu", (X3 - 8, -5, 4), (X3, 0, 1.5), 0, (1, .85, .6), size=.3, spot=(math.radians(18), .3))
lamp('AREA', "IsiLemari", (X3, -6, 4), (X3, 0, 1.5), 1400, (1, .8, .7), size=6, shadow=False)
haze(.01, (1, .85, .7), size=(20, 12, 7), loc=(X3, -2, 3.5))
end_world('cab', b0)

# ======================================================= TRIBUN BENDERA (era emas)
X4 = 12000.0; b0 = set(bpy.data.objects)
mtb = Mesh()
for k in range(12): mtb.box((X4, k * .8 + .4, 0), (70, .8, .5 + k * .45), lin('#7d6a4c') if k % 2 else lin('#6e5d42'))
mtb.box((X4, -20, -.05), (200, 50, .05), lin('#857a4a')); mtb.box((X4, 30, 0), (200, 20, 14), lin('#5a4a36'))
mtb.obj("Tribun1930", mat_attr("KayuTribun", rough=.9, vary=.3, bump=.2, nscale=5))
FPP = [];
for k in range(12):
    for x in np.arange(X4 - 34, X4 + 34, .62):
        if hsh(x * 1.3 + k * 17) < .72: FPP.append((x, k * .8 + .4, .5 + k * .45))
FPP = np.array(FPP); nf = len(FPP); hf = hsh(np.arange(nf) * 2.7)
FPC = np.where((hf < .35)[:, None], np.array(lin('#e8dcc0')), np.where((hf < .65)[:, None], np.array(lin('#7a5a40')), np.where((hf < .85)[:, None], np.array(lin('#8a3a28')), np.array(lin('#3a3228')))))
FPH = hsh(np.arange(nf) * 6.6) * 6.28; FG = {'cheer': 1.0}
def fp_f(m, t):
    z = FG['cheer'] * np.abs(np.sin(t * 6 + FPH)) * .2; base = FPP + np.outer(z, Z3)
    m.boxes(base, (1, 0, 0), (0, 1, 0), .42, .26, 1.4, FPC); m.boxes(base + [0, 0, 1.42], (1, 0, 0), (0, 1, 0), .2, .22, .24, lin('#8a6a4a'))
    up = FG['cheer'] * (.5 + .5 * np.sin(t * 6 + FPH)); m.boxes(base + [.25, 0, 1.15], (1, 0, 0), (0, 1, 0), .09, .09, .2 + .55 * up, FPC); m.boxes(base + [-.25, 0, 1.15], (1, 0, 0), (0, 1, 0), .09, .09, .2 + .55 * up, FPC)
FPO = dyn("Suporter1930", mat_attr("BajuSup", rough=.85), fp_f)
NFX, NFZ = 44, 22
def flag_f(m, t):
    xs, zs = np.linspace(-12, 12, NFX + 1), np.linspace(0, 1, NFZ + 1); X, Zz = np.meshgrid(xs, zs, indexing='ij')
    Y = 4.6 + .9 * np.sin(X * .35 - t * 4.5) * (.35 + .65 * Zz) + .3 * np.sin(Zz * 5 + t * 3)
    G = np.stack([X4 + X, Y, 7 + 6 * Zz], -1)
    Q = np.stack([G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:]], 2).reshape(-1, 4, 3)
    ii, jj = np.meshgrid(np.arange(NFX), np.arange(NFZ), indexing='ij'); edge = ((jj < 2) | (jj >= NFZ - 2)).ravel()
    m.quads(Q, np.where(edge[:, None], np.array([lin('#E8DCC4')]), np.array([lin('#8E2A1E')])))
    m.bars([(X4 - 12, 4.6, 0), (X4 + 12, 4.6, 0)], [(X4 - 12, 4.6 + .9 * math.sin(-4.2 - t * 4.5), 13.3), (X4 + 12, 4.6 + .9 * math.sin(4.2 - t * 4.5), 13.3)], .14, lin('#4a3420'))
FLAG = dyn("Bendera", mat_attr("Kain", rough=.9, spec=.2), flag_f)
lamp('SUN', "Matahari1930", (X4, 0, 100), None, 3.6, (1, .82, .6)).rotation_euler = (math.radians(55), 0, math.radians(-25))
haze(.002, (1, .9, .75), size=(200, 120, 40), loc=(X4, 0, 20))
end_world('flag', b0)

# ======================================================= STATE MANAHAN
SKY_N, SKY_S, SKY_R, SKY_C = lin('#07080F'), lin('#7c6648'), lin('#120c08'), lin('#0d0405')
def man(board=True, bz=0.0, swap=1.0, sl=(1., 1.), crowd=True, stand=0., cheer=0., tw=(1, 1, 1, 1), roofl=1.0, scr=('', '', ''), scrbg=(.02, .03, .08), scrs=1.2,
        rz=1.5, fall=0.0, stamp=0.0, pts=('34', '34'), ptsg=5.0, perg=1.3, dust=0.0, t=0.0, venue='home'):
    show('man', SKY_N); hide(BOBJ + [BOARD], not board); BOARD.location = (0, 0, bz)
    away = venue != 'home'; SEAT1.hide_render = away; SEAT2.hide_render = not away; ST['cc'] = CC2 if away else CC
    zp, zm = SLOT[15] + (SLOT[16] - SLOT[15]) * swap, SLOT[16] + (SLOT[15] - SLOT[16]) * swap
    ROWS['persis'].location = (2 + 48 * (1 - sl[1]), -1.6 * math.sin(math.pi * swap), zp); ROWS['psm'].location = (2 - 48 * (1 - sl[0]), 0, zm)
    PTS_PSM.data.body, PTS_PER.data.body = pts; set_emit(MPTS, GOLD, ptsg); set_emit(MROW['persis'], tuple(RED), perg); set_emit(MRZ, lin('#8E0A14'), rz)
    f = c01(fall); dr = 11.0 * min(1., (f / .75) ** 2) if f > .12 else 0
    jit = shake(t, .08) if .02 < f < .12 else np.zeros(3)
    PL.location = tuple(np.array((-5 - 2.5 * f, -1.5 * f, -dr)) + jit); PL.rotation_euler = (.25 * f, -.6 * f, .15 * f)
    PR.location = tuple(np.array((8 + 2.0 * f, -1.0 * f, -dr * .98)) - jit); PR.rotation_euler = (-.2 * f, .9 * f, -.1 * f)
    STAMP.hide_render = not (board and stamp > 0); s_ = 1 + 2.5 * (1 - eout(stamp)); STAMP.scale = (s_, s_, s_)
    CROWD.hide_render = not crowd; ST['stand'], ST['cheer'] = stand, cheer
    if crowd: upd("Penonton", t)
    towers(tw); set_strength(MLR, 1.5 * roofl); FILL.data.energy = 6.0e3 * (.4 + .6 * roofl)
    SCR_A.data.body, SCR_B.data.body, SCR_C.data.body = scr; set_emit(MSCR, scrbg, scrs)
    set_strength(DUSTM, 2.0 * dust); DUSTO.hide_render = dust <= 0
    if dust > 0: upd("Debu", t)
    upd("Mobil", t)
    for o in (BALLF, PFO, NETO, FWO, CFO, TROF): o.hide_render = True
    for L in FWL: L.data.energy = 0

# ======================================================= SHOT
WORDS = [9, 6, 9, 8, 6, 8, 12, 4, 4, 11, 3, 10, 17, 5, 10, 7, 12, 10, 9]
PEND = {3, 6, 8, 11, 12, 14, 17, 19}
SHOTS = [(f"s{i + 1:02d}", round(max(2.6, w / 2.5) + (.4 if i + 1 in PEND else 0) + .3, 2)) for i, w in enumerate(WORDS)]

def s01(u, t):
    tw = [eout(ramp(u, .08 + .1 * i, .2 + .1 * i)) for i in (2, 3, 0, 1)]
    man(bz=-32 * (1 - eout(ramp(u, .42, .92))), swap=0, stand=eio(ramp(u, .5, .9)), cheer=.3 * ramp(u, .6, 1), tw=tw, roofl=ramp(u, .45, .6), scr=('PERSIS SOLO', '', ''), t=t)
    k = eio(u); return lerp((0, -320, 230), (4, -46, 17), k), lerp((0, 0, 0), (0, 0, 11), k), 24 + 4 * k
def s02(u, t):
    sw = eio(ramp(u, .3, .75)); fl = 3.0 * abs(math.sin(t * 14)) if .3 < u < .85 else 0
    man(swap=sw, stand=.6, rz=1.5 + 2.5 * abs(math.sin(t * 9)) * (u > .5), perg=1.3 + fl, t=t)
    loc = np.array(lerp((4, -46, 15), (1, -27, 12.8), eout(u))) + shake(t, .05 * ramp(u, .7, .8) * (1 - ramp(u, .85, 1)))
    return tuple(loc), (0, 0, 12.2), 30, .12 * eio(ramp(u, 0, .5))
def s03(u, t):
    g = 5 + 12 * (math.exp(-((u - .25) / .07) ** 2) + math.exp(-((u - .7) / .07) ** 2))
    man(stand=.3, ptsg=g, rz=2.0, t=t); a = math.radians(-128 + 76 * eio(u))
    return (30 * math.cos(a), 30 * math.sin(a), 11 + 2 * u), (2, 0, 12.5), 32
def s04(u, t):
    show('w23', SKY_S, .9); G23['sid'], G23['u'] = 's04', u; upd("Orang1923", t); upd("Debu1923", t)
    BRD23.location = (X1 - 6, -12, -4 * (1 - eout(ramp(u, .35, .85)))); BALL23.location = (X1 + 8, 2, .11)
    k = eio(u); return lerp((X1 - 9, -72, 38), (X1 - 6, -24, 2.2), eout(u)), lerp((X1 - 6, -12, 0), (X1 - 6, -12, 2.3), k), 26
def s05(u, t):
    show('w23', SKY_S, .9); G23['sid'], G23['u'] = 's05', u; upd("Orang1923", t); upd("Debu1923", t); BRD23.location = (X1 - 6, -12, 0)
    k = ramp(u, .35, 1); BALL23.location = lerp((X1 + 22, -21, .11), (X1 + 7, -32.6, .11), eout(k)); BALL23.rotation_euler = (0, -8 * eout(k), 0)
    k = eio(u); return lerp((X1 - 24, -34.6, 1.5), (X1 + 5, -34.3, 1.3), k), lerp((X1 + 50, -10, 1.5), (X1 + 40, -22, .8), k), 30
def s06(u, t):
    show('w23', SKY_S, .9); G23['sid'], G23['u'] = 's06', u; upd("Orang1923", t); upd("Debu1923", t); BRD23.location = (X1 - 6, -12, 0)
    k = eout(ramp(u, .65, 1)); BALL23.location = lerp((X1 + 4, -16, .11), (X1 + 26, -6, .11), k); BALL23.location.z = .11 + 1.6 * math.sin(math.pi * k)
    k = eio(u); return lerp((X1 + 4.5, -19.8, .9), (X1 - 6, -50, 24), k), lerp((X1 + 4, -16, .4), (X1 + 6, -14, 0), k), 26
def room(u, t, sid):
    show('room', SKY_R, .6); PAP['sid'], PAP['u'] = sid, u; upd("Kertas1930", t); PIV.rotation_euler = (.22 * math.sin(t * 2.2), .08 * math.sin(t * 1.7), 0)
def s07(u, t):
    room(u, t, 's07')
    for i, c in enumerate(CHAIRS):
        k = math.sin(math.pi * eio(ramp(u, .05 + .05 * i, .5 + .04 * i))); c.location.x = X2 + c['home'] * (1.15 + .45 * k)
    INK.scale = (0, 0, 0); STMP.location = (X2 - .5, 3.0, 1.4)
    return lerp((X2, -4.0, 2.2), (X2, .4, 3.9), eio(u)), ('E', (math.radians(62) * (1 - eio(u)), 0, .25 * eio(u))), 24
def s08(u, t):
    room(u, t, 's08')
    for c in CHAIRS: c.location.x = X2 + c['home'] * 1.15
    z = .78 + .5 * (1 - ein(ramp(u, .3, .5))) if u < .5 else .78 + .35 * eout(ramp(u, .58, .85))
    STMP.location = (X2 - .5, 3.0, z); k = ramp(u, .5, .56); INK.scale = (k, k, k)
    hit = math.exp(-max(0, u - .5) * 18) * (u > .5)
    loc = np.array(lerp((X2 - 1.6, -3.0, 1.9), (X2 - 1.0, 2.0, 1.45), eio(ramp(u, 0, .55)))) + shake(t, .04 * hit)
    return tuple(loc), lerp((X2 - .5, -1, .8), (X2 - .5, 3.0, .8), eio(ramp(u, 0, .5))), 30
def cab(u, t, door, rise, sweep):
    show('cab', SKY_C, .5)
    for pv, sx in DOORS: pv.rotation_euler = (0, 0, sx * math.radians(110) * door)
    for i, o in enumerate(TROFS):
        k = eout(ramp(rise, .08 + .11 * i, .2 + .11 * i)); o.location.z = .4 + .72 * k
        set_emit(MPL[i], GOLD, .3 + 6 * k); bpy.data.objects[f"SorotTrofi{i}"].data.energy = 60 + 420 * k
    SWEEP.data.energy = 900 * sweep; aim(SWEEP, (X3 - 4 + 8 * eio(c01(sweep * 1.0 if sweep < 1 else 1)), 0, 1.6))
def s09(u, t):
    cab(u, t, eio(ramp(u, .1, .7)), 0, 1.0); aim(SWEEP, (X3 - 4 + 8 * eio(u), 0, 1.6))
    return lerp((X3, -7.5, 1.7), (X3, -2.6, 1.55), eio(u)), (X3, 0, 1.55), 26
def s10(u, t):
    cab(u, t, 1, u, .4)
    if u < .7: k = eio(ramp(u, 0, .7)); loc, tgt, lens = lerp((X3 - 4, -1.6, 1.55), (X3 + 3, -1.9, 1.6), k), lerp((X3 - 2.5, 0, 1.45), (X3 + 4, 0, 1.45), k), 34
    else: k = eio(ramp(u, .7, 1)); loc, tgt, lens = lerp((X3 + 3, -1.9, 1.6), (X3, -6.8, 1.9), k), lerp((X3 + 4, 0, 1.45), (X3, 0, 1.5), k), 34 - 8 * k
    return loc, tgt, lens
def s11(u, t):
    show('flag', SKY_S, .9); FG['cheer'] = 1.0; upd("Suporter1930", t); upd("Bendera", t)
    cam = np.array(lerp((X4 - 4, -26, 4.5), (X4 - 1, -20, 5.5), eio(u))); ph = math.radians(-10 + 100 * eout(ramp(u, 0, .2)))
    tgt = cam + np.array([math.cos(ph), math.sin(ph), .12]) * 30; tgt = np.array(lerp(tgt, (X4, 4, 9), eio(ramp(u, .2, .6))))
    return tuple(cam), tuple(tgt), 26
def s12(u, t):
    tw = [1 - ramp(u, .52, .6), 1 - ramp(u, .32, .4), 1 - ramp(u, .12, .2), 1 - .75 * ramp(u, .8, 1)]
    man(board=False, crowd=False, tw=tw, roofl=1 - ramp(u, .02, .2), scrbg=(0, 0, 0), scrs=0, dust=1.0, t=t)
    return lerp((0, -38, 9), (0, -160, 62), eio(u)), (0, 0, 4), 26
def s13(u, t):
    goal = u > .45
    man(board=False, stand=.5 + .5 * goal, cheer=1.0 * goal, scr=('PERSIS · RANS CILEGON', '2 - 1' if goal else '', 'FINAL LIGA 2 · PAKANSARI'), scrbg=(.25, .02, .03) if goal else (.02, .03, .08), scrs=1.2 + 2 * goal * abs(math.sin(t * 8)), t=t, venue='pakansari')
    FS['sid'], FS['u'] = 's13', u; PFO.hide_render = False; upd("PemainFinal", t)
    k = ramp(u, .2, .42); BALLF.hide_render = False
    BALLF.location = lerp((39.9, -5.2, .11), (53.3, 1.2, 1.4), k) if u < .42 else (53.3 + .3 * eout(ramp(u, .42, .5)), 1.2, max(.11, 1.4 - 2.5 * ramp(u, .45, .7)))
    NET['b'] = math.sin(math.pi * ramp(u, .4, .62)); NETO.hide_render = False; upd("Jaring", t)
    k = eio(u); return lerp((40.5, -9.5, .35), (42, -12, 2.6), k), lerp((52, 0, 1.4), (73, 0, 19), eio(ramp(u, .5, 1))), 22
def s14(u, t):
    man(board=False, stand=1, cheer=1, scr=('PERSIS · RANS CILEGON', '2 - 1', 'JUARA LIGA 2'), scrbg=(.25, .02, .03), scrs=2.5, t=t, venue='pakansari')
    FS['sid'], FS['u'] = 's14', u; PFO.hide_render = False; upd("PemainFinal", t)
    TROF.hide_render = False; TROF.location = (16, 0, 1.9 + .6 * eout(ramp(u, .2, .5)) + .4 * abs(math.sin(t * 6.5)))
    FWB[:] = [(.15 + .32 * b, (-30 + 12 * b, (-1) ** b * 22, 44 + 6 * (b % 3))) for b in range(NB)]; FWO.hide_render = False; upd("KembangApi", t)
    for b, L in enumerate(FWL):
        tau = t - FWB[b][0]; L.location = FWB[b][1]; L.data.energy = 4e5 * math.exp(-tau * 2.2) if 0 < tau < 2.4 else 0
    CONF['t0'] = .2; CFO.hide_render = False; upd("Konfeti", t)
    k, kz = eio(u), eout(ramp(u, 0, .6)); return (32 - 22 * k, -30 - 85 * k, 5 + 53 * kz), lerp((18, 0, 5), (0, 0, 28), k), 24
def s15(u, t):
    k1, k2 = eout(ramp(u, 0, .4)), eout(ramp(u, .1, .5)); v = str(int(round(34 * eout(ramp(u, .3, .85)))))
    man(sl=(k1, k2), pts=(v, v), ptsg=5 + 8 * (u > .85), stand=.1, t=t)
    return lerp((-14, -34, 16), (8, -31, 15), eio(u)), lerp((-3, 0, 16), (4, 0, 15), eio(u)), 28
def s16(u, t):
    g = u > .3
    man(board=False, stand=.3 + .7 * g, cheer=.8 * g, scr=('PERSITA · PERSIS', '1 - 3' if g else '', '23 MEI 2026 · TANDANG'), scrbg=(.25, .02, .03) if g else (.02, .03, .08), scrs=1.2 + 1.5 * g * abs(math.sin(t * 7)), t=t, venue='persita')
    return lerp((24, -9, 6), (58, -1.5, 16.6), eio(u)), (73.6, 0, 19.3), 30
def s17(u, t):
    f = ramp(u, .12, .7); st = ramp(u, .72, .8); hit = math.exp(-max(0, u - .55) * 9) * (u > .55) + math.exp(-max(0, u - .8) * 12) * (u > .8)
    man(fall=f, stamp=st, rz=2.0 + 3 * abs(math.sin(t * 10)), stand=0, t=t)
    k = eio(ramp(u, .2, .85)); loc = np.array(lerp((-5, -13, 12.6), (-2, -19, 6.5), k)) + shake(t, .05 + .3 * hit)
    return tuple(loc), lerp((-3, 0, 12.4), (-1, 0, 4.5), k), 26
CTA_SCR = (('PERSIS SOLO', 'LANGSUNG BALIK?', 'MUSIM DEPAN'), ('PERSIS SOLO', 'BUTUH WAKTU LAMA?', ''))
def s18(u, t):
    tw = [eout(ramp(u, .1 + .12 * i, .2 + .12 * i)) for i in (2, 3, 0, 1)]
    man(fall=1, stamp=1, tw=tw, roofl=ramp(u, .55, .7), stand=.5, cheer=.2, scr=CTA_SCR[int(t / .9) % 2], scrbg=(.25, .02, .03), scrs=2.0, t=t)
    return lerp((0, -50, 18), (0, -150, 85), eio(u)), (0, 0, 6), 26
def s19(u, t):
    man(fall=1, stamp=1, stand=.5, cheer=.2, scr=CTA_SCR[int((t + 2) / .9) % 2], scrbg=(.25, .02, .03), scrs=2.0, t=t)
    k = eio(u); return lerp((0, -150, 85), (-40, -480, 330), k), lerp((0, 0, 6), (0, -40, 0), k), 26 + 4 * k
STATE = {k: v for k, v in globals().items() if len(k) == 3 and k[0] == 's' and k[1:].isdigit()}

def wpos(o, off=(0, 0, 0)): return tuple(np.array(o.matrix_world.translation) + off)
def pins(sid):
    if sid in ('s01', 's02', 's03', 's15', 's17', 's18'): return {'persis': project(cam, wpos(ROWS['persis'], (0, -1, 1.6))), 'psm': project(cam, wpos(ROWS['psm'], (0, -1, 1.6))), 'judul': project(cam, wpos(BOARD, (0, 0, 22)))}
    if sid in ('s13', 's14', 's16', 's19'): return {'layar': project(cam, (SX - .4, 0, 24.2))}
    if sid in ('s04', 's05', 's06'): return {'papan': project(cam, wpos(BRD23, (0, 0, 3.8))), 'vvb': project(cam, (X1 - 18, -36.2, 1.4))}
    if sid in ('s07', 's08'): return {'stempel': project(cam, (X2 - .5, 3.0, .8))}
    if sid == 's10': return {f't{i}': project(cam, wpos(o, (0, 0, .6))) for i, o in enumerate(TROFS)}
    if sid == 's11': return {'bendera': project(cam, (X4, 4.6, 13.3))}
    return {}

setup_render(RES, 24, 'JPEG'); sc.render.image_settings.quality = 88
cam, cd = camera(); cd.clip_start = .03
os.makedirs(OUT, exist_ok=True)
json.dump({k: d for k, d in SHOTS}, open(os.path.join(OUT, 'durasi.json'), 'w'))
print(f"bangun {time.time() - TS0:.1f} dtk", flush=True)
for sid, dur in SHOTS:
    if ONLY and sid not in ONLY: continue
    n = max(2, round(dur * FPS)); od = os.path.join(OUT, sid); os.makedirs(od, exist_ok=True); P_ = []; ts = time.time()
    for f in range(n):
        u = f / (n - 1); t = f / FPS; r = STATE[sid](u, t); cam.location = r[0]; cd.lens = r[2]
        if isinstance(r[1], tuple) and len(r[1]) == 2 and r[1][0] == 'E': cam.rotation_euler = r[1][1]
        else:
            q = (Vector(r[1]) - cam.location).to_track_quat('-Z', 'Y')
            if len(r) > 3 and r[3]: q = q @ Quaternion((0, 0, 1), r[3])
            cam.rotation_euler = q.to_euler()
        bpy.context.view_layer.update(); P_.append(pins(sid))
        if f % FSTEP and f != n - 1: continue
        sc.render.filepath = os.path.join(od, f"f{f:04d}.jpg"); bpy.ops.render.render(write_still=True)
    json.dump({'n': n, 'fps': FPS, 'dur': dur, 'pins': P_}, open(os.path.join(od, 'pins.json'), 'w'))
    print(f"{sid} {n} frame {time.time() - ts:.1f} dtk", flush=True)
print(f"total {time.time() - TS0:.1f} dtk")
