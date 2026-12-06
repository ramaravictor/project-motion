# Style frame Tahap 1: satu stadion Bali, tiga suasana (hook senja, sedih 2017 hujan, juara malam).
# Pakai: blender -b --factory-startup -P opsi-3d-blender.py -- <hook|sedih|juara> <out.png> [persen]
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix

A = sys.argv[sys.argv.index("--") + 1:]
MOOD, OUT = A[0], A[1]
PCT = int(A[2]) if len(A) > 2 else 60
FONT = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
tau = math.tau

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError:
    try: sc.render.engine = "BLENDER_EEVEE"
    except TypeError as e: print(e)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.render.image_settings.file_format = "PNG"
try: sc.eevee.taa_render_samples = 48
except Exception: pass
try: sc.view_settings.view_transform = "AgX"
except Exception: pass

def bsdf_of(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def flat(name, c, rough=0.6, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = bsdf_of(m)
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m
def emit(name, c, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = bsdf_of(m)
    b.inputs["Base Color"].default_value = (*c, 1)
    for k in ("Emission Color", "Emission"):
        if k in b.inputs: b.inputs[k].default_value = (*c, 1)
    b.inputs["Emission Strength"].default_value = s
    return m
def obj(name, bm, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(m); return o
def box(name, size, loc, m, rot=0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*size, 1)))
    o = obj(name, bm, m); o.location = loc; o.rotation_euler.z = rot; return o
def text(name, s, loc, size, m, rot=(math.pi / 2, 0, 0), extrude=0.12):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.extrude = extrude
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    try: cu.font = bpy.data.fonts.load(FONT)
    except Exception as e: print(e)
    o = bpy.data.objects.new(name, cu); col.objects.link(o); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(m); return o

# ---- palet per suasana ----
SKY = {"hook": ((0.95, 0.45, 0.22), (0.20, 0.10, 0.22), 3.0),
       "sedih": ((0.16, 0.18, 0.21), (0.05, 0.06, 0.08), 0.8),
       "juara": ((0.06, 0.05, 0.14), (0.01, 0.01, 0.03), 0.6)}[MOOD]
w = bpy.data.worlds.new("Langit"); sc.world = w; w.use_nodes = True
N, L = w.node_tree.nodes, w.node_tree.links
bg = next(n for n in N if n.type == "BACKGROUND")
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); ramp = N.new("ShaderNodeValToRGB")
L.new(tc.outputs["Generated"], sep.inputs[0]); L.new(sep.outputs["Z"], ramp.inputs["Fac"])
ramp.color_ramp.elements[0].position = 0.48; ramp.color_ramp.elements[0].color = (*SKY[0], 1)
ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (*SKY[1], 1)
L.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = SKY[2]

# ---- material ----
m_pitch = flat("Rumput", (0.10, 0.32, 0.08), 0.85)
m_line = emit("Garis", (0.9, 0.9, 0.9), 0.6 if MOOD != "juara" else 1.2)
m_red = flat("Kursi merah", (0.55, 0.03, 0.04), 0.7)
m_blk = flat("Kursi hitam", (0.03, 0.03, 0.035), 0.7)
m_con = flat("Beton", (0.55, 0.53, 0.50), 0.8)
m_roof = flat("Atap", (0.85, 0.85, 0.86), 0.4)
m_steel = flat("Baja", (0.7, 0.7, 0.72), 0.3, 0.8)
m_gold = flat("Emas", (0.95, 0.70, 0.25), 0.22, 1.0)
m_white = flat("Jersey putih", (0.93, 0.92, 0.89), 0.65)
m_ink = flat("Tinta", (0.02, 0.02, 0.02), 0.5)
m_jred = flat("Strip merah", (0.78, 0.04, 0.10), 0.5)
m_lamp = emit("Lampu", (1.0, 0.95, 0.85), 30)

# ---- stadion: lapangan + mangkuk tribun ber-belang merah/hitam + atap cincin ----
box("Lapangan", (21, 14, 0.05), (0, 0, 0), m_pitch)
for sz, p in [((20, .08, .01), (0, 6.6, .03)), ((20, .08, .01), (0, -6.6, .03)), ((.08, 13.2, .01), (0, 0, .03)),
              ((.08, 13.2, .01), (10, 0, .03)), ((.08, 13.2, .01), (-10, 0, .03))]:
    box("Garis", sz, p, m_line)
bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=48, radius=1.8, cap_ends=False)
o = obj("Lingkaran tengah", bm, m_line); o.location.z = 0.04
def ring(name, a, b, z0, z1, m, n=96, depth=0.8):
    bm = bmesh.new(); vs = []
    for k in range(n):
        th = k / n * tau; c, s = math.cos(th), math.sin(th)
        vs.append((bm.verts.new((a * c, b * s, z0)), bm.verts.new((a * c, b * s, z1)),
                   bm.verts.new(((a + depth) * c, (b + depth) * s, z1)), bm.verts.new(((a + depth) * c, (b + depth) * s, 0))))
    for k in range(n):
        P, Q = vs[k], vs[(k + 1) % n]
        for q in ((P[0], Q[0], Q[1], P[1]), (P[1], Q[1], Q[2], P[2]), (P[2], Q[2], Q[3], P[3])): bm.faces.new(q)
    return obj(name, bm, m)
