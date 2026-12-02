# Style frame opsi A: stadion bertrack lari (lintasan merah di antara lapangan dan tribun).
# Pakai: blender -b --factory-startup -P opsi-a-blender.py -- <out.png> <anchors.json>
import bpy, bmesh, math, sys, json
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

OUT, ANK = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection
tau = math.tau
try: sc.render.engine = "BLENDER_EEVEE"
except TypeError as e: print("engine:", e)
try: sc.view_settings.view_transform = "Standard"
except TypeError as e: print("view:", e)
try: sc.eevee.taa_render_samples = 32
except Exception as e: print("samples:", e)
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.film_transparent = True
sc.render.image_settings.color_mode = "RGBA"
w = bpy.data.worlds.new("W"); w.use_nodes = True; sc.world = w
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (0.55, 0.78, 0.95, 1)

def mat(name, c, r=0.75):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r
    return m
def obj(name, bm, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def box(name, size, c, m):
    bm = bmesh.new(); sx, sy, sz = size
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((c[0], c[1], c[2] + sz / 2)) @ Matrix.Diagonal((sx, sy, sz, 1)))
    return obj(name, bm, m)
def band(name, ai, bi, ao, bo, z0, z1, m, n=128):
    bm = bmesh.new(); vs = []
    for k in range(n):
        th = k / n * tau; c, s = math.cos(th), math.sin(th)
        vs.append((bm.verts.new((ai*c, bi*s, z0)), bm.verts.new((ai*c, bi*s, z1)), bm.verts.new((ao*c, bo*s, z1)), bm.verts.new((ao*c, bo*s, z0))))
    for k in range(n):
        A, B = vs[k], vs[(k + 1) % n]
        for q in ((A[0], B[0], B[1], A[1]), (A[1], B[1], B[2], A[2]), (A[2], B[2], B[3], A[3]), (A[3], B[3], B[0], A[0])):
            bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm, m)

g = mat("Rumput luar", (0.16, 0.42, 0.16)); p = mat("Rumput", (0.12, 0.45, 0.15)); p2 = mat("Rumput terang", (0.17, 0.55, 0.2))
wh = mat("Putih", (0.95, 0.95, 0.95), 0.5); tr = mat("Tartan", (0.62, 0.17, 0.10), 0.9); con = mat("Beton", (0.62, 0.62, 0.64), 0.8)
box("Tanah", (120, 120, 0.1), (0, 0, -0.1), g)
box("Lapangan", (10.4, 6.4, 0.02), (0, 0, 0), p)
for k in range(5): box("Strip", (1.04, 6.4, 0.004), (-4.16 + k * 2.08, 0, 0.02), p2)
for sz, c in [((10, .07, .01), (0, 3, .03)), ((10, .07, .01), (0, -3, .03)), ((.07, 6, .01), (-5, 0, .03)), ((.07, 6, .01), (5, 0, .03)), ((.07, 6, .01), (0, 0, .03))]:
    box("Garis", sz, c, wh)
# lintasan: oval tartan 8 lajur + garis lajur putih
AI, BI, W = 7.0, 4.6, 2.2
band("Lintasan", AI, BI, AI + W, BI + W, 0.0, 0.025, tr)
for k in range(9):
    d = k * W / 8
    band(f"Lajur {k}", AI + d - 0.02, BI + d - 0.02, AI + d + 0.02, BI + d + 0.02, 0.025, 0.03, wh)
# tribun 5 baris di luar lintasan
A0, B0, RISE = AI + W + 0.6, BI + W + 0.6, 0.45
for i in range(1, 5):
    a, b = A0 + 0.6 * i, B0 + 0.6 * i
    band(f"Tribun {i}", a - 0.3, b - 0.3, a + 0.3, b + 0.3, 0, RISE * i, con, 96)
shirts = [mat(f"Baju{i}", c, 0.6) for i, c in enumerate([(0.95, .25, .15), (.15, .35, .9), (1, .72, .08), (.92, .92, .95), (.15, .7, .5)])]
skin = mat("Kulit", (0.85, 0.62, 0.45), 0.6)
meshes = []
for sm in shirts:
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=.17, radius2=.14, depth=.5, matrix=Matrix.Translation((0, 0, .25)))
    nb = len(bm.faces)
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=.15, matrix=Matrix.Translation((0, 0, .66)))
    bm.faces.ensure_lookup_table()
    for j, f in enumerate(bm.faces): f.material_index = 0 if j < nb else 1; f.smooth = True
    me = bpy.data.meshes.new("Orang"); bm.to_mesh(me); bm.free(); me.materials.append(sm); me.materials.append(skin); meshes.append(me)
for i in range(5):
    a, b = A0 + 0.6 * i, B0 + 0.6 * i
    n = round(math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b))) / 0.62)
    for j in range(n):
        th = (j + .5) / n * tau
        o = bpy.data.objects.new("P", meshes[(i * 7 + j * 3) % 5]); col.objects.link(o)
        o.location = (a * math.cos(th), b * math.sin(th), RISE * i)

sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); col.objects.link(sun)
sun.data.energy = 4; sun.rotation_euler = (math.radians(42), 0, math.radians(35))
tgt = bpy.data.objects.new("T", None); col.objects.link(tgt); tgt.location = (0, -1.0, 0.4)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); col.objects.link(cam); cam.data.lens = 35
cam.location = tgt.location + Vector((0.75, -1, 1.15)).normalized() * 34
tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
sc.camera = cam
bpy.context.view_layer.update()
pts = {"garis": (0, -3.2, 0.03), "tribun": (0, -(B0 - 0.3), 0.3), "lintasan": (0, -(BI + W / 2), 0.03)}
ank = {}
for k, v in pts.items():
    s = world_to_camera_view(sc, cam, Vector(v)); ank[k] = [round(s.x * 1080), round((1 - s.y) * 1920)]
json.dump(ank, open(ANK, "w")); print("ANK", ank)
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("OPSI_A_OK")
