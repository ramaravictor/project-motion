# Stadion Gelora Bumi Kartini, Jepara (prosedural) untuk Kisah Klub #20 Persijap.
# Acuan foto user (assets/ref/): mangkuk oval satu tingkat, lintasan atletik biru, atap tribun utama berbentuk kapal (biru),
# kursi per sektor (barat/utama biru, selatan biru, timur merah-putih, utara kuning), layar LED di atas tribun timur,
# 4 menara lampu berkisi, pepohonan rimbun + tambak di sekeliling. Ukuran lapangan 105x68 (Wikipedia).
#   Blender -b --factory-startup --python gbk.py -- <out> [RES%] [kamera,..] [siang|malam]
# Sumber: kelas Mesh, strip, hsh, mat_attr, lamp, aim, setelan EEVEE/AgX, dan lapangan diambil dari
#   .agents/skills/blender-video-3d/scripts/stadion.py. Denah oval + lintasan, tribun 1 tingkat, atap kapal,
#   warna kursi per sektor, layar, menara lampu, dan sekitar ditulis baru sesuai foto Gelora Bumi Kartini.
import bpy, sys, os, math, time, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/gbk"
RES = int(argv[1]) if len(argv) > 1 else 50
ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
MODE = argv[3] if len(argv) > 3 else 'malam'
SPP = int(os.environ.get('PJ_SPP', '32'))
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

# ---------- mesh numpy (dari skill blender-video-3d) ----------
SG = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float)
FT = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
Z3 = np.array([0, 0, 1.0])
class Mesh:
    def __init__(s): s.V, s.F, s.C, s.n = [], [], [], 0
    def _col(s, col, k): return np.broadcast_to(np.asarray(col, float).reshape(-1, 3), (k, 3))
    def box8(s, V8, col):
        k = len(V8)
        if not k: return
        s.V.append(V8.reshape(-1, 3)); s.F.append((FT[None] + (s.n + 8 * np.arange(k))[:, None, None]).reshape(-1, 4))
        s.C.append(np.repeat(s._col(col, k), 6, 0)); s.n += 8 * k
    def boxes(s, C, T, N, w, d, h, col):
        w, d, h = [np.asarray(x, float).reshape(-1, 1, 1) for x in (w, d, h)]
        s.box8(C[:, None, :] + SG[None, :, 0:1] * T[:, None, :] * w / 2 + SG[None, :, 1:2] * N[:, None, :] * d / 2 + SG[None, :, 2:3] * Z3 * h, col)
    def bars(s, P, Q, th, col):
        P, Q = np.asarray(P, float).reshape(-1, 3), np.asarray(Q, float).reshape(-1, 3)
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

def hsh(i): x = np.sin(np.asarray(i, float) * 12.9898 + 78.233) * 43758.5453; return x - np.floor(x)

# ---------- denah oval lintasan atletik: lurus 84,39 m, jari-jari dalam 36,5 m ----------
SX, R0 = 42.195, 36.5
NL, NA = 168, 120
def oval(d, sp=None):
    r = R0 + d
    if sp: nl = max(1, int(round(2 * SX / sp))); na = max(1, int(round(math.pi * r / sp)))
    else: nl, na = NL, NA
    u = (np.arange(nl) + .5) / nl
    P0 = np.column_stack([-SX + 2 * SX * u, np.full(nl, -r)]); N0 = np.tile([0, -1.], (nl, 1))
    a = -math.pi / 2 + math.pi * (np.arange(na) + .5) / na
    N1 = np.column_stack([np.cos(a), np.sin(a)]); P1 = np.array([SX, 0]) + N1 * r
    P2 = np.column_stack([SX - 2 * SX * u, np.full(nl, r)]); N2 = np.tile([0, 1.], (nl, 1))
    a2 = math.pi / 2 + math.pi * (np.arange(na) + .5) / na
    N3 = np.column_stack([np.cos(a2), np.sin(a2)]); P3 = np.array([-SX, 0]) + N3 * r
    tag = np.concatenate([np.zeros(nl), np.ones(na), np.full(nl, 2), np.full(na, 3)]).astype(int)
    return np.vstack([P0, P1, P2, P3]), np.vstack([N0, N1, N2, N3]), tag
def to3(P, z): return np.column_stack([P, np.broadcast_to(np.asarray(z, float), (len(P),))])
def n3(N): return np.column_stack([N, np.zeros(len(N))])
def t3(N): return np.column_stack([-N[:, 1], N[:, 0], np.zeros(len(N))])

