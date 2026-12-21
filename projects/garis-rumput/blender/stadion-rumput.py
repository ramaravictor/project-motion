# Stadion koreo suporter (projects/koreo-suporter-proses/blender/stadion.py, SIANG) + lapangan 18 pita UEFA.
# File koreo TIDAK diubah: sumbernya dibaca, 14 garis lama dibuang, lalu lapangan pita dibangun di atasnya.
# Terang/gelap pita bergantung arah pandang (rumput rebah), jadi dari sisi seberang warnanya tertukar.
#   Blender -b --factory-startup --python stadion-rumput.py -- <out> [RES%] [kamera,..]
import bpy, sys, os, math, time
from mathutils import Vector, Matrix
import bmesh

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/stadion-rumput"; RES = int(argv[1]) if len(argv) > 1 else 40
ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', 'koreo-suporter-proses', 'blender', 'stadion.py')
src = open(SRC).read().split('# ---------- daftar sudut kamera')[0]
OLD = src[src.index('for s in range(14):'):src.index('def line(p, q')]
assert 'pit.boxes' in OLD and OLD.count('\n') == 3, OLD
src = src.replace(OLD, '')
sys.argv = ['blender', '--', OUT, str(RES), 'zz', 'siang']
g = {'__name__': '__main__', '__file__': SRC}
exec(compile(src, SRC, 'exec'), g)
sc = bpy.context.scene; aim = g['aim']

# ---------- pita UEFA ----------
L = 105.0
BANDS = [5.5] * 4 + [(L / 2 - 22) / 5] * 5
E = [0.0]
for b in BANDS: E.append(E[-1] + b)
X = [-L / 2 + e for e in E] + [L / 2 - e for e in reversed(E[:-1])]          # 19 batas, 18 pita
XS = [-60.0] + X + [60.0]                                                      # + run-off di kedua ujung
G = bpy.data.materials.new("RumputPita"); G.use_nodes = True; nt = G.node_tree
b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
tc = nt.nodes.new("ShaderNodeTexCoord")
n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 3.0; n1.inputs["Detail"].default_value = 8
n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 140; n2.inputs["Detail"].default_value = 4
for n in (n1, n2): nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
cr = nt.nodes.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
el[0].position, el[0].color = .3, (.055, .2, .03, 1); el[1].position, el[1].color = .72, (.12, .3, .05, 1)
nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"])
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .35
nt.links.new(cr.outputs["Color"], mx.inputs[6]); nt.links.new(n2.outputs["Color"], mx.inputs[7])
at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "dir"; at.attribute_type = 'GEOMETRY'
geo = nt.nodes.new("ShaderNodeNewGeometry")
dv = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(at.outputs["Fac"], dv.inputs["X"])
dp = nt.nodes.new("ShaderNodeVectorMath"); dp.operation = 'DOT_PRODUCT'
nt.links.new(geo.outputs["Incoming"], dp.inputs[0]); nt.links.new(dv.outputs[0], dp.inputs[1])
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -.4; mr.inputs["From Max"].default_value = .4
mr.inputs["To Min"].default_value = 1.75; mr.inputs["To Max"].default_value = .5
nt.links.new(dp.outputs["Value"], mr.inputs["Value"])
sca = nt.nodes.new("ShaderNodeVectorMath"); sca.operation = 'SCALE'
nt.links.new(mx.outputs[2], sca.inputs[0]); nt.links.new(mr.outputs["Result"], sca.inputs["Scale"])
nt.links.new(sca.outputs["Vector"], b.inputs["Base Color"])
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .3; bp.inputs["Distance"].default_value = .02
nt.links.new(n2.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
b.inputs["Roughness"].default_value = 1.0
for k in ("Specular IOR Level", "Specular"):
    if k in b.inputs: b.inputs[k].default_value = 0.0; break
# Pita melintang: mesin berjalan sepanjang lebar lapangan (sumbu y), jadi rumput rebah ke +y atau -y.
dv.inputs["X"].default_value = 0.0
for l in list(nt.links):
    if l.to_node == dv: nt.links.remove(l)
nt.links.new(at.outputs["Fac"], dv.inputs["Y"])
def pitch(name, rects):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); D = []
    for x0, x1, y0, y1, dd in rects:
        bm.faces.new([bm.verts.new(v) for v in ((x0, y0, -.01), (x1, y0, -.01), (x1, y1, -.01), (x0, y1, -.01))]); D.append(dd)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(G)
    me.attributes.new("dir", 'FLOAT', 'FACE').data.foreach_set("value", D); return o