for r in range(16):
    ring(f"Tribun {r}", 13 + r * 0.55, 9 + r * 0.55, 0, 0.4 + r * 0.32, m_red if (r // 4) % 2 == 0 else m_blk, depth=0.55)
ring("Dinding luar", 21.8, 17.8, 0, 6.2, m_con, depth=0.6)
ring("Atap", 17.0, 13.0, 7.2, 7.4, m_roof, depth=5.6)
for k in range(24):   # tiang penyangga atap
    th = k / 24 * tau
    box("Tiang", (0.25, 0.25, 7.3), (22.2 * math.cos(th), 18.2 * math.sin(th), 3.65), m_steel)
for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:   # menara lampu
    box("Menara", (0.4, 0.4, 14), (sx * 21, sy * 16, 7), m_steel)
    box("Lampu sorot", (2.4, 0.3, 1.4), (sx * 21, sy * 16, 14.4), m_lamp, rot=math.atan2(sy, sx) + math.pi / 2)

# ---- cahaya ----
sun = bpy.data.lights.new("Matahari", "SUN"); so = bpy.data.objects.new("Matahari", sun); col.objects.link(so)
if MOOD == "hook":
    sun.energy, sun.color = 4.0, (1.0, 0.62, 0.38); so.rotation_euler = (math.radians(72), 0, math.radians(-120))
elif MOOD == "sedih":
    sun.energy, sun.color = 1.2, (0.7, 0.78, 0.9); so.rotation_euler = (math.radians(40), 0, math.radians(30))
else:
    sun.energy, sun.color = 0.6, (0.6, 0.65, 1.0); so.rotation_euler = (math.radians(30), 0, 0)
for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
    sp = bpy.data.lights.new("Sorot", "SPOT"); sp.energy = 60000 if MOOD == "juara" else 25000
    sp.spot_size = math.radians(70); sp.color = (1, 0.96, 0.88)
    lo = bpy.data.objects.new("Sorot", sp); col.objects.link(lo); lo.location = (sx * 20, sy * 15, 14)
    lo.rotation_euler = (Vector((0, 0, 0)) - lo.location).to_track_quat("-Z", "Y").to_euler()

# ---- objek per suasana ----
def jersey(loc, s=1.0):
    pts = [(-1.4, 2.0), (-3.2, 1.0), (-2.5, -0.6), (-1.6, 0.0), (-1.6, -3.4), (1.6, -3.4), (1.6, 0.0), (2.5, -0.6), (3.2, 1.0), (1.4, 2.0), (0.7, 1.5), (0, 1.35), (-0.7, 1.5)]
    bm = bmesh.new(); vv = [bm.verts.new((x * s, 0, y * s)) for x, y in pts]; f = bm.faces.new(vv)
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0.3 * s, 0), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    j = obj("Jersey", bm, m_white); j.location = loc
    for side in (-1, 1):   # strip bahu merah
        st = box("Strip bahu", (1.9 * s, 0.05, 0.18 * s), (loc[0] + side * 2.25 * s, loc[1] - 0.03, loc[2] + 1.45 * s), m_jred)
        st.rotation_euler.y = side * 0.5
    box("Kerah", (1.6 * s, 0.06, 0.2 * s), (loc[0], loc[1] - 0.04, loc[2] + 1.5 * s), m_ink)
    for k, ang in enumerate((-35, 0, 35)):   # trefoil: tiga daun + garis bawah
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1)
        o = obj("Trefoil daun", bm, m_ink); o.scale = (0.18 * s, 0.04, 0.42 * s)
        o.location = (loc[0] - 0.75 * s + 0.0 * k + math.sin(math.radians(ang)) * 0.35 * s, loc[1] - 0.06, loc[2] + 0.45 * s + math.cos(math.radians(ang)) * 0.25 * s)
        o.rotation_euler.y = math.radians(ang)
    box("Trefoil dasar", (0.9 * s, 0.05, 0.08 * s), (loc[0] - 0.75 * s, loc[1] - 0.06, loc[2] + 0.05 * s), m_ink)
    return j

