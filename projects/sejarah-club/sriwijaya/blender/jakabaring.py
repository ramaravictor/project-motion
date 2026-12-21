# Stadion Gelora Sriwijaya (Jakabaring), prosedural numpy. Acuan bentuk: foto Commons di assets/foto/.
# Oval + lintasan atletik 8 jalur, kursi kuning/merah/biru per sektor, dua atap melengkung dengan rangka busur
# di kedua sisi panjang, menara obor PON, 4 tiang lampu sorot, jalur + stasiun LRT, pohon, danau.
#   Blender -b --factory-startup --python jakabaring.py -- <folder-out> [RES%] [kamera,..] [siang|malam]
import bpy, sys, os, math, time, random, numpy as np
from mathutils import Vector

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if len(argv) > 0 else "/tmp/jakabaring"
RES = int(argv[1]) if len(argv) > 1 else 40
ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
MODE = argv[3] if len(argv) > 3 else 'siang'
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

# ---------- denah oval: dua garis lurus + dua setengah lingkaran (lintasan 400 m) ----------
L = 42.2                     # setengah panjang garis lurus
CNT_S, CNT_A = 140, 180      # titik tetap per potongan untuk strip yang disambung

def path(r, fixed=False, sp=.52):
    Ps, Ns, Us = [], [], []
    for i in range(4):
        if i % 2 == 0:
            k = CNT_S if fixed else max(1, int(round(2 * L / sp))); u = (np.arange(k) + .5) / k
            if i == 0: x = -L + 2 * L * u; y = np.full(k, -r); n = (0., -1.); U = x + L
            else: x = L - 2 * L * u; y = np.full(k, r); n = (0., 1.); U = 300 + 2 * L * u
            P = np.column_stack([x, y]); N = np.tile(n, (k, 1))
        else:
            k = CNT_A if fixed else max(1, int(round(math.pi * max(r, .01) / sp))); u = (np.arange(k) + .5) / k
            a0, cx = (-math.pi / 2, L) if i == 1 else (math.pi / 2, -L)
            ang = a0 + u * math.pi; N = np.column_stack([np.cos(ang), np.sin(ang)])
            P = np.array([cx, 0.]) + N * r; U = (100 if i == 1 else 500) + u * math.pi * 55
        Ps.append(P); Ns.append(N); Us.append(U)
    return np.concatenate(Ps), np.concatenate(Ns), np.concatenate(Us)

def to3(P, z): return np.column_stack([P, np.broadcast_to(np.asarray(z, float), (len(P),))])
def n3(N): return np.column_stack([N, np.zeros(len(N))])
def t3(N): return np.column_stack([-N[:, 1], N[:, 0], np.zeros(len(N))])
def hsh(i): x = np.sin(np.asarray(i, float) * 12.9898 + 78.233) * 43758.5453; return x - np.floor(x)

SG = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float)
FT = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
Z3 = np.array([0, 0, 1.0]); X3 = np.array([[1., 0, 0]]); Y3 = np.array([[0, 1., 0]])
class Mesh:
    def __init__(s): s.V, s.F, s.C, s.n = [], [], [], 0
    def _col(s, col, k): return np.broadcast_to(np.asarray(col, float).reshape(-1, 3), (k, 3))
    def box8(s, V8, col):
        k = len(V8)
        if not k: return
        s.V.append(V8.reshape(-1, 3)); s.F.append((FT[None] + (s.n + 8 * np.arange(k))[:, None, None]).reshape(-1, 4))
        s.C.append(np.repeat(s._col(col, k), 6, 0)); s.n += 8 * k
    def boxes(s, C, T, N, w, d, h, col):
        C = np.asarray(C, float).reshape(-1, 3); k = len(C)
        T = np.broadcast_to(np.asarray(T, float).reshape(-1, 3), (k, 3)); N = np.broadcast_to(np.asarray(N, float).reshape(-1, 3), (k, 3))
        w, d, h = [np.broadcast_to(np.asarray(x, float).reshape(-1), (k,)).reshape(-1, 1, 1) for x in (w, d, h)]
        s.box8(C[:, None, :] + SG[None, :, 0:1] * T[:, None, :] * w / 2 + SG[None, :, 1:2] * N[:, None, :] * d / 2 + SG[None, :, 2:3] * Z3 * h, col)
    def bars(s, P, Q, th, col):
        P = np.asarray(P, float).reshape(-1, 3); Q = np.asarray(Q, float).reshape(-1, 3)
        u = Q - P; u = u / np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-6)
        ref = np.where(np.abs(u[:, 2:3]) > .9, np.array([[1., 0, 0]]), np.array([[0, 0, 1.]]))
        v = np.cross(u, ref); v /= np.linalg.norm(v, axis=1, keepdims=True); w = np.cross(u, v)
        r = np.broadcast_to(np.asarray(th, float).reshape(-1), (len(P),)).reshape(-1, 1) / 2
        cn = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        s.box8(np.stack([P + (a * v + b * w) * r for a, b in cn] + [Q + (a * v + b * w) * r for a, b in cn], 1), col)
    def quads(s, Q, col):
        k = len(Q)
        if not k: return
        s.V.append(Q.reshape(-1, 3)); s.F.append(np.arange(4)[None] + s.n + 4 * np.arange(k)[:, None]); s.C.append(s._col(col, k)); s.n += 4 * k
    def obj(s, name, mat):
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

