# Diorama Stadion Segiri Samarinda + Sungai Mahakam (stilisasi dari foto udara Commons segiri-luar.jpg, bukan replika).
# Tribun utama (+Y) beratap biru melengkung bersirip, tribun seberang (-Y) berkanopi merah, ujung lengkung terbuka beton,
# lintasan terakota, lorong pemain di sisi -Y, layar raksasa di ujung +X, kota padat, Sungai Mahakam di -Y,
# Islamic Center (stilisasi) di tepi sungai, jembatan lengkung, pesut low-poly. Blender Z-up.
# Pakai: blender -b --factory-startup -P segiri.py -- <out.jpg> <persen> <kamera> <siang|senja|fajar|malam|padam> [crowd]
import bpy, bmesh, math, sys, os, time
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

T0 = time.time()
ARG = sys.argv[sys.argv.index("--") + 1:]
OUT, PCT, CAM, MOOD = ARG[0], int(ARG[1]), ARG[2], ARG[3]
CROWD = len(ARG) > 4 and ARG[4] == "crowd"
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
rad = math.radians
NIGHT = MOOD in ("malam", "padam")

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1296, 2304, PCT
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
for k, v in (("taa_render_samples", 64), ("use_gtao", True), ("use_shadows", True)):
    try: setattr(sc.eevee, k, v)
    except Exception as e: print("eevee", k, e)
try: sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
except Exception as e: print("look", e)

def hsh(i, s=0.0):
    v = math.sin(i * 12.9898 + s * 78.233) * 43758.5453
    return v - math.floor(v)
def srgb(hx):
    hx = hx.lstrip("#"); c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
def mat(name, hx, rough=.75, metal=0., em=None, es=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*srgb(hx), 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if em:
        b.inputs["Emission Color"].default_value = (*srgb(em), 1); b.inputs["Emission Strength"].default_value = es
    return m
LIT = MOOD == "malam"
M = {"tanah": mat("tanah", "#6f7a5a", .95), "aspal": mat("aspal", "#3a3b3e", .9), "air": mat("air", "#4b5e58", .07),
     "lap1": mat("lap1", "#3f8f35", .9), "lap2": mat("lap2", "#4a9c3e", .9), "garis": mat("garis", "#f2f2ec", .6),
     "lintasan": mat("lintasan", "#a8553c", .9), "beton": mat("beton", "#b4b0a8", .9), "beton_g": mat("beton_g", "#686560", .9),
     "navy": mat("navy", "#1d2a4a", .55), "oranye": mat("oranye", "#e5761c", .5), "hitam": mat("hitam", "#18181b", .55),
     "abu": mat("abu", "#8d8f94", .6), "merah": mat("merah", "#b52a20", .5), "putih": mat("putih", "#e8e6e0", .6),
     "atap_b": mat("atap_b", "#7fb2d8", .4, .35), "sirip": mat("sirip", "#4d7ea8", .45, .4), "besi": mat("besi", "#eef0f2", .35, .6),
     "lampu": mat("lampu", "#fff4d6", .3, em="#fff1cc", es=80.0 if LIT else (6.0 if MOOD == "padam" else 2.0)),
     "rumah1": mat("rumah1", "#d9d4ca", .8), "rumah2": mat("rumah2", "#b8523a", .8), "rumah3": mat("rumah3", "#5d7f9e", .8),
     "rumah4": mat("rumah4", "#8e9196", .8), "jendela": mat("jendela", "#ffd48a", .5, em="#ffc46a", es=0.0 if MOOD == "siang" else 8.0),
     "masjid": mat("masjid", "#d8c7a0", .6), "kubah": mat("kubah", "#c9a24a", .35, .5), "pesut": mat("pesut", "#8a96a3", .35),
     "layar": mat("layar", "#0b1520", .3, em="#0e2238", es=3.0 if NIGHT else 1.0), "kulit": mat("kulit", "#6a4630", .7),
     "jembatan": mat("jembatan", "#c8323a", .45, .3, em="#ff5a3a", es=4.0 if NIGHT else 0.0)}

def link(name, bm, mats):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def tag(r, mi):
    for f in {f for v in r["verts"] for f in v.link_faces}: f.material_index = mi
def box(bm, c, s, mi=0, rz=0., rx=0.):
    tag(bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(rx, 4, "X") @ Matrix.Diagonal((*s, 1))), mi)
