# Tangga divisi: Liga 1 -> Liga 2 -> Liga Nusantara -> Liga 4. Emblem koin emas berlogo SFC asli,
# trofi di puncak, retak, lantai Liga 1 ambrol per bongkahan, palu sidang + 36 berkas di Liga Nusantara.
# Semua keadaan dihitung dari set_state() (deterministik, siap dianimasikan per frame).
#   Blender -b --factory-startup --python tangga.py -- <folder-out> [RES%] [kamera,..]
import bpy, bmesh, sys, os, math, time
from mathutils import Vector, Matrix

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if len(argv) > 0 else "/tmp/tangga"
RES = int(argv[1]) if len(argv) > 1 else 40
ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(HERE, '..', 'assets', 'logo', 'sfc-baru.png')
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

# ---------- latar: stadion Jakabaring (bagian bangun jakabaring.py), digeser supaya tangga di tengah lapangan ----------
MOOD = argv[3] if len(argv) > 3 else 'siang'
_i = sys.argv.index("--") if "--" in sys.argv else len(sys.argv)
sys.argv = sys.argv[:_i] + ["--", OUT, str(RES), "", MOOD]
_before = set(bpy.data.objects)
_src = open(os.path.join(HERE, 'jakabaring.py')).read().split('# ---------- studi sudut kamera')[0]
exec(compile(_src, 'jakabaring.py', 'exec'), {'__name__': 'jakabaring'})
for o in set(bpy.data.objects) - _before:
    if o.parent is None: o.location = o.location + Vector((20, 0, 0))

def hsh(i, s=0.0): v = math.sin(i * 12.9898 + s * 78.233) * 43758.5453; return v - math.floor(v)
def link(o): sc.collection.objects.link(o); return o
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def mat(name, col, rough=.5, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = bsdf(m)
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m
def stone(name, col, rough=.45, var=.3, scale=.35):
    m = mat(name, col, rough); nt = m.node_tree; b = bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 12; nz.inputs["Roughness"].default_value = .65
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements
    e[0].color = (*[c * (1 - var) for c in col], 1); e[1].color = (*col, 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .15; bp.inputs["Distance"].default_value = .05
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m
def box(name, size, loc, m, bevel=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*size, 1))); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = loc; me.materials.append(m)
    if bevel:
        md = o.modifiers.new("Bevel", 'BEVEL'); md.width = bevel; md.segments = 3; md.limit_method = 'ANGLE'
    return o
def cyl(name, r, h, m, axis='Z', seg=48):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rot = {'Z': Matrix(), 'X': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'Y': Matrix.Rotation(math.pi / 2, 4, 'X')}[axis]
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h, matrix=rot); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); me.materials.append(m)
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    return o
def empty(name, loc=(0, 0, 0)):
    o = link(bpy.data.objects.new(name, None)); o.location = loc; return o
def child(o, parent, loc=(0, 0, 0)): o.parent = parent; o.location = loc; return o
def text(name, body, size, m, loc, ext=.06):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = ext
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = link(bpy.data.objects.new(name, cu)); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0); cu.materials.append(m); return o

# ---------- material ----------
GOLD = mat("Emas", (1.0, .7, .25), rough=.22, metal=1.0)
GLOW = mat("EmasNyala", (1.0, .62, .18), rough=.3, emit=8.0)
WOOD = stone("Kayu", (.32, .16, .07), rough=.4, var=.45, scale=3.0)
PAPER = mat("Kertas", (.92, .9, .84), rough=.7)
CRACK = mat("Retak", (1.0, .2, .05), emit=14.0)
FLOOR = mat("Lantai", (.025, .025, .03), rough=.22)
TOP = [16.0, 12.0, 8.0, 4.0]
NAMES = ['LIGA 1', 'LIGA 2', 'LIGA NUSANTARA', 'LIGA 4']
STONES = [stone("Marmer", (.78, .74, .67)), stone("Batu2", (.5, .5, .5)), stone("Batu3", (.3, .3, .31)), stone("Batu4", (.14, .14, .15), var=.45)]
W, D = 10.0, 12.0

