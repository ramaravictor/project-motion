# Lorong stadion (ruang ganti -> lapangan), stilisasi realis untuk video persib-persebaya-lorong.
# Pakai: blender -b --factory-startup -P lorong-blender.py -- <out.glb>
# Satuan meter. Blender Z-up: x = lebar lorong, -y = arah lapangan. glTF Y-up: three (x, z, -y) -> lorong ke arah -z.
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
col = bpy.context.scene.collection
WD, HT, LN = 4.0, 3.2, 40.0

def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
def mat(name, hexc, rough=0.8, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*srgb(hexc), 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit:
        for key in ("Emission Color", "Emission"):
            if key in b.inputs: b.inputs[key].default_value = (*srgb(emit), 1); break
        b.inputs["Emission Strength"].default_value = strength
    return m
M = {k: mat(k, *v) for k, v in {
    "dinding": ("#8f959b", .85), "lantai": ("#454a52", .3, .15), "plafon": ("#272b31", .9),
    "lis_biru": ("#1450B4", .6), "lis_hijau": ("#1E7F4A", .6), "pintu": ("#2b3a52", .45, .35),
    "kusen": ("#c9ced4", .4, .6), "pipa": ("#6d737b", .4, .7), "neon": ("#ffffff", .3, 0, "#e6f3ff", 8.0),
    "neon_mati": ("#3a3d42", .5), "bangku": ("#b9884a", .7), "rangka": ("#2a2d33", .5, .5),
    "tanda": ("#0f6e3a", .5, 0, "#2bd46f", 3.0), "lapangan": ("#e9f6ff", 1, 0, "#f2fbff", 6.0),
    "rumput": ("#5fb24e", 1, 0, "#58b04a", 2.0)}.items()}

def obj(name, bm, mats):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def box(bm, cx, cy, cz, sx, sy, sz, mi=0):
    r = bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1)))
    for f in {f for v in r["verts"] for f in v.link_faces}: f.material_index = mi
def quad(bm, pts, mi=0):
    f = bm.faces.new([bm.verts.new(p) for p in pts]); f.material_index = mi

# cangkang lorong: lantai, plafon, dua dinding (dengan panel beton bersekat)
bm = bmesh.new()
quad(bm, [(-WD/2, 0, 0), (WD/2, 0, 0), (WD/2, -LN, 0), (-WD/2, -LN, 0)])
obj("lantai", bm, [M["lantai"]])
bm = bmesh.new()
quad(bm, [(-WD/2, 0, HT), (-WD/2, -LN, HT), (WD/2, -LN, HT), (WD/2, 0, HT)])
obj("plafon", bm, [M["plafon"]])
bm = bmesh.new()
for s in (-1, 1):
    x = s * WD / 2
    for i in range(20):                                   # panel 2 m dengan nat 2 cm
        y0, y1 = -i * 2 - .01, -(i + 1) * 2 + .01
        quad(bm, [(x, y0, .5), (x, y1, .5), (x, y1, HT), (x, y0, HT)] if s > 0 else [(x, y1, .5), (x, y0, .5), (x, y0, HT), (x, y1, HT)])
    for i in range(20): box(bm, x - s * .005, -i * 2, (HT + .5) / 2, .03, .03, HT - .5, 1)
obj("dinding", bm, [M["dinding"], M["rangka"]])
bm = bmesh.new()
for s, mi in ((-1, 0), (1, 1)):
    box(bm, s * (WD/2 - .02), -LN / 2, .25, .04, LN, .5, mi)
obj("lis_bawah", bm, [M["lis_biru"], M["lis_hijau"]])

