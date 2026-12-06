# Arsitektur Stadion Gelora Sriwijaya Jakabaring (stilisasi dari foto udara referensi user).
# Kursi & penonton TIDAK di sini; dibuat di Three.js (InstancedMesh) supaya warnanya bisa berganti per scene.
# Pakai: blender -b --factory-startup -P jakabaring-blender.py -- <out.glb>
# Satuan meter. Blender Z-up: x = sumbu panjang, y = sumbu pendek. glTF diekspor Y-up: three (x, z, -y).
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index("--") + 1]
tau = math.tau
bpy.ops.wm.read_factory_settings(use_empty=True)
col = bpy.context.scene.collection

# ---- parameter mangkuk (WAJIB sama dengan BOWL di index.html) ----
ROWS, RX0, RY0, STEP, RISE, GAP_ROW, GAP_H, SEG = 40, 74.0, 54.0, 0.85, 0.42, 22, 2.5, 160
def row_z(k): return 1.0 + k * RISE + (GAP_H if k > GAP_ROW else 0)
OUTX, OUTY = RX0 + ROWS * STEP, RY0 + ROWS * STEP
TOPZ = row_z(ROWS) + 1.2

def mat(name, rgb, rough=0.8, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        for key in ("Emission Color", "Emission"):
            if key in b.inputs: b.inputs[key].default_value = (*emit, 1); break
        b.inputs["Emission Strength"].default_value = strength
    return m
def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

M = {
    "conc": mat("beton", srgb("#8f8c87"), 0.9),
    "concD": mat("beton_gelap", srgb("#4d4d52"), 0.9),
    "band": mat("pita_kuning", srgb("#d8b85a"), 0.7),
    "sail": mat("atap_layar", srgb("#f1f3f5"), 0.35),
    "steel": mat("baja", srgb("#cfd5dc"), 0.35, 0.6),
    "red": mat("merah", srgb("#c4202b"), 0.7),
    "white": mat("putih", srgb("#f3efe8"), 0.7),
    "track": mat("lintasan", srgb("#9b3a2a"), 1.0),
    "lamp": mat("lampu", srgb("#ffffff"), 0.3, 0, srgb("#fff6dc"), 12.0),
    "road": mat("jalan", srgb("#1f2126"), 0.95),
    "plaza": mat("plaza", srgb("#b8823a"), 0.9),
}

def new_obj(name, bm, mats):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); return ob

def ell(a, rx, ry, z): return Vector((math.cos(a) * rx, math.sin(a) * ry, z))

# ---- mangkuk tribun berundak ----
bm = bmesh.new()
prev = None
for k in range(ROWS + 1):
    rx, ry, z = RX0 + k * STEP, RY0 + k * STEP, row_z(k)
    lo = [bm.verts.new(ell(i / SEG * tau, rx, ry, z - (RISE if k else 1.0))) for i in range(SEG)]
    hi = [bm.verts.new(ell(i / SEG * tau, rx, ry, z)) for i in range(SEG)]
    out = [bm.verts.new(ell(i / SEG * tau, rx + STEP, ry + STEP, z)) for i in range(SEG)]
    for i in range(SEG):
        j = (i + 1) % SEG
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))          # tegak (riser)
        if k < ROWS: bm.faces.new((hi[i], hi[j], out[j], out[i]))  # pijakan (tread)
    if prev:
        for i in range(SEG):
            j = (i + 1) % SEG
            bm.faces.new((prev[i], prev[j], lo[j], lo[i]))
    prev = out
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bowl = new_obj("tribun", bm, [M["conc"]])

# pita kuning pemisah tingkat bawah/atas
bm = bmesh.new()
rk = GAP_ROW + 1
a_ = [bm.verts.new(ell(i / SEG * tau, RX0 + rk * STEP - 0.05, RY0 + rk * STEP - 0.05, row_z(GAP_ROW))) for i in range(SEG)]
b_ = [bm.verts.new(ell(i / SEG * tau, RX0 + rk * STEP - 0.05, RY0 + rk * STEP - 0.05, row_z(GAP_ROW) + GAP_H)) for i in range(SEG)]
for i in range(SEG): j = (i + 1) % SEG; bm.faces.new((a_[i], a_[j], b_[j], b_[i]))
new_obj("pita", bm, [M["band"]])