# ---------- tangga ----------
for n in range(1, 4):
    box(f"Tangga{n}", (W, D, TOP[n]), (n * W + W / 2, 0, TOP[n] / 2), STONES[n], bevel=.08)
CH = []                                                                     # Liga 1 = 4x4x2 bongkahan
for i in range(4):
    for j in range(4):
        for k in range(2):
            c = Vector((W / 8 + i * W / 4, -D / 2 + D / 8 + j * D / 4, TOP[0] / 4 + k * TOP[0] / 2))
            o = box(f"Bongkah{i}{j}{k}", (W / 4, D / 4, TOP[0] / 2), c, STONES[0], bevel=.015); o["c0"] = c; o["id"] = i * 8 + j * 2 + k; CH.append(o)
for n in range(4):                                                          # strip emas di bibir depan
    o = box(f"Bibir{n}", (W - .2, .12, .12), (n * W + W / 2, -D / 2 - .02, TOP[n] - .06), GLOW)
    o.data.materials[0] = mat(f"Bibir{n}m", (1.0, .62, .18), emit=8.0 * (1 - .27 * n))
    if n == 0: o["lv1"] = 1
LAB = [text(f"Label{n}", NAMES[n], 1.25 if n != 2 else .95, GLOW, (n * W + W / 2, -D / 2 - .06, TOP[n] - 1.6)) for n in range(4)]
CRK = []                                                                    # retak zigzag di lantai Liga 1
for s, (x0, y0, a0) in enumerate(((2.0, -5.5, .9), (7.5, -5.8, 2.2), (5.0, 5.5, -1.6))):
    x, y, a = x0, y0, a0
    for q in range(7):
        a += (hsh(q + s * 9, 4) - .5) * 1.6; L = 1.2 + hsh(q, s) * .6
        nx, ny = x + math.cos(a) * L, y + math.sin(a) * L
        o = box(f"Retak{s}{q}", (L, .09, .03), ((x + nx) / 2, (y + ny) / 2, TOP[0] + .01), CRACK); o.rotation_euler.z = a; CRK.append(o); x, y = nx, ny

# ---------- trofi ----------
def trophy(name, s):
    prof = [(0, 0), (.6, 0), (.6, .18), (.28, .3), (.14, .5), (.12, 1.0), (.22, 1.12), (.55, 1.35), (.72, 1.8), (.76, 2.3), (.7, 2.34), (0, 2.0)]
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((x * s, 0, z * s)) for x, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=40)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); me.materials.append(GOLD)
    for p in me.polygons: p.use_smooth = True
    for sx in (-1, 1):
        hd = cyl(name + "g", .07 * s, .9 * s, GOLD, 'Y'); hd.parent = o; hd.location = (sx * .9 * s, 0, 1.75 * s)
    return o
TR = []
for q, (x, y, s) in enumerate(((3.0, 1.5, 1.3), (6.8, 2.0, 1.1), (5.0, 3.6, 1.0), (1.6, 3.8, .9), (8.4, 3.9, .95))):
    t = trophy(f"Trofi{q}", s); t["p0"] = Vector((x, y, TOP[0])); t.location = t["p0"]; TR.append(t)

