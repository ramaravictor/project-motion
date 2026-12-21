# Lapangan 105 x 68 m dengan 18 pita potong UEFA (4 x 5,50 m + 5 x ~6,10 m per babak), malam + lampu sorot.
# Terang/gelap pita TIDAK dicat: tiap pita punya normal miring (rumput rebah) ke arah berlawanan,
# jadi dari sisi seberang lapangan warnanya tertukar. Helai rumput close-up = instanced cone, rebah sesuai pita.
#   Blender -b --factory-startup --python lapangan.py -- <out> [RES%] [kamera,..]
import bpy, bmesh, sys, os, math, time, random
from mathutils import Vector, Matrix

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/lapangan"; RES = int(argv[1]) if len(argv) > 1 else 40
ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
def link(o): sc.collection.objects.link(o); return o
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def mat(name, col, rough=.6, emit=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = bsdf(m)
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m
def box(name, size, loc, m):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*size, 1)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me)); o.location = loc; me.materials.append(m); return o

L, Wd = 105.0, 68.0
BANDS = [5.5] * 4 + [(L / 2 - 22) / 5] * 5          # per babak, dari garis gawang ke tengah
EDGES = [0.0]
for b in BANDS: EDGES.append(EDGES[-1] + b)
X = [-L / 2 + e for e in EDGES] + [L / 2 - e for e in reversed(EDGES[:-1])]   # 19 batas x, 18 pita

# ---------- material rumput: normal miring per pita (atribut 'dir' = +1/-1) ----------
G = bpy.data.materials.new("Rumput"); G.use_nodes = True; nt = G.node_tree; b = bsdf(G)
tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60; nz.inputs["Detail"].default_value = 6
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements
e[0].position, e[0].color = .3, (.05, .17, .035, 1); e[1].position, e[1].color = .75, (.11, .3, .06, 1)
nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "dir"; at.attribute_type = 'GEOMETRY'
# Terang/gelap bergantung arah pandang: dot(Incoming, arah rebah). Rebah menjauhi kamera = terang,
# rebah ke arah kamera = gelap, jadi dari sisi seberang warnanya tertukar (perilaku nyata garis potong).
geo = nt.nodes.new("ShaderNodeNewGeometry")
dv = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(at.outputs["Fac"], dv.inputs["X"])
dp = nt.nodes.new("ShaderNodeVectorMath"); dp.operation = 'DOT_PRODUCT'
nt.links.new(geo.outputs["Incoming"], dp.inputs[0]); nt.links.new(dv.outputs[0], dp.inputs[1])
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -.35; mr.inputs["From Max"].default_value = .35
mr.inputs["To Min"].default_value = 1.55; mr.inputs["To Max"].default_value = .4
nt.links.new(dp.outputs["Value"], mr.inputs["Value"])
sca = nt.nodes.new("ShaderNodeVectorMath"); sca.operation = 'SCALE'
nt.links.new(cr.outputs["Color"], sca.inputs[0]); nt.links.new(mr.outputs["Result"], sca.inputs["Scale"])
for l in list(nt.links):
    if l.to_socket == b.inputs["Base Color"]: nt.links.remove(l)
nt.links.new(sca.outputs["Vector"], b.inputs["Base Color"])
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .25; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
b.inputs["Roughness"].default_value = .42
for k in ("Specular IOR Level", "Specular"):
    if k in b.inputs: b.inputs[k].default_value = .9; break
if "Sheen Weight" in b.inputs: b.inputs["Sheen Weight"].default_value = .6; b.inputs["Sheen Tint"].default_value = (.7, 1, .5, 1)

me = bpy.data.meshes.new("Lapangan"); bm = bmesh.new()
for i in range(18):
    x0, x1 = X[i], X[i + 1]
    bm.faces.new([bm.verts.new(v) for v in ((x0, -Wd / 2 - 4, 0), (x1, -Wd / 2 - 4, 0), (x1, Wd / 2 + 4, 0), (x0, Wd / 2 + 4, 0))])
bm.to_mesh(me); bm.free(); pitch = link(bpy.data.objects.new("Lapangan", me)); me.materials.append(G)
att = me.attributes.new("dir", 'FLOAT', 'FACE')             # +1 / -1 bergantian = arah rebah rumput
att.data.foreach_set("value", [1.0 if i % 2 == 0 else -1.0 for i in range(18)])