def cyl(bm, c, r, h, mi=0, r2=None, seg=12):
    tag(bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h, matrix=Matrix.Translation(c)), mi)
def ball(bm, c, s, mi=0, rot=Matrix.Identity(4)):
    tag(bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=1, matrix=Matrix.Translation(c) @ rot @ Matrix.Diagonal((*s, 1))), mi)

# ---------- daratan, sungai, kota ----------
RIV0, RIV1 = -250.0, -780.0          # tepi utara / selatan Sungai Mahakam
bm = bmesh.new()
box(bm, (0, (RIV0 + 1600) / 2, 0.3), (4000, 1600 - RIV0, 1.0))
box(bm, (0, (RIV1 - 2200) / 2, 0.3), (4000, 2200 + RIV1, 1.0))
link("darat", bm, [M["tanah"]])
bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, -.6)); bpy.context.object.data.materials.append(M["air"])
bm = bmesh.new(); box(bm, (0, RIV0 + 14, .85), (4000, 10, .1)); box(bm, (-150, 0, .85), (10, 500, .1)); box(bm, (150, 0, .85), (10, 500, .1))
link("jalan", bm, [M["aspal"]])

ISL = (-190.0, RIV0 + 60)            # Islamic Center (stilisasi)
BRX = 230.0                          # jembatan
bm = bmesh.new(); bw = bmesh.new(); k = 0
for gx in range(-1100, 1101, 15):
    for gy in list(range(int(RIV0) + 30, 1000, 15)) + list(range(int(RIV1) - 40, -1500, -18)):
        k += 1
        x, y = gx + (hsh(k, 1) - .5) * 7, gy + (hsh(k, 2) - .5) * 7
        if abs(x) < 135 and -105 < y < 110: continue
        if math.hypot(x - ISL[0], y - ISL[1]) < 95 or abs(x - BRX) < 30 or abs(x - 150) < 9 or abs(x + 150) < 9 or abs(y - RIV0 - 14) < 8: continue
        far = math.hypot(x, y) / 1000
        if hsh(k, 3) < .35 + .25 * far: continue
        w, d = 7 + hsh(k, 4) * 6, 7 + hsh(k, 5) * 5
        hh = 4 + hsh(k, 6) * 8 + (28 * hsh(k, 10) if hsh(k, 11) < .05 else 0)
        box(bm, (x, y, hh / 2), (w, d, hh), int(hsh(k, 7) * 4), hsh(k, 8) * .4)
        if hsh(k, 9) < .45: box(bw, (x, y - d / 2 - .05, hh * .6), (w * .5, .2, 1.1))
link("kota", bm, [M["rumah1"], M["rumah2"], M["rumah3"], M["rumah4"]]); link("jendela", bw, [M["jendela"]])

bm = bmesh.new(); ix, iy = ISL
box(bm, (ix, iy, 9), (70, 46, 18), 0)
cyl(bm, (ix, iy, 18 + 9), 17, 18, 0, seg=16); ball(bm, (ix, iy, 36), (17, 17, 15), 1)
for dx, dy, h in ((-38, -26, 66), (38, -26, 66), (-38, 26, 66), (38, 26, 66), (0, -46, 96)):
    cyl(bm, (ix + dx, iy + dy, h / 2), 2.4, h, 0, seg=10); cyl(bm, (ix + dx, iy + dy, h + 4), 2.6, 8, 1, r2=.2, seg=10)
for dx in (-20, 20): ball(bm, (ix + dx, iy - 12, 20), (7, 7, 6), 1)
link("islamic", bm, [M["masjid"], M["kubah"]])