def trophy(loc, s=1.0):
    prof = [(0.0, 0), (1.0, 0), (1.0, 0.5), (0.4, 0.7), (0.25, 1.6), (0.3, 1.9), (1.1, 2.6), (1.3, 3.8), (1.25, 3.9), (0.0, 3.9)]
    bm = bmesh.new(); vv = [bm.verts.new((x * s, 0, z * s)) for x, z in prof]
    for a, b in zip(vv, vv[1:]): bm.edges.new((a, b))
    bmesh.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], cent=(0, 0, 0), axis=(0, 0, 1), angle=tau, steps=40, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    o = obj("Trofi", bm, m_gold); o.location = loc
    for e in o.data.polygons: e.use_smooth = True
    for side in (-1, 1):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=0.7 * s, radius2=0.7 * s, depth=0.12 * s)
        h = obj("Telinga", bm, m_gold); h.location = (loc[0] + side * 1.3 * s, loc[1], loc[2] + 3.0 * s); h.rotation_euler.x = math.pi / 2
    return o

cam = bpy.data.cameras.new("Kamera"); co = bpy.data.objects.new("Kamera", cam); col.objects.link(co); sc.camera = co
cam.clip_end = 2000
def aim(loc, target, lens):
    co.location = loc; cam.lens = lens
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

if MOOD == "hook":
    jersey((0, 0, 5.5), 1.25)
    aim((9, -34, 16), (0, 0, 4.5), 30)
elif MOOD == "sedih":
    m_led = emit("Papan skor", (1.0, 0.25, 0.2), 6)
    box("Layar skor", (12, 0.4, 5), (0, 18.6, 9.5), flat("Rangka layar", (0.05, 0.05, 0.06), 0.4))
    for x, s in ((-3.2, "68"), (3.2, "68")):
        text("Skor", s, (x, 18.3, 9.5), 3.4, m_led, extrude=0.05)
    text("Sama", "=", (0, 18.3, 9.5), 2.6, emit("Sama", (1, 1, 1), 4), extrude=0.05)
    m_rain = emit("Hujan", (0.7, 0.8, 0.95), 0.6)
    k = 0
    for i in range(520):   # tirai hujan deterministik
        hx = math.sin(i * 12.9898) * 43758.5453; hx -= math.floor(hx)
        hy = math.sin(i * 78.233) * 12345.678; hy -= math.floor(hy)
        hz = math.sin(i * 39.425) * 24634.6345; hz -= math.floor(hz)
        box("Hujan", (0.02, 0.02, 1.4), ((hx - 0.5) * 34, -14 + hy * 30, 1 + hz * 16), m_rain).rotation_euler.y = 0.12
    trophy((0, 2, 0), 0.9)
    aim((-4, -8.5, 2.0), (0, 12, 6.5), 26)   # di dalam lapangan; di luar dinding kamera hanya melihat beton
else:
    trophy((-4.2, 0, 0.05), 1.15); trophy((4.2, 0, 0.05), 1.15)
    m_txt = emit("Teks emas", (1.0, 0.78, 0.38), 3.0)
    text("Tahun", "2019", (-4.2, 0, 6.4), 1.9, m_txt)
    text("Tahun", "2021-22", (4.2, 0, 6.4), 1.5, m_txt)
    cols = [(1.0, 0.2, 0.15), (1.0, 0.8, 0.3), (1.0, 1.0, 1.0)]
    for b in range(5):   # kembang api: semburan bola emisi
        cx, cz = (-16, -6, 4, 14, 0)[b], (20, 25, 22, 19, 29)[b]
        mb = emit(f"Api {b}", cols[b % 3], 18)
        for k in range(36):
            th, ph = k * 2.39996, math.acos(1 - 2 * (k + .5) / 36)
            p = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph))) * 3.2
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=0.14)
            obj("Percik", bm, mb).location = (cx + p.x, 22 + p.y, cz + p.z)
    aim((0, -10, 2.4), (0, 2, 5.5), 24)

sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("STYLE_OK", MOOD, OUT)
