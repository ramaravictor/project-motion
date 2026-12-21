# Diorama Stadion Mandala Jayapura (stilisasi dari foto acuan user, bukan replika): stadion oval berlintasan merah,
# atap merah di kedua sisi panjang, tribun lengkung terbuka biru-kuning di kedua ujung, menara lampu putih,
# bukit curam di belakang (+Y), Teluk Humboldt di depan (-Y), jalan pesisir, rumah di lereng. Blender Z-up.
# Pakai: blender -b --factory-startup -P mandala.py -- <out.jpg> <persen> <kamera> <siang|senja|malam> [crowd]
import bpy, bmesh, math, sys, os, time
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

T0 = time.time()
ARG = sys.argv[sys.argv.index("--") + 1:]
OUT, PCT, CAM, MOOD = ARG[0], int(ARG[1]), ARG[2], ARG[3]
CROWD = len(ARG) > 4 and ARG[4] == "crowd"
os.makedirs(os.path.dirname(OUT), exist_ok=True)
rad = math.radians
SY = 20.0                       # pusat stadion digeser ke darat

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
NIGHT = MOOD == "malam"
M = {"hutan": mat("hutan", "#24572e", .9), "rumput_b": mat("rumput_b", "#4f8a3c", .9), "tanah": mat("tanah", "#8c7a5c", .95),
     "lap1": mat("lap1", "#3f8f35", .9), "lap2": mat("lap2", "#4a9c3e", .9), "garis": mat("garis", "#f2f2ec", .6),
     "lintasan": mat("lintasan", "#b04a32", .9), "beton": mat("beton", "#b9b3a8", .9), "beton_g": mat("beton_g", "#6e6a64", .9),
     "merah": mat("merah", "#b5121f", .5), "hitam": mat("hitam", "#18181b", .55), "putih": mat("putih", "#e8e6e0", .6),
     "biru": mat("biru", "#2a5db0", .5), "kuning": mat("kuning", "#e0b23a", .5),
     "atap": mat("atap", "#a8322a", .45, .35), "besi": mat("besi", "#eef0f2", .35, .6),
     "lampu": mat("lampu", "#fff4d6", .3, em="#fff1cc", es=80.0 if NIGHT else 3.0),
     "laut": mat("laut", "#0f4f7a", .06), "aspal": mat("aspal", "#3a3b3e", .9),
     "rumah1": mat("rumah1", "#eeeae2", .8), "rumah2": mat("rumah2", "#c4553a", .8), "rumah3": mat("rumah3", "#5a87b0", .8),
     "rumah4": mat("rumah4", "#d9c27a", .8), "jendela": mat("jendela", "#ffd48a", .5, em="#ffc46a", es=10.0 if MOOD != "siang" else 0.0),
     "kulit": mat("kulit", "#5a3a28", .7)}

def link(name, bm, mats):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def box(bm, c, s, mi=0, rz=0., rx=0.):
    r = bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(rx, 4, "X") @ Matrix.Diagonal((*s, 1)))
    for f in {f for v in r["verts"] for f in v.link_faces}: f.material_index = mi

# ---------- medan ----------
def sstep(a, b, x):
    t = max(0., min(1., (x - a) / (b - a))); return t * t * (3 - 2 * t)
def H(x, y):
    if y < -100: return -4.0 + 3.6 * sstep(-125, -100, y)
    land = -0.4 + 1.2 * sstep(-100, -80, y)
    hill = max(0., y - 135) * 0.85 + max(0., abs(x) - 260) * 0.55 * sstep(-60, 60, y)
    hill *= 1 + .22 * math.sin(x * .021 + 1.3) * math.cos(y * .017)
    hill += 14 * math.sin(x * .033 + .7) * math.sin(y * .029 + .4) * sstep(0, 40, hill)
    pad = sstep(115, 160, max(abs(x) * .78, abs(y - SY)))
    return land + min(240., max(0., hill)) * pad
X0, X1, Y0, Y1, NX, NY = -600, 600, -170, 660, 240, 166
bm = bmesh.new(); V = []
for j in range(NY + 1):
    V.append([bm.verts.new((X0 + (X1 - X0) * i / NX, Y0 + (Y1 - Y0) * j / NY, H(X0 + (X1 - X0) * i / NX, Y0 + (Y1 - Y0) * j / NY))) for i in range(NX + 1)])
