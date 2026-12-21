# Style frame Tahap 1 (3D): stadion klasik Mattoanging stilisasi + kapal pinisi di pelabuhan, warna merah Juku Eja.
# Pakai: blender -b --factory-startup -P stadion-blender.py -- glb <out.glb>   (model untuk Three.js, tanpa laut/lampu/kamera)
import bpy, bmesh, math, sys
from mathutils import Matrix

ARG = sys.argv[sys.argv.index("--") + 1:]
MOOD, OUT = ARG[0], ARG[1]
PCT = int(ARG[2]) if len(ARG) > 2 else 50
rad = math.radians

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: sc.render.engine = eng; break
    except TypeError as e: print("engine", e)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.render.image_settings.file_format = "PNG"
for k, v in (("taa_render_samples", 48), ("use_gtao", True), ("use_shadows", True)):
    try: setattr(sc.eevee, k, v)
    except Exception as e: print("eevee", k, e)
try: sc.view_settings.view_transform = "AgX"
except Exception as e: print(e)

def h(i, s=0.0):
    v = math.sin(i * 12.9898 + s * 78.233) * 43758.5453
    return v - math.floor(v)
def srgb(hx):
    hx = hx.lstrip("#"); c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
def mat(name, hx, rough=.7, metal=0., em=None, es=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*srgb(hx), 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if em:
        b.inputs["Emission Color"].default_value = (*srgb(em), 1); b.inputs["Emission Strength"].default_value = es
    return m
M = {"rumput": mat("rumput", "#2f6b34", .9), "rumput2": mat("rumput2", "#3a7d3f", .9),
     "beton": mat("beton", "#b8afa2", .9), "beton_g": mat("beton_g", "#7a7068", .9),
     "merah": mat("merah", "#b3191f", .55), "merah_g": mat("merah_g", "#6e0f14", .6),
     "atap": mat("atap", "#e9e4dc", .45, .2), "besi": mat("besi", "#8b9098", .35, .8),
     "lampu": mat("lampu", "#fff4d6", .3, em="#fff1cc", es=40.0 if MOOD == "juara" else 6.0),
     "laut": mat("laut", "#123a5a", .08, .0), "kayu": mat("kayu", "#6b3e1f", .7),
     "layar": mat("layar", "#efe2c4", .8), "garis": mat("garis", "#f3f3ee", .6)}

def link(name, bm, mats):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def box(bm, c, s, mi=0, rz=0.):
    r = bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Diagonal((*s, 1)))
    for f in {f for v in r["verts"] for f in v.link_faces}: f.material_index = mi

# ---- lapangan bergaris (strip potong rumput) + garis putih ----
bm = bmesh.new()
for i in range(12): box(bm, (-52.5 + 8.75 * (i + .5), 0, -.05), (8.75, 68, .1), i % 2)
link("lapangan", bm, [M["rumput"], M["rumput2"]])
bm = bmesh.new(); w = .15
for c, s in (((0, 34, 0), (105, w, .02)), ((0, -34, 0), (105, w, .02)), ((52.5, 0, 0), (w, 68, .02)),
             ((-52.5, 0, 0), (w, 68, .02)), ((0, 0, 0), (w, 68, .02))):
    box(bm, c, s)
for k in range(48):
    a = k / 48 * math.tau; box(bm, (9.15 * math.cos(a), 9.15 * math.sin(a), 0), (1.25, w, .02), 0, a + math.pi / 2)
link("garis", bm, [M["garis"]])
# gawang
bm = bmesh.new()
for sx in (-1, 1):
    x = sx * 52.6
    for y in (-3.66, 3.66): box(bm, (x, y, 1.22), (.12, .12, 2.44))
    box(bm, (x, 0, 2.44), (.12, 7.44, .12))
link("gawang", bm, [M["garis"]])

# ---- tribun oval bertingkat (bowl), sabuk kursi merah ----
bm = bmesh.new(); N = 96; RX, RY = 70.0, 52.0
for r in range(14):
    k = 1 + r * .055; z = .6 + r * .85
    mi = 1 if 4 <= r <= 9 else (2 if r in (3, 10) else 0)
    for i in range(N):
        a = (i + .5) / N * math.tau
        if MOOD == "hook" and abs(math.sin(a)) < .05 and math.cos(a) > 0: continue  # celah pintu masuk
        x, y = RX * k * math.cos(a), RY * k * math.sin(a)
        seg = math.tau / N * RX * k * 1.04
        box(bm, (x, y, z), (seg, 2.6, .85), mi, a + math.pi / 2)
link("tribun", bm, [M["beton"], M["merah"], M["merah_g"]])
# dinding luar
bm = bmesh.new()
for i in range(N):
    a = (i + .5) / N * math.tau; k = 1 + 14 * .055
    box(bm, (RX * k * math.cos(a), RY * k * math.sin(a), 6.6), (math.tau / N * RX * k * 1.04, 1.2, 13.2), 0, a + math.pi / 2)
link("dinding", bm, [M["beton_g"]])
# atap tribun utama (sisi -Y), kantilever
bm = bmesh.new(); k = 1.75
for i in range(28):
    a = rad(-125) + i * rad(70) / 27
    box(bm, (RX * k * .92 * math.cos(a), RY * k * .92 * math.sin(a), 15.5), (8.4, 15, .5), 0, a + math.pi / 2)