def strip(m, r0, z0, r1, z1, col):
    P0 = path(r0, True)[0]; P1 = path(r1, True)[0]; n = len(P0); i = np.arange(n); j = (i + 1) % n
    m.quads(np.stack([to3(P0[i], z0), to3(P0[j], z0), to3(P1[j], z1), to3(P1[i], z1)], 1), col)
def ring(m, r, z, th, col):
    P = to3(path(r, True)[0], z); m.bars(P, np.roll(P, -1, 0), th, col)

# ---------- warna ----------
CONC, CONC2, DARK, WHITE, STEEL = (.6, .6, .58), (.5, .5, .49), (.12, .13, .15), (.92, .92, .9), (.85, .86, .88)
PAL = np.array([[.95, .72, .04], [.78, .07, .05], [.05, .24, .72]])
tri, seat, roof, memb, pit, grnd, emit, tree, water = [Mesh() for _ in range(9)]

# ---------- lapangan + lintasan ----------
strip(pit, .01, 0, 36.5, 0, (.08, .33, .07))
for s in range(16):
    x0 = -52.5 + s * 105 / 16
    pit.boxes([[x0 + 105 / 32, 0, .005]], X3, Y3, 105 / 16, 68, .01, (.07, .29, .06) if s % 2 else (.1, .37, .08))
def line(p, q, th=.12): pit.bars([[p[0], p[1], .03]], [[q[0], q[1], .03]], th, (.95, .95, .95))
for y in (-34, 34): line((-52.5, y), (52.5, y))
for x in (-52.5, 0, 52.5): line((x, -34), (x, 34))
for sg in (-1, 1):
    X = 52.5 * sg
    for dx, hw in ((16.5, 20.16), (5.5, 9.16)):
        line((X, -hw), (X - sg * dx, -hw)); line((X, hw), (X - sg * dx, hw)); line((X - sg * dx, -hw), (X - sg * dx, hw))
    pit.bars([[X, -3.66, 0], [X, 3.66, 0], [X, -3.66, 2.44]], [[X, -3.66, 2.44], [X, 3.66, 2.44], [X, 3.66, 2.44]], .14, (1, 1, 1))
ang = np.linspace(0, 2 * math.pi, 49)
pit.bars(np.column_stack([9.15 * np.cos(ang[:-1]), 9.15 * np.sin(ang[:-1]), np.full(48, .03)]),
         np.column_stack([9.15 * np.cos(ang[1:]), 9.15 * np.sin(ang[1:]), np.full(48, .03)]), .12, (.95, .95, .95))
strip(pit, 36.5, .01, 46.5, .01, (.52, .16, .08))                      # lintasan tartan
for k in range(9): ring(pit, 36.5 + 1.22 * k + (.04 if k == 0 else 0), .03, .07, (.95, .95, .95))
strip(pit, 46.5, .01, 48.8, .01, (.32, .34, .33))                       # apron

