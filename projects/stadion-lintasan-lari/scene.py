# Scene animasi "stadion bertrack vs stadion khusus bola".
# Pakai: blender -b --factory-startup -P scene.py -- /tmp/_w.png /tmp/_w.json EEVEE <TEST|FULL>
#   TEST: render beberapa frame 40 % ke cek/ ; FULL: anchors.js + semua frame JPEG ke frames/ + simpan .blend
import bpy, bmesh, math, sys, json, os
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

P = "/Users/ramaravictor/rvctr_remotion_demo/projects/stadion-lintasan-lari"
MODE = sys.argv[sys.argv.index("--") + 1:][3]
g = {"BUILD_ONLY": True, "__name__": "__main__"}
exec(open(os.path.join(P, "style-options", "opsi-a-realis-blender.py")).read(), g)
sc, col, cam, tgt, cd = g["sc"], g["col"], g["cam"], g["tgt"], g["cd"]
AI, BI, W, A0, B0, flat, obj = g["AI"], g["BI"], g["W"], g["A0"], g["B0"], g["flat"], g["obj"]
tau = math.tau
TM = json.load(open(os.path.join(P, "timing.json")))
T0, CUTS, FPS = TM["T0"], TM["CUTS"], 30
NF = round(TM["TOTAL"] * FPS)
c = lambda t: round(t * FPS) + 1
sc.frame_start, sc.frame_end = 1, NF
sc.render.fps = FPS
try: sc.eevee.taa_render_samples = 32
except Exception as e: print(e)

def vis(o, keys):
    for f, show in keys:
        o.hide_render = not show; o.keyframe_insert("hide_render", frame=f)
        o.hide_viewport = not show; o.keyframe_insert("hide_viewport", frame=f)

# ---- tiga stadion: bertrack (s1–s3), Eropa khusus bola (s4), JIS (s5–s6) ----
F_EU, F_JIS = c(T0[3]), c(T0[4])
box, emit, bsdf_of, tex_mat = g["box"], g["emit"], g["bsdf_of"], g["tex_mat"]
m_crowd, m_beton, m_steel, m_white, m_pitch, m_gelap, m_led = g["m_crowd"], g["m_beton"], g["m_steel"], g["m_white"], g["m_pitch"], g["m_gelap"], g["m_led"]
INDO = ("Rumput dalam", "Lintasan", "Lajur", "Garis finish", "Nomor lajur", "Papan LED", "Dinding tribun", "Bawah ", "Lorong",
        "Atas ", "Dinding luar", "Pita kaca", "Sirip", "Gerbang", "Atap", "Tiang atap", "Rangka atap", "Layar skor", "Rangka layar")
n_st = 0
for o in list(sc.objects):
    if o.name.startswith(INDO) and not o.name.startswith("Atap mesin"):
        vis(o, [(1, True), (F_EU, False)]); n_st += 1

def built(fn):
    before = set(sc.objects); fn(); return [o for o in sc.objects if o not in before]
def boards(hx, hy, tag):   # papan LED mepet garis lapangan
    for k, (sz, p) in enumerate([((10.2, .03, .1), (0, -hy, 0)), ((10.2, .03, .1), (0, hy, 0)),
                                 ((.03, 6.2, .1), (-hx, 0, 0)), ((.03, 6.2, .1), (hx, 0, 0))]):
        box("Papan " + tag, sz, p, m_led[k % 3])

# Eropa (model umum, bukan stadion tertentu): 4 tribun terpisah mepet lapangan, kanopi, dinding bata
m_bata = tex_mat("Bata", (0.30, 0.08, 0.05), (0.46, 0.15, 0.09), 18, 0.9, 0.3)
m_kanopi = flat("Kanopi EU", (0.16, 0.18, 0.21), 0.4, 0.6)
def stand(tag, L, f, D, rows, z0, z1, rot, roof_h):
    root = bpy.data.objects.new("Tribun " + tag, None); col.objects.link(root); root.rotation_euler = (0, 0, rot)
    bm = bmesh.new(); dr, dz = D / rows, (z1 - z0) / rows
    for i in range(rows):
        y, hh = f + i * dr, z0 + (i + 1) * dz
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, -(y + dr / 2), hh / 2)) @ Matrix.Diagonal((L, dr, hh, 1)))
    obj("Kursi " + tag, bm, m_crowd).parent = root
    box("Bata " + tag, (L + 0.3, 0.25, roof_h), (0, -(f + D + 0.12), 0), m_bata).parent = root
    box("Kanopi " + tag, (L + 0.3, D + 0.7, 0.08), (0, -(f + D / 2 - 0.2), roof_h), m_kanopi).parent = root
    box("Lis " + tag, (L + 0.3, 0.06, 0.18), (0, -(f - 0.15), roof_h - 0.1), m_white).parent = root
    for j in range(7):
        x = -L / 2 + (j + 0.5) * L / 7
        box("Rangka " + tag, (0.06, D + 0.6, 0.1), (x, -(f + D / 2 - 0.2), roof_h + 0.08), m_steel).parent = root