for i in range(0, 28, 4):
    a = rad(-125) + i * rad(70) / 27
    box(bm, (RX * k * math.cos(a), RY * k * math.sin(a), 8), (.6, .6, 16), 1)
link("atap", bm, [M["atap"], M["besi"]])
# empat menara lampu
bm = bmesh.new(); bl = bmesh.new()
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * 88, sy * 66
        box(bm, (x, y, 19), (1.2, 1.2, 38))
        box(bm, (x * .99, y * .99, 39), (7, 1.2, 4.5), 0, math.atan2(y, x) + math.pi / 2)
        box(bl, (x * .975, y * .975, 39), (6.2, .3, 3.8), 0, math.atan2(y, x) + math.pi / 2)
link("menara", bm, [M["besi"]]); link("lampu", bl, [M["lampu"]])

# ---- laut + kapal pinisi di belakang stadion (Makassar kota pelabuhan) ----
if MOOD != "glb":
    bpy.ops.mesh.primitive_plane_add(size=1400, location=(0, 0, -.4))
    sea = bpy.context.object; sea.data.materials.append(M["laut"])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -.3)); land = bpy.context.object
land.scale = (240, 200, 1); land.data.materials.append(M["beton_g"])
def pinisi(px, py, rz, s):
    bm = bmesh.new(); bs = bmesh.new()
    box(bm, (0, 0, 1.4), (26, 6, 2.8)); box(bm, (14, 0, 2.2), (6, 4, 1.4)); box(bm, (-12, 0, 3.2), (5, 6, 1.6))
    for mx in (-4, 5): box(bm, (mx, 0, 14), (.5, .5, 22))
    for i, (mx, sw) in enumerate(((-4, 9), (5, 10))):
        for j in range(3): box(bs, (mx - sw * .5 + j * .3, .3 + j * .05, 9 + j * 5.5), (sw - j * 2, .2, 5))
    box(bs, (15, .3, 12), (8, .2, 10), 0, 0)
    o1 = link("pinisi_badan", bm, [M["kayu"]]); o2 = link("pinisi_layar", bs, [M["layar"]])
    for o in (o1, o2):
        o.location = (px, py, -.4); o.rotation_euler = (0, 0, rz); o.scale = (s, s, s)
pinisi(-60, 290, rad(15), 1.6); pinisi(120, 330, rad(-20), 1.2); pinisi(-210, 360, rad(40), 1.0)

# ---- ekspor GLB ----
if MOOD == "glb":
    bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_apply=True)
    print("SELESAI", OUT); sys.exit(0)

# ---- suasana ----
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
nt = wd.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
sky = nt.nodes.new("ShaderNodeTexSky")
try:
    for st in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA"):
        try: sky.sky_type = st; break
        except TypeError: pass
    for k, v in (("sun_elevation", rad(3 if MOOD == "hook" else -6)), ("sun_rotation", rad(200)),
                 ("altitude", 200), ("air_density", 2.2), ("dust_density", 3.0), ("aerosol_density", 3.0)):
        try: setattr(sky, k, v)
        except Exception as e: print("sky", k, e)
    nt.links.new(sky.outputs[0], bg.inputs[0])
except Exception as e:
    print("sky", e); bg.inputs[0].default_value = (*srgb("#d4643a"), 1)
bg.inputs[1].default_value = .9 if MOOD == "hook" else .35

sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.2 if MOOD == "hook" else .2
sun.color = srgb("#ffb070"); so = bpy.data.objects.new("sun", sun); col.objects.link(so)
so.rotation_euler = (rad(84), 0, rad(200 + 180))
if MOOD == "juara":
    for sx in (-1, 1):
        for sy in (-1, 1):
            L = bpy.data.lights.new("flood", "SPOT"); L.energy = 2.6e6; L.spot_size = rad(70); L.color = srgb("#fff2d8")
            o = bpy.data.objects.new("flood", L); col.objects.link(o); o.location = (sx * 86, sy * 64, 39)
            c = bpy.data.objects.new("t", None); col.objects.link(c)
            tr = o.constraints.new("TRACK_TO"); tr.target = c
    # suar merah di tribun + kertas merah beterbangan
    for i in range(18):
        a = h(i) * math.tau; k = 1.25 + h(i, 1) * .45
        L = bpy.data.lights.new("suar", "POINT"); L.energy = 9e4; L.color = srgb("#ff2a1a")
        o = bpy.data.objects.new("suar", L); col.objects.link(o)
        o.location = (RX * k * math.cos(a), RY * k * math.sin(a), 6 + h(i, 2) * 8)
    bm = bmesh.new()
    for i in range(900):
        x, y, z = (h(i, 3) - .5) * 150, (h(i, 4) - .5) * 110, 2 + h(i, 5) * 34
        box(bm, (x, y, z), (.5, .32, .02), i % 2, h(i, 6) * 6)
    link("konfeti", bm, [M["merah"], mat("putih_k", "#f4efe6", .5)])

# ---- kamera ----
cd = bpy.data.cameras.new("cam"); cd.lens = 24 if MOOD == "hook" else 20
cam = bpy.data.objects.new("cam", cd); col.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new("tgt", None); col.objects.link(tgt)
if MOOD == "hook":
    cam.location = (-150, -175, 92); tgt.location = (0, 50, 0)
else:
    cam.location = (-34, -58, 26); tgt.location = (8, 26, 3)
t = cam.constraints.new("TRACK_TO"); t.target = tgt
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("SELESAI", OUT)