# pintu ruang ganti + kusen + papan tanda
bm = bmesh.new()
DOORS = [(-1, -9), (1, -13), (-1, -20), (1, -26)]
for s, y in DOORS:
    x = s * (WD/2 - .05)
    box(bm, x, y, 1.1, .08, 1.2, 2.2, 0)
    box(bm, x - s * .02, y - .65, 1.15, .1, .1, 2.3, 1); box(bm, x - s * .02, y + .65, 1.15, .1, .1, 2.3, 1)
    box(bm, x - s * .02, y, 2.3, .1, 1.4, .1, 1)
    box(bm, x - s * .06, y - .45, 1.05, .04, .04, .22, 1)       # gagang
obj("pintu", bm, [M["pintu"], M["kusen"]])
bm = bmesh.new()
box(bm, 0, -3.5, HT - .35, .9, .05, .25)                         # tanda keluar hijau
obj("tanda_keluar", bm, [M["tanda"]])

# neon di plafon (satu mati: indeks 2)
bm = bmesh.new()
NEON = []
for i in range(9):
    y = -2 - i * 4.2
    box(bm, 0, y, HT - .03, .22, 1.7, .05, 1)
    box(bm, 0, y, HT - .07, .12, 1.6, .05, 2 if i == 2 else 0)
    if i != 2: NEON.append(round(-y, 2))
obj("neon", bm, [M["neon"], M["rangka"], M["neon_mati"]])

# pipa & kabel di plafon, bangku di sisi lorong
bm = bmesh.new()
for x, r in ((-1.3, .07), (-1.1, .045), (1.35, .06)):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=r, radius2=r, depth=LN,
                          matrix=Matrix.Translation((x, -LN / 2, HT - .2)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
obj("pipa", bm, [M["pipa"]])
bm = bmesh.new()
for s, y in ((1, -6), (-1, -16), (1, -21)):
    x = s * (WD/2 - .25)
    box(bm, x, y, .45, .4, 2.2, .06, 0)
    for k in (-.9, .9): box(bm, x, y + k, .22, .36, .05, .44, 1)
obj("bangku", bm, [M["bangku"], M["rangka"]])

# ujung lorong: bukaan terang ke lapangan
bm = bmesh.new()
quad(bm, [(-WD/2, -LN, 0), (WD/2, -LN, 0), (WD/2, -LN, HT), (-WD/2, -LN, HT)], 0)
quad(bm, [(-WD/2, -LN + .01, 0), (WD/2, -LN + .01, 0), (WD/2, -LN + .01, .9), (-WD/2, -LN + .01, .9)], 1)
obj("ujung", bm, [M["lapangan"], M["rumput"]])

# figur pemain (realis sederhana: kapsul) -> diwarnai ulang di Three.js lewat nama material
def figure(name, jersey):
    jm = mat("jersey_" + name, jersey, .75); skin = mat("kulit_" + name, "#6b4630", .6); dark = mat("celana_" + name, "#16171b", .8)
    bm = bmesh.new()
    def caps(c, rx, ry, rz, mi):
        r = bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=12, radius=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((rx, ry, rz, 1)))
        for f in {f for v in r["verts"] for f in v.link_faces}: f.material_index = mi
    caps((0, 0, 1.32), .24, .15, .36, 0)                     # torso
    caps((0, 0, 1.03), .21, .14, .16, 1 + 1)                # celana atas
    caps((0, 0, 1.78), .12, .13, .14, 1)                    # kepala
    caps((0, 0, 1.62), .06, .06, .07, 1)                    # leher
    for s in (-1, 1):
        caps((s * .1, 0, .55), .085, .09, .42, 1 + 1)        # kaki
        caps((s * .1, .04, .08), .07, .14, .06, 2)           # sepatu
        caps((s * .31, 0, 1.3), .07, .07, .3, 0)             # lengan atas
        caps((s * .34, .02, .92), .055, .055, .2, 1)         # lengan bawah
    return obj("figur_" + name, bm, [jm, skin, dark])
f1 = figure("persib", "#eef0f2"); f1.location = (-.35, -11, 0)
f2 = figure("persebaya", "#1E7F4A"); f2.location = (-.1, -12.6, 0)

for o in col.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_apply=True, export_yup=True)
print("NEON_Z", NEON)