def eropa():
    box("Apron EU", (11.6, 7.6, 0.015), (0, 0, 0), m_pitch)
    stand("EU selatan", 10.8, 3.55, 3.0, 13, 0.15, 2.4, 0, 3.1)
    stand("EU utara", 10.8, 3.55, 3.8, 16, 0.15, 3.2, math.pi, 3.9)
    stand("EU barat", 6.6, 5.6, 2.6, 11, 0.15, 2.1, -math.pi / 2, 2.8)
    stand("EU timur", 6.6, 5.6, 2.6, 11, 0.15, 2.1, math.pi / 2, 2.8)
    boards(5.35, 3.3, "EU")
eu_objs = built(eropa)
for o in eu_objs: vis(o, [(1, False), (F_EU, True), (F_JIS, False)])

# JIS: mangkuk 3 tingkat memeluk lapangan, fasad loreng (warna Persija), atap ETFE yang bisa dibuka
def sxy(a, b, k, n, p=3.0):
    th = k / n * tau; cc, ss = math.cos(th), math.sin(th); e = 2 / p
    return a * math.copysign(abs(cc) ** e, cc), b * math.copysign(abs(ss) ** e, ss)
def sband(name, d0, d1, z0, zi, zo, m, n=160, A=5.6, B=3.6):
    bm = bmesh.new(); vs = []
    for k in range(n):
        x0, y0 = sxy(A + d0, B + d0, k, n); x1, y1 = sxy(A + d1, B + d1, k, n)
        vs.append((bm.verts.new((x0, y0, z0)), bm.verts.new((x0, y0, zi)), bm.verts.new((x1, y1, zo)), bm.verts.new((x1, y1, z0))))
    for k in range(n):
        P_, Q = vs[k], vs[(k + 1) % n]
        for q in ((P_[0], Q[0], Q[1], P_[1]), (P_[1], Q[1], Q[2], P_[2]), (P_[2], Q[2], Q[3], P_[3]), (P_[3], Q[3], Q[0], P_[0])):
            bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm, m)
m_loreng = bpy.data.materials.new("Fasad loreng"); m_loreng.use_nodes = True
Nn, Ll = m_loreng.node_tree.nodes, m_loreng.node_tree.links; bl_ = bsdf_of(m_loreng)
tcj = Nn.new("ShaderNodeTexCoord"); wv = Nn.new("ShaderNodeTexWave")
try: wv.wave_type = "BANDS"; wv.bands_direction = "DIAGONAL"
except Exception as e: print("wave", e)
wv.inputs["Scale"].default_value = 1.6; wv.inputs["Distortion"].default_value = 9; wv.inputs["Detail"].default_value = 3
rpj = Nn.new("ShaderNodeValToRGB"); rpj.color_ramp.interpolation = "CONSTANT"
rpj.color_ramp.elements[0].color = (0.05, 0.04, 0.04, 1); rpj.color_ramp.elements[1].position = 0.42
rpj.color_ramp.elements[1].color = (0.85, 0.27, 0.05, 1)
Ll.new(tcj.outputs["Object"], wv.inputs["Vector"]); Ll.new(wv.outputs["Fac"], rpj.inputs["Fac"]); Ll.new(rpj.outputs["Color"], bl_.inputs["Base Color"])
bl_.inputs["Roughness"].default_value = 0.5
m_atapJ = flat("Atap JIS", (0.86, 0.87, 0.88), 0.35, 0.2)
m_etfe = flat("ETFE", (0.78, 0.85, 0.90), 0.12, 0.1)
led_o = emit("LED oranye", (0.95, 0.35, 0.05), 1.6)
panels = []
def jis():
    box("Apron JIS", (12.0, 8.0, 0.015), (0, 0, 0), m_pitch)
    for i, (d0, D, z0, z1, rows) in enumerate([(0.0, 1.8, 0.15, 1.6, 8), (2.1, 1.6, 1.9, 3.0, 7), (4.0, 1.8, 3.3, 4.6, 8)]):
        dr, dz = D / rows, (z1 - z0) / rows
        for r in range(rows):
            sband(f"JIS tingkat {i} {r}", d0 + r * dr, d0 + (r + 1) * dr, 0, z0 + (r + 1) * dz, z0 + (r + 1) * dz, m_crowd)
        if i < 2:
            sband(f"JIS fasia {i}", d0 + D, d0 + D + 0.3, 0, z1 + 0.3, z1 + 0.3, m_beton)
            sband(f"JIS pita LED {i}", d0 + D - 0.02, d0 + D + 0.01, z1, z1 + 0.28, z1 + 0.28, led_o)
    sband("JIS fasad", 6.0, 6.25, 0, 5.1, 5.1, m_loreng)
    sband("JIS dasar", 6.26, 6.29, 0, 0.6, 0.6, m_gelap)
    sband("JIS atap", 1.0, 6.4, 5.1, 5.3, 5.3, m_atapJ)
    for sx in (-1, 1):
        box("JIS rel", (0.18, 19.0, 0.16), (sx * 6.0, 0, 5.3), m_steel)
    for sy in (-1, 1):
        o = box("JIS panel ETFE", (13.4, 4.7, 0.1), (0, 0, 0), m_etfe); o.location = (0, sy * 2.35, 5.5); panels.append((o, sy))
    boards(5.35, 3.3, "JIS")
