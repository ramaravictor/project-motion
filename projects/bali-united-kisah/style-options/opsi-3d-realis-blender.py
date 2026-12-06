# Style frame Tahap 1 (realis): Stadion Kapten I Wayan Dipta (3 suasana) + Bali United Training Center.
# Pakai: blender -b --factory-startup -P opsi-3d-realis-blender.py -- <hook|sedih|juara|tc|tc2> <out.png> [persen]
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

ARG = sys.argv[sys.argv.index("--") + 1:]
MOOD, OUT = ARG[0], ARG[1]
TC2 = MOOD == "tc2"
if TC2: MOOD = "tc"
LW = 0.45 if (MOOD == "tc" and not TC2) else 0.12   # garis lapangan lebih tebal untuk shot udara TC
PCT = int(ARG[2]) if len(ARG) > 2 else 60
FONT = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
tau, rad = math.tau, math.radians

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: sc.render.engine = eng; break
    except TypeError as e: print("engine", e)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.render.image_settings.file_format = "PNG"
for k, v in (("taa_render_samples", 64), ("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 2),
             ("shadow_step_count", 8), ("use_gtao", True)):
    try: setattr(sc.eevee, k, v)
    except Exception as e: print("eevee", k, e)
try: sc.view_settings.view_transform = "AgX"
except Exception as e: print(e)
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception as e: print("look", e)
sc.view_settings.exposure = {"hook": 0.0, "sedih": 0.4, "juara": 0.0, "tc": -1.3}[MOOD]

def h(i, s=0.0):
    v = math.sin(i * 12.9898 + s * 78.233) * 43758.5453
    return v - math.floor(v)

# ---------- material ----------
def bsdf_of(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, bsdf_of(m)
def flat(name, c, rough=0.6, metal=0.0):
    m, N, L, b = mat(name)
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m
def emit(name, c, s, base=None):
    m, N, L, b = mat(name)
    b.inputs["Base Color"].default_value = (*(base or c), 1)
    b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = s
    return m
def ramp(N, stops, constant=False):
    r = N.new("ShaderNodeValToRGB"); cr = r.color_ramp
    if constant: cr.interpolation = "CONSTANT"
    while len(cr.elements) < len(stops): cr.elements.new(0.5)
    for el, (p, c) in zip(cr.elements, stops): el.position = p; el.color = (*c, 1)
    return r
def add_haze(m, hc, d0, d1, s=1.0):   # perspektif udara tanpa volume: campur ke warna kabut menurut jarak kamera
    N, L = m.node_tree.nodes, m.node_tree.links
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); b = bsdf_of(m)
    cd = N.new("ShaderNodeCameraData"); mr = N.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = d0; mr.inputs["From Max"].default_value = d1
    L.new(cd.outputs["View Distance"], mr.inputs["Value"])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*hc, 1); em.inputs["Strength"].default_value = s
    mx = N.new("ShaderNodeMixShader")
    L.new(mr.outputs["Result"], mx.inputs[0]); L.new(b.outputs["BSDF"], mx.inputs[1]); L.new(em.outputs["Emission"], mx.inputs[2])
    L.new(mx.outputs["Shader"], out.inputs["Surface"])
    return m

WET = MOOD == "sedih"
HAZE = {"hook": ((0.95, 0.58, 0.42), 1.0), "sedih": ((0.30, 0.32, 0.35), 1.0), "juara": ((0.035, 0.03, 0.055), 1.0), "tc": ((0.55, 0.66, 0.80), 1.0)}[MOOD]

# rumput belang potongan mesin (strip 5,25 m) + noise
m_pitch, N, L, b = mat("Rumput")
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = math.pi / 5.25; L.new(sep.outputs["X"], mu.inputs[0])
sn = N.new("ShaderNodeMath"); sn.operation = "SINE"; L.new(mu.outputs[0], sn.inputs[0])
gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0; L.new(sn.outputs[0], gt.inputs[0])
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; nz.inputs["Detail"].default_value = 8; L.new(tc.outputs["Object"], nz.inputs["Vector"])
n2 = N.new("ShaderNodeMath"); n2.operation = "MULTIPLY"; n2.inputs[1].default_value = 0.22; L.new(nz.outputs["Fac"], n2.inputs[0])
ma = N.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = 0.55
L.new(gt.outputs[0], ma.inputs[0]); L.new(n2.outputs[0], ma.inputs[2])
rp = ramp(N, [(0.2, (0.03, 0.12, 0.025)), (0.8, (0.10, 0.30, 0.05))]); L.new(ma.outputs[0], rp.inputs["Fac"])
L.new(rp.outputs["Color"], b.inputs["Base Color"])
bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
b.inputs["Roughness"].default_value = 0.22 if WET else 0.85