for j in range(NY):
    for i in range(NX):
        f = bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
        z = sum(v.co.z for v in f.verts) / 4
        f.material_index = 2 if z < 0.9 and V[j][i].co.y < -78 else (0 if z > 26 else 1)
link("medan", bm, [M["hutan"], M["rumput_b"], M["tanah"]])
bpy.ops.mesh.primitive_plane_add(size=5000, location=(0, 0, -.4)); bpy.context.object.data.materials.append(M["laut"])

bm = bmesh.new(); box(bm, (0, -88, .95), (1300, 12, .4)); link("jalan", bm, [M["aspal"]])
bm = bmesh.new(); bw = bmesh.new(); k = 0
for gx in range(-580, 581, 15):
    for gy in range(-70, 580, 14):
        k += 1
        x, y = gx + (hsh(k, 1) - .5) * 8, gy + (hsh(k, 2) - .5) * 8
        if abs(x) < 150 and -82 < y < 128: continue
        z = H(x, y)
        if z < 0.6 or z > 120 or hsh(k, 3) < .45 - .002 * z: continue
        w, d, hh = 6 + hsh(k, 4) * 6, 6 + hsh(k, 5) * 5, 4 + hsh(k, 6) * (9 if z < 10 else 4)
        box(bm, (x, y, z + hh / 2 - 1), (w, d, hh + 2), int(hsh(k, 7) * 4), hsh(k, 8) * .5)
        if hsh(k, 9) < .5: box(bw, (x, y - d / 2 - .05, z + hh * .55), (w * .5, .2, 1.2))
link("rumah", bm, [M["rumah1"], M["rumah2"], M["rumah3"], M["rumah4"]]); link("jendela", bw, [M["jendela"]])

# ---------- stadion oval ----------
A = 42.0                          # setengah panjang bagian lurus; ujung = setengah lingkaran berpusat (±A, SY)
def oval(r, n=40):
    pts = [(A + r * math.cos(a), SY + r * math.sin(a)) for a in (rad(-90 + 180 * i / n) for i in range(n + 1))]
    pts += [(-A + r * math.cos(a), SY + r * math.sin(a)) for a in (rad(90 + 180 * i / n) for i in range(n + 1))]
    return pts
def ring(name, r0, r1, z, m):
    bm = bmesh.new(); a, b = oval(r0), oval(r1)
    va = [bm.verts.new((x, y, z)) for x, y in a]; vb = [bm.verts.new((x, y, z)) for x, y in b]
    for i in range(len(va)):
        j = (i + 1) % len(va); bm.faces.new((va[i], va[j], vb[j], vb[i]))
    return link(name, bm, [m])
bm = bmesh.new(); box(bm, (0, SY, .5), (270, 180, 1.4)); link("pelataran", bm, [M["beton_g"]])
ring("lintasan", 30, 46, 1.26, M["lintasan"])
bm = bmesh.new(); box(bm, (0, SY, 1.255), (90, 58, .02)); link("dalam", bm, [M["lap2"]])
bm = bmesh.new()
for i in range(12): box(bm, (-52.5 + 8.75 * (i + .5), SY, 1.30), (8.75, 68, .06), i % 2)
link("lapangan", bm, [M["lap1"], M["lap2"]])
bm = bmesh.new(); w = .15; zl = 1.34
for c, s in (((0, 34, zl), (105, w, .02)), ((0, -34, zl), (105, w, .02)), ((52.5, 0, zl), (w, 68, .02)), ((-52.5, 0, zl), (w, 68, .02)),
             ((0, 0, zl), (w, 68, .02)), ((-36, 0, zl), (w, 40.3, .02)), ((36, 0, zl), (w, 40.3, .02)),
             ((-44.25, 20.15, zl), (16.5, w, .02)), ((-44.25, -20.15, zl), (16.5, w, .02)), ((44.25, 20.15, zl), (16.5, w, .02)), ((44.25, -20.15, zl), (16.5, w, .02))):
    box(bm, (c[0], c[1] + SY, c[2]), s)
for q in range(48):
    a = q / 48 * math.tau; box(bm, (9.15 * math.cos(a), SY + 9.15 * math.sin(a), zl), (1.25, w, .02), 0, a + math.pi / 2)
