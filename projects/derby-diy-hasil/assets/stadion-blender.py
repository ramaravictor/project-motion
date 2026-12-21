# Stadion stilisasi (gaya SSA Bantul) untuk video derby-diy-islah: lapangan, lintasan merah,
# tribun utama beratap dengan kursi biru-putih (sisi PSIM) dan tribun seberang (sisi PSS), lampu sorot.
# Pakai: blender -b --factory-startup -P stadion-blender.py -- <out.glb>
# Blender Z-up; glTF Y-up. Lapangan 105 x 68 di pusat. Tribun utama di +Y (three: z = -Y).
import bpy, bmesh, math, sys
from mathutils import Matrix

OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
col = bpy.context.scene.collection

def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
def mat(name, hexc, rough=0.8, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*srgb(hexc), 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m
M = {k: mat(k, *v) for k, v in {
    "lintasan": ("#a8432f", .9), "beton": ("#b9b4aa", .9), "beton_gelap": ("#6f6c66", .9),
    "kursi_biru": ("#1b4fb0", .55), "kursi_putih": ("#e9edf2", .55), "kursi_hijau": ("#1d7a45", .55),
    "atap": ("#2b2f36", .5, .4), "rangka": ("#8a9099", .4, .7), "pagar": ("#d8dde3", .4, .5),
    "papan": ("#20242b", .5), "tiang": ("#9aa1aa", .35, .8)}.items()}

def obj(name, bm, mats):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def box(bm, cx, cy, cz, sx, sy, sz, mi=0):
    r = bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1)))
    for f in {f for v in r["verts"] for f in v.link_faces}: f.material_index = mi

# lintasan merah di sekeliling lapangan (lapangan rumput digambar di Three.js)
bm = bmesh.new(); box(bm, 0, 0, -.06, 130, 92, .1, 0); obj("lintasan", bm, [M["lintasan"]])

# tribun bertingkat: rows anak tangga, kursi berpola chevron
def tribun(name, y0, sgn, length, rows, seatA, seatB, chevron):
    bm = bmesh.new()
    for r in range(rows):
        y = y0 + sgn * (r * .85); z = 1.2 + r * .45
        box(bm, 0, y + sgn * .42, z / 2, length, .85, z, 0)          # anak tangga beton
        n = int(length / .6)
        for k in range(n):
            x = -length / 2 + .3 + k * .6
            band = (abs(x) * .18 + r) % 6 < 3 if chevron else (r // 4) % 2 == 0
            box(bm, x, y + sgn * .25, z + .22, .46, .4, .36, 1 if band else 2)
    box(bm, 0, y0 - sgn * .2, 1.1, length, .12, 1.2, 3)                # pagar depan
    return obj(name, bm, [M["beton"], seatA, seatB, M["pagar"]])
ROWS = 26
tribun("tribun_utama", 50, 1, 110, ROWS, M["kursi_biru"], M["kursi_putih"], True)
tribun("tribun_seberang", -50, -1, 110, ROWS, M["kursi_hijau"], M["kursi_putih"], False)

# atap kantilever tribun utama + rangka + dinding belakang
bm = bmesh.new()
top = 50 + ROWS * .85; zt = 1.2 + ROWS * .45
box(bm, 0, top + 1, zt / 2 + 3, 112, 1.2, zt + 6, 1)                      # dinding belakang
box(bm, 0, top - 9, zt + 7.5, 116, 22, .5, 0)                             # atap
for k in range(-5, 6):
    box(bm, k * 11, top - 9, zt + 6.9, .5, 22, .7, 2)                     # balok atap
obj("atap_utama", bm, [M["atap"], M["beton_gelap"], M["rangka"]])
# papan nama di fasia atap (teks dipasang di Three.js)
bm = bmesh.new(); box(bm, 0, top - 20.2, zt + 6.2, 60, .3, 2.4, 0); obj("papan_nama", bm, [M["papan"]])

# tiang lampu sorot di empat sudut
bm = bmesh.new()
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * 66, sy * 58
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=.7, radius2=.35, depth=40,
                              matrix=Matrix.Translation((x, y, 20)))
        box(bm, x, y, 41, 7, .6, 4, 0)
obj("tiang_lampu", bm, [M["tiang"]])

for o in col.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_apply=True, export_yup=True)
print("ATAP_Z", zt + 7.5, "TOP_Y", top)