# penonton: satu sel Voronoi ≈ satu kursi, warna acak dari palet suporter
m_crowd, N, L, b = mat("Penonton")
tc = N.new("ShaderNodeTexCoord"); vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 2.3
L.new(tc.outputs["Object"], vo.inputs["Vector"])
sp_ = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], sp_.inputs[0])
RED, BLK, WHT, SKIN, SEAT = (0.50, 0.02, 0.03), (0.025, 0.025, 0.03), (0.75, 0.74, 0.72), (0.42, 0.26, 0.17), (0.30, 0.02, 0.03)
if MOOD == "sedih":
    st = [(0.0, RED), (0.22, BLK), (0.30, (0.08, 0.18, 0.45)), (0.36, SEAT)]   # banyak kursi kosong, jas hujan biru
else:
    st = [(0.0, RED), (0.42, BLK), (0.58, WHT), (0.66, SKIN), (0.74, RED), (0.93, SEAT)]
rp = ramp(N, st, constant=True); L.new(sp_.outputs[0], rp.inputs["Fac"]); L.new(rp.outputs["Color"], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.75

m_con = flat("Beton", (0.40, 0.39, 0.37) if WET else (0.60, 0.58, 0.55), 0.35 if WET else 0.85)
m_roof = flat("Atap", (0.86, 0.86, 0.87), 0.35)
m_fin = flat("Sirip", (0.88, 0.87, 0.85), 0.5)
m_glass = flat("Kaca", (0.03, 0.045, 0.06), 0.05)
m_steel = flat("Baja", (0.72, 0.73, 0.75), 0.3, 0.9)
m_plaza = flat("Plaza", (0.30, 0.29, 0.28) if WET else (0.52, 0.49, 0.45), 0.3 if WET else 0.8)
m_white = flat("Putih", (0.92, 0.92, 0.90), 0.55)
LS = {"hook": 0.6, "sedih": 6.0, "juara": 14.0, "tc": 0.3}[MOOD]
AD = {"hook": 1.2, "sedih": 3.0, "juara": 5.0, "tc": 1.0}[MOOD]
m_led = emit("LED tribun", (0.95, 0.07, 0.06), AD)
m_strip = emit("Lampu atap", (1.0, 0.96, 0.9), LS)
m_ad = [emit("Papan merah", (0.92, 0.06, 0.08), AD), emit("Papan putih", (0.9, 0.9, 0.88), AD * 0.6), emit("Papan hitam", (0.05, 0.05, 0.06), 0.4, (0.02, 0.02, 0.02))]
m_gold = flat("Emas", (1.0, 0.72, 0.32), 0.16, 1.0)
m_stone = flat("Batu hitam", (0.02, 0.02, 0.022), 0.25)

def make_obj(name, bm, mats):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    return o
def box(name, size, loc, m, rz=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*size, 1)))
    o = make_obj(name, bm, m); o.location = loc; o.rotation_euler.z = rz; return o
def beam(bm, p0, p1, w, t=None):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((p0 + p1) / 2) @ q @ Matrix.Diagonal((w, t or w, d.length, 1)))
def text(name, s, loc, size, m):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.extrude = 0.12 * size; cu.bevel_depth = 0.02 * size
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    try: cu.font = bpy.data.fonts.load(FONT)
    except Exception as e: print(e)
    o = bpy.data.objects.new(name, cu); col.objects.link(o); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0)
    cu.materials.append(m); return o

# ---------- Stadion Kapten I Wayan Dipta (perkiraan bentuk): khusus bola, tribun satu tingkat, atap hanya tribun utama barat ----------
PX = 9.0; A0, B0 = 58.0, 40.0; NS = 240
def sxy(a, b_, th):
    c, s = math.cos(th), math.sin(th); e = 2 / PX
    return a * math.copysign(abs(c) ** e, c), b_ * math.copysign(abs(s) ** e, s)
def sweep(name, prof, mats, mi=None, closed=False, ns=NS):
    bm = bmesh.new()
    rows = [[bm.verts.new((*sxy(A0 + d, B0 + d, k / ns * tau), z)) for d, z in prof] for k in range(ns)]
    seg = len(prof) - (0 if closed else 1)
    for k in range(ns):
        R, S = rows[k], rows[(k + 1) % ns]
        for j in range(seg):
            j2 = (j + 1) % len(prof)
            f = bm.faces.new((R[j], S[j], S[j2], R[j2])); f.material_index = mi[j] if mi else 0
    return make_obj(name, bm, mats)

