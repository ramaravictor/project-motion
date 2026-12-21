# Peta low-poly bergaya: Kalimantan, Sulawesi, Jawa, Bali (garis pantai kasar, digambar sendiri dari koordinat perkiraan).
# Pin Samarinda (oranye) dan Gianyar (emas). Laut gelap bergrid, tepi pulau bercahaya. Blender Z-up.
# Pakai: blender -b --factory-startup -P peta-kb.py -- <out.jpg> <persen>
import bpy, bmesh, math, sys, os, time
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

T0 = time.time()
ARG = sys.argv[sys.argv.index("--") + 1:]
OUT, PCT = ARG[0], int(ARG[1])
rad = math.radians
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1296, 2304, PCT
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
try: sc.eevee.taa_render_samples = 64
except Exception: pass
try: sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
def srgb(hx):
    hx = hx.lstrip("#"); c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
def mat(name, hx, rough=.7, em=None, es=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*srgb(hx), 1); b.inputs["Roughness"].default_value = rough
    if em: b.inputs["Emission Color"].default_value = (*srgb(em), 1); b.inputs["Emission Strength"].default_value = es
    return m
M = {"darat": mat("darat", "#1f3a2c", .85), "darat_k": mat("darat_k", "#2c5a3c", .85), "laut": mat("laut", "#06101c", .3),
     "grid": mat("grid", "#0f2236", .5, em="#16385a", es=1.2), "tepi": mat("tepi", "#3fa9f5", .4, em="#3fa9f5", es=6.0),
     "pin_o": mat("pin_o", "#f08a1c", .3, em="#f08a1c", es=25.0), "pin_g": mat("pin_g", "#f2c14e", .3, em="#f2c14e", es=25.0)}
S = 30.0
P = lambda lon, lat: ((lon - 116) * S, (lat + 2) * S)
ISL = {
 "kalimantan": ([(109.0,1.8),(109.6,2.1),(111.0,1.4),(111.8,2.9),(113.0,3.1),(114.0,4.6),(115.4,5.2),(116.0,6.9),(117.3,6.6),(117.7,5.9),
   (119.2,5.3),(118.3,4.4),(117.6,3.6),(117.9,1.9),(118.9,1.0),(117.9,0.8),(117.5,-0.6),(116.7,-1.5),(116.5,-2.6),(116.0,-3.7),(114.6,-4.1),
   (114.4,-3.5),(113.0,-3.1),(111.7,-3.0),(111.0,-3.4),(110.2,-2.9),(110.0,-1.7),(109.4,-0.9),(109.0,0.2)], 1),
 "sulawesi": ([(119.4,-5.5),(119.6,-3.5),(118.8,-2.6),(119.8,0.0),(120.3,0.9),(121.5,1.0),(123.0,0.9),(124.6,1.5),(125.2,1.6),(124.3,0.4),
   (121.6,0.5),(121.0,-0.9),(123.3,-0.9),(121.7,-1.9),(122.4,-3.2),(122.6,-4.6),(121.6,-4.8),(121.3,-3.7),(120.9,-2.6),(120.6,-3.5),(120.4,-5.6)], 0),
 "jawa": ([(105.2,-6.8),(106.0,-5.9),(107.0,-6.0),(108.3,-6.3),(110.4,-6.9),(111.5,-6.6),(112.6,-6.9),(114.4,-7.7),(114.4,-8.6),(112.5,-8.4),
   (110.5,-8.1),(108.5,-7.8),(106.4,-7.4),(105.5,-6.9)], 0),
 "bali": ([(114.45,-8.1),(115.2,-8.05),(115.7,-8.4),(115.2,-8.85),(114.6,-8.4)], 1),
 "sumatra": ([(104.0,-1.0),(105.9,-4.0),(105.8,-5.8),(104.6,-5.9),(103.4,-4.6),(102.3,-3.9),(101.0,-2.0),(102.5,0.5)], 0)}
for name, (pts, hi) in ISL.items():
    bm = bmesh.new(); h = 6 if hi else 4
    top = [bm.verts.new((*P(*p), h)) for p in pts]; bot = [bm.verts.new((*P(*p), 0)) for p in pts]
    bm.faces.new(top)
    for i in range(len(pts)):
        j = (i + 1) % len(pts); bm.faces.new((bot[i], bot[j], top[j], top[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M["darat_k" if hi else "darat"])
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    bm = bmesh.new()
    for i in range(len(pts)):
        a, b = Vector((*P(*pts[i]), h + .3)), Vector((*P(*pts[(i + 1) % len(pts)]), h + .3)); d = b - a
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((a + b) / 2) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z") @ Matrix.Diagonal((d.length + 1.2, 1.2 if hi else .7, .4, 1)))
    me = bpy.data.meshes.new(name + "_tepi"); bm.to_mesh(me); bm.free(); me.materials.append(M["tepi"])
    col.objects.link(bpy.data.objects.new(name + "_tepi", me))
bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, -.2)); bpy.context.object.data.materials.append(M["laut"])
bm = bmesh.new()
for g in range(-20, 21):
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((g * 30, 0, 0)) @ Matrix.Diagonal((.6, 1400, .1, 1)))
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, g * 30, 0)) @ Matrix.Diagonal((1400, .6, .1, 1)))
me = bpy.data.meshes.new("grid"); bm.to_mesh(me); bm.free(); me.materials.append(M["grid"]); col.objects.link(bpy.data.objects.new("grid", me))
PINS = {"samarinda": ((117.15, -0.50), "pin_o"), "gianyar": ((115.33, -8.54), "pin_g")}
for k, (ll, m) in PINS.items():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=5, location=(*P(*ll), 9)); bpy.context.object.data.materials.append(M[m])
    bpy.ops.mesh.primitive_cylinder_add(radius=.8, depth=9, location=(*P(*ll), 4.5)); bpy.context.object.data.materials.append(M[m])
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
bg = next(n for n in wd.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (*srgb("#03060c"), 1); bg.inputs[1].default_value = .4
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 2.2; so = bpy.data.objects.new("sun", sun); col.objects.link(so); so.rotation_euler = (rad(40), 0, rad(30))
cx, cy = P(116.2, -3.2)
cd = bpy.data.cameras.new("peta"); cd.lens = 30; cd.clip_end = 5000
cam = bpy.data.objects.new("peta", cd); col.objects.link(cam); cam.location = (cx, cy - 170, 560)
t = bpy.data.objects.new("t", None); t.location = (cx, cy - 10, 0); col.objects.link(t)
tr = cam.constraints.new("TRACK_TO"); tr.target = t; tr.up_axis = "UP_Y"; sc.camera = cam; bpy.context.view_layer.update()
for k, (ll, _) in list(PINS.items()) + [("jawa", ((110.5, -7.3), 0)), ("kalimantan", ((113.8, 0.8), 0))]:
    v = world_to_camera_view(sc, cam, Vector((*P(*ll), 9)))
    if 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0: print(f"PROJ peta {k} [{round(v.x * 1296)}, {round((1 - v.y) * 2304)}]")
sc.render.filepath = os.path.abspath(OUT)
bpy.ops.render.render(write_still=True)
print(f"SELESAI peta {time.time() - T0:.1f}s")
