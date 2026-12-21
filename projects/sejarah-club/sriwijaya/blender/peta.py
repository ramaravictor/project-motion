# Bola dunia (tekstur Natural Earth) dan peta 3D Jawa-Sumatra (poligon pantai asli diekstrusi).
#   Blender -b --factory-startup --python peta.py -- <folder-out> [RES%] [kamera,..] [bola|peta]
import bpy, bmesh, sys, os, math, json, time, random
from mathutils import Vector

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if len(argv) > 0 else "/tmp/peta"
RES = int(argv[1]) if len(argv) > 1 else 40
ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
MODE = argv[3] if len(argv) > 3 else 'bola'
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data-peta')
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

CITY = {'jaktim': (106.9, -6.22), 'solo': (110.82, -7.57), 'palembang': (104.75, -2.98), 'osaka': (135.5, 34.69), 'seoul': (126.98, 37.57)}

def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def mat(name, col, rough=.6, emit=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = bsdf(m)
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m
def link(o): sc.collection.objects.link(o); return o
def tube(pts, r, m, name):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = link(bpy.data.objects.new(name, cu)); cu.materials.append(m); return o
def sphere(loc, r, m, name, seg=24):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me)); o.location = loc; me.materials.append(m)
    for pl in me.polygons: pl.use_smooth = True
    return o