def pitch(ox, oy, grass=(114, 76)):
    P = Matrix.Translation((ox, oy, 0))
    box("Lapangan", (*grass, 0.02), (ox, oy, 0.01), m_pitch)
    bm = bmesh.new(); Z = 0.03
    def line(x0, y0, x1, y1): beam(bm, P @ Vector((x0, y0, Z)), P @ Vector((x1, y1, Z)), LW, 0.01)
    line(-52.5, -34, 52.5, -34); line(-52.5, 34, 52.5, 34); line(-52.5, -34, -52.5, 34); line(52.5, -34, 52.5, 34); line(0, -34, 0, 34)
    for sx in (-1, 1):
        line(sx * 52.5, -20.16, sx * 36, -20.16); line(sx * 52.5, 20.16, sx * 36, 20.16); line(sx * 36, -20.16, sx * 36, 20.16)
        line(sx * 52.5, -9.16, sx * 47, -9.16); line(sx * 52.5, 9.16, sx * 47, 9.16); line(sx * 47, -9.16, sx * 47, 9.16)
    for k in range(64):
        a0, a1 = k / 64 * tau, (k + 1) / 64 * tau
        line(9.15 * math.cos(a0), 9.15 * math.sin(a0), 9.15 * math.cos(a1), 9.15 * math.sin(a1))
    make_obj("Garis", bm, m_white)
    bm = bmesh.new()
    for sx in (-1, 1):
        x = sx * 52.6
        for sy in (-1, 1): beam(bm, P @ Vector((x, sy * 3.66, 0)), P @ Vector((x, sy * 3.66, 2.44)), 0.12)
        beam(bm, P @ Vector((x, -3.72, 2.44)), P @ Vector((x, 3.72, 2.44)), 0.12)
    make_obj("Tiang gawang", bm, m_white)
    bm = bmesh.new()
    for sx in (-1, 1):
        xm = sx * 53.6
        bmesh.ops.create_grid(bm, x_segments=12, y_segments=36, size=1, matrix=P @ Matrix.Translation((sx * 54.6, 0, 1.22)) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Diagonal((1.22, 3.66, 1, 1)))
        bmesh.ops.create_grid(bm, x_segments=10, y_segments=36, size=1, matrix=P @ Matrix.Translation((xm, 0, 2.44)) @ Matrix.Diagonal((1.0, 3.66, 1, 1)))
        for sy in (-1, 1):
            bmesh.ops.create_grid(bm, x_segments=10, y_segments=12, size=1, matrix=P @ Matrix.Translation((xm, sy * 3.66, 1.22)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Diagonal((1.0, 1.22, 1, 1)))
    net = make_obj("Jaring", bm, m_white); wf = net.modifiers.new("Kawat", "WIREFRAME"); wf.thickness = 0.02

m_bata, N, L, b = mat("Bata merah Bali")
br = N.new("ShaderNodeTexBrick"); tcb = N.new("ShaderNodeTexCoord"); L.new(tcb.outputs["Object"], br.inputs["Vector"])
br.inputs["Color1"].default_value = (0.36, 0.10, 0.05, 1); br.inputs["Color2"].default_value = (0.48, 0.17, 0.09, 1)
br.inputs["Mortar"].default_value = (0.55, 0.50, 0.44, 1); br.inputs["Scale"].default_value = 3.0; br.inputs["Mortar Size"].default_value = 0.015
L.new(br.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.85
m_paras = flat("Batu paras", (0.45, 0.43, 0.38), 0.9)
TOWERS = []
if MOOD != "tc":
    pitch(0, 0, grass=(124, 88))
    prof, mi, d, z = [(0, 0), (0, 1.1)], [1], 0.0, 1.1          # tribun satu tingkat, 26 baris, mepet lapangan
    for r in range(26):
        prof.append((d + 0.8, z)); mi.append(0); z += 0.42; prof.append((d + 0.8, z)); mi.append(1); d += 0.8
    ZT = z
    prof += [(d + 1.4, z), (d + 1.4, z + 1.1), (d + 1.7, z + 1.1), (d + 1.7, 0)]; mi += [1, 1, 1, 1]
    D_OUT = d + 1.7
    sweep("Tribun", prof, [m_crowd, m_con, m_led], mi)
    sweep("Dinding bata", [(D_OUT, 0.5), (D_OUT + 0.3, 0.5), (D_OUT + 0.3, ZT + 1.2), (D_OUT, ZT + 1.2)], m_bata, closed=True)
    sweep("Kaki paras", [(D_OUT, 0), (D_OUT + 0.5, 0), (D_OUT + 0.5, 0.6), (D_OUT, 0.6)], m_paras, closed=True)
    sweep("Plaza", [(D_OUT + 0.3, 0.03), (90, 0.03)], m_plaza, ns=120)
    XB = -(A0 + D_OUT)                                          # tribun utama barat: gedung VIP + atap kantilever
    box("Gedung VIP", (10, 74, ZT + 5), (XB - 5, 0, (ZT + 5) / 2), m_con)
    box("Kaca royal box", (2.4, 46, 3.0), (XB + 1.0, 0, ZT + 2.6), m_glass)
    XF = -(A0 + 3.0)
    roof = box("Atap tribun utama", (XF - (XB - 9), 80, 0.5), ((XF + XB - 9) / 2, 0, ZT + 8.0), m_roof); roof.rotation_euler.y = -0.06
    box("Lampu atap", (0.4, 78, 0.2), (XF - 0.3, 0, ZT + 7.0), m_strip)
    bm = bmesh.new()
    for y in [-38 + 76 * k / 11 for k in range(12)]:
        beam(bm, (XB - 8, y, 0), (XB - 8, y, ZT + 15), 0.5)
        beam(bm, (XB - 8, y, ZT + 15), (XF, y, ZT + 8.5), 0.14)
        beam(bm, (XB - 8, y, ZT + 7.2), (XF, y, ZT + 7.6), 0.35)
    make_obj("Rangka atap", bm, m_steel)
    XE = A0 + D_OUT + 6                                         # candi bentar di gerbang timur
    for sy in (-1, 1):
        for k in range(7):
            w_, H = 6.5 - 0.75 * k, 2.6
            box("Candi bentar", (w_, 3.4 - 0.32 * k, H), (XE, sy * (3.5 + w_ / 2), 0.8 + k * H * 0.92 + H / 2), m_bata if k % 2 == 0 else m_paras)
    for i, x in enumerate(range(-54, 54, 6)):                   # papan iklan LED
        for sy in (-1, 1): box("Papan", (5.9, 0.12, 0.9), (x + 3, sy * 38.5, 0.45), m_ad[(i + (sy > 0)) % 3])
    for i, y in enumerate(range(-36, 36, 6)):
        for sx in (-1, 1): box("Papan", (0.12, 5.9, 0.9), (sx * 56.5, y + 3, 0.45), m_ad[(i + 1) % 3])
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):         # menara lampu di sudut
        x, y = sx * (A0 + 24), sy * (B0 + 24); TOWERS.append((x, y))
        box("Menara lampu", (0.9, 0.9, 40), (x, y, 20), m_steel)
        o = box("Panel lampu", (6, 0.6, 3.5), (x, y, 40), m_strip); o.rotation_euler = (0.5, 0, math.atan2(-y, -x) + math.pi / 2)

# ---------- lingkungan Bali: kelapa, rumah genteng, gunung berkabut ----------
m_ground = add_haze(flat("Tanah", (0.13, 0.11, 0.065) if MOOD == "tc" else ((0.07, 0.12, 0.045) if MOOD != "juara" else (0.02, 0.03, 0.02)), 0.9), *HAZE[:1], 350, 5200, HAZE[1])
box("Tanah", (12000, 12000, 0.02), (0, 0, -0.02), m_ground)
m_trunk = add_haze(flat("Batang kelapa", (0.25, 0.19, 0.13), 0.8), HAZE[0], 350, 5200, HAZE[1])
m_leaf = add_haze(flat("Daun kelapa", (0.10, 0.22, 0.05), 0.6), HAZE[0], 350, 5200, HAZE[1])
bm = bmesh.new()
for i in range(150):
    ang, r = h(i, 1) * tau, 112 + 260 * h(i, 2)
    x, y, H, lean = r * math.cos(ang), r * math.sin(ang), 9 + 6 * h(i, 3), (h(i, 4) - 0.5) * 0.35
    if MOOD == "tc": x, y = -520 + 1040 * h(i, 2), ((-150 + 34 * h(i, 6)) if i % 3 == 0 else (118 + 320 * h(i, 6)))
    bmesh.ops.create_cone(bm, cap_ends=False, segments=6, radius1=0.3, radius2=0.2, depth=H,
                          matrix=Matrix.Translation((x, y, H / 2)) @ Matrix.Rotation(lean, 4, "X"))
    top = Vector((x, y - math.sin(lean) * H / 2, H / 2 + math.cos(lean) * H / 2))
    for k in range(9):
        a = k / 9 * tau + h(i, 5); dvec, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        edge = []
        for j in range(7):
            t = j / 6; p = top + dvec * 5.2 * t + Vector((0, 0, 1.6 * t - 3.6 * t * t)); w_ = 0.75 * math.sin(math.pi * min(t, 0.98)) + 0.05
            edge.append((bm.verts.new(p - side * w_), bm.verts.new(p + side * w_)))
        for (l0, r0), (l1, r1) in zip(edge, edge[1:]):
            bm.faces.new((l0, r0, r1, l1)).material_index = 1
make_obj("Kelapa", bm, [m_trunk, m_leaf])
m_wall = add_haze(emit("Dinding rumah", (1.0, 0.75, 0.45), 0.8, (0.78, 0.72, 0.62)) if MOOD == "juara" else flat("Dinding rumah", (0.78, 0.72, 0.62), 0.8), HAZE[0], 350, 5200, HAZE[1])
m_tile = add_haze(flat("Genteng", (0.42, 0.13, 0.06), 0.7), HAZE[0], 350, 5200, HAZE[1])
bm = bmesh.new()
for i in range(110):
    ang, r = h(i, 11) * tau, 125 + 330 * h(i, 12)
    x, y, w_, d_, rz = r * math.cos(ang), r * math.sin(ang), 7 + 6 * h(i, 13), 6 + 4 * h(i, 14), h(i, 15) * math.pi
    if MOOD == "tc" and y < 115: continue
    R_ = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rz, 4, "Z")
    nf = len(bm.faces); bmesh.ops.create_cube(bm, size=1, matrix=R_ @ Matrix.Translation((0, 0, 1.75)) @ Matrix.Diagonal((w_, d_, 3.5, 1)))
    bm.faces.ensure_lookup_table(); nf2 = len(bm.faces)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.78 * math.hypot(w_, d_), radius2=0, depth=3.2,
                          matrix=R_ @ Matrix.Translation((0, 0, 5.1)) @ Matrix.Rotation(math.pi / 4, 4, "Z") @ Matrix.Diagonal((w_ / math.hypot(w_, d_) * 1.41, d_ / math.hypot(w_, d_) * 1.41, 1, 1)))
    bm.faces.ensure_lookup_table()
    for f in bm.faces[nf2:]: f.material_index = 1