# ---------- emblem: koin emas + logo asli ----------
img = bpy.data.images.load(LOGO)
px = img.pixels; iw, ih = img.size
print("logo", iw, ih, "alpha pojok", round(px[3], 3), round(px[(iw * ih - 1) * 4 + 3], 3), flush=True)
EM = empty("Emblem")
child(cyl("Koin", 2.1, .38, GOLD, 'Y', 96), EM)
child(cyl("KoinMuka", 1.92, .4, mat("Marun", (.28, .02, .03), rough=.35), 'Y', 96), EM)
lh = 3.3; lw = lh * iw / ih
me = bpy.data.meshes.new("Logo"); bm = bmesh.new(); bm.loops.layers.uv.new("UVMap")
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=.5, matrix=Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Diagonal((lw, lh, 1, 1)), calc_uvs=True)
bm.to_mesh(me); bm.free(); logo = child(link(bpy.data.objects.new("Logo", me)), EM, (0, -.215, 0))
ml = bpy.data.materials.new("Logo"); ml.use_nodes = True; nt = ml.node_tree; b = bsdf(ml)
ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = img
nt.links.new(ti.outputs["Color"], b.inputs["Base Color"]); nt.links.new(ti.outputs["Alpha"], b.inputs["Alpha"])
nt.links.new(ti.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .6; b.inputs["Roughness"].default_value = .3
for k, v in (("surface_render_method", 'DITHERED'), ("blend_method", 'HASHED')):
    try: setattr(ml, k, v)
    except Exception: pass
me.materials.append(ml)

# ---------- palu sidang + 36 berkas ----------
GV = empty("Palu", (34.5, 1.2, 10.4))
child(cyl("Gagang", .22, 7.0, WOOD, 'X'), GV, (-3.5, 0, 0))
child(cyl("Kepala", 1.0, 2.8, WOOD, 'Y'), GV, (-7.4, 0, 0))
for sy in (-1, 1): child(cyl("Cincin", 1.04, .22, GOLD, 'Y'), GV, (-7.4, sy * 1.0, 0))
PP = []
for i in range(36):
    o = box(f"Berkas{i}", (1.7, 2.2, .06), (0, 0, 0), PAPER); o["i"] = i; PP.append(o)
DEB = [box(f"Puing{i}", (.3 + hsh(i, 1) * .6,) * 3, (0, 0, 0), STONES[0]) for i in range(40)]

def emblem_on(n): return Vector((n * W + W / 2, -1.0, TOP[n] + 2.1))
def set_state(em, emrot=0.0, col=0.0, retak=False, palu=None):
    EM.location = em; EM.rotation_euler = (0, emrot, 0)
    for o in CH:
        c, i = o["c0"], o["id"]
        if col <= 0: o.location = c; o.rotation_euler = (0, 0, 0); continue
        k = col * (.75 + .5 * hsh(i, 2))
        o.location = (c[0] + (hsh(i, 3) - .35) * 7 * k, c[1] + (hsh(i, 5) - .5) * 9 * k, max(TOP[0] / 4, c[2] - k * k * (c[2] + 6)))
        o.rotation_euler = ((hsh(i, 6) - .5) * 3 * k, (hsh(i, 7) - .5) * 3 * k, (hsh(i, 8) - .5) * 2 * k)
    for q, t in enumerate(TR):
        k = col * (.9 + .3 * hsh(q, 9)); p = t["p0"]
        t.location = (p[0] + 5 * k, p[1] - 4 * k * hsh(q, 1), p[2] + 3 * k - 14 * k * k)
        t.rotation_euler = (k * (2 + q), k * 1.3, k * (q - 2))
    for o in CRK: o.hide_render = not (retak and col == 0)
    LAB[0].hide_render = col > 0
    for i, o in enumerate(DEB):
        o.hide_render = col <= 0
        o.location = (2 + hsh(i, 1) * 9, (hsh(i, 2) - .5) * 14, 2 + hsh(i, 3) * 16 * (1 - col * .6)); o.rotation_euler = (i, i * .7, i * 1.3)
    GV.hide_render = palu is None
    for ch in GV.children: ch.hide_render = palu is None
    if palu is not None: GV.rotation_euler = (0, math.radians(palu), 0)
    for o in PP:
        i = o["i"]; o.hide_render = palu is None
        fly = i >= 26
        if fly: o.location = (22 + hsh(i, 1) * 6, -2 + hsh(i, 2) * 6, 10 + hsh(i, 3) * 6); o.rotation_euler = (hsh(i, 4) * 3, hsh(i, 5) * 3, hsh(i, 6) * 3)
        else: o.location = (24.3 + (hsh(i, 1) - .5) * .3, 2.2 + (hsh(i, 2) - .5) * .3, TOP[2] + .03 + i * .065); o.rotation_euler = (0, 0, (hsh(i, 3) - .5) * .35)

# ---------- cahaya ----------
def aim(o, t): o.rotation_euler = (Vector(t) - o.location).to_track_quat('-Z', 'Y').to_euler()
def lamp(kind, name, loc, tgt, power, col=(1, 1, 1), spot=None, size=None, shadow=True):
    ld = bpy.data.lights.new(name, kind); ld.energy = power; ld.color = col; ld.use_shadow = shadow
    if spot: ld.spot_size, ld.spot_blend = spot
    if size is not None:
        if kind == 'AREA': ld.size = size
        else: ld.shadow_soft_size = size
    o = link(bpy.data.objects.new(name, ld)); o.location = loc
    if tgt: aim(o, tgt)
    return o
for n in range(4):
    c = (n * W + W / 2, 0, TOP[n])
    lamp('SPOT', f"Sorot{n}", (c[0] - 2, -6, 34), c, 9000 * (1 - .2 * n), (1, .92, .8) if n < 2 else (.75, .85, 1.0), spot=(math.radians(26), .5), size=.8)
lamp('AREA', "Kunci", (-14, -30, 26), (16, 0, 8), 9000, (1, .9, .78), size=12)
lamp('AREA', "Tepi", (30, 26, 22), (16, 0, 8), 4000, (.55, .7, 1.0), size=16, shadow=False)

r = sc.render
try: r.engine = 'BLENDER_EEVEE'
except TypeError as e: print("engine:", e)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, RES
for k, v in (("taa_render_samples", 48), ("use_raytracing", True), ("ray_tracing_method", 'SCREEN'), ("use_shadows", True), ("use_fast_gi", True),
             ("volumetric_tile_size", '8'), ("volumetric_samples", 64), ("volumetric_end", 1200.0), ("use_volumetric_shadows", True)):
    try: setattr(sc.eevee, k, v)
    except Exception as e: print("eevee", k, e)
try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("look:", e)
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88
print(f"bangun {time.time() - T0:.1f} dtk", flush=True)

# ---------- studi: sudut kamera x keadaan ----------
cd = bpy.data.cameras.new("Cam"); cam = link(bpy.data.objects.new("Cam", cd)); sc.camera = cam; cd.clip_start = .1; cd.clip_end = 2000
CAMS = [
    ("t1-lebar",  (64, -60, 34), (18, 0, 7), 32, dict(em=emblem_on(0))),
    ("t2-depan",  (20, -54, 9), (20, 0, 8), 30, dict(em=emblem_on(0))),
    ("t3-rendah", (40, -9, 1.2), (6, 0, 17), 18, dict(em=emblem_on(0))),
    ("t4-atas",   (20, 0, 95), None, 32, dict(em=emblem_on(0))),
    ("t5-retak",  (14, -22, 23), (5, 0, 15), 26, dict(em=emblem_on(0), retak=True)),
    ("t6-ambrol", (26, -36, 18), (9, 0, 9), 26, dict(em=Vector((9, -1.5, 13.5)), emrot=.9, col=.55)),
    ("t7-palu",   (38, -26, 15), (25, 0, 9), 26, dict(em=emblem_on(2), palu=35)),
    ("t8-dasar",  (45, -13, 7), (35, -1, 5.6), 32, dict(em=emblem_on(3), col=1.0)),
    ("t9-koin",   (5, -14, 18.6), (5, -1, 18.1), 50, dict(em=emblem_on(0))),
]
for name, loc, tgt, lens, st in CAMS:
    if ONLY and name not in ONLY: continue
    t = time.time(); set_state(**st); cam.location = loc; cd.lens = lens
    if tgt is None: cam.rotation_euler = (0, 0, math.pi / 2)
    else: aim(cam, tgt)
    r.filepath = os.path.join(OUT, name + ".jpg"); bpy.ops.render.render(write_still=True)
    print(f"{name} {time.time() - t:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