DIR = lambda i: 1.0 if i % 2 else -1.0                                         # i=0 run-off; pita UEFA = i 1..18
pitch("LapanganPita", [(XS[i], XS[i + 1], -48, 48, DIR(i)) for i in range(len(XS) - 1)])
# versi "sedang dipotong" (s04): pita 0..4 selesai, pita 5 sedang dipotong per lajur 0,87 m, sisanya belum (dir 0)
BI, NL = 5, 7; LW = (XS[BI + 1] - XS[BI]) / NL; MX = XS[BI] + 3.5 * LW; MY = 4.0
R = [(XS[i], XS[i + 1], -48, 48, DIR(i)) for i in range(BI)]
for k in range(NL):
    a0 = XS[BI] + k * LW
    if k < 3: R.append((a0, a0 + LW, -48, 48, DIR(BI)))
    elif k == 3: R += [(a0, a0 + LW, -48, MY - .3, DIR(BI)), (a0, a0 + LW, MY - .3, 48, 0.0)]
    else: R.append((a0, a0 + LW, -48, 48, 0.0))
R += [(XS[i], XS[i + 1], -48, 48, 0.0) for i in range(BI + 1, len(XS) - 1)]
pitch("LapanganPotong", R)
g['X_PITA'] = X
Mesh, path, aisle_mask, vom_mask, to3, t3, n3, hsh, mat_attr = (g[k] for k in ("Mesh", "path", "aisle_mask", "vom_mask", "to3", "t3", "n3", "hsh", "mat_attr"))
import numpy as np

# ---------- penonton (duduk, 72 % kursi terisi; posisi kursi dihitung persis seperti tier()) ----------
def seat_rows(d0, z0, rows, Dd, Rr, vom_rows=(), sp=.52):
    Ps, Ns, Zs = [], [], []
    for rr in range(rows):
        d, z = d0 + rr * Dd, z0 + rr * Rr
        P, N, AX, CO, rc = path(d + Dd * .45, sp=sp)
        keep = ~aisle_mask(AX, CO, rc)
        if rr in vom_rows: keep &= ~vom_mask(AX, CO)
        Ps.append(P[keep]); Ns.append(N[keep]); Zs.append(np.full(keep.sum(), z))
    return [np.concatenate(v) for v in (Ps, Ns, Zs)]
LP, LN, LZ = seat_rows(g['L_D0'], g['L_Z0'], g['L_ROWS'], g['L_D'], g['L_R'], range(6, 14))
UP, UN, UZ = seat_rows(g['U_D0'], g['U_Z0'], g['U_ROWS'], g['U_D'], g['U_R'], sp=.55)
AP, AN, AZ = np.concatenate([LP, UP]), np.concatenate([LN, UN]), np.concatenate([LZ, UZ])
sel = hsh(np.arange(len(AP)) * 13 + 5) < .72; AP, AN, AZ = AP[sel], AN[sel], AZ[sel]; k = len(AP)
SKINS = np.array([[.55, .38, .27], [.45, .3, .2], [.62, .45, .33], [.38, .25, .17]])
PAL = np.array([[.02, .3, .08], [.02, .3, .08], [.85, .85, .83], [.07, .07, .08], [.7, .05, .04], [.1, .16, .4],
                [.8, .6, .05], [.45, .45, .47], [.02, .3, .08], [.85, .85, .83]])                 # tuan rumah hijau-putih
hs = hsh(np.arange(k) * 7 + 1); SH = PAL[(hs * len(PAL)).astype(int) % len(PAL)] * (.8 + .3 * hsh(np.arange(k) * 3 + 2))[:, None]
SK = SKINS[(hsh(np.arange(k) * 11 + 4) * 4).astype(int) % 4]
T3, N3 = t3(AN), n3(AN); jit = (hsh(np.arange(k) * 17 + 9) - .5)[:, None] * .08
crowd = Mesh()
B0 = to3(AP - AN * .02, AZ + .42) + T3 * jit
crowd.boxes(to3(AP - AN * .32, AZ + .2), T3, N3, .34, .42, .22, (.09, .09, .11))            # paha
crowd.boxes(B0, T3, N3, .42, .26, .5 + .1 * hsh(np.arange(k) * 5)[:, None, None].ravel(), SH)  # badan
crowd.boxes(B0 + np.column_stack([np.zeros(k), np.zeros(k), .5 + .1 * hsh(np.arange(k) * 5)]), T3, N3, .21, .22, .24, SK)  # kepala
MB = mat_attr("Baju", rough=.85, vary=.1, nscale=4, spec=.3)
PEN = crowd.obj("Penonton", MB)