def cyl(loc, r, h, m, name):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=r, radius2=r, depth=h); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = (loc[0], loc[1], loc[2] + h / 2); me.materials.append(m); return o
def aim(o, t): o.rotation_euler = (Vector(t) - o.location).to_track_quat('-Z', 'Y').to_euler()
def lamp(kind, name, loc, power, col=(1, 1, 1), rot=None, tgt=None, size=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = power; ld.color = col
    if size is not None and kind == 'SUN': ld.angle = size
    o = link(bpy.data.objects.new(name, ld)); o.location = loc
    if rot: o.rotation_euler = rot
    if tgt: aim(o, tgt)
    return o
GOLD = mat("Emas", (1.0, .62, .12), rough=.3, emit=6.0)
PIN = mat("Pin", (.92, .92, .9), rough=.35, metal=.4)

w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")

if MODE == 'bola':
    R0 = 10.0
    def P(lon, lat, r=R0):
        lo, la = math.radians(lon), math.radians(lat)
        return Vector((-math.sin(lo) * math.cos(la), math.cos(lo) * math.cos(la), math.sin(la))) * r
    me = bpy.data.meshes.new("Bumi"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=256, v_segments=128, radius=R0); bm.to_mesh(me); bm.free()
    earth = link(bpy.data.objects.new("Bumi", me))
    for pl in me.polygons: pl.use_smooth = True
    m = bpy.data.materials.new("Bumi"); m.use_nodes = True; nt = m.node_tree; b = bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord"); ti = nt.nodes.new("ShaderNodeTexImage"); ti.projection = 'FLAT'
    ti.image = bpy.data.images.load(os.path.join(DATA, 'bumi-8k.png'))
    # UV equirectangular dihitung eksplisit, rumus sama dengan P(lon, lat): lon = atan2(-x, y), lat = asin(z/|p|)
    def mth(op, a=None, b=None, va=None, vb=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        if a is not None: nt.links.new(a, n.inputs[0])
        elif va is not None: n.inputs[0].default_value = va
        if b is not None: nt.links.new(b, n.inputs[1])
        elif vb is not None: n.inputs[1].default_value = vb
        return n.outputs[0]
    sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sx.inputs[0])
    vl = nt.nodes.new("ShaderNodeVectorMath"); vl.operation = 'LENGTH'; nt.links.new(tc.outputs["Object"], vl.inputs[0])
    lon = mth('ARCTAN2', mth('MULTIPLY', sx.outputs["X"], vb=-1.0), sx.outputs["Y"])
    lat = mth('ARCSINE', mth('DIVIDE', sx.outputs["Z"], vl.outputs["Value"]))
    u = mth('ADD', mth('DIVIDE', lon, vb=2 * math.pi), vb=.5); v = mth('ADD', mth('DIVIDE', lat, vb=math.pi), vb=.5)
    cxyz = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(u, cxyz.inputs[0]); nt.links.new(v, cxyz.inputs[1])
    nt.links.new(cxyz.outputs[0], ti.inputs["Vector"])
    nt.links.new(ti.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .62
    me.materials.append(m)
    # atmosfer: tepi bercahaya biru
    me2 = bpy.data.meshes.new("Atmosfer"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=R0 * 1.03); bm.to_mesh(me2); bm.free()
    atm = link(bpy.data.objects.new("Atmosfer", me2))
    for pl in me2.polygons: pl.use_smooth = True
    ma = bpy.data.materials.new("Atmosfer"); ma.use_nodes = True; nt = ma.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED": nt.nodes.remove(n)
    outn = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .35
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (.3, .6, 1.0, 1); em.inputs["Strength"].default_value = 3.5
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], pw.inputs[0]); nt.links.new(pw.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], outn.inputs["Surface"])
    for k, v in (("surface_render_method", 'BLENDED'), ("blend_method", 'BLEND'), ("use_backface_culling", True)):
        try: setattr(ma, k, v)
        except Exception: pass
    me2.materials.append(ma)
    # bintang
    STAR = mat("Bintang", (1, 1, 1), emit=4.0); rng = random.Random(3)
    bm = bmesh.new()
    for i in range(2500):
        v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() * 500; s = rng.uniform(.25, .9)
        bmesh.ops.create_cube(bm, size=s, matrix=__import__('mathutils').Matrix.Translation(v))
    me3 = bpy.data.meshes.new("Bintang"); bm.to_mesh(me3); bm.free(); link(bpy.data.objects.new("Bintang", me3)); me3.materials.append(STAR)
    # kota + busur
    for k, (lo, la) in CITY.items(): sphere(P(lo, la, R0 * 1.004), .09 if k in ('jaktim', 'solo', 'palembang') else .12, GOLD, "K_" + k)
    def arc(a, b, h, n=64):
        A, B = P(*CITY[a]).normalized(), P(*CITY[b]).normalized(); om = math.acos(max(-1, min(1, A.dot(B)))); pts = []
        for i in range(n + 1):
            t = i / n; v = (A * math.sin((1 - t) * om) + B * math.sin(t * om)) / math.sin(om)
            pts.append(tuple(v.normalized() * R0 * (1.004 + h * math.sin(math.pi * t))))
        return pts
    tube(arc('jaktim', 'solo', .02), .025, GOLD, "B_jaktim_solo"); tube(arc('solo', 'palembang', .04), .025, GOLD, "B_solo_palembang")
    tube(arc('palembang', 'osaka', .12), .035, GOLD, "B_osaka"); tube(arc('palembang', 'seoul', .12), .035, GOLD, "B_seoul")
    bg.inputs["Color"].default_value = (.002, .003, .008, 1)
    lamp('SUN', "Matahari", (0, 0, 50), 4.0, (1, .96, .9), tgt=None, size=math.radians(.6))
    sun = sc.objects["Matahari"]; d = (P(150, 25) * 3); sun.location = d; aim(sun, (0, 0, 0))
    def C(name, lon, lat, dist, tl=None, lens=50):
        tgt = (0, 0, 0) if tl is None else tuple(P(*tl))
        return (name, tuple(P(lon, lat, dist)), tgt, lens)
    CAMS = [C("g1-bumi", 112, -3, 62), C("g2-asia", 122, 12, 58), C("g3-indonesia", 109, -12, 24, (108, -4), 40),
            C("g4-jawa", 108, -14, 15.5, (107.5, -6), 30), C("g5-palembang", 103, -8, 13.2, (104.75, -2.98), 26)]