# ---------- garis kapur ----------
CH = mat("Kapur", (.9, .92, .88), rough=.8)
def ln(x0, y0, x1, y1, w=.12):
    c = ((x0 + x1) / 2, (y0 + y1) / 2, .012); sx = max(w, abs(x1 - x0)); sy = max(w, abs(y1 - y0)); box("Garis", (sx, sy, .01), c, CH)
ln(-L / 2, -Wd / 2, L / 2, -Wd / 2); ln(-L / 2, Wd / 2, L / 2, Wd / 2); ln(-L / 2, -Wd / 2, -L / 2, Wd / 2); ln(L / 2, -Wd / 2, L / 2, Wd / 2); ln(0, -Wd / 2, 0, Wd / 2)
for s in (-1, 1):
    gx = s * L / 2
    for d, hw in ((16.5, 20.16), (5.5, 9.16)):
        ln(gx, -hw, gx - s * d, -hw); ln(gx, hw, gx - s * d, hw); ln(gx - s * d, -hw, gx - s * d, hw)
bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=96, radius=9.15)
for v in bm.verts: v.co.z = .012
mc = bpy.data.meshes.new("Lingkaran"); bm.to_mesh(mc); bm.free(); oc = link(bpy.data.objects.new("Lingkaran", mc))
mod = oc.modifiers.new("w", 'SKIN'); [setattr(v, 'radius', (.06, .06)) for v in mc.skin_vertices[0].data]; mc.materials.append(CH)
# gawang
GP = mat("Tiang", (.95, .95, .95), rough=.3)
for s in (-1, 1):
    for y in (-3.66, 3.66): box("Tiang", (.12, .12, 2.44), (s * L / 2, y, 1.22), GP)
    box("Mistar", (.12, 7.44, .12), (s * L / 2, 0, 2.44), GP)

# ---------- tribun gelap + lampu ----------
TR = mat("Tribun", (.04, .045, .06), rough=.8)
for s in (-1, 1):
    for r in range(14):
        box("TribunPanjang", (L + 30, 1.2, .5), (0, s * (Wd / 2 + 10 + r * 1.2), .4 + r * .6), TR)
        box("TribunUjung", (1.2, Wd + 20, .5), (s * (L / 2 + 10 + r * 1.2), 0, .4 + r * .6), TR)
SEAT = mat("KursiLampu", (.9, .7, .3), emit=1.2)
rng = random.Random(4)
for i in range(700):                    # titik cahaya penonton (HP / lampu tribun)
    s = rng.choice((-1, 1)); r = rng.randrange(14)
    if rng.random() < .5: box("t", (.18, .05, .18), (rng.uniform(-60, 60), s * (Wd / 2 + 10 + r * 1.2), .8 + r * .6), SEAT)
    else: box("t", (.05, .18, .18), (s * (L / 2 + 10 + r * 1.2), rng.uniform(-40, 40), .8 + r * .6), SEAT)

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
FL = mat("Lampu", (1, .95, .8), emit=40)
for sx in (-1, 1):
    for sy in (-1, 1):
        p = (sx * 70, sy * 52, 42); box("TiangLampu", (.8, .8, 42), (p[0], p[1], 21), TR); box("PanelLampu", (5, .6, 3), (p[0], p[1], 42), FL)
        lamp('SPOT', "Sorot", p, (sx * 15, sy * 8, 0), 2.5e5, (1, .95, .85), spot=(math.radians(70), .6), size=1.5)
# lampu kunci rendah: membuat pita terlihat (sudut grazing)
lamp('SUN', "Bulan", (0, 0, 50), None, 2.2, (.75, .82, 1.0), size=math.radians(2)).rotation_euler = (math.radians(55), 0, math.radians(90))