# ---------- papan LED pinggir lapangan + layar raksasa (tekstur dari make-tex.py) ----------
TEX = os.path.join(HERE, '..', 'assets', 'tex')
def emit_mat(name, img, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree
    bb = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    ti = t.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.join(TEX, img)); ti.interpolation = 'Linear'
    bb.inputs["Base Color"].default_value = (0, 0, 0, 1); bb.inputs["Roughness"].default_value = .25
    t.links.new(ti.outputs["Color"], bb.inputs["Emission Color"]); bb.inputs["Emission Strength"].default_value = strength
    return m
def uvquads(name, quads, uvs, mat):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    for q, uv in zip(quads, uvs):
        f = bm.faces.new([bm.verts.new(v) for v in q])
        for lp, c in zip(f.loops, uv): lp[uvl].uv = c
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat); return o
Z = Vector((0, 0, 1)); QF, UF, QB = [], [], []
for p0, p1 in (((50, -38), (-50, -38)), ((-50, 38), (50, 38)), ((-57, -20), (-57, 20)), ((57, 20), (57, -20))):
    a, c = Vector((*p0, 0)), Vector((*p1, 0)); dr = (c - a).normalized(); n = dr.cross(Z); Lb = (c - a).length
    lo, hi = Vector((0, 0, .05)), Vector((0, 0, .95)) - n * .12
    QF.append((a + lo, c + lo, c + hi, a + hi)); UF.append(((0, 0), (Lb / 64, 0), (Lb / 64, 1), (0, 1)))
    QB.append((a + hi - n * .08, c + hi - n * .08, c + lo - n * .08, a + lo - n * .08))
uvquads("PapanLED", QF, UF, emit_mat("LED", "led.png", 2.2))
MBK = bpy.data.materials.new("PapanBelakang"); MBK.use_nodes = True
next(n for n in MBK.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.03, .03, .035, 1)
uvquads("PapanBelakang", QB, [((0, 0),) * 4] * 4, MBK)
SXL = -(g['A'] + 20.5) + .12
uvquads("LayarIsi", [((SXL, -11, 21), (SXL, 11, 21), (SXL, 11, 29), (SXL, -11, 29))], [((0, 0), (1, 0), (1, 1), (0, 1))], emit_mat("Layar", "layar.png", 2.6))

# ---------- mesin potong silinder + operator (s04) ----------
mw = Mesh(); TX, NY = np.array([[1., 0, 0]]), np.array([[0, 1., 0]])
def bx(c, w, d, h, col): mw.boxes(np.array([c], float), TX, NY, w, d, h, col)
bx((MX, MY + .05, .1), .95, .42, .28, (.03, .2, .07))           # rumah pisau silinder
bx((MX, MY + .55, .14), .9, .36, .26, (.55, .56, .58))          # bak rumput di depan
bx((MX, MY - .08, .38), .42, .36, .3, (.6, .06, .04))            # mesin
bx((MX, MY - .08, .68), .3, .2, .06, (.08, .08, .08))            # tutup tangki
for sx in (-.3, .3):
    mw.bars(np.array([[MX + sx, MY - .3, .42]]), np.array([[MX + sx, MY - 1.05, .98]]), .035, (.1, .1, .1))
mw.bars(np.array([[MX - .33, MY - 1.05, .98]]), np.array([[MX + .33, MY - 1.05, .98]]), .04, (.1, .1, .1))
# operator berjalan di belakang mesin, menghadap +y, seragam hijau tua
PX, PY = MX, MY - 1.45
bx((PX - .1, PY, 0), .13, .16, .85, (.08, .1, .09)); bx((PX + .1, PY + .12, 0), .13, .16, .85, (.08, .1, .09))
bx((PX, PY, .85), .42, .26, .6, (.04, .22, .1)); bx((PX, PY + .02, 1.45), .21, .22, .24, (.5, .34, .24))
bx((PX, PY + .01, 1.66), .26, .28, .06, (.04, .22, .1))
for sx in (-.27, .27): mw.bars(np.array([[PX + sx, PY, 1.38]]), np.array([[PX + sx * 1.15, PY + .42, .98]]), .1, (.04, .22, .1))
MESIN = [mw.obj("Mesin", mat_attr("Cat", rough=.4, vary=.08, nscale=6, spec=.55))]
MROL = bpy.data.materials.new("Rol"); MROL.use_nodes = True
br = next(n for n in MROL.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); br.inputs["Base Color"].default_value = (.5, .5, .52, 1)
br.inputs["Metallic"].default_value = .9; br.inputs["Roughness"].default_value = .35
for yy, rr in ((MY + .36, .09), (MY - .3, .13)):                 # rol depan + rol belakang berat (yang merebahkan rumput)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=rr, depth=.96, location=(MX, yy, rr), rotation=(0, math.pi / 2, 0))
    o = bpy.context.object; o.data.materials.append(MROL); MESIN.append(o)