bm = bmesh.new(); L = RIV0 - RIV1 + 60; yc = (RIV0 + RIV1) / 2
box(bm, (BRX, yc, 12), (18, L, 1.6), 0)
for i in range(61):
    y = RIV1 - 30 + L * i / 60; u = (y - yc) / (L / 2)
    z = 12 + 58 * max(0, 1 - u * u)
    for sx in (-1, 1): box(bm, (BRX + sx * 8.5, y, z), (1.4, L / 60 * 1.05, 2.4), 0)
    if i % 3 == 0 and z > 14:
        for sx in (-1, 1): box(bm, (BRX + sx * 8.5, y, (z + 12) / 2), (.4, .4, z - 12), 1)
for i in range(1, 6): box(bm, (BRX, yc + (i - 3) * 30, 70 - abs(i - 3) * 6), (17, 1, 1), 0)
link("jembatan", bm, [M["jembatan"], M["besi"]])

bm = bmesh.new()
for k in range(22):
    x = (hsh(k, 21) - .5) * 1600; y = RIV1 + 40 + hsh(k, 22) * (RIV0 - RIV1 - 80)
    big = hsh(k, 23) < .3
    box(bm, (x, y, .4), ((40 if big else 12) + hsh(k, 24) * 6, 4 if not big else 14, 1.6 if not big else 2.2), 0 if big else 1, hsh(k, 25) * .3)
link("kapal", bm, [M["hitam"], M["putih"]])

# pesut low-poly (dibuat sendiri), melompat di dekat kamera fajar
bm = bmesh.new(); px, py = 60.0, -440.0
# badan = rantai elipsoid menyamping (sumbu X) di sepanjang busur lompatan; kepala bulat tanpa paruh (ciri pesut)
N = 11
for q in range(N):
    u = q / (N - 1)                       # 0 = kepala, 1 = pangkal ekor
    x = px - 5 + 10 * u; z = 1.2 + 3.4 * math.sin(math.pi * (0.15 + 0.7 * u))
    r = 1.25 * (1 - 0.72 * u ** 1.6) * (0.85 + 0.15 * math.sin(math.pi * min(1, u * 3)))
    ang = math.atan2(3.4 * math.pi * 0.7 * math.cos(math.pi * (0.15 + 0.7 * u)), 10)
    ball(bm, (x, py, z), (r * 1.5, r * .9, r), 0, Matrix.Rotation(-ang, 4, "Y"))
box(bm, (px - 1.4, py - .9, 3.6), (1.4, .2, .5), 0, rad(25), rad(-35))
box(bm, (px - 1.4, py + .9, 3.6), (1.4, .2, .5), 0, rad(-25), rad(35))
box(bm, (px + .8, py, 5.0), (1.0, .2, .6), 0)
box(bm, (px + 5.6, py, 1.0), (.9, 3.0, .2), 0, 0, 0)
link("pesut", bm, [M["pesut"]])
bm = bmesh.new()
for q in range(24):
    a = q / 24 * math.tau; box(bm, (px + 5 * math.cos(a), py - 3 + 5 * math.sin(a), -.45), (1.6, .5, .15), 0, a + math.pi / 2)
link("cipratan", bm, [M["putih"]])

# ---------- stadion oval ----------
A = 40.0
def oval(r, n=40):
    pts = [(A + r * math.cos(a), r * math.sin(a)) for a in (rad(-90 + 180 * i / n) for i in range(n + 1))]
    pts += [(-A + r * math.cos(a), r * math.sin(a)) for a in (rad(90 + 180 * i / n) for i in range(n + 1))]
    return pts
def ring(name, r0, r1, z, m):
    bm = bmesh.new(); a, b = oval(r0), oval(r1)
    va = [bm.verts.new((x, y, z)) for x, y in a]; vb = [bm.verts.new((x, y, z)) for x, y in b]
    for i in range(len(va)):
        j = (i + 1) % len(va); bm.faces.new((va[i], va[j], vb[j], vb[i]))
    return link(name, bm, [m])
