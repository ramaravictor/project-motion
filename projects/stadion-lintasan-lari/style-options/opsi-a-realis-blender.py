# Style frame opsi A (realis v2): stadion bertrack lari, material & cahaya realistis.
# Pakai: blender -b --factory-startup -P opsi-a-realis-blender.py -- <out.png> <anchors.json> [EEVEE|CYCLES]
# Satuan: 1 unit ≈ 10 m (lapangan 10,4 × 6,4).
import bpy, bmesh, math, sys, json, time
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, ANK = ARGS[:2]
ENGINE = ARGS[2] if len(ARGS) > 2 else "EEVEE"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection
tau = math.tau
if ENGINE == "CYCLES":
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    for attr, val in [("device", "GPU"), ("samples", 128), ("use_denoising", True), ("max_bounces", 6)]:
        try: setattr(cy, attr, val)
        except Exception as e: print(attr, e)
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        pr.compute_device_type = "METAL"; pr.get_devices()
        for d in pr.devices: d.use = True
    except Exception as e: print("gpu", e)
else:
    try: sc.render.engine = "BLENDER_EEVEE"
    except TypeError as e: print("engine:", e)
    ee = sc.eevee
    for attr, val in [("taa_render_samples", 64), ("use_raytracing", True), ("use_shadows", True),
                      ("volumetric_end", 600.0), ("volumetric_tile_size", "8")]:
        try: setattr(ee, attr, val)
        except Exception as e: print(attr, e)
for attr, val in [("view_transform", "AgX"), ("look", "AgX - Medium High Contrast")]:
    try: setattr(sc.view_settings, attr, val)
    except TypeError as e: print(attr, e)
sc.view_settings.exposure = -1.2
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920

# ---- langit fisik + kabut atmosfer (perspektif udara) ----
w = bpy.data.worlds.new("Langit"); w.use_nodes = True; sc.world = w
nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
out_w = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
sky = nt.nodes.new("ShaderNodeTexSky")
for attr, val in [("sky_type", "MULTIPLE_SCATTERING"), ("sun_elevation", math.radians(32)), ("sun_rotation", math.radians(215)),
                  ("air_density", 1.2), ("aerosol_density", 1.6)]:
    try: setattr(sky, attr, val)
    except Exception as e: print("sky", attr, e)