# ---------- helai rumput makro di batas dua pita (s05) ----------
JB = 5; XB = X[JB]; YB = -12.0; rng = np.random.default_rng(7); nb = 180000
bx_ = XB + rng.uniform(-1.6, 1.6, nb); by_ = YB + rng.uniform(-.45, 2.6, nb)
dirb = np.where(bx_ < XB, DIR(JB), DIR(JB + 1))                     # face i = X[i-1]..X[i]
h = rng.uniform(.022, .032, nb); wb = rng.uniform(.0025, .0035, nb); lean = rng.uniform(.45, .75, nb)
ang = rng.uniform(-.35, .35, nb); ox, oy = np.sin(ang), np.cos(ang)
base = np.column_stack([bx_, by_, np.zeros(nb)])
side = np.tile([1.0, 0, 0], (nb, 1))
ld = np.column_stack([ox * .3, oy * dirb, np.zeros(nb)])
mid = base + ld * (h * lean * .35)[:, None] + np.column_stack([np.zeros(nb), np.zeros(nb), h * .6])
tip = base + ld * (h * lean)[:, None] + np.column_stack([np.zeros(nb), np.zeros(nb), h * .85])
hw = (wb / 2)[:, None] * side
Q1 = np.stack([base - hw, base + hw, mid + hw * .75, mid - hw * .75], 1); Q2 = np.stack([mid - hw * .75, mid + hw * .75, tip, tip], 1)
me = bpy.data.meshes.new("Helai"); V = np.concatenate([Q1, Q2]).reshape(-1, 3).astype(np.float32); F = np.arange(len(V)).reshape(-1, 4)
me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32))
try: me.polygons.foreach_set('loop_total', np.full(len(F), 4, np.int32))
except Exception: pass
me.update(calc_edges=True); me.attributes.new("dir", 'FLOAT', 'FACE').data.foreach_set("value", np.concatenate([dirb, dirb]).astype(np.float32))
HELAI = bpy.data.objects.new("Helai", me); sc.collection.objects.link(HELAI); me.materials.append(G)
print("helai", nb, "penonton", k, flush=True)

# ---------- kamera per scene ----------
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_start = .05; cd.clip_end = 3000
r = sc.render; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88
# mode: 'laga' = penonton, lapangan penuh pita | 'kosong' = stadion pagi tanpa penonton (mesin, makro)
CAMS = [
    ("s01-drone",    (-40, -120, 150), (0, -4, 0), 30, 'laga'),
    ("s02-tribun",   (6, -63.1, 9.4), (-10, 0, 1.0), 24, 'laga'),
    ("s03a-selatan", (-35, -45, 30), (0, 8, 0), 24, 'laga'),
    ("s03b-utara",   (35, 45, 30), (0, -8, 0), 24, 'laga'),
    ("s04-mesin",    (MX + 5, MY - 8, 3.2), (MX - 2, MY + 4, 0), 26, 'potong'),
    ("s05-makro",    (XB + .03, YB - .42, .1), (XB, YB + .55, .0), 32, 'makro'),
    ("s06-atas",     (0, 0, 260), None, 30, 'laga'),
    ("s07-garis",    (X[7], -40, 3.0), (X[7], 20, 0), 26, 'laga'),
    ("s08-pojok",    (80.5, -62.5, 23.4), (-20, 10, 0), 22, 'laga'),
    ("s09-cta",      (-18, -37, 1.7), (8, 40, 9), 22, 'laga'),
]
OBJ = lambda n: bpy.data.objects[n]
def mode(m):
    OBJ("Penonton").hide_render = m != 'laga'
    OBJ("LapanganPita").hide_render = m == 'potong'; OBJ("LapanganPotong").hide_render = m != 'potong'
    for o in MESIN: o.hide_render = m != 'potong'
    HELAI.hide_render = m != 'makro'
    cd.dof.use_dof = m == 'makro'
    if m == 'makro': cd.dof.focus_distance = .45; cd.dof.aperture_fstop = 4.0
T0 = time.time()
for name, loc, tgt, lens, md in CAMS:
    if ONLY and name not in ONLY: continue
    t = time.time(); cam.location = loc; cd.lens = lens; mode(md)
    cd.clip_start = .005 if md == 'makro' else .05
    if tgt is None: cam.rotation_euler = (0, 0, math.pi / 2)
    else: aim(cam, tgt)
    r.filepath = os.path.join(OUT, name + ".jpg"); bpy.ops.render.render(write_still=True)
    print(f"{name} {time.time() - t:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