bm = bmesh.new(); box(bm, (0, 0, .5), (250, 200, 1.2)); link("pelataran", bm, [M["beton_g"]])
ring("lintasan", 30, 44, 1.16, M["lintasan"])
bm = bmesh.new(); box(bm, (0, 0, 1.15), (86, 58, .02)); link("dalam", bm, [M["lap2"]])
bm = bmesh.new()
for i in range(14): box(bm, (-52.5 + 7.5 * (i + .5), 0, 1.20), (7.5, 68, .06), i % 2)
link("lapangan", bm, [M["lap1"], M["lap2"]])
bm = bmesh.new(); w = .15; zl = 1.24
for c, s in (((0, 34), (105, w)), ((0, -34), (105, w)), ((52.5, 0), (w, 68)), ((-52.5, 0), (w, 68)), ((0, 0), (w, 68)),
             ((-36, 0), (w, 40.3)), ((36, 0), (w, 40.3)), ((-44.25, 20.15), (16.5, w)), ((-44.25, -20.15), (16.5, w)),
             ((44.25, 20.15), (16.5, w)), ((44.25, -20.15), (16.5, w))):
    box(bm, (c[0], c[1], zl), (*s, .02))
for q in range(48):
    a = q / 48 * math.tau; box(bm, (9.15 * math.cos(a), 9.15 * math.sin(a), zl), (1.25, w, .02), 0, a + math.pi / 2)
for sx in (-1, 1):
    for yy in (-3.66, 3.66): box(bm, (sx * 52.6, yy, 2.45), (.12, .12, 2.44))
    box(bm, (sx * 52.6, 0, 3.67), (.12, 7.44, .12))
link("garis", bm, [M["garis"]])