jis_objs = built(jis)
for o in jis_objs: vis(o, [(1, False), (F_JIS, True)])
for o, sy in panels:   # atap terbuka di awal scene JIS
    for f, y in [(1, 2.35), (F_JIS + 10, 2.35), (c(T0[4] + 2.8), 7.0)]:
        o.location.y = sy * y; o.keyframe_insert("location", index=1, frame=f)

# ---- figur orang kecil (pemain & pelari) ----
def figure_mesh(name, shirt, skin=(0.62, 0.42, 0.28)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.032, radius2=0.026, depth=0.12, matrix=Matrix.Translation((0, 0, 0.06)))
    nb = len(bm.faces)
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.028, matrix=Matrix.Translation((0, 0, 0.15)))
    bm.faces.ensure_lookup_table()
    for j, fc in enumerate(bm.faces): fc.material_index = 0 if j < nb else 1; fc.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(flat(name + " baju", shirt, 0.6)); me.materials.append(flat(name + " kulit", skin, 0.6))
    return me
me_red, me_white = figure_mesh("Tim merah", (0.75, 0.05, 0.05)), figure_mesh("Tim putih", (0.92, 0.92, 0.92))
me_run = [figure_mesh(f"Pelari {i}", cc) for i, cc in enumerate(
    [(0.1, 0.3, 0.8), (0.95, 0.7, 0.05), (0.1, 0.6, 0.3), (0.85, 0.2, 0.5), (0.95, 0.95, 0.95), (0.2, 0.2, 0.2)])]
def h(n): v = math.sin(n * 127.1) * 43758.5453; return v - math.floor(v)

players = []
for k in range(14):
    bx, by = (h(k + 1) - 0.5) * 8.4, (h(k + 30) - 0.5) * 5.0
    o = bpy.data.objects.new(f"Pemain {k}", me_red if k % 2 else me_white); col.objects.link(o)
    for f in range(1, NF + 1, 15):
        t = (f - 1) / FPS
        o.location = (bx + 0.6 * math.sin(t * 0.5 + k), by + 0.4 * math.cos(t * 0.37 + k * 1.3), 0.02)
        o.keyframe_insert("location", frame=f)
    players.append(o)

W_RUN = 0.25
base = lambda t: -math.pi / 2 - 1.2 + W_RUN * (t - 12.61)
runners = []
for l in range(6):
    o = bpy.data.objects.new(f"Pelari {l}", me_run[l]); col.objects.link(o)
    al, bl = AI + (l + 1.5) * W / 8, BI + (l + 1.5) * W / 8
    for f in range(1, c(T0[3]) + 1, 3):
        t = (f - 1) / FPS
        th = base(t) - l * 0.025 - 0.04 * math.sin(t * 0.7 + l)
        o.location = (al * math.cos(th), bl * math.sin(th), 0.022 + 0.012 * abs(math.sin(t * 11 + l)))
        o.rotation_euler = (0, 0, math.atan2(bl * math.cos(th), -al * math.sin(th)) - math.pi / 2)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", index=2, frame=f)
    vis(o, [(1, True), (c(T0[3]), False)])
    runners.append(o)

# ---- kamera: 8 shot mengikuti VO ----
for o in (cam, tgt):
    if o.animation_data: o.animation_data_clear()
def key(f, target, loc, lens=30):
    tgt.location = target; tgt.keyframe_insert("location", frame=f)
    cam.location = loc; cam.keyframe_insert("location", frame=f)
    cd.lens = lens; cd.keyframe_insert("lens", frame=f)
def orbit(f, target, d_, dist, lens=30):
    t_ = Vector(target); key(f, t_, t_ + Vector(d_).normalized() * dist, lens)
E = lambda t: c(t) - 1   # frame terakhir sebelum potongan