make_obj("Rumah", bm, [m_wall, m_tile])
m_mtn = add_haze(flat("Gunung", (0.06, 0.09, 0.06), 0.9), HAZE[0], 700, 7000, HAZE[1])
bm = bmesh.new(); ring = []
for k in range(480):
    th = k / 480 * tau; dth = (th - rad(135) + math.pi) % tau - math.pi
    H = 140 + 80 * math.sin(3 * th + 1) + 50 * math.sin(7 * th + 2) + 25 * math.sin(19 * th) + 620 * max(0.0, 1 - abs(dth) / 0.42) ** 1.25 + 30 * math.sin(41 * th) * max(0.0, 1 - abs(dth) / 0.42)
    ring.append((bm.verts.new((1900 * math.cos(th), 1900 * math.sin(th), -5)), bm.verts.new((2300 * math.cos(th), 2300 * math.sin(th), H))))
for (a0, a1), (b0, b1) in zip(ring, ring[1:] + ring[:1]): bm.faces.new((a0, b0, b1, a1))
make_obj("Gunung", bm, m_mtn)


# ---------- Bali United Training Center (Pantai Purnama): 7 lapangan, 5 mini soccer, gedung, tepi pantai ----------
if MOOD == "tc":
    for x, y in ((-125, -60), (0, -60), (125, -60), (-125, 35), (0, 35), (125, 35), (250, -60)): pitch(x, y)
    m_seat = flat("Kursi TC", (0.55, 0.03, 0.04), 0.6)
    for r in range(9): box("Tribun TC", (72, 0.8, 0.4 * (r + 1)), (0, -21 + r * 0.8, 0.2 * (r + 1)), m_seat if r % 2 else m_con)
    box("Kanopi TC", (76, 8, 0.3), (0, -16.5, 7.6), m_roof)
    for x in range(-36, 37, 12): box("Tiang kanopi", (0.3, 0.3, 7.6), (x, -13, 3.8), m_steel)
    bm = bmesh.new()
    for (bx, by, w_, d_) in ((250, 40, 70, 34), (330, 75, 30, 22)):
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((bx, by, 4.5)) @ Matrix.Diagonal((w_, d_, 9, 1)))
        nf = len(bm.faces)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.76 * math.hypot(w_, d_), radius2=0, depth=6,
                              matrix=Matrix.Translation((bx, by, 12)) @ Matrix.Rotation(math.pi / 4, 4, "Z") @ Matrix.Diagonal((w_ / math.hypot(w_, d_) * 1.41, d_ / math.hypot(w_, d_) * 1.41, 1, 1)))
        bm.faces.ensure_lookup_table()
        for f in bm.faces[nf:]: f.material_index = 1
    make_obj("Gedung TC", bm, [m_wall, m_tile])
    for k in range(5):
        box("Mini soccer", (42, 25, 0.02), (380, -95 + k * 30, 0.012), m_pitch)
        bm = bmesh.new()
        for (x0, y0, x1, y1) in ((-20, -11.5, 20, -11.5), (-20, 11.5, 20, 11.5), (-20, -11.5, -20, 11.5), (20, -11.5, 20, 11.5), (0, -11.5, 0, 11.5)):
            beam(bm, (380 + x0, -95 + k * 30 + y0, 0.03), (380 + x1, -95 + k * 30 + y1, 0.03), 0.1, 0.01)
        make_obj("Garis mini", bm, m_white)
    box("Pasir", (2400, 46, 0.04), (0, -168, 0.015), add_haze(flat("Pasir", (0.62, 0.55, 0.42), 0.9), HAZE[0], 350, 5200, HAZE[1]))
    box("Laut", (6000, 3000, 0.02), (0, -1690, 0.02), add_haze(flat("Laut", (0.015, 0.08, 0.11), 0.06), HAZE[0], 350, 5200, HAZE[1]))