def strip(m, d0, z0, d1, z1, col):
    P0, _, tag = oval(d0); P1 = oval(d1)[0]
    n = len(P0); i = np.arange(n); j = (i + 1) % n
    Q = np.stack([to3(P0[i], z0), to3(P0[j], z0), to3(P1[j], z1), to3(P1[i], z1)], 1)
    col = col(tag) if callable(col) else col
    m.quads(Q, col)

def ring_bars(m, d, z, th, col, sp=1.0):
    P = to3(oval(d, sp)[0], z); m.bars(P, np.roll(P, -1, 0), th, col)

# ---------- warna ----------
CONC, CONC2, DARK = (.52, .52, .5), (.44, .44, .43), (.06, .07, .09)
TRACK = (.03, .2, .62)
BLUE, BLUE2, YEL = np.array([.03, .22, .7]), np.array([.06, .32, .82]), np.array([.95, .66, .04])
RED, WHT = np.array([.72, .05, .14]), np.array([.88, .88, .86])
CREAM, STEEL, ROOFB = (.78, .74, .64), (.82, .84, .88), (.02, .2, .62)

tri, seat, roof, pit, land, emit, scr = Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh()

# ---------- lintasan, lapangan ----------
def fan(m, r, z, col):                       # isi oval dalam (area D di belakang gawang ikut biru)
    m.boxes(np.array([[0, 0, z - .01]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), 2 * SX, 2 * r, .01, col)
    for cxs, a0 in ((SX, -math.pi / 2), (-SX, math.pi / 2)):
        a = a0 + math.pi * np.arange(61) / 60
        p = np.column_stack([cxs + r * np.cos(a), r * np.sin(a)]); c = np.array([[cxs, 0.]])
        Q = np.stack([to3(np.repeat(c, 60, 0), z), to3(np.repeat(c, 60, 0), z), to3(p[1:], z), to3(p[:-1], z)], 1)
        m.quads(Q, col)
fan(land, R0, .006, TRACK)
strip(land, 0, .008, 9.76, .008, TRACK)
for k in range(9): ring_bars(land, 1.22 * k, .016, .06, (.92, .92, .92), sp=1.2)
strip(land, 9.76, .008, 12.0, .008, (.3, .33, .36))          # apron
for s in range(14):
    x0 = -52.5 + s * 7.5
    pit.boxes(np.array([[x0 + 3.75, 0, .01]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), 7.5, 70, .02, (.07, .3, .06) if s % 2 else (.1, .37, .07))
def line(p, q, th=.12): pit.bars([[p[0], p[1], .035]], [[q[0], q[1], .035]], th, (.95, .95, .95))
for y in (-34, 34): line((-52.5, y), (52.5, y))
for x in (-52.5, 0, 52.5): line((x, -34), (x, 34))
for sg in (-1, 1):
    X = 52.5 * sg
    for dx, hw in ((16.5, 20.16), (5.5, 9.16)):
        line((X, -hw), (X - sg * dx, -hw)); line((X, hw), (X - sg * dx, hw)); line((X - sg * dx, -hw), (X - sg * dx, hw))
    pit.bars(np.array([[X, -3.66, 0], [X, 3.66, 0], [X, -3.66, 2.44]]), np.array([[X, -3.66, 2.44], [X, 3.66, 2.44], [X, 3.66, 2.44]]), .14, (1, 1, 1))
ang = np.linspace(0, 2 * math.pi, 49)
pit.bars(np.column_stack([9.15 * np.cos(ang[:-1]), 9.15 * np.sin(ang[:-1]), np.full(48, .035)]),
         np.column_stack([9.15 * np.cos(ang[1:]), 9.15 * np.sin(ang[1:]), np.full(48, .035)]), .12, (.95, .95, .95))

# ---------- tribun satu tingkat ----------
D0, Z0, ROWS, DD, RR = 12.0, 1.6, 20, .8, .45
DT = D0 + ROWS * DD; ZT = Z0 + (ROWS - 1) * RR
strip(tri, D0, 0, D0, Z0, (.04, .1, .24))                     # dinding depan
for r in range(ROWS):
    d, z = D0 + r * DD, Z0 + r * RR
    strip(tri, d, z, d + DD, z, CONC)
    if r: strip(tri, d, z - RR, d, z, CONC2)
    P, N, tag = oval(d + DD * .45, sp=.5); idx = np.arange(len(P))
    keep = (idx % 22) < 20                                     # celah tangga
    P, N, tag, idx = P[keep], N[keep], tag[keep], idx[keep]
    blk = (idx // 22) % 2 == 0
    col = np.where(tag[:, None] == 1, YEL[None], np.where(tag[:, None] == 3, BLUE2[None], BLUE[None]))
    col = np.where((tag[:, None] == 0), np.where(blk[:, None], RED[None], WHT[None]), col)
    col = col * (0.9 + 0.12 * hsh(idx + r * 977))[:, None]
    C, T3, N3 = to3(P, z), t3(N), n3(N)
    seat.boxes(C, T3, N3, .44, .40, .40, col)
    seat.boxes(C + N3 * .18, T3, N3, .44, .06, .75, col * .85)
strip(tri, DT, ZT, DT, ZT + 1.2, CONC)                        # parapet atas
strip(tri, DT + .3, 0, DT + .3, ZT + 1.2, CREAM)              # dinding luar krem
P, N, _ = oval(DT + .9, sp=6.0)
tri.boxes(to3(P, 0), t3(N), n3(N), .9, .9, ZT + 1.2, (.7, .66, .57))   # pilar fasad
P = oval(D0 - .15, sp=2.0)[0]                                  # pagar hitam depan tribun
tri.bars(to3(P, Z0), to3(P, Z0 + 1.1), .06, DARK)
ring_bars(tri, D0 - .15, Z0 + 1.1, .07, DARK, sp=2.0)

# ---------- atap tribun utama berbentuk kapal (sisi barat = y+) ----------
YB, XR = R0 + DT + 1.2, 36.0
def yf(x): return R0 + 9.0 + (YB - (R0 + 9.0)) * (np.abs(x) / XR) ** 3
def zf(x): return 16.0 + 3.2 * (np.abs(x) / XR) ** 2       # garis lambung naik di kedua ujung (haluan & buritan)
def zb(x): return 18.2 + 1.6 * (np.abs(x) / XR) ** 2
xs = np.linspace(-XR, XR, 73); tt = np.linspace(0, 1, 7)
G = np.array([[[x, yf(x) + (YB - yf(x)) * t, zf(x) + (zb(x) - zf(x)) * t + .6 * math.sin(math.pi * t)] for t in tt] for x in xs])
Q = np.stack([G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:]], 2).reshape(-1, 4, 3)
roof.quads(Q, ROOFB)
F0 = G[:, 0]; Fb = F0 - np.array([0, 0, 2.2])                  # lambung kapal (fascia)
roof.quads(np.stack([F0[:-1], F0[1:], Fb[1:], Fb[:-1]], 1), (.015, .12, .42))
roof.bars(F0[:-1] - [0, .05, .7], F0[1:] - [0, .05, .7], .18, (.95, .95, .95))   # pita putih
roof.bars(Fb[:-1], Fb[1:], .22, (.95, .8, .2))                                     # lis emas bawah
for x in np.arange(-32, 33, 4.0):
    k = int(round((x + XR) / (2 * XR) * 72))
    roof.bars(G[k, :-1] - [0, 0, .5], G[k, 1:] - [0, 0, .5], .35, STEEL)          # rusuk
for x in np.arange(-30, 31, 6.0):
    roof.bars([[x, YB + .6, 0]], [[x, YB + .6, zb(x)]], .9, (.92, .92, .92))      # kolom belakang
    roof.bars([[x, YB + .6, ZT + 2]], [[x, yf(x) + 4, zf(x) - .4]], .3, STEEL)    # penopang miring

# ---------- layar LED di atas tribun timur (y-) ----------
SY_ = -(R0 + DT + 2.4)
tri.boxes(np.array([[0, SY_ - .5, 10.6]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), 21, .8, 8.8, DARK)
for x in (-8, 8): tri.bars([[x, SY_ - .5, 0]], [[x, SY_ - .5, 10.6]], .7, (.3, .3, .32))
SCR = np.array([[-10, SY_ + .01, 11.0], [10, SY_ + .01, 11.0], [10, SY_ + .01, 19.0], [-10, SY_ + .01, 19.0]])
scr.quads(SCR[None], (.05, .25, .9))

# ---------- menara lampu berkisi ----------
TW = [(sx * (SX + 24), sy * (R0 + DT + 10)) for sx in (-1, 1) for sy in (-1, 1)]
HT = 44.0
for (tx, ty) in TW:
    legs = []
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        legs.append(([tx + a * 1.6, ty + b * 1.6, 0], [tx + a * .7, ty + b * .7, HT]))
    for P0_, P1_ in legs: tri.bars([P0_], [P1_], .22, (.62, .63, .66))
    for h in np.arange(3, HT, 3.0):
        s = 1.6 - .9 * h / HT; c = [[tx - s, ty - s, h], [tx + s, ty - s, h], [tx + s, ty + s, h], [tx - s, ty + s, h]]
        tri.bars(c, np.roll(c, -1, 0), .1, (.62, .63, .66))
    to = Vector((-tx, -ty, 0)).normalized(); n = np.array([[to.x, to.y, 0]]); t = np.array([[-to.y, to.x, 0]])
    tri.boxes(np.array([[tx, ty, HT]]), t, n, 9, .8, 5, (.25, .26, .28))
    emit.boxes(np.array([[tx + to.x * .45, ty + to.y * .45, HT + .3]]), t, n, 8.4, .1, 4.4, (14, 13.5, 12) if MODE == 'malam' else (1.2, 1.2, 1.15))

# ---------- sekitar: tanah, pepohonan rimbun, tambak ----------
land.boxes(np.array([[0, 0, -.2]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), 2400, 2400, .05, (.16, .26, .1))
land.boxes(np.array([[0, 0, -.12]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), 2 * (SX + R0 + DT + 26), 2 * (R0 + DT + 22), .1, (.42, .42, .4))
for i in range(6):                                              # tambak
    land.boxes(np.array([[260 + 70 * (i % 3), -180 + 90 * (i // 3) * 2.2, -.1]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), 60, 70, .05, (.1, .2, .22))
Cs, Ws, Hs, Cols, Tr = [], [], [], [], []
for i in range(900):
    a, rr = hsh(i) * 2 * math.pi, 1.0 + hsh(i + 311) * 1.4
    x = math.cos(a) * (SX + R0 + DT + 30) * rr; y = math.sin(a) * (R0 + DT + 30) * rr * 1.1
    if abs(x) > 240 or abs(y) > 240: continue
    Cs.append((x, y, 2.2)); Ws.append(5 + 5 * hsh(i + 7)); Hs.append(5 + 6 * hsh(i + 9)); Tr.append((x, y, 0))
    g = .5 + .5 * hsh(i + 13); Cols.append((.05 * g + .03, .2 * g + .08, .05 * g + .02))
k = len(Cs); I3, J3 = np.tile([[1., 0, 0]], (k, 1)), np.tile([[0, 1., 0]], (k, 1))
land.boxes(np.array(Tr), I3, J3, .5, .5, 2.6, (.2, .13, .07))
land.boxes(np.array(Cs), I3, J3, np.array(Ws), np.array(Ws) * .9, np.array(Hs), np.array(Cols))
land.boxes(np.array(Cs) + np.array([0, 0, 2.0]), I3, J3, np.array(Ws) * .7, np.array(Ws) * 1.1, np.array(Hs) * .8, np.array(Cols) * 1.15)

# ---------- material ----------
def mat_attr(name, rough=.75, emit_=False, metal=0.0, vary=0.0, bump=0.0, nscale=1.0, spec=0.5, coat=0.0, glow=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = 'c'
    if emit_:
        b.inputs["Base Color"].default_value = (0, 0, 0, 1); nt.links.new(at.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
        return m
    src = at.outputs["Color"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    for kk in ("Specular IOR Level", "Specular"):
        if kk in b.inputs: b.inputs[kk].default_value = spec; break
    if coat and "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = coat
    if vary or bump:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = nscale; nz.inputs["Detail"].default_value = 8
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        if vary:
            cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (1 - vary, 1 - vary, 1 - vary, 1)
            nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
            nt.links.new(src, mx.inputs[6]); nt.links.new(cr.outputs["Color"], mx.inputs[7]); src = mx.outputs[2]
        if bump:
            bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump; bm.inputs["Distance"].default_value = .02
            nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(src, b.inputs["Base Color"])
    return m
tri.obj("Tribun", mat_attr("Beton", rough=.88, vary=.3, bump=.25, nscale=.9, spec=.3))
seat.obj("Kursi", mat_attr("Plastik", rough=.38, vary=.06, nscale=3, spec=.5, coat=.12))
roof.obj("AtapKapal", mat_attr("AtapBiru", rough=.4, metal=.35, vary=.08, nscale=.4, spec=.6))
pit.obj("Lapangan", mat_attr("Rumput", rough=.92, vary=.26, bump=.3, nscale=1.6, spec=.2))
land.obj("Sekitar", mat_attr("Tanah", rough=.85, vary=.3, nscale=.08, spec=.25))
emit.obj("Lampu", mat_attr("LampuSorot", emit_=True))
scr.obj("Layar", mat_attr("LayarLED", emit_=True, glow=3.0 if MODE == 'malam' else 1.5))

# ---------- cahaya ----------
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
w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; wn = w.node_tree
bg = next(n for n in wn.nodes if n.type == "BACKGROUND")
if MODE == 'siang':
    sky = wn.nodes.new("ShaderNodeTexSky")
    types = [i.identifier for i in sky.bl_rna.properties["sky_type"].enum_items]
    for t in types:
        if t not in ('PREETHAM', 'HOSEK_WILKIE'): sky.sky_type = t; break
    for kk, v in (("sun_disc", False), ("sun_elevation", math.radians(38)), ("sun_rotation", math.radians(140)), ("altitude", 200.0)):
        try: setattr(sky, kk, v)
        except Exception: pass
    wn.links.new(sky.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = .32
    sd = lamp('SUN', "Matahari", (0, 0, 100), None, 4.4, (1, .95, .88)); sd.data.angle = math.radians(1.2)
    sd.rotation_euler = (math.radians(52), 0, math.radians(230))
else:
    bg.inputs["Color"].default_value = (.008, .016, .04, 1); bg.inputs["Strength"].default_value = 1.0
    lamp('SUN', "Bulan", (0, 0, 100), None, .06, (.6, .7, 1.0)).rotation_euler = (math.radians(50), 0, math.radians(120))
    for q, (tx, ty) in enumerate(TW):
        lamp('SPOT', f"Sorot{q}", (tx, ty, HT + 1), (tx * .2, ty * .2, 0), 9e5, (.95, .97, 1.0), size=2.0, spot=(math.radians(62), .4), shadow=q < 2)
    lamp('AREA', "Isi", (0, 0, 70), (0, 0, 0), 5e4, (.75, .82, 1.0), size=120, shadow=False)
    # lampu fasad hangat di luar tribun utama + plaza, supaya sudut luar tidak hitam
    lamp('AREA', "Fasad", (0, YB + 45, 9), (0, YB, 10), 4e4, (1.0, .8, .55), size=60, shadow=False)
    for x in (-28, -14, 0, 14, 28):
        lamp('POINT', f"Plaza{x}", (x, YB + 14, 6), None, 2500, (1.0, .78, .5), size=1.0, shadow=False)

r = sc.render
try: r.engine = 'BLENDER_EEVEE'
except TypeError as e: print("engine:", e)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, RES
ee = sc.eevee
for kk, v in (("taa_render_samples", SPP), ("use_raytracing", True), ("ray_tracing_method", 'SCREEN'), ("use_shadows", True),
              ("use_fast_gi", True), ("fast_gi_method", 'GLOBAL_ILLUMINATION')):
    try: setattr(ee, kk, v)
    except Exception as e: print("eevee", kk, e)
try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("look:", e)
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
print(f"bangun {time.time() - T0:.1f} dtk", flush=True)

# ---------- kamera ----------
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_end = 3000
CAMS = [
    ("c01-drone",       (-150, -175, 105), (0, 5, 0), 26),            # hook: drone turun ke mangkuk
    ("c02-fasad",       (34, R0 + DT + 62, 1.7), (0, R0 + 20, 13), 20),# setinggi mata di luar tribun utama
    ("c03-atap-kapal",  (14, -22, 1.7), (0, R0 + 18, 13), 18),        # dari lapangan: atap kapal tribun utama
    ("c04-layar",       (0, 14, 1.7), (0, SY_, 14), 22),               # dari lapangan ke layar LED timur
    ("c05-orbit",       (165, 70, 85), (0, 0, 0), 26),                 # drone mengitari
    ("c06-lapangan",    (-44, -16, 1.7), (40, 14, 5), 17),             # wide setinggi mata (tangga kasta)
    ("c07-pojok",       (SX + 18, -(R0 - 4), 1.7), (SX + 40, -(R0 + 26), 9), 16),
    ("c08-lintasan",    (-SX - 20, R0 + 4, .9), (10, 0, 1.2), 18),     # rendah dari lintasan
    ("c09-balik-kursi", (6, -(R0 + 24), 9.5), (0, R0 + 12, 5), 24),    # dari tribun timur ke tribun utama
    ("c10-top-down",    (0, 0, 240), None, 30),
]
for name, loc, tgt, lens in CAMS:
    if ONLY and name not in ONLY and name[:3] not in ONLY: continue
    t = time.time(); cam.location = loc; cd.lens = lens
    if tgt is None: cam.rotation_euler = (0, 0, 0)
    else: aim(cam, tgt)
    bpy.context.view_layer.update()
    pr = [world_to_camera_view(sc, cam, Vector(p)) for p in SCR]
    print("PROJ", name, "layar", [[round(v.x * 1080), round((1 - v.y) * 1920)] for v in pr], flush=True)
    r.filepath = os.path.join(OUT, f"{name}-{MODE}.jpg"); bpy.ops.render.render(write_still=True)
    print(f"{name} {time.time() - t:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