# ---------- helai rumput close-up (hanya di petak dekat x=X[4]) ----------
BL = bpy.data.materials.new("Helai"); BL.use_nodes = True; bb = bsdf(BL); bb.inputs["Base Color"].default_value = (.09, .32, .05, 1); bb.inputs["Roughness"].default_value = .35
if "Subsurface Weight" in bb.inputs: bb.inputs["Subsurface Weight"].default_value = .2
bm = bmesh.new(); rng = random.Random(7)
X0 = X[4]
for i in range(26000):
    x = X0 + rng.uniform(-1.6, 1.6); y = rng.uniform(-1.4, 1.4); h = rng.uniform(.06, .1)
    d = 1 if x < X0 else -1                       # pita kiri rebah ke +x, kanan ke -x
    lean = math.radians(rng.uniform(52, 66)) * d; yaw = rng.uniform(-.25, .25)
    w = .004
    base = [Vector((-w, 0, 0)), Vector((w, 0, 0))]; tip = Vector((0, 0, h))
    R = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(lean, 3, 'Y')
    vs = [bm.verts.new(Vector((x, y, 0)) + R @ v) for v in base + [tip]]
    bm.faces.new(vs)
mb = bpy.data.meshes.new("Helai"); bm.to_mesh(mb); bm.free(); ob = link(bpy.data.objects.new("Helai", mb)); mb.materials.append(BL)

# ---------- mesin potong silinder + roller ----------
MW = mat("Mesin", (.85, .12, .1), rough=.35, metal=.3); RL = mat("Roller", (.15, .15, .16), rough=.4, metal=.8)
mow = bpy.data.objects.new("Mesin", None); link(mow); mow.location = (X[5] + 2.5, -6, 0)
for nm, sz, lc, m in (("Badan", (.9, .7, .35), (0, 0, .45), MW), ("Stang", (.06, .06, 1.0), (-.6, 0, .75), RL), ("Gagang", (.06, .7, .06), (-1.0, 0, 1.2), RL)):
    o = box(nm, sz, lc, m); o.parent = mow
bmr = bmesh.new(); bmesh.ops.create_cone(bmr, cap_ends=True, segments=32, radius1=.17, radius2=.17, depth=.75, matrix=Matrix.Rotation(math.pi / 2, 4, 'X'))
mr = bpy.data.meshes.new("Roller"); bmr.to_mesh(mr); bmr.free(); orl = link(bpy.data.objects.new("Roller", mr)); mr.materials.append(RL); orl.parent = mow; orl.location = (-.45, 0, .17)
mow.rotation_euler = (0, 0, math.pi / 2)

# ---------- dunia + render ----------
w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bgn = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bgn.inputs["Color"].default_value = (.004, .007, .016, 1); bgn.inputs["Strength"].default_value = 1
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

# ---------- studi kamera ----------
cd = bpy.data.cameras.new("Cam"); cam = link(bpy.data.objects.new("Cam", cd)); sc.camera = cam; cd.clip_start = .01; cd.clip_end = 2000
CAMS = [   # satu sudut per scene (s03 = orbit barat -> timur, dua ujung dirender)
    ("s01-drone",     (-95, -20, 60), (-5, 0, 0), 30),        # hook: pita jelas, garis pandang bebas tiang lampu
    ("s02-tribun",    (-20, -58, 14), (-30, 0, 0), 24),       # salah kaprah: mata penonton
    ("s03a-barat",    (-95, -20, 60), (-5, 0, 0), 30),        # bukti: awal orbit
    ("s03b-timur",    (95, 20, 60), (5, 0, 0), 30),           # bukti: akhir orbit, warna tertukar
    ("s04-mesin",     (X[5] - 6, -10, 2.2), (X[5] + 2.5, -6, .4), 32),
    ("s05-makro",     (X0 - .9, -1.0, .22), (X0 + .2, .1, .02), 50),
    ("s06-atas",      (0, 0, 150), None, 34),                 # 18 pita + kotak penalti
    ("s07-offside",   (X[7], -45, 6), (X[7], 10, 0), 28),     # sepanjang batas pita = penggaris
    ("s08-diagonal",  (-60, -95, 95), (0, 0, 0), 30),         # tinggi, untuk pola diagonal (dilarang) di HTML
    ("s09-cta",       (0, -30, 1.5), (0, 40, 4), 18),         # setinggi rumput, lampu di atas
]
for name, loc, tgt, lens in CAMS:
    if ONLY and name not in ONLY and name[:2] not in ONLY: continue
    t = time.time(); cam.location = loc; cd.lens = lens
    if tgt is None: cam.rotation_euler = (0, 0, 0)
    else: aim(cam, tgt)
    r.filepath = os.path.join(OUT, name + ".jpg"); bpy.ops.render.render(write_still=True)
    print(f"{name} {time.time() - t:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