nt.links.new(sky.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.18   # cahaya langit lebih kuat supaya tribun di bawah atap tidak gelap
FOG = "--fog" in ARGS   # kabut world-volume membuat render EEVEE hitam total (Blender 5.3), default mati
if FOG:
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = 0.0035
    vol.inputs["Color"].default_value = (0.75, 0.84, 0.95, 1)
    nt.links.new(vol.outputs[0], out_w.inputs["Volume"])

def bsdf_of(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def tex_mat(name, c1, c2, scale, rough, bump=0.15, wave=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; b = bsdf_of(m)
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8
    rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color = (*c1, 1); rp.color_ramp.elements[1].color = (*c2, 1)
    L.new(tc.outputs["Object"], nz.inputs["Vector"]); L.new(nz.outputs["Fac"], rp.inputs["Fac"])
    col_out = rp.outputs["Color"]
    if wave:   # strip potong rumput
        wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = wave
        try: wv.wave_profile = "SAW"
        except Exception: pass
        L.new(tc.outputs["Object"], wv.inputs["Vector"])
        gm = N.new("ShaderNodeValToRGB"); gm.color_ramp.elements[0].color = (0.78, 0.78, 0.78, 1); gm.color_ramp.elements[1].color = (1, 1, 1, 1)
        L.new(wv.outputs["Fac"], gm.inputs["Fac"])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1
        ca, cb = [s for s in mx.inputs if s.type == "RGBA"][:2]   # soket warna (bukan float) node Mix
        L.new(rp.outputs["Color"], ca); L.new(gm.outputs["Color"], cb); col_out = [s for s in mx.outputs if s.type == "RGBA"][0]
    L.new(col_out, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
    nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = scale * 40
    L.new(tc.outputs["Object"], nz2.inputs["Vector"]); L.new(nz2.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m
def flat(name, c, r=0.6, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = bsdf_of(m)
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = metal
    return m

m_luar = tex_mat("Rumput luar", (0.06, 0.13, 0.04), (0.24, 0.30, 0.12), 0.25, 0.95, 0.5)
m_pitch = tex_mat("Rumput lapangan", (0.09, 0.30, 0.07), (0.14, 0.40, 0.10), 0.6, 0.8, 0.2, wave=0.55)
m_track = tex_mat("Tartan", (0.42, 0.10, 0.06), (0.55, 0.16, 0.09), 30, 0.95, 0.4)
m_beton = tex_mat("Beton", (0.40, 0.40, 0.39), (0.58, 0.57, 0.54), 4, 0.9, 0.2)
m_aspal = tex_mat("Aspal", (0.07, 0.07, 0.075), (0.16, 0.16, 0.17), 12, 0.85, 0.3)
m_white = flat("Cat putih", (0.85, 0.85, 0.83), 0.5)
m_steel = flat("Baja", (0.55, 0.57, 0.6), 0.35, 0.8)
m_atap = flat("Atap", (0.72, 0.74, 0.76), 0.45, 0.3)
m_trunk = flat("Batang", (0.22, 0.14, 0.08), 0.9)
m_leaf = [tex_mat(f"Daun {i}", c1, c2, 3, 0.9, 0.6) for i, (c1, c2) in enumerate(
    [((0.03, 0.10, 0.03), (0.10, 0.22, 0.06)), ((0.05, 0.14, 0.04), (0.14, 0.26, 0.07)), ((0.04, 0.11, 0.05), (0.09, 0.20, 0.09))])]

# gedung: grid jendela (kaca gelap reflektif) di bingkai beton, 3 variasi warna
def building_mat(name, frame, glass):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; b = bsdf_of(m)
    tc = N.new("ShaderNodeTexCoord"); br = N.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = (*glass, 1); br.inputs["Color2"].default_value = tuple(min(1, c * 1.35) for c in glass) + (1,)
    br.inputs["Mortar"].default_value = (*frame, 1)
    br.inputs["Scale"].default_value = 2.2
    br.inputs["Mortar Size"].default_value = 0.035
    br.inputs["Brick Width"].default_value = 0.35; br.inputs["Row Height"].default_value = 0.16
    br.offset = 0.0
    L.new(tc.outputs["Object"], br.inputs["Vector"]); L.new(br.outputs["Color"], b.inputs["Base Color"])
    # kaca lebih licin daripada bingkai
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.12; rr.inputs["To Max"].default_value = 0.7
    L.new(br.outputs["Fac"], rr.inputs["Value"]); L.new(rr.outputs["Result"], b.inputs["Roughness"])
    return m
m_kota = [building_mat("Gedung A", (0.62, 0.61, 0.58), (0.05, 0.08, 0.12)),
          building_mat("Gedung B", (0.45, 0.42, 0.38), (0.08, 0.10, 0.11)),
          building_mat("Gedung C", (0.70, 0.70, 0.72), (0.06, 0.11, 0.18))]

# kerumunan: titik warna-warni kecil (orang dari jauh)
m_crowd = bpy.data.materials.new("Kerumunan"); m_crowd.use_nodes = True
N, L = m_crowd.node_tree.nodes, m_crowd.node_tree.links; b = bsdf_of(m_crowd)
tc = N.new("ShaderNodeTexCoord"); vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 44
rp = N.new("ShaderNodeValToRGB"); el = rp.color_ramp.elements
for pos, c in [(0.2, (0.80, 0.14, 0.10)), (0.38, (0.92, 0.92, 0.92)), (0.55, (0.10, 0.22, 0.62)), (0.72, (0.88, 0.66, 0.10))]:
    e = el.new(pos); e.color = (*c, 1)
el[0].color = (0.12, 0.10, 0.08, 1); el[-1].color = (0.55, 0.40, 0.30, 1)
L.new(tc.outputs["Object"], vo.inputs["Vector"]); L.new(vo.outputs["Color"], rp.inputs["Fac"]); L.new(rp.outputs["Color"], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.85
bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6
L.new(vo.outputs["Distance"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])

def obj(name, bm, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for mm in (m if isinstance(m, list) else [m]): me.materials.append(mm)
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def box(name, size, c, m):
    bm = bmesh.new(); sx, sy, sz = size
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((c[0], c[1], c[2] + sz / 2)) @ Matrix.Diagonal((sx, sy, sz, 1)))
    return obj(name, bm, m)
def band(name, ai, bi, ao, bo, z0, z1, m, n=160, zo=None):
    zo = z1 if zo is None else zo
    bm = bmesh.new(); vs = []
    for k in range(n):
        th = k / n * tau; c, s = math.cos(th), math.sin(th)
        vs.append((bm.verts.new((ai*c, bi*s, z0)), bm.verts.new((ai*c, bi*s, z1)), bm.verts.new((ao*c, bo*s, zo)), bm.verts.new((ao*c, bo*s, z0))))
    for k in range(n):
        A, B = vs[k], vs[(k + 1) % n]
        for q in ((A[0], B[0], B[1], A[1]), (A[1], B[1], B[2], A[2]), (A[2], B[2], B[3], A[3]), (A[3], B[3], B[0], A[0])):
            bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm, m)
def disc(name, a, b, z, m, n=160):
    bm = bmesh.new(); vs = [bm.verts.new((a * math.cos(k / n * tau), b * math.sin(k / n * tau), z)) for k in range(n)]
    bm.faces.new(vs); return obj(name, bm, m)

box("Tanah", (3000, 3000, 0.1), (0, 0, -0.1), m_luar)

AI, BI, W = 7.0, 4.6, 2.2
disc("Rumput dalam", AI, BI, 0.005, m_pitch)                 # rumput di dalam lintasan (termasuk area D)
box("Lapangan", (10.4, 6.4, 0.02), (0, 0, 0), m_pitch)
for sz, c in [((10, .06, .005), (0, 3, .02)), ((10, .06, .005), (0, -3, .02)), ((.06, 6, .005), (-5, 0, .02)), ((.06, 6, .005), (5, 0, .02)), ((.06, 6, .005), (0, 0, .02))]:
    box("Garis", sz, c, m_white)
for k in range(32):
    a = k / 32 * tau
    g = box("Lingkaran", (0.2, 0.05, 0.005), (0, 0, 0), m_white); g.location = (0.9 * math.cos(a), 0.9 * math.sin(a), 0.02); g.rotation_euler = (0, 0, a + math.pi / 2)
band("Lintasan", AI, BI, AI + W, BI + W, 0.0, 0.02, m_track)
for k in range(9):
    d = k * W / 8
    band(f"Lajur {k}", AI + d - 0.015, BI + d - 0.015, AI + d + 0.015, BI + d + 0.015, 0.02, 0.024, m_white)

# tribun berundak: tiap baris = riser beton + pijakan berisi kerumunan
A0, B0 = AI + W + 0.4, BI + W + 0.4
band("Dinding tribun", A0 - 0.15, B0 - 0.15, A0, B0, 0, 0.7, m_beton)
def tier(prefix, a0, depth, z0, z1, rows):
    dr, dz = depth / rows, (z1 - z0) / rows
    for i in range(rows):
        a, h = a0 + i * dr, z0 + i * dz
        band(f"{prefix} riser {i}", a, B0 + (a - A0), a + 0.03, B0 + (a - A0) + 0.03, 0, h + dz, m_beton, 128)
        band(f"{prefix} pijak {i}", a + 0.03, B0 + (a - A0) + 0.03, a + dr, B0 + (a - A0) + dr, 0, h + dz, m_crowd, 128)
tier("Bawah", A0, 3.0, 0.7, 2.4, 12)
band("Lorong", A0 + 3.0, B0 + 3.0, A0 + 3.4, B0 + 3.4, 0, 2.45, m_beton)
tier("Atas", A0 + 3.4, 2.6, 2.45, 4.2, 10)
band("Dinding luar", A0 + 6.0, B0 + 6.0, A0 + 6.3, B0 + 6.3, 0, 4.4, m_beton)
# fasad: sirip vertikal, pita kaca, 8 gerbang
m_kaca = flat("Kaca", (0.04, 0.07, 0.10), 0.08, 0.3)
m_sirip = flat("Sirip", (0.80, 0.81, 0.82), 0.4, 0.4)
m_gelap = flat("Gerbang", (0.03, 0.03, 0.035), 0.9)
band("Pita kaca", A0 + 6.31, B0 + 6.31, A0 + 6.34, B0 + 6.34, 3.2, 3.9, m_kaca)
for k in range(140):
    th = k / 140 * tau
    g = box("Sirip", (0.2, 0.06, 4.5), (0, 0, 0), m_sirip)
    g.location = ((A0 + 6.4) * math.cos(th), (B0 + 6.4) * math.sin(th), 0); g.rotation_euler = (0, 0, th)
for k in range(8):
    th = (k + 0.5) / 8 * tau
    g = box("Gerbang", (0.3, 1.4, 1.2), (0, 0, 0), m_gelap)
    g.location = ((A0 + 6.32) * math.cos(th), (B0 + 6.32) * math.sin(th), 0); g.rotation_euler = (0, 0, th)
band("Atap", A0 + 2.2, B0 + 2.2, A0 + 6.6, B0 + 6.6, 5.6, 5.75, m_atap)
for k in range(24):
    th = k / 24 * tau
    p = Vector(((A0 + 6.4) * math.cos(th), (B0 + 6.4) * math.sin(th), 0))
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.12, radius2=0.12, depth=5.6, matrix=Matrix.Translation((0, 0, 2.8)))
    o = obj("Tiang atap", bm, m_steel); o.location = p

# pelataran: jalan aspal keliling + parkir bergaris
band("Jalan", A0 + 7.0, B0 + 7.0, A0 + 10.5, B0 + 10.5, 0.0, 0.01, m_aspal, 128)
for k in range(120):
    th = k / 120 * tau
    g = box("Marka parkir", (0.9, 0.025, 0.004), (0, 0, 0), m_white)
    g.location = ((A0 + 8.75) * math.cos(th), (B0 + 8.75) * math.sin(th), 0.012); g.rotation_euler = (0, 0, th)

# menara lampu
for sx, sy in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
    x, y = sx * (A0 + 8.5) * 0.72, sy * (B0 + 8.5) * 0.72
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.25, radius2=0.15, depth=11, matrix=Matrix.Translation((0, 0, 5.5)))
    o = obj("Menara", bm, m_steel); o.location = (x, y, 0)
    box("Panel lampu", (1.6, 0.25, 0.9), (x, y, 11), m_white)

def h(n): v = math.sin(n * 127.1) * 43758.5453; return v - math.floor(v)
# pohon peneduh di luar jalan (posisi deterministik)
n = 0
for ring, (a, b, cnt) in enumerate([(A0 + 12, B0 + 12, 60), (A0 + 15, B0 + 15, 70)]):
    for j in range(cnt):
        th = (j + 0.5 * ring + 0.3 * h(n)) / cnt * tau; r = 1 + (h(n + 50) - 0.5) * 0.08; s = 0.7 + h(n + 99) * 0.5
        x, y = a * r * math.cos(th), b * r * math.sin(th)
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.08 * s, radius2=0.06 * s, depth=0.8 * s, matrix=Matrix.Translation((0, 0, 0.4 * s)))
        obj("Batang", bm, m_trunk).location = (x, y, 0)
        bm = bmesh.new()
        for j, (ox, oy, oz, rr) in enumerate([(0, 0, 1.2, 0.7), (0.35, 0.15, 1.0, 0.5), (-0.3, -0.2, 1.05, 0.55)]):   # mahkota 3 gumpal
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=rr * s, matrix=Matrix.Translation((ox * s, oy * s, oz * s)) @ Matrix.Diagonal((1, 1, 0.8, 1)))
        for f in bm.faces: f.smooth = True
        obj("Daun", bm, m_leaf[n % 3]).location = (x, y, 0)
        n += 1
# kota di kejauhan: gedung berjendela + atap mesin
for k in range(90):
    th = k / 90 * tau; r = 60 + h(k) * 60
    gw, gd, gh = 3 + h(k + 3) * 5, 3 + h(k + 7) * 5, 4 + h(k + 11) * 22
    x, y = r * math.cos(th), r * math.sin(th)
    box("Gedung", (gw, gd, gh), (x, y, 0), m_kota[k % 3])
    box("Atap mesin", (gw * 0.4, gd * 0.4, 0.8), (x, y, gh), m_beton)

# ---- detail tambahan ----
def emit(name, c, s=2.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = bsdf_of(m)
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = s
    return m
# gawang (tiang + mistar) di kedua ujung
for sx in (-1, 1):
    x = sx * 5.0
    for y in (-0.37, 0.37):
        box("Tiang gawang", (0.03, 0.03, 0.24), (x, y, 0.02), m_white)
    box("Mistar", (0.03, 0.77, 0.03), (x, 0, 0.25), m_white)
    box("Jaring", (0.2, 0.74, 0.22), (x + sx * 0.12, 0, 0.02), flat("Jaring", (0.8, 0.8, 0.8), 0.9))
# papan LED keliling lapangan (di tepi dalam lintasan)
m_led = [emit("LED merah", (0.9, 0.12, 0.08)), emit("LED biru", (0.08, 0.3, 0.9)), emit("LED kuning", (0.95, 0.7, 0.05))]
for k in range(36):
    th = (k + 0.5) / 36 * tau
    g = box("Papan LED", (0.9, 0.03, 0.1), (0, 0, 0), m_led[k % 3])
    g.location = ((AI - 0.25) * math.cos(th), (BI - 0.25) * math.sin(th), 0.0)
    g.rotation_euler = (0, 0, th + math.pi / 2)
# garis start/finish di lintasan (sisi depan)
box("Garis finish", (0.06, W, 0.004), (0, -(BI + W / 2), 0.025), m_white)
for i in range(8):
    box("Nomor lajur", (0.18, 0.12, 0.004), (0.35, -(BI + (i + 0.5) * W / 8), 0.025), m_white)
# rangka baja radial di atas atap
for k in range(48):
    th = k / 48 * tau
    r0, r1 = A0 + 2.2, A0 + 6.6
    mid = (r0 + r1) / 2
    g = box("Rangka atap", (r1 - r0, 0.06, 0.12), (0, 0, 0), m_steel)
    g.location = (mid * math.cos(th), (mid - A0 + B0) * math.sin(th), 5.75); g.rotation_euler = (0, 0, th)
# mobil di parkir (warna & posisi deterministik)
m_ban = flat("Ban", (0.02, 0.02, 0.02), 0.8)
car_cols = [flat(f"Mobil {i}", c, 0.25, 0.6) for i, c in enumerate(
    [(0.85, 0.85, 0.85), (0.08, 0.08, 0.09), (0.55, 0.05, 0.05), (0.15, 0.25, 0.55), (0.6, 0.6, 0.62)])]
for k in range(120):
    if h(k + 300) < 0.45: continue
    th = (k + 0.5) / 120 * tau
    r = A0 + 8.75 + (0.6 if k % 2 else -0.6)
    car = bpy.data.objects.new("Mobil", None); col.objects.link(car)
    car.location = (r * math.cos(th), (r - A0 + B0) * math.sin(th), 0.0); car.rotation_euler = (0, 0, th + math.pi / 2)
    box("Bodi", (0.44, 0.19, 0.07), (0, 0, 0.03), car_cols[k % 5]).parent = car
    box("Kabin", (0.24, 0.17, 0.06), (-0.02, 0, 0.10), m_kaca).parent = car
    bm = bmesh.new()
    for wx in (-0.14, 0.14):
        for wy in (-0.095, 0.095):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.035, radius2=0.035, depth=0.03,
                                  matrix=Matrix.Translation((wx, wy, 0.035)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    obj("Roda", bm, m_ban).parent = car
# awan (elipsoid pipih putih di langit jauh)
m_cloud = flat("Awan", (0.95, 0.96, 0.98), 1.0)
# Kamera melihat ke arah ±119°, tepi atas frame hanya ±5° di atas cakrawala:
# awan diletakkan jauh (r 900–1500) dan rendah (1,5–4,5° di atas mata kamera) supaya masuk frame.
CAM_Z = 13.5
for k in range(16):
    th = math.radians(98 + k * 2.7 + h(k + 500) * 2); r = 900 + h(k + 520) * 600
    el = math.radians(1.5 + h(k + 540) * 3.0)
    sz = r * (0.022 + 0.014 * h(k + 560))
    bm = bmesh.new()
    for j in range(5):
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=sz * (0.7 + 0.5 * h(k * 7 + j)),
            matrix=Matrix.Translation(((j - 2) * sz * 1.1, h(k + j) * sz * 0.5, h(k * 3 + j) * sz * 0.35)) @ Matrix.Diagonal((1.5, 1, 0.42, 1)))
    for f in bm.faces: f.smooth = True
    o = obj("Awan", bm, m_cloud); o.location = (r * math.cos(th), r * math.sin(th), CAM_Z + r * math.tan(el))

# pegunungan jauh: siluet bergelombang (fungsi sinus, deterministik)
m_gunung = flat("Gunung", (0.10, 0.17, 0.15), 0.9)
bm = bmesh.new(); top, bot = [], []
NM = 360
for k in range(NM):
    th = k / NM * tau
    r = 2000 + 250 * math.sin(th * 5 + 1)
    hh = 70 + 45 * math.sin(th * 3 + 1) + 30 * math.sin(th * 11 + 2) + 15 * math.sin(th * 29)
    bot.append(bm.verts.new((r * math.cos(th), r * math.sin(th), -5)))
    top.append(bm.verts.new((r * math.cos(th), r * math.sin(th), max(15, hh))))
for k in range(NM):
    j = (k + 1) % NM
    bm.faces.new((bot[k], bot[j], top[j], top[k]))
obj("Gunung", bm, m_gunung)

# kabut jarak di material (pengganti world volume yang membuat EEVEE hitam)
HAZE = (0.60, 0.68, 0.78)
def add_haze(m, d0, d1, amt):
    N, L = m.node_tree.nodes, m.node_tree.links; b = bsdf_of(m); inp = b.inputs["Base Color"]
    cdn = N.new("ShaderNodeCameraData"); mr = N.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = d0; mr.inputs["From Max"].default_value = d1
    mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = amt
    L.new(cdn.outputs["View Distance"], mr.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
    fac = [s for s in mx.inputs if s.type == "VALUE"][0]
    ca, cb = [s for s in mx.inputs if s.type == "RGBA"][:2]
    out = [s for s in mx.outputs if s.type == "RGBA"][0]
    if inp.is_linked: L.new(inp.links[0].from_socket, ca)
    else: ca.default_value = inp.default_value
    cb.default_value = (*HAZE, 1)
    L.new(mr.outputs["Result"], fac); L.new(out, inp)
add_haze(m_luar, 40, 1500, 0.8)
for mk in m_kota: add_haze(mk, 40, 400, 0.55)
add_haze(m_gunung, 500, 2400, 0.85)
for ml in m_leaf: add_haze(ml, 40, 400, 0.5)

# bendera sudut + layar skor di ujung barat
m_bendera = flat("Bendera", (0.95, 0.75, 0.05), 0.6)
for sx in (-1, 1):
    for sy in (-1, 1):
        box("Tiang bendera", (0.012, 0.012, 0.15), (sx * 5, sy * 3, 0.02), m_white)
        box("Bendera", (0.05, 0.005, 0.035), (sx * 5 + 0.03, sy * 3, 0.13), m_bendera)
box("Layar skor", (0.15, 3.0, 1.3), (-(A0 + 5.6), 0, 4.4), emit("Layar", (0.15, 0.35, 0.8), 1.2))
box("Rangka layar", (0.25, 3.2, 1.5), (-(A0 + 5.75), 0, 4.3), m_steel)

sun = bpy.data.objects.new("Matahari", bpy.data.lights.new("Matahari", "SUN")); col.objects.link(sun)
sun.data.energy = 3.0; sun.data.angle = math.radians(1.5)
sun.rotation_euler = (math.radians(58), 0, math.radians(35))

tgt = bpy.data.objects.new("T", None); col.objects.link(tgt); tgt.location = (0, 0.5, 0.5)
cd = bpy.data.cameras.new("Cam"); cd.lens = 30; cd.clip_end = 5000   # 600 memotong tanah → garis biru di cakrawala
cam = bpy.data.objects.new("Cam", cd); col.objects.link(cam)
cam.location = tgt.location + Vector((0.55, -1, 0.55)).normalized() * 30
tc2 = cam.constraints.new("TRACK_TO"); tc2.target = tgt; tc2.track_axis = "TRACK_NEGATIVE_Z"; tc2.up_axis = "UP_Y"
sc.camera = cam
bpy.context.view_layer.update()
pts = {"garis": (0, -3.0, 0.03), "tribun": (0, -(B0 - 0.1), 0.7), "lintasan": (0, -(BI + W / 2), 0.03)}
ank = {}
for k, v in pts.items():
    s = world_to_camera_view(sc, cam, Vector(v)); ank[k] = [round(s.x * 1080), round((1 - s.y) * 1920)]
json.dump(ank, open(ANK, "w")); print("ANK", ank)
if not globals().get("BUILD_ONLY"):   # scene.py memakai skrip ini sebagai pembangun dunia saja
    sc.render.filepath = OUT
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"REALIS_OK {ENGINE} {time.time() - t0:.1f}s")