# ---- fasad luar: lantai concourse terbuka ----
bm = bmesh.new()
def ring_wall(rx, ry, z0, z1):
    A = [bm.verts.new(ell(i / SEG * tau, rx, ry, z0)) for i in range(SEG)]
    B = [bm.verts.new(ell(i / SEG * tau, rx, ry, z1)) for i in range(SEG)]
    for i in range(SEG): j = (i + 1) % SEG; bm.faces.new((A[i], A[j], B[j], B[i]))
def ring_slab(r0x, r0y, r1x, r1y, z):
    A = [bm.verts.new(ell(i / SEG * tau, r0x, r0y, z)) for i in range(SEG)]
    B = [bm.verts.new(ell(i / SEG * tau, r1x, r1y, z)) for i in range(SEG)]
    for i in range(SEG): j = (i + 1) % SEG; bm.faces.new((A[i], A[j], B[j], B[i]))
ring_wall(OUTX - 2, OUTY - 2, 0, TOPZ)                     # dinding belakang (gelap)
for z in (0.1, 5.5, 11.0, 16.5, TOPZ):
    ring_slab(OUTX - 2, OUTY - 2, OUTX + 6, OUTY + 6, z)     # pelat lantai
new_obj("fasad", bm, [M["concD"]])
bm = bmesh.new()
for z in (5.5, 11.0, 16.5, TOPZ):
    ring_wall(OUTX + 6, OUTY + 6, z - 0.9, z)              # tepi pelat terang
new_obj("fasad_tepi", bm, [M["conc"]])

# ---- lintasan, jalan lingkar, plaza ----
def flat_ring(name, r0x, r0y, r1x, r1y, z, m):
    global bm
    bm = bmesh.new(); ring_slab(r0x, r0y, r1x, r1y, z); return new_obj(name, bm, [m])
bm = bmesh.new()
c = bm.verts.new((0, 0, 0.02)); vs = [bm.verts.new(ell(i / SEG * tau, 72, 52, 0.02)) for i in range(SEG)]
for i in range(SEG): bm.faces.new((c, vs[i], vs[(i + 1) % SEG]))
new_obj("lintasan", bm, [M["track"]])
flat_ring("jalan_lingkar", OUTX + 14, OUTY + 14, OUTX + 26, OUTY + 26, 0.03, M["road"])
bm = bmesh.new()
for i in range(10):
    for j in range(6):
        x0, y0 = OUTX + 30 + i * 6, -OUTY - 10 - j * 6
        q = [bm.verts.new((x0, y0, .04)), bm.verts.new((x0 + 5.6, y0, .04)), bm.verts.new((x0 + 5.6, y0 - 5.6, .04)), bm.verts.new((x0, y0 - 5.6, .04))]
        f = bm.faces.new(q); f.material_index = (i + j) % 2
new_obj("plaza", bm, [M["plaza"], M["red"]])

# ---- tabung (silinder antar dua titik) ----
def tube_into(bm, a, b, r, seg=8):
    d = b - a; L = d.length
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    mtx = Matrix.Translation(a + d * 0.5) @ rot
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=L, matrix=mtx)

# ---- atap layar putih besar (barat, sudut sekitar pi) ----
bm = bmesh.new()
SU, SV = 64, 14
grid = []
for u in range(SU + 1):
    a = math.pi + (u / SU - 0.5) * 2.3
    lift = math.sin(u / SU * math.pi)
    rowv = []
    for v in range(SV + 1):
        f = v / SV; r = 1.04 - f * 0.30
        z = TOPZ + 4 + lift * 9 * (1 - f * 0.4) + f * 3.0 - f * f * 2.0
        rowv.append(bm.verts.new(ell(a, OUTX * r, OUTY * r, z)))
    grid.append(rowv)
for u in range(SU):
    for v in range(SV):
        bm.faces.new((grid[u][v], grid[u + 1][v], grid[u + 1][v + 1], grid[u][v + 1]))
sail = new_obj("atap_layar", bm, [M["sail"]])
sm = sail.modifiers.new("tebal", "SOLIDIFY"); sm.thickness = 0.5
# rusuk penopang di bawah layar
bm = bmesh.new()
for u in range(0, SU + 1, 4):
    a = math.pi + (u / SU - 0.5) * 2.3; lift = math.sin(u / SU * math.pi)
    tube_into(bm, ell(a, OUTX * 1.04, OUTY * 1.04, 0), ell(a, OUTX * 1.04, OUTY * 1.04, TOPZ + 4 + lift * 9), 0.7)