else:
    rings = json.load(open(os.path.join(DATA, 'land-regional.json')))
    S, LON0, LAT0, H = 10.0, 108.0, -4.0, 1.2
    def M(lon, lat, z=0.0): return ((lon - LON0) * S, (lat - LAT0) * S, z)
    bm = bmesh.new(); faces = []
    for r in rings:
        pts = r[:-1] if r[0] == r[-1] else r
        if len(pts) < 3: continue
        vs = [bm.verts.new(M(*p)) for p in pts]
        try: faces.append(bm.faces.new(vs))
        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    for f in faces:
        if f.normal.z < 0: f.normal_flip()
    ex = bmesh.ops.extrude_face_region(bm, geom=faces)
    top = [g for g in ex['geom'] if isinstance(g, bmesh.types.BMVert)]
    for v in top: v.co.z += H
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("Daratan"); bm.to_mesh(me); bm.free(); land = link(bpy.data.objects.new("Daratan", me))
    print("daratan", len(me.polygons), "face", flush=True)
    m = bpy.data.materials.new("Daratan"); m.use_nodes = True; nt = m.node_tree; b = bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = .12; nz.inputs["Detail"].default_value = 12; nz.inputs["Roughness"].default_value = .62
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements
    e[0].position, e[0].color = .35, (.06, .16, .05, 1); e[1].position, e[1].color = .72, (.36, .3, .16, 1)
    mid = e.new(.52); mid.color = (.13, .25, .08, 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .6; bp.inputs["Distance"].default_value = .3
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = .85; me.materials.append(m)
    sea = bpy.data.meshes.new("Laut"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=900); bm.to_mesh(sea); bm.free()
    so = link(bpy.data.objects.new("Laut", sea)); so.location = (0, 0, .25); sea.materials.append(mat("Laut", (.02, .07, .12), rough=.12))
    for k in ('jaktim', 'solo', 'palembang'):
        x, y, _ = M(*CITY[k]); cyl((x, y, H), .22, 3.0, PIN, "T_" + k); sphere((x, y, H + 3.4), .55, GOLD, "K_" + k)
    def arc(a, b, h, n=80):
        A, B = Vector(M(*CITY[a], H + 3.4)), Vector(M(*CITY[b], H + 3.4))
        return [tuple(A.lerp(B, i / n) + Vector((0, 0, h * math.sin(math.pi * i / n)))) for i in range(n + 1)]
    tube(arc('jaktim', 'solo', 6), .16, GOLD, "B_jaktim_solo"); tube(arc('solo', 'palembang', 14), .16, GOLD, "B_solo_palembang")
    sky = w.node_tree.nodes.new("ShaderNodeTexSky")
    for t in [i.identifier for i in sky.bl_rna.properties["sky_type"].enum_items]:
        if t not in ('PREETHAM', 'HOSEK_WILKIE'): sky.sky_type = t; break
    for k, v in (("sun_disc", False), ("sun_elevation", math.radians(22)), ("sun_rotation", math.radians(200)), ("altitude", 2000.0), ("air_density", 1.4)):
        try: setattr(sky, k, v)
        except Exception: pass
    w.node_tree.links.new(sky.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = .28
    lamp('SUN', "Matahari", (0, 0, 100), 3.6, (1, .9, .78), rot=(math.radians(68), 0, math.radians(200 + 90)), size=math.radians(1.5))
    J, So, Pa = M(*CITY['jaktim']), M(*CITY['solo']), M(*CITY['palembang'])
    CAMS = [("p1-atas", (0, -12, 300), None, 30), ("p2-miring", (70, -150, 80), (0, -10, 0), 28),
            ("p3-jakarta", (J[0] + 6, J[1] - 20, 14), (J[0], J[1], 2.5), 24), ("p4-solo", (So[0] + 12, So[1] - 20, 13), (So[0], So[1], 2.5), 24),
            ("p5-palembang", (Pa[0] + 12, Pa[1] - 18, 16), (Pa[0], Pa[1], 3), 24), ("p6-lintas", (So[0] + 18, So[1] - 22, 30), (Pa[0], Pa[1], 3), 30)]

r = sc.render
try: r.engine = 'BLENDER_EEVEE'
except TypeError as e: print("engine:", e)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, RES
for k, v in (("taa_render_samples", 48), ("use_raytracing", True), ("ray_tracing_method", 'SCREEN'), ("use_shadows", True), ("use_fast_gi", True)):
    try: setattr(sc.eevee, k, v)
    except Exception as e: print("eevee", k, e)
try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("look:", e)
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88
print(f"bangun {time.time() - T0:.1f} dtk", flush=True)
cd = bpy.data.cameras.new("Cam"); cam = link(bpy.data.objects.new("Cam", cd)); sc.camera = cam; cd.clip_start = .05; cd.clip_end = 3000
for name, loc, tgt, lens in CAMS:
    if ONLY and name not in ONLY: continue
    t = time.time(); cam.location = loc; cd.lens = lens
    if tgt is None: cam.rotation_euler = (0, 0, 0)
    else: aim(cam, tgt)
    r.filepath = os.path.join(OUT, name + ".jpg"); bpy.ops.render.render(write_still=True)
    print(f"{name} {time.time() - t:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