for sx in (-1, 1):
    for yy in (-3.66, 3.66): box(bm, (sx * 52.6, SY + yy, 2.55), (.12, .12, 2.44))
    box(bm, (sx * 52.6, SY, 3.77), (.12, 7.44, .12))
link("garis", bm, [M["garis"]])

SEATS = []                       # (x, y, z, rz) kursi untuk penonton
def stand_straight(bm, side, rows, cols):
    for r in range(rows):
        rb = 48 + r * 1.6; z = 1.5 + r * .85; y = SY + side * rb
        box(bm, (0, y, z / 2 + .4), (2 * A + 2, 1.6, z), 0)
        for s in range(int((2 * A) // 3)):
            x = -A + 1.5 + s * 3; SEATS.append((x, y - side * .3, z + .9, 0.))
            box(bm, (x, y - side * .3, z + .45), (2.6, .7, .9), cols[(s // 4 + r) % len(cols)])
def stand_arc(bm, sx, rows, cols):
    for r in range(rows):
        rb = 48 + r * 1.6; z = 1.5 + r * .85; n = int(math.pi * rb / 3)
        for s in range(n):
            a = rad(-90 + 180 * (s + .5) / n) if sx > 0 else rad(90 + 180 * (s + .5) / n)
            cx, cy = sx * A + rb * math.cos(a), SY + rb * math.sin(a)
            box(bm, (cx, cy, z / 2 + .4), (1.6, math.pi * rb / n * 1.05, z), 0, a)
            px, py = cx - .3 * math.cos(a), cy - .3 * math.sin(a); SEATS.append((px, py, z + .9, a))
            box(bm, (px, py, z + .45), (.7, 2.6, .9), cols[(s // 5 + r) % len(cols)], a)
bm = bmesh.new()
stand_straight(bm, 1, 16, [1, 2, 1]); stand_straight(bm, -1, 14, [1, 3])
stand_arc(bm, 1, 10, [4, 5]); stand_arc(bm, -1, 10, [5, 4])
link("tribun", bm, [M["beton"], M["merah"], M["hitam"], M["putih"], M["biru"], M["kuning"]])

# atap merah lengkung di kedua sisi panjang
bm = bmesh.new()
for side, rows in ((1, 16), (-1, 14)):
    rb1 = 48 + rows * 1.6; L = 2 * A + 16
    for i in range(36):
        x = -L / 2 + L * (i + .5) / 36; zc = 21 + 3.5 * math.cos(math.pi * x / L)
        box(bm, (x, SY + side * (rb1 - 11), zc), (L / 36 * 1.02, 26, .45), 0, 0, rad(-9 * side))
    for x in range(-48, 49, 12):
        zc = 21 + 3.5 * math.cos(math.pi * x / L)
        box(bm, (x, SY + side * (rb1 + 1), zc / 2), (.9, .9, zc), 1)
link("atap", bm, [M["atap"], M["besi"]])

# menara lampu putih (rangka kisi 4 kaki)
bm = bmesh.new(); bl = bmesh.new()
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * 100, SY + sy * 60
        for dx in (-1, 1):
            for dy in (-1, 1): box(bm, (x + dx * .9, y + dy * .9, 22), (.3, .3, 44))
        for zz in range(4, 44, 4):
            box(bm, (x, y + .9, zz), (1.8, .2, .2)); box(bm, (x, y - .9, zz), (1.8, .2, .2))
            box(bm, (x + .9, y, zz), (.2, 1.8, .2)); box(bm, (x - .9, y, zz), (.2, 1.8, .2))
        a = math.atan2(y - SY, x) + math.pi / 2
        box(bm, (x, y, 45.5), (8, 1.4, 5), 0, a); box(bl, (x - .8 * math.copysign(1, x), y - .8 * sy, 45.5), (7, .3, 4.2), 0, a)
link("menara", bm, [M["besi"]]); link("lampu", bl, [M["lampu"]])

bm = bmesh.new()
for k in range(16):
    box(bm, ((hsh(k, 11) - .5) * 800, -140 - hsh(k, 12) * 280, .3), (10 + hsh(k, 13) * 8, 3, 1.4), k % 2, hsh(k, 14) * 3)
link("perahu", bm, [M["putih"], M["rumah2"]])

# penonton merah-hitam (Mutiara Hitam)
if CROWD:
    bm = bmesh.new()
    for i, (x, y, z, a) in enumerate(SEATS):
        for k in range(2):
            if hsh(i * 2 + k, 31) < .1: continue
            ox = (k - .5) * 1.2
            px, py = x + ox * math.cos(a + math.pi / 2), y + ox * math.sin(a + math.pi / 2)
            c = 0 if hsh(i * 2 + k, 32) < .55 else (1 if hsh(i * 2 + k, 33) < .8 else 2)
            box(bm, (px, py, z + .2 + hsh(i, 34) * .15), (.6, .5, 1.1), c, a)
            box(bm, (px, py, z + 1.0), (.38, .38, .4), 3, a)
    link("penonton", bm, [M["merah"], M["hitam"], M["putih"], M["kulit"]])

# ---------- suasana ----------
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
nt = wd.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
if NIGHT:
    bg.inputs[0].default_value = (*srgb("#070a18"), 1); bg.inputs[1].default_value = .6
else:
    sky = nt.nodes.new("ShaderNodeTexSky")
    for st in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA"):
        try: sky.sky_type = st; break
        except TypeError: pass
    for k, v in (("sun_elevation", rad(38 if MOOD == "siang" else 3)), ("sun_rotation", rad(300)), ("altitude", 100), ("air_density", 1.4), ("aerosol_density", 1.6)):
        try: setattr(sky, k, v)
        except Exception as e: print("sky", k, e)
    nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .55 if MOOD == "siang" else .75
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = {"siang": 4.0, "senja": 2.4, "malam": .05}[MOOD]
sun.color = srgb("#fff1dc" if MOOD == "siang" else "#ff9a5a")
so = bpy.data.objects.new("sun", sun); col.objects.link(so)
so.rotation_euler = (rad(52 if MOOD == "siang" else 84), 0, rad(300 + 90))
if NIGHT:
    for sx in (-1, 1):
        for sy in (-1, 1):
            Ls = bpy.data.lights.new("flood", "SPOT"); Ls.energy = 3.5e6; Ls.spot_size = rad(75); Ls.color = srgb("#fff2d8")
            try: Ls.use_shadow = sx > 0
            except Exception: pass
            o = bpy.data.objects.new("flood", Ls); col.objects.link(o); o.location = (sx * 98, SY + sy * 58, 46)
            t = bpy.data.objects.new("ft", None); t.location = (0, SY, 0); col.objects.link(t); o.constraints.new("TRACK_TO").target = t
    Lf = bpy.data.lights.new("isi", "AREA"); Lf.energy = 6e4; Lf.size = 200
    try: Lf.use_shadow = False
    except Exception: pass
    o = bpy.data.objects.new("isi", Lf); col.objects.link(o); o.location = (0, SY, 90)

# ---------- kamera ----------
CAMS = {  # nama: (lokasi, target, lensa)
    "hook":      ((-70, -500, 230), (0, 70, 15), 30),
    "menukik":   ((55, -230, 95), (0, 45, 4), 24),
    "lapangan":  ((-26, SY - 14, 1.9), (14, SY + 64, 13), 18),
    "mendongak": ((4, SY + 38, 1.6), (0, SY + 64, 24), 16),
    "payoff":    ((-280, -600, 300), (0, 100, 30), 24),
}
loc, tgt, lens = CAMS[CAM]
cd = bpy.data.cameras.new(CAM); cd.lens = lens; cd.clip_start = .3; cd.clip_end = 8000
cam = bpy.data.objects.new(CAM, cd); col.objects.link(cam)
t = bpy.data.objects.new("t", None); t.location = tgt; col.objects.link(t)
tr = cam.constraints.new("TRACK_TO"); tr.target = t; tr.up_axis = "UP_Y"
cam.location = loc; sc.camera = cam; bpy.context.view_layer.update()
PROBE = {"stadion": (0, SY, 2), "atap": (0, SY + 62, 22), "bukit": (0, 260, 110), "teluk": (0, -200, 0), "tribun": (0, SY + 60, 8)}
for k, p in PROBE.items():
    v = world_to_camera_view(sc, cam, Vector(p))
    if 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0: print(f"PROJ {CAM} {k} [{round(v.x * 1296)}, {round((1 - v.y) * 2304)}]")
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print(f"SELESAI {CAM}-{MOOD} {time.time() - T0:.1f}s")