# ---------- langit & cahaya ----------
w = bpy.data.worlds.new("Langit"); sc.world = w; w.use_nodes = True
N, L = w.node_tree.nodes, w.node_tree.links
bg = next(n for n in N if n.type == "BACKGROUND"); out = next(n for n in N if n.type == "OUTPUT_WORLD")
def grad(lo, hi, p0=0.5, p1=0.72):
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); r = ramp(N, [(p0, lo), (p1, hi)])
    L.new(tc.outputs["Generated"], sp.inputs[0]); L.new(sp.outputs["Z"], r.inputs["Fac"]); return r, tc
sun = bpy.data.lights.new("Matahari", "SUN"); so = bpy.data.objects.new("Matahari", sun); col.objects.link(so)
if MOOD in ("hook", "tc"):
    sky = N.new("ShaderNodeTexSky"); items = [i.identifier for i in sky.bl_rna.properties["sky_type"].enum_items]; print("SKY", items)
    ok = False
    for k in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA"):
        if k in items: sky.sky_type = k; ok = True; break
    for k, v in (("sun_elevation", rad(7 if MOOD == "hook" else 40)), ("sun_rotation", rad(135)), ("altitude", 300.0), ("air_density", 1.3),
                 ("dust_density", 5.0), ("aerosol_density", 5.0), ("sun_size", rad(2.0)), ("sun_intensity", 0.8)):
        try: setattr(sky, k, v)
        except Exception as e: print("sky", k, e)
    if ok: L.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.6 if MOOD == "hook" else 0.3
    tcw = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.4, 1.4, 9.0)
    L.new(tcw.outputs["Generated"], mp.inputs["Vector"])
    nzc = N.new("ShaderNodeTexNoise"); nzc.inputs["Scale"].default_value = 2.2; nzc.inputs["Detail"].default_value = 10; nzc.inputs["Roughness"].default_value = 0.6
    L.new(mp.outputs["Vector"], nzc.inputs["Vector"])
    rc = ramp(N, [(0.52, (0, 0, 0)), (0.68, (1, 1, 1))]); L.new(nzc.outputs["Fac"], rc.inputs["Fac"])
    spz = N.new("ShaderNodeSeparateXYZ"); L.new(tcw.outputs["Generated"], spz.inputs[0])
    mz = ramp(N, [(0.505, (0, 0, 0)), (0.56, (1, 1, 1))]); L.new(spz.outputs["Z"], mz.inputs["Fac"])
    mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L.new(rc.outputs["Color"], mm.inputs[0]); L.new(mz.outputs["Color"], mm.inputs[1])
    bgc = N.new("ShaderNodeBackground"); bgc.inputs["Color"].default_value = ((1.0, 0.55, 0.42, 1) if MOOD == "hook" else (0.95, 0.95, 0.97, 1)); bgc.inputs["Strength"].default_value = 0.9
    mxs = N.new("ShaderNodeMixShader"); L.new(mm.outputs[0], mxs.inputs[0]); L.new(bg.outputs[0], mxs.inputs[1]); L.new(bgc.outputs[0], mxs.inputs[2])
    L.new(mxs.outputs[0], out.inputs["Surface"])
    if not ok:
        r, _ = grad((1.0, 0.5, 0.25), (0.2, 0.25, 0.45)); L.new(r.outputs["Color"], bg.inputs["Color"])
    sun.energy, sun.color, sun.angle = 3.5, ((1.0, 0.58, 0.34) if MOOD == "hook" else (1.0, 0.94, 0.86)), rad(1.0)
    so.rotation_euler = (rad(86 if MOOD == "hook" else 50), 0, rad(-135))