SEATS = []; GAP = 3.6                 # GAP = setengah lebar lorong pemain di tribun -Y
def stand_straight(bm, side, rows, cols):
    for r in range(rows):
        rb = 46 + r * 1.6; z = 1.4 + r * .85; y = side * rb
        segs = [(-A - 1, A + 1)] if side > 0 else [(-A - 1, -GAP), (GAP, A + 1)]
        for a0, a1 in segs: box(bm, ((a0 + a1) / 2, y, z / 2 + .4), (a1 - a0, 1.6, z), 0)
        for s in range(int((2 * A) // 3)):
            x = -A + 1.5 + s * 3
            if side < 0 and abs(x) < GAP + 1: continue
            SEATS.append((x, y - side * .3, z + .9, 0.))
            box(bm, (x, y - side * .3, z + .45), (2.6, .7, .9), cols[(s // 5 + r) % len(cols)])
def stand_arc(bm, sx, rows, cols):
    for r in range(rows):
        rb = 46 + r * 1.6; z = 1.4 + r * .75; n = int(math.pi * rb / 3)
        for s in range(n):
            a = rad(-90 + 180 * (s + .5) / n) if sx > 0 else rad(90 + 180 * (s + .5) / n)
            cx, cy = sx * A + rb * math.cos(a), rb * math.sin(a)
            box(bm, (cx, cy, z / 2 + .4), (1.6, math.pi * rb / n * 1.05, z), 0, a)
            qx, qy = cx - .3 * math.cos(a), cy - .3 * math.sin(a); SEATS.append((qx, qy, z + .9, a))
            box(bm, (qx, qy, z + .45), (.7, 2.6, .9), cols[(s // 6 + r) % len(cols)], a)
bm = bmesh.new()
stand_straight(bm, 1, 18, [1, 1, 2]); stand_straight(bm, -1, 12, [2, 3, 2])
stand_arc(bm, 1, 10, [0, 4]); stand_arc(bm, -1, 10, [4, 0])
link("tribun", bm, [M["beton"], M["navy"], M["oranye"], M["hitam"], M["abu"]])

# lorong pemain (one-point) di bawah tribun -Y
bm = bmesh.new()
for sx in (-1, 1): box(bm, (sx * (GAP + .3), -56, 2.2), (.6, 22, 4.4), 0)
box(bm, (0, -56, 4.6), (2 * GAP + 1.2, 22, .5), 0); box(bm, (0, -56, .95), (2 * GAP, 22, .1), 1)
link("lorong", bm, [M["beton_g"], M["hitam"]])
bl = bmesh.new()
for i in range(5): box(bl, (0, -64 + i * 4, 4.3), (2.6, .3, .08))
link("lorong_lampu", bl, [M["lampu"]])

# atap biru melengkung bersirip (tribun utama +Y)
bm = bmesh.new(); rb1 = 46 + 18 * 1.6; Lr = 2 * A + 24
for i in range(44):
    x = -Lr / 2 + Lr * (i + .5) / 44; zc = 23 + 4 * math.cos(math.pi * x / Lr)
    for j in range(6):
        yy = rb1 + 2 - j * 5.2; zz = zc + 2.2 * math.sin(math.pi * j / 5)
        box(bm, (x, yy, zz), (Lr / 44 * 1.02, 5.4, .4), 0, 0, rad(-6))
for x in range(-int(Lr / 2) + 4, int(Lr / 2), 6):
    zc = 23 + 4 * math.cos(math.pi * x / Lr)
    box(bm, (x, rb1 - 11, zc + 1.4), (.7, 30, .9), 1, 0, rad(-6))
    box(bm, (x, rb1 + 2, zc / 2), (.9, .9, zc), 2)
link("atap_utama", bm, [M["atap_b"], M["sirip"], M["besi"]])
# kanopi merah tribun -Y
bm = bmesh.new(); rb2 = 46 + 12 * 1.6
box(bm, (0, -(rb2 - 5), 16), (2 * A + 8, 14, .5), 0, 0, rad(5))
for x in (-44, -33, -22, -11, 11, 22, 33, 44): box(bm, (x, -(rb2 + 1), 8), (.8, .8, 16), 1)
link("kanopi", bm, [M["merah"], M["besi"]])

# layar raksasa di ujung +X
bm = bmesh.new(); SX = A + 66
box(bm, (SX + .8, 0, 17), (1.0, 34, 18), 1); box(bm, (SX + 1.4, 0, 4), (1.0, 3, 8), 1)
link("rangka_layar", bm, [M["layar"], M["hitam"]])
bm = bmesh.new(); box(bm, (SX, 0, 17), (.2, 32, 16), 0); link("layar", bm, [M["layar"]])

# menara lampu
bm = bmesh.new(); bl = bmesh.new()
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * 92, sy * 68
        cyl(bm, (x, y, 22), .9, 44, 0, r2=.6, seg=8)
        a = math.atan2(y, x) + math.pi / 2
        box(bm, (x, y, 45.5), (9, 1.2, 5), 0, a); box(bl, (x - .7 * sx, y - .7 * sy, 45.5), (8, .3, 4.2), 0, a)
link("menara", bm, [M["besi"]]); link("lampu", bl, [M["lampu"]])

if CROWD:
    bm = bmesh.new()
    for i, (x, y, z, a) in enumerate(SEATS):
        for k in range(2):
            if hsh(i * 2 + k, 31) < .12: continue
            ox = (k - .5) * 1.2
            qx, qy = x + ox * math.cos(a + math.pi / 2), y + ox * math.sin(a + math.pi / 2)
            c = 0 if hsh(i * 2 + k, 32) < .6 else (1 if hsh(i * 2 + k, 33) < .8 else 2)
            box(bm, (qx, qy, z + .2 + hsh(i, 34) * .15), (.6, .5, 1.1), c, a)
            box(bm, (qx, qy, z + 1.0), (.38, .38, .4), 3, a)
    link("penonton", bm, [M["oranye"], M["hitam"], M["putih"], M["kulit"]])

# ---------- suasana ----------
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
nt = wd.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
if NIGHT:
    bg.inputs[0].default_value = (*srgb("#060914"), 1); bg.inputs[1].default_value = .5
else:
    sky = nt.nodes.new("ShaderNodeTexSky")
    for st in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA"):
        try: sky.sky_type = st; break
        except TypeError: pass
    el = {"siang": 40, "senja": 3, "fajar": 4}[MOOD]; ro = {"siang": 300, "senja": 280, "fajar": 95}[MOOD]
    for k, v in (("sun_elevation", rad(el)), ("sun_rotation", rad(ro)), ("altitude", 100), ("air_density", 1.4), ("aerosol_density", 1.8)):
        try: setattr(sky, k, v)
        except Exception as e: print("sky", k, e)
    nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .55 if MOOD == "siang" else .8
sun = bpy.data.lights.new("sun", "SUN")
sun.energy = {"siang": 4.0, "senja": 2.2, "fajar": 2.0, "malam": .05, "padam": .03}[MOOD]
sun.color = srgb("#fff1dc" if MOOD == "siang" else ("#ffb27a" if MOOD == "fajar" else "#ff9a5a"))
so = bpy.data.objects.new("sun", sun); col.objects.link(so)
so.rotation_euler = (rad(50 if MOOD == "siang" else 84), 0, rad({"siang": 30, "senja": 10, "fajar": 185}.get(MOOD, 30)))
if NIGHT:
    for sx in (-1, 1):
        for sy in (-1, 1):
            Ls = bpy.data.lights.new("flood", "SPOT"); Ls.spot_size = rad(75); Ls.color = srgb("#fff2d8")
            Ls.energy = 3.2e6 if LIT else (2.5e5 if (sx, sy) == (1, 1) else 0)
            try: Ls.use_shadow = sx > 0
            except Exception: pass
            o = bpy.data.objects.new("flood", Ls); col.objects.link(o); o.location = (sx * 90, sy * 66, 46)
            t = bpy.data.objects.new("ft", None); t.location = (0, 0, 0); col.objects.link(t); o.constraints.new("TRACK_TO").target = t
    Lf = bpy.data.lights.new("isi", "AREA"); Lf.energy = 5e4 if LIT else 6e3; Lf.size = 220
    try: Lf.use_shadow = False
    except Exception: pass
    o = bpy.data.objects.new("isi", Lf); col.objects.link(o); o.location = (0, 0, 90)
    Lc = bpy.data.lights.new("kota", "AREA"); Lc.energy = 4e5; Lc.size = 1500; Lc.color = srgb("#ffb070")
    try: Lc.use_shadow = False
    except Exception: pass
    o = bpy.data.objects.new("kota", Lc); col.objects.link(o); o.location = (0, -200, 300)

# ---------- kamera ----------
CAMS = {  # nama: (lokasi, target, lensa)
    "hook":   ((-150, -640, 250), (0, 10, 8), 30),
    "sungai": ((0, -480, 560), (0, -330, 0), 22),
    "tribun": ((-24, 62, 12.5), (14, -40, 3), 18),
    "lahir":  ((-34, -18, 1.8), (18, 60, 15), 18),
    "lorong": ((0, -66.5, 2.0), (0, 0, 2.6), 20),
    "layar":  ((8, -6, 1.6), (SX, 0, 18), 20),
    "fajar":  ((70, -500, 7), (-80, -40, 16), 22),
}
loc, tgt, lens = CAMS[CAM]
cd = bpy.data.cameras.new(CAM); cd.lens = lens; cd.clip_start = .2; cd.clip_end = 9000
cam = bpy.data.objects.new(CAM, cd); col.objects.link(cam)
t = bpy.data.objects.new("t", None); t.location = tgt; col.objects.link(t)
tr = cam.constraints.new("TRACK_TO"); tr.target = t; tr.up_axis = "UP_Y"
cam.location = loc; sc.camera = cam; bpy.context.view_layer.update()
PROBE = {"stadion": (0, 0, 2), "atap": (0, 70, 25), "sungai": (0, -515, 0), "islamic": (ISL[0], ISL[1], 40), "jembatan": (BRX, -515, 60),
         "layar": (SX, 0, 17), "layar_tl": (SX, 16, 25), "layar_br": (SX, -16, 9), "pesut": (px, py, 3), "tribun": (0, 60, 10), "ujung_lorong": (0, -44, 2.2)}
for k, p in PROBE.items():
    v = world_to_camera_view(sc, cam, Vector(p))
    if 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0: print(f"PROJ {CAM} {k} [{round(v.x * 1296)}, {round((1 - v.y) * 2304)}]")
sc.render.filepath = os.path.abspath(OUT)
bpy.ops.render.render(write_still=True)
print(f"SELESAI {CAM}-{MOOD} {time.time() - T0:.1f}s")