key(1, (0, 0, 0.05), (0, -12.4, 4.7), 32); key(E(T0[1]), (0, 0, 0.05), (0, -11.9, 4.45), 32)          # s1 POV tribun
orbit(c(T0[1]), (0, 0.5, 0.5), (0.55, -1, 0.55), 31); orbit(E(T0[2]), (0, 0.5, 0.5), (0.55, -1, 0.55), 28)   # s2 iso
am, bm_ = AI + 1.1, BI + 1.1                                                                         # s3 ikut pelari
ts = [T0[2] + k for k in range(int(CUTS["s3b"] - T0[2]) + 1)] + [CUTS["s3b"] - 1 / FPS]
for t in ts:
    # kamera di dalam lapangan menghadap pelari (di luar lintasan kamera masuk ke geometri tribun → frame abu-abu)
    th = base(t); p = Vector((am * math.cos(th), bm_ * math.sin(th), 0.1))
    camp = Vector((p.x * 0.3, p.y * 0.3, 1.9))
    key(c(t) if t < CUTS["s3b"] - 0.01 else E(CUTS["s3b"]), p, camp, 28)
orbit(c(CUTS["s3b"]), (0, 0, 0.6), (-0.9, -1, 0.65), 33); orbit(E(T0[3]), (0, 0, 0.6), (-0.45, -1, 0.65), 33)   # s3b GBK
orbit(c(T0[3]), (0, 0, 0.6), (0.8, -1, 0.85), 22); orbit(E(T0[4]), (0, 0, 0.6), (0.55, -1, 0.75), 17)  # s4 Eropa
orbit(c(T0[4]), (0, 0, 1.5), (0.35, -1, 0.55), 25); orbit(E(CUTS["s5b"]), (0, 0, 1.5), (0.7, -1, 0.5), 22)  # s5 JIS
orbit(c(CUTS["s5b"]), (0, 0, 0), (0.04, 0, 1), 36); orbit(E(T0[5]), (0, 0, 0), (0.04, 0, 1), 33)       # s5b atas
orbit(c(T0[5]), (0, 0, 1.2), (-0.6, -1, 0.7), 24); orbit(NF, (0, 0, 1.2), (-0.6, -1, 0.7), 34)         # s6 CTA

# ---- titik jangkar untuk HTML ----
def anchor(name, p, parent=None):
    e = bpy.data.objects.new("ANK_" + name, None); col.objects.link(e); e.location = p
    if parent: e.parent = parent
    return e
anchor("garis", (0, -3.0, 0.03)); anchor("tengah", (0, 0, 0.05))
anchor("tribun", (0, -(B0 - 0.05), 0.75))
anchor("tribunE", (0, -3.6, 0.4))   # tepi depan tribun Eropa (garis lapangan y = -3)
anchor("pemain", (0, 0, 0.13), players[2])
for k in range(16):
    th = k / 16 * tau
    anchor(f"trk{k}", ((AI + W / 2) * math.cos(th), (BI + W / 2) * math.sin(th), 0.03))
print("SCENE_OK tribun", n_st, "frame", NF)

if MODE == "TEST":
    sc.render.resolution_percentage = 40; sc.eevee.taa_render_samples = 8
    sc.render.image_settings.file_format = "JPEG"
    os.makedirs(os.path.join(P, "cek"), exist_ok=True)
    for t in [31, 37, 39.6, 42.5, 46, 49, 51.5, 57]:
        sc.frame_set(c(t)); sc.render.filepath = os.path.join(P, "cek", f"t{t:05.1f}.jpg")
        bpy.ops.render.render(write_still=True, scene=sc.name)
    print("TEST_OK")
else:
    anks = sorted([o for o in sc.objects if o.name.startswith("ANK_")], key=lambda o: o.name)
    data = {o.name[4:]: [] for o in anks}
    for f in range(1, NF + 1):
        sc.frame_set(f)
        for o in anks:
            v = world_to_camera_view(sc, cam, o.matrix_world.translation)
            ok = v.z > 0 and -0.2 < v.x < 1.2 and -0.2 < v.y < 1.2
            data[o.name[4:]].append([round(v.x * 1080, 1), round((1 - v.y) * 1920, 1), 1 if ok else 0])
    open(os.path.join(P, "anchors.js"), "w").write("window.ANCHORS = " + json.dumps(data, separators=(",", ":")) + ";\n")
    print("ANCHORS_OK", len(anks))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P, "stadion-lintasan-lari.blend"))
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
    sc.render.filepath = os.path.join(P, "frames", "f_####")
    sc.frame_start = int(os.environ.get("START_FRAME", "1"))
    bpy.ops.render.render(animation=True, scene=sc.name)
    print("RENDER_OK")