elif MOOD == "sedih":
    r, _ = grad((0.34, 0.36, 0.39), (0.14, 0.15, 0.18), 0.48, 0.8); L.new(r.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.1
    sun.energy, sun.color, sun.angle = 0.5, (0.75, 0.8, 0.9), rad(40)
    so.rotation_euler = (rad(35), 0, rad(20))
else:
    r, tc = grad((0.05, 0.03, 0.06), (0.004, 0.004, 0.012), 0.5, 0.62); L.new(r.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.0
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 260; L.new(tc.outputs["Generated"], vo.inputs["Vector"])
    lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.035; L.new(vo.outputs["Distance"], lt.inputs[0])
    bg2 = N.new("ShaderNodeBackground"); bg2.inputs["Color"].default_value = (1, 1, 1, 1); L.new(lt.outputs[0], bg2.inputs["Strength"])
    ad = N.new("ShaderNodeAddShader"); L.new(bg.outputs[0], ad.inputs[0]); L.new(bg2.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out.inputs["Surface"])
    sun.energy, sun.color = 0.05, (0.6, 0.65, 1.0); so.rotation_euler = (rad(30), 0, 0)
SP = {"hook": 0, "sedih": 1.2e5, "juara": 1.8e5, "tc": 0}[MOOD]
if SP:
    for k, (x, y) in enumerate(TOWERS * 2):   # dua lampu sorot per menara sudut
        sp = bpy.data.lights.new("Sorot", "SPOT"); sp.energy, sp.spot_size, sp.spot_blend, sp.color = SP, rad(62), 0.6, (1, 0.97, 0.92)
        try: sp.shadow_soft_size = 1.5
        except Exception: pass
        lo = bpy.data.objects.new("Sorot", sp); col.objects.link(lo); lo.location = (x, y, 40.0 - 3.0 * (k // 4))
        lo.rotation_euler = (Vector((x * 0.15, y * 0.15, 0)) - lo.location).to_track_quat("-Z", "Y").to_euler()

# ---------- objek cerita ----------
def trophy(loc, s, name="Trofi"):
    prof = [(0, 0), (.30, 0), (.30, .05), (.22, .07), (.20, .17), (.11, .19), (.055, .24), (.045, .42), (.08, .46), (.20, .55),
            (.28, .68), (.31, .84), (.305, .87), (.28, .87), (.265, .71), (.18, .61), (0, .58)]
    bm = bmesh.new(); vv = [bm.verts.new((x * s, 0, z_ * s)) for x, z_ in prof]
    for a, b_ in zip(vv, vv[1:]): bm.edges.new((a, b_))
    bmesh.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], cent=(0, 0, 0), axis=(0, 0, 1), angle=tau, steps=64, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    o = make_obj(name, bm, m_gold); o.location = loc
    for p in o.data.polygons: p.use_smooth = True
    sub = o.modifiers.new("Halus", "SUBSURF"); sub.levels = sub.render_levels = 1
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.15 * s, minor_radius=0.02 * s, major_segments=40, minor_segments=12,
                                         location=(loc[0] + sx * 0.31 * s, loc[1], loc[2] + 0.70 * s), rotation=(math.pi / 2, 0, 0))
        t_ = bpy.context.active_object; t_.data.materials.append(m_gold)
        for p in t_.data.polygons: p.use_smooth = True
    box("Alas trofi", (0.62 * s, 0.62 * s, 0.10 * s), (loc[0], loc[1], loc[2] - 0.05 * s), m_stone)
def pedestal(x, y, H=1.0):
    box("Podium", (0.9, 0.9, H), (x, y, H / 2), m_stone); box("Plat emas", (0.5, 0.02, 0.12), (x, y - 0.46, H * 0.7), m_gold)

cam = bpy.data.cameras.new("Kamera"); co = bpy.data.objects.new("Kamera", cam); col.objects.link(co); sc.camera = co
cam.clip_end, cam.sensor_fit = 6000, "AUTO"
def aim(loc, target, lens, focus=None, fstop=2.8):
    co.location = loc; cam.lens = lens
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if focus is not None:
        cam.dof.use_dof = True; cam.dof.focus_distance = focus; cam.dof.aperture_fstop = fstop

if MOOD == "hook":
    m_jw, m_ink, m_jr = flat("Kain putih", (0.92, 0.91, 0.88), 0.75), flat("Hitam", (0.015, 0.015, 0.015), 0.6), flat("Merah", (0.72, 0.03, 0.07), 0.6)
    root = bpy.data.objects.new("Jersey", None); col.objects.link(root); root.location = (0, 0, 22); root.rotation_euler.z = math.atan2(70, 60)
    S = 6.0
    pts = [(-1.4, 2.0), (-3.2, 1.0), (-2.5, -0.6), (-1.6, 0.0), (-1.6, -3.4), (1.6, -3.4), (1.6, 0.0), (2.5, -0.6), (3.2, 1.0), (1.4, 2.0), (0.7, 1.5), (0, 1.3), (-0.7, 1.5)]
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x * S, 0, y * S)) for x, y in pts])
    r_ = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0.35 * S, 0), verts=[v for v in r_["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    j = make_obj("Badan jersey", bm, m_jw); j.parent = root
    bv = j.modifiers.new("Tepi", "BEVEL"); bv.width = 0.12 * S; bv.segments = 4
    def part(o, loc): o.parent = root; o.location = loc; return o
    for sx in (-1, 1):
        o = part(box("Strip bahu", (1.9 * S, 0.05 * S, 0.16 * S), (0, 0, 0), m_jr), (sx * 2.3 * S, -0.03 * S, 1.45 * S)); o.rotation_euler.y = sx * 0.5
        o = part(box("Manset", (0.95 * S, 0.05 * S, 0.14 * S), (0, 0, 0), m_jr), (sx * 2.85 * S, -0.03 * S, 0.2 * S)); o.rotation_euler.y = -sx * 1.15
    part(box("Kerah", (1.5 * S, 0.06 * S, 0.22 * S), (0, 0, 0), m_ink), (0, -0.04 * S, 1.45 * S))
    TX, TZ = -0.8 * S, 0.05 * S   # Trefoil: tiga daun elips pipih, alas rata, tiga potongan putih
    for ang in (-52, 0, 52):
        a_ = rad(ang); bx, bz = TX + math.sin(a_) * 0.12 * S, TZ
        cx, cz = bx + math.sin(a_) * 0.46 * S, bz + math.cos(a_) * 0.46 * S
        bm = bmesh.new(); vs = []
        for k in range(48):
            t = k / 48 * tau; u, v = 0.2 * S * math.cos(t), 0.5 * S * math.sin(t)
            x_, z_ = cx + u * math.cos(a_) + v * math.sin(a_), cz - u * math.sin(a_) + v * math.cos(a_)
            vs.append(bm.verts.new((x_, -0.04 * S, max(z_, TZ))))
        f = bm.faces.new(vs); r2 = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, -0.03 * S, 0), verts=[v for v in r2["geom"] if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        make_obj("Trefoil daun", bm, m_ink).parent = root
    for dz in (0.13, 0.27, 0.41):
        part(box("Celah trefoil", (1.9 * S, 0.02 * S, 0.055 * S), (0, 0, 0), m_jw), (TX, -0.085 * S, TZ + dz * S))
    bpy.context.view_layer.update()
    aim((70, -60, 40), (-45, -5, 14), 24)
elif MOOD == "sedih":
    box("Layar skor", (26, 1.0, 10), (0, B0 + D_OUT + 3, 19.5), flat("Rangka layar", (0.03, 0.03, 0.035), 0.4))
    m_sk = emit("Angka skor", (1.0, 0.32, 0.12), 9)
    text("Skor", "68", (-7.5, B0 + D_OUT + 2.4, 19.5), 6.5, m_sk); text("Skor", "68", (7.5, B0 + D_OUT + 2.4, 19.5), 6.5, m_sk)
    text("Sama", "=", (0, B0 + D_OUT + 2.4, 19.8), 4.5, emit("Sama", (1, 1, 1), 6))
    pedestal(-0.5, -15.5); trophy((-0.5, -15.5, 1.05), 1.0)
    m_rain, N, L, b = mat("Hujan")
    outm = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    tr = N.new("ShaderNodeBsdfTransparent"); em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.8, 0.85, 0.95, 1); em.inputs["Strength"].default_value = 0.6
    mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.55
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], outm.inputs["Surface"])
    for k, v in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        try: setattr(m_rain, k, v)
        except Exception as e: print("rain", k, e)
    bm = bmesh.new()
    for i in range(3200):
        x, y, z_ = -16 + 32 * h(i, 21), -19 + 60 * h(i, 22), 26 * h(i, 23)
        L_ = 0.5 + 0.5 * h(i, 24)
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((x, y, z_)) @ Matrix.Rotation(0.1, 4, "Y") @ Matrix.Diagonal((0.012, 0.012, L_, 1)))
    make_obj("Hujan", bm, m_rain)
    cl, tg = Vector((-2, -20, 1.5)), Vector((0, B0 + D_OUT, 16.5))
    aim(cl, tg, 26, focus=(Vector((-0.5, -15.5, 1.6)) - cl).length, fstop=2.8)