# ---------- tribun satu tingkat, oval penuh ----------
R_D0, Z0, ROWS, D, R = 49.0, 1.2, 34, .82, .44
strip(tri, R_D0 - .3, 0, R_D0 - .3, Z0, DARK)                            # dinding depan
strip(emit, R_D0 - .6, .1, R_D0 - .6, .95, (1.6, 1.0, .25))              # papan iklan
for r in range(ROWS):
    d, z = R_D0 + r * D, Z0 + r * R
    strip(tri, d, z, d + D, z, CONC); strip(tri, d, z - R if r else 0, d, z, CONC2)
    P, N, U = path(d + D * .45)
    keep = (U % 24) > 1.3; P, N, U = P[keep], N[keep], U[keep]; k = len(P)
    col = PAL[(U // 24).astype(int) % 3] * (.86 + .16 * hsh(np.arange(k) + r * 977))[:, None]
    C, T, Nn = to3(P, z), t3(N), n3(N)
    seat.boxes(C, T, Nn, .46, .42, .42, col); seat.boxes(C + Nn * .19, T, Nn, .46, .06, .78, col * .82)
TOP_D, TOP_Z = R_D0 + ROWS * D, Z0 + (ROWS - 1) * R
strip(tri, TOP_D, TOP_Z, TOP_D + 2.5, TOP_Z, CONC)                        # selasar atas
strip(tri, TOP_D + 2.5, TOP_Z, TOP_D + 2.5, TOP_Z + 1.2, WHITE)          # tembok pembatas
strip(tri, TOP_D + 3.5, 0, TOP_D + 3.5, TOP_Z + 2.5, (.8, .8, .77))      # fasad luar
Pf, Nf, _ = path(TOP_D + 4.6, sp=4.0)
roof.bars(to3(Pf, 0), to3(Pf, TOP_Z + 2.0), .5, WHITE)                    # sirip fasad
for zz in (5, 10): ring(roof, TOP_D + 4.6, zz, .35, WHITE)

# ---------- dua atap melengkung + rangka busur di sisi panjang ----------
za = lambda x: 24 + 22 * (1 - (x / 72) ** 2)
zr = lambda x, y: za(x) - .022 * (y - 64) ** 2
XS, YS = np.linspace(-68, 68, 35), np.linspace(46, 82, 10)
for s in (-1, 1):
    Q = []
    for a in range(len(XS) - 1):
        for b in range(len(YS) - 1):
            x0, x1, y0, y1 = XS[a], XS[a + 1], YS[b], YS[b + 1]
            Q.append([[x0, s * y0, zr(x0, y0)], [x1, s * y0, zr(x1, y0)], [x1, s * y1, zr(x1, y1)], [x0, s * y1, zr(x0, y1)]])
    memb.quads(np.array(Q), (.94, .94, .93))
    for x in XS[::2]:                                                       # rusuk melintang
        P = np.array([[x, s * y, zr(x, y) - .4] for y in YS]); roof.bars(P[:-1], P[1:], .35, STEEL)
    for y in (46, 82): P = np.array([[x, s * y, zr(x, y) - .2] for x in XS]); roof.bars(P[:-1], P[1:], .5, WHITE)
    xa = np.linspace(-72, 72, 49)                                           # busur utama: dua chord + diagonal
    TOPc = np.array([[x, s * 64, za(x) + 3.2] for x in xa]); BOTc = np.array([[x, s * 64, za(x) + .3] for x in xa])
    for c in (TOPc, BOTc): roof.bars(c[:-1], c[1:], .9, WHITE)
    roof.bars(TOPc[:-1:2], BOTc[1::2], .4, WHITE); roof.bars(BOTc[1::2], TOPc[2::2], .4, WHITE)
    for sx in (-1, 1):                                                      # kaki busur ke tanah
        roof.bars([[sx * 72, s * 64, za(72)]], [[sx * 82, s * 64, 0]], 2.2, WHITE)
        roof.bars([[sx * 72, s * 64, za(72) + 3]], [[sx * 82, s * 64, 0]], 1.4, WHITE)
    emit.boxes(np.array([[x, s * 47, zr(x, 47) - .6] for x in XS[1::3]]), X3, Y3, 1.6, .9, .2, (6, 6, 5.6))

# ---------- menara obor PON ----------
TX, TY, TH = 128.0, -30.0, 46.0
for a in range(4):
    g = a * math.pi / 2 + math.pi / 4
    roof.bars([[TX + 2.2 * math.cos(g), TY + 2.2 * math.sin(g), 0]], [[TX + .9 * math.cos(g), TY + .9 * math.sin(g), TH]], .7, (.78, .74, .62))
for zz in np.arange(4, TH, 4.5):
    rr = 2.2 - 1.3 * zz / TH; P = np.array([[TX + rr * math.cos(a * math.pi / 2 + math.pi / 4), TY + rr * math.sin(a * math.pi / 2 + math.pi / 4), zz] for a in range(5)])
    roof.bars(P[:-1], P[1:], .3, (.78, .74, .62))
tri.boxes([[TX, TY, TH]], X3, Y3, 4.2, 4.2, 1.6, (.25, .22, .2))
tri.boxes([[TX, TY, 0]], X3, Y3, 9, 9, 1.0, CONC2)
emit.boxes([[TX, TY, TH + 1.6]], X3, Y3, 3.0, 3.0, 2.2 if MODE != 'siang' else .01, (9, 3.2, .5))

# ---------- tiang lampu sorot ----------
MASTS = [(sx * 104, sy * 80) for sx in (-1, 1) for sy in (-1, 1)]
for mx, my in MASTS:
    roof.bars([[mx, my, 0]], [[mx, my, 52]], 1.4, (.7, .7, .7))
    nv = -np.array([mx, my, 0.]) / math.hypot(mx, my); tv = np.array([-nv[1], nv[0], 0])
    tri.boxes([[mx, my, 50]], tv, nv, 9, 1.0, 5, DARK)
    emit.boxes([[mx + nv[0] * .6, my + nv[1] * .6, 50.5]], tv, nv, 8.2, .1, 4, (8, 8, 7.5) if MODE != 'siang' else (.4, .4, .4))

# ---------- sekitar: tanah, plaza, LRT, pohon, danau, kota ----------
grnd.boxes([[0, 0, -.25]], X3, Y3, 2400, 2400, .05, (.2, .3, .14))
strip(grnd, TOP_D + 3.5, -.12, TOP_D + 30, -.12, (.6, .6, .57))           # plaza keliling
grnd.boxes([[0, -128, -.14]], X3, Y3, 300, 26, .05, (.2, .2, .21))       # jalan raya selatan
LY = -150.0                                                               # LRT elevated
grnd.boxes([[0, LY, 11.5]], X3, Y3, 1200, 7, 1.6, (.82, .82, .8))
xs = np.arange(-600, 601, 30.0)
grnd.boxes(np.column_stack([xs, np.full(len(xs), LY), np.zeros(len(xs))]), X3, Y3, 2.2, 2.2, 11.6, (.75, .75, .72))
grnd.boxes([[40, LY, 13.1]], X3, Y3, 80, 24, 9, (.88, .88, .86))          # stasiun
QS = []
for b in range(16):
    u0, u1 = b / 16, (b + 1) / 16; y0, y1 = LY - 14 + 28 * u0, LY - 14 + 28 * u1
    h0, h1 = 22.1 + 6 * math.sin(math.pi * u0), 22.1 + 6 * math.sin(math.pi * u1)
    QS.append([[-2, y0, h0], [82, y0, h0], [82, y1, h1], [-2, y1, h1]])
memb.quads(np.array(QS), (.75, .1, .08))
for c, x in enumerate((-60, -40, -20)):                                   # kereta
    grnd.boxes([[x, LY, 13.1]], X3, Y3, 19, 3, 3.6, WHITE); grnd.boxes([[x, LY, 14.2]], X3, Y3, 19.1, 3.1, .7, (.75, .08, .06))
water.boxes([[0, 300, -.18]], X3, Y3, 900, 220, .05, (.04, .09, .12))     # danau Jakabaring
rng = random.Random(7); TC, TS = [], []
while len(TC) < 420:
    x, y = rng.uniform(-380, 380), rng.uniform(-260, 180)
    if (abs(x) < L + 115 and abs(y) < 112) or abs(y - LY) < 16 or abs(y + 128) < 15 or math.hypot(x - TX, y - TY) < 12: continue
    TC.append((x, y)); TS.append(rng.uniform(4, 8))
TC, TS = np.array(TC), np.array(TS)
tree.boxes(to3(TC, 0), X3, Y3, .6, .6, TS * .5, (.25, .17, .1))
tree.boxes(to3(TC, 0) + np.column_stack([np.zeros((len(TC), 2)), TS * .45]), X3, Y3, TS * .9, TS * .9, TS * .8,
           np.column_stack([.1 + .06 * hsh(np.arange(len(TC))), .26 + .1 * hsh(np.arange(len(TC)) + 3), .07 * np.ones(len(TC))]))
rng = random.Random(5); Cs, Ws, Hs, Cols = [], [], [], []
while len(Cs) < 140:
    rr, g = rng.uniform(450, 900), rng.uniform(0, 2 * math.pi)
    Cs.append((rr * math.cos(g), rr * math.sin(g), 0)); Ws.append(rng.uniform(16, 40)); Hs.append(rng.uniform(12, 90))
    v = rng.uniform(.55, .85); Cols.append((v * .92, v * .94, v))
grnd.boxes(np.array(Cs), X3, Y3, np.array(Ws), np.array(Ws) * .8, np.array(Hs), np.array(Cols))

# ---------- material ----------
def mat_attr(name, rough=.75, emit_=False, metal=0.0, vary=0.0, bump=0.0, nscale=1.0, spec=0.5, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = 'c'
    if emit_:
        b.inputs["Base Color"].default_value = (0, 0, 0, 1); nt.links.new(at.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.0
        return m
    src = at.outputs["Color"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs: b.inputs[k].default_value = spec; break
    if coat and "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = coat
    if vary or bump:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = nscale; nz.inputs["Detail"].default_value = 10; nz.inputs["Roughness"].default_value = .6
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        if vary:
            cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (1 - vary, 1 - vary, 1 - vary, 1); cr.color_ramp.elements[1].color = (1, 1, 1, 1)
            nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
            nt.links.new(src, mx.inputs[6]); nt.links.new(cr.outputs["Color"], mx.inputs[7]); src = mx.outputs[2]
        if bump:
            bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump; bm.inputs["Distance"].default_value = .02
            nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(src, b.inputs["Base Color"])
    return m
tri.obj("Tribun", mat_attr("Beton", rough=.88, vary=.3, bump=.25, nscale=.9, spec=.3))
seat.obj("Kursi", mat_attr("Plastik", rough=.36, vary=.08, nscale=3, spec=.55, coat=.15))
roof.obj("Rangka", mat_attr("Baja", rough=.32, metal=.6, vary=.05, nscale=2))
memb.obj("Atap", mat_attr("Membran", rough=.5, spec=.35, vary=.05, nscale=.2))
pit.obj("Lapangan", mat_attr("Rumput", rough=.92, vary=.25, bump=.3, nscale=1.6, spec=.2))
grnd.obj("Sekitar", mat_attr("Tanah", rough=.8, vary=.2, nscale=.04, spec=.3))
tree.obj("Pohon", mat_attr("Daun", rough=.85, vary=.3, bump=.4, nscale=.6, spec=.2))
water.obj("Danau", mat_attr("Air", rough=.06, spec=.8))
emit.obj("Cahaya", mat_attr("Lampu", emit_=True))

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
def haze(density, col):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 60)); c = bpy.context.object; c.name = "Kabut"; c.scale = (1400, 1400, 120)
    m = bpy.data.materials.new("Kabut"); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED": nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (*col, 1); v.inputs["Density"].default_value = density; v.inputs["Anisotropy"].default_value = .5
    nt.links.new(v.outputs[0], out.inputs["Volume"]); c.data.materials.append(m)

w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; wn = w.node_tree
bg = next(n for n in wn.nodes if n.type == "BACKGROUND")
SUN_EL, SUN_AZ = math.radians(34), math.radians(212)
if MODE == 'siang':
    sky = wn.nodes.new("ShaderNodeTexSky")
    types = [i.identifier for i in sky.bl_rna.properties["sky_type"].enum_items]
    for t in types:
        if t not in ('PREETHAM', 'HOSEK_WILKIE'): sky.sky_type = t; break
    for k, v in (("sun_disc", False), ("sun_elevation", SUN_EL), ("sun_rotation", SUN_AZ), ("altitude", 200.0), ("air_density", 1.2), ("dust_density", 1.6)):
        try: setattr(sky, k, v)
        except Exception: pass
    wn.links.new(sky.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = .32
    sd = lamp('SUN', "Matahari", (0, 0, 100), None, 4.6, (1, .95, .88)); sd.data.angle = math.radians(1.2)
    sd.rotation_euler = (math.pi / 2 - SUN_EL, 0, SUN_AZ + math.pi / 2)
    haze(.0004, (.78, .86, 1.0))
else:
    bg.inputs["Color"].default_value = (.01, .016, .04, 1); bg.inputs["Strength"].default_value = 1.0
    lamp('SUN', "Bulan", (0, 0, 100), None, .08, (.6, .7, 1.0)).rotation_euler = (math.radians(50), 0, math.radians(120))
    for q, (mx, my) in enumerate(MASTS):
        lamp('SPOT', f"Sorot{q}", (mx * .97, my * .97, 50), (mx * .1, my * .1, 0), 4.5e5, (.95, .97, 1.0), size=1.0, spot=(math.radians(60), .4), shadow=True)
    for s in (-1, 1):
        for x in (-40, 0, 40):
            lamp('SPOT', f"Atap{s}{x}", (x, s * 47, zr(x, 47) - 1), (x * .5, -s * 5, 0), 1.2e5, (1, .97, .9), size=.6, spot=(math.radians(70), .5), shadow=False)
    lamp('POINT', "Obor", (TX, TY, TH + 4), None, 2.5e4, (1, .55, .2), size=2, shadow=False)
    lamp('AREA', "Isi", (0, 0, 90), (0, 0, 0), 1.0e5, (.75, .82, 1.0), size=140, shadow=False)
    haze(.0011, (.85, .88, 1.0))

r = sc.render
try: r.engine = 'BLENDER_EEVEE'
except TypeError as e: print("engine:", e)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, RES
ee = sc.eevee
for k, v in (("taa_render_samples", 48), ("use_raytracing", True), ("ray_tracing_method", 'SCREEN'), ("use_shadows", True), ("shadow_ray_count", 2),
             ("shadow_step_count", 8), ("use_fast_gi", True), ("fast_gi_method", 'GLOBAL_ILLUMINATION'), ("fast_gi_distance", 6.0),
             ("volumetric_tile_size", '8'), ("volumetric_samples", 64), ("volumetric_end", 1200.0), ("use_volumetric_shadows", True)):
    try: setattr(ee, k, v)
    except Exception as e: print("eevee", k, e)
try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("look:", e)
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88
print(f"bangun {time.time() - T0:.1f} dtk", flush=True)

# ---------- studi sudut kamera ----------
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_end = 4000
CAMS = [
    ("01-drone",       (230, -300, 190), (0, 0, 8), 30),      # establishing + LRT + kota
    ("02-drone-rendah",(150, -165, 48), (0, 15, 14), 22),     # sapuan rendah di atas plaza
    ("03-atap",        (0, -40, 1.7), (0, -64, 40), 16),      # dari lintasan mendongak ke atap melengkung
    ("04-tribun",      (6, -74, 17.6), (0, 0, 0), 22),        # dari selasar atas menyeberang mangkuk
    ("05-lintasan",    (30, -41.5, 1.6), (-60, 40, 8), 20),   # setinggi mata di lintasan
    ("06-top-down",    (0, 0, 330), None, 30),                # peta, alamat kursi
    ("07-obor",        (110, -52, 2), (128, -30, 40), 18),     # menara obor PON
    ("08-lrt",         (130, -185, 30), (0, 0, 8), 26),       # dari stasiun LRT
]
for name, loc, tgt, lens in CAMS:
    if ONLY and name not in ONLY and name[:2] not in ONLY: continue
    t = time.time(); cam.location = loc; cd.lens = lens
    if tgt is None: cam.rotation_euler = (0, 0, math.pi / 2)
    else: aim(cam, tgt)
    r.filepath = os.path.join(OUT, name + ("" if MODE == "siang" else "-" + MODE) + ".jpg"); bpy.ops.render.render(write_still=True)
    print(f"{name} {time.time() - t:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
