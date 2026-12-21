# Peta Indonesia low-poly STILISASI (garis pantai disederhanakan tangan, bukan data GIS) untuk scene "kalah sebelum main".
# Pulau = poligon lon/lat diekstrusi. Jalur terbang digambar di HTML dari titik proyeksi Jakarta & Jayapura (PROJ).
# Pakai: blender -b --factory-startup -P peta.py -- <out.jpg> <persen>
import bpy, bmesh, math, sys, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ARG = sys.argv[sys.argv.index("--") + 1:]
OUT, PCT = ARG[0], int(ARG[1]); rad = math.radians
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1296, 2304, PCT
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
for k, v in (("taa_render_samples", 64), ("use_gtao", True)):
    try: setattr(sc.eevee, k, v)
    except Exception: pass
try: sc.view_settings.view_transform = "AgX"
except Exception: pass

def srgb(hx):
    hx = hx.lstrip("#"); c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
def mat(name, hx, rough=.8, em=None, es=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*srgb(hx), 1); b.inputs["Roughness"].default_value = rough
    if em: b.inputs["Emission Color"].default_value = (*srgb(em), 1); b.inputs["Emission Strength"].default_value = es
    return m
K = 10.0
P = lambda lon, lat: ((lon - 118) * K, (lat + 2) * K)
ISL = {
 "sumatra": [(95.3,5.6),(97.5,5.2),(100.3,2.5),(103.8,-1.0),(106.0,-3.2),(105.8,-5.8),(104.5,-5.9),(102.3,-4.0),(100.4,-1.0),(98.6,1.7),(95.4,4.0)],
 "jawa": [(105.2,-6.8),(106.5,-6.0),(108.5,-6.3),(110.5,-6.8),(112.6,-6.9),(114.5,-7.8),(114.4,-8.7),(111.0,-8.2),(108.0,-7.8),(105.5,-7.0)],
 "kalimantan": [(109.0,1.5),(109.6,-1.0),(110.3,-3.0),(114.5,-3.9),(116.5,-3.0),(116.0,-0.5),(117.6,1.0),(117.9,4.2),(116.5,6.8),(115.5,4.9),(113.0,3.2),(111.0,1.9)],
 "sulawesi": [(119.4,-5.5),(120.4,-5.6),(120.3,-2.9),(121.3,-4.5),(122.8,-4.7),(121.4,-2.0),(123.3,-0.9),(121.1,-1.0),(120.6,0.5),(124.9,1.5),(125.2,1.2),(120.9,0.6),(119.8,0.0),(118.8,-2.6),(119.4,-3.5)],
 "bali_nt": [(114.6,-8.2),(116.0,-8.3),(119.0,-8.3),(123.0,-8.3),(123.0,-8.8),(119.0,-8.9),(116.0,-8.9),(114.6,-8.8)],
 "timor": [(123.6,-10.2),(125.2,-9.0),(127.2,-8.4),(124.4,-10.1)],
 "halmahera": [(127.5,1.8),(128.5,1.5),(128.0,0.4),(128.8,-0.8),(127.6,-0.6),(127.4,0.6)],
 "seram": [(128.0,-3.0),(130.8,-3.2),(130.5,-3.8),(128.2,-3.6)],
 "papua": [(131.0,-1.3),(132.5,-0.4),(134.2,-0.9),(135.4,-3.3),(137.8,-1.5),(140.7,-2.5),(144.5,-3.8),(147.5,-6.0),(150.2,-10.5),(147.0,-10.1),(144.0,-7.8),(141.0,-9.1),(139.0,-8.1),(138.0,-7.9),(137.7,-5.1),(135.5,-4.4),(133.6,-3.8),(132.0,-2.9),(132.7,-4.0),(131.8,-2.0)],
}
LAND = mat("darat", "#2f7a52", .85); EDGE = mat("tepi", "#6fd3a6", .5, em="#6fd3a6", es=1.5)
for name, pts in ISL.items():
    bm = bmesh.new(); vs = [bm.verts.new((*P(*p), 0)) for p in pts]
    f = bm.faces.new(vs); r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z = 1.8
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(LAND)
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    o2 = o.copy(); o2.data = o.data.copy(); o2.data.materials[0] = EDGE; o2.scale = (1, 1, .2); o2.location.z = -.05; col.objects.link(o2)
bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -.2)); bpy.context.object.data.materials.append(mat("laut", "#071a2e", .3))
# kisi garis lintang/bujur tipis
gm = mat("kisi", "#1d4a6a", .5, em="#1d4a6a", es=.6)
for lon in range(95, 152, 5):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(*P(lon, -2), -.1)); o = bpy.context.object; o.scale = (.15, 260, .02); o.data.materials.append(gm)
for lat in range(-12, 10, 4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(*P(123, lat), -.1)); o = bpy.context.object; o.scale = (620, .15, .02); o.data.materials.append(gm)
# kota: Jakarta & Jayapura (pin berpendar)
for nm, ll, c in (("jakarta", (106.85, -6.2), "#ffffff"), ("jayapura", (140.72, -2.53), "#ff3344")):
    bpy.ops.mesh.primitive_cylinder_add(radius=1.4, depth=4, location=(*P(*ll), 2)); bpy.context.object.data.materials.append(mat(nm, c, .3, em=c, es=12))
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
bgn = next(n for n in wd.node_tree.nodes if n.type == "BACKGROUND"); bgn.inputs[0].default_value = (*srgb("#040b16"), 1); bgn.inputs[1].default_value = 1
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 2.6; so = bpy.data.objects.new("sun", sun); col.objects.link(so); so.rotation_euler = (rad(35), 0, rad(20))
cd = bpy.data.cameras.new("cam"); cd.lens = 18; cd.clip_end = 5000
cam = bpy.data.objects.new("cam", cd); col.objects.link(cam); sc.camera = cam
t = bpy.data.objects.new("t", None); t.location = (*P(123.8, -4.5), 0); col.objects.link(t)
cam.location = (*P(123.8, -26), 330); tr = cam.constraints.new("TRACK_TO"); tr.target = t; tr.up_axis = "UP_Y"
bpy.context.view_layer.update()
for nm, ll in (("jakarta", (106.85, -6.2)), ("jayapura", (140.72, -2.53)), ("tengah", (123.8, 6.0))):
    v = world_to_camera_view(sc, cam, Vector((*P(*ll), 2)))
    print(f"PROJ peta {nm} [{round(v.x * 1296)}, {round((1 - v.y) * 2304)}]")
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("SELESAI peta")