elif MOOD == "juara":
    for x in (-3.0, 3.0): pedestal(x, 1.5); trophy((x, 1.5, 1.05), 2.0)
    for lx, ly, lz, e in ((-6, -6, 6, 2500), (6, -6, 6, 2500), (0, 6, 7, 1800)):   # lampu kunci & rim untuk trofi
        ar = bpy.data.lights.new("Kunci trofi", "AREA"); ar.energy, ar.size, ar.color = e, 3.0, (1.0, 0.9, 0.75)
        lo = bpy.data.objects.new("Kunci trofi", ar); col.objects.link(lo); lo.location = (lx, ly, lz)
        lo.rotation_euler = (Vector((0, 1.5, 2.5)) - lo.location).to_track_quat("-Z", "Y").to_euler()
    m_tx = emit("Teks emas", (1.0, 0.74, 0.34), 2.5, (1.0, 0.74, 0.34))
    text("Tahun", "2019", (-3.0, 1.5, 4.7), 1.0, m_tx); text("Tahun", "2021–22", (3.0, 1.5, 4.7), 0.72, m_tx)
    cols = [(1.0, 0.18, 0.12), (1.0, 0.78, 0.35), (1.0, 0.95, 0.9), (1.0, 0.3, 0.2)]
    for bI, (cx, cy, cz, R) in enumerate([(-32, 112, 82, 22), (14, 124, 98, 26), (40, 106, 70, 18), (-6, 100, 58, 15)]):
        mb = emit(f"Kembang api {bI}", cols[bI], 30); bm = bmesh.new(); n = 80
        for k in range(n):
            th_, ph = k * 2.39996, math.acos(1 - 2 * (k + 0.5) / n)
            dv = Vector((math.sin(ph) * math.cos(th_), math.sin(ph) * math.sin(th_), math.cos(ph)))
            c0 = Vector((cx, cy, cz)); p1 = c0 + dv * R + Vector((0, 0, -0.08 * R))
            beam(bm, c0 + dv * R * 0.55, p1, 0.18)
            bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=0.45, matrix=Matrix.Translation(p1))
        make_obj(f"Kembang api {bI}", bm, mb)
    cl = Vector((0, -14, 1.7))
    aim(cl, (0, 10, 6), 26, focus=(Vector((0, 1.5, 2.5)) - cl).length, fstop=4.0)

else:
    if TC2: aim((6, -19.5, 2.4), (0, -80, 1.5), 22)
    else: aim((60, -330, 300), (60, -10, 0), 24)   # miring dari laut: dua baris lapangan + pantai terbaca

if os.environ.get("BU_JERSEY", "1") == "0":   # jersey diganti foto asli di HTML
    for o in list(sc.objects):
        if o.name.split(".")[0] in ("Jersey", "Badan jersey", "Strip bahu", "Manset", "Kerah", "Trefoil daun", "Celah trefoil", "Garis trefoil"):
            bpy.data.objects.remove(o, do_unlink=True)

sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("STYLE_OK", MOOD, OUT)