new_obj("rusuk_layar", bm, [M["steel"]])

# ---- kanopi rangka lengkung (timur, sudut sekitar 0) ----
bm = bmesh.new()
N = 30
pts = []
for i in range(N + 1):
    a = (i / N - 0.5) * 1.9
    base = ell(a, OUTX + 1, OUTY + 1, TOPZ)
    arch = ell(a, OUTX * 0.93, OUTY * 0.93, TOPZ + 12)
    tip = ell(a, OUTX * 0.80, OUTY * 0.80, TOPZ + 7)
    tube_into(bm, base, arch, 0.45); tube_into(bm, arch, tip, 0.4); tube_into(bm, base, tip, 0.3)
    pts.append((base, arch, tip))
for i in range(N):
    for idx, r in ((1, 0.35), (2, 0.3), (0, 0.3)):
        tube_into(bm, pts[i][idx], pts[i + 1][idx], r)
    tube_into(bm, pts[i][0], pts[i + 1][1], 0.22)
new_obj("kanopi_rangka", bm, [M["steel"]])
# panel atap tipis di rangka
bm = bmesh.new()
for i in range(N):
    q = [bm.verts.new(pts[i][1]), bm.verts.new(pts[i + 1][1]), bm.verts.new(pts[i + 1][2]), bm.verts.new(pts[i][2])]
    bm.faces.new(q)
new_obj("panel_kanopi", bm, [M["sail"]])

# ---- menara tangga kotak-kotak merah-putih (fasad barat) ----
bm = bmesh.new()
TS, TR = 12, 14
H = TOPZ + 5
for t in range(9):
    a = math.pi + (t / 8 - 0.5) * 2.0
    cx, cy = math.cos(a) * (OUTX + 10), math.sin(a) * (OUTY + 10)
    ring = []
    for j in range(TR + 1):
        ring.append([bm.verts.new((cx + math.cos(i / TS * tau) * 3.4, cy + math.sin(i / TS * tau) * 3.4, j / TR * H)) for i in range(TS)])
    for j in range(TR):
        for i in range(TS):
            k2 = (i + 1) % TS
            f = bm.faces.new((ring[j][i], ring[j][k2], ring[j + 1][k2], ring[j + 1][i]))
            f.material_index = (i + j) % 2
    cap = bm.faces.new(ring[TR]); cap.material_index = 1
new_obj("menara", bm, [M["red"], M["white"]])

# ---- 4 tiang lampu sorot ----
bm = bmesh.new(); bl = bmesh.new()
MAST = []
for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
    x, y = sx * (OUTX + 12), sy * (OUTY + 4)
    top = Vector((x, y, 58))
    tube_into(bm, Vector((x, y, 0)), top, 1.1)
    # rangka kepala lampu menghadap lapangan
    d = Vector((-x, -y, 0)).normalized(); side = Vector((-d.y, d.x, 0))
    for r in range(3):
        for c2 in range(5):
            p = top + side * (c2 - 2) * 2.4 + Vector((0, 0, 2 + r * 2.2)) + d * 0.8
            bmesh.ops.create_cube(bl, size=1.9, matrix=Matrix.Translation(p))
    MAST.append([round(v, 2) for v in (x, y, 62)])
new_obj("tiang_lampu", bm, [M["steel"]])
new_obj("kepala_lampu", bl, [M["lamp"]])

# ---- papan skor (layar diisi di Three.js, ini rangkanya) ----
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, -(OUTY - 3), TOPZ - 1)) @ Matrix.Diagonal((22, 1.2, 8, 1)))
new_obj("rangka_skor", bm, [M["concD"]])

for ob in col.objects: ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_apply=True, export_yup=True)
print("BOWL", dict(ROWS=ROWS, RX0=RX0, RY0=RY0, STEP=STEP, RISE=RISE, GAP_ROW=GAP_ROW, GAP_H=GAP_H, TOPZ=round(TOPZ, 2), OUTX=OUTX, OUTY=OUTY))
print("MAST", MAST)
