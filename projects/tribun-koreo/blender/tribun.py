# Tribun suporter koreo, prosedural, satu kamera terkunci. Jalankan di Blender dengan STAGE (1-7) dan OUT (png).
#   STAGE=4; OUT="/abs/langkah-4.png"; exec(open(".../tribun.py").read())
# 1 kotak abu  2 warna  3 material  4 lampu malam  5 koreo  6 flare + asap  7 DOF + kamera maju
import bpy, random, math
from mathutils import Vector

STAGE = globals().get("STAGE", 7)
OUT = globals().get("OUT", None)
RES = globals().get("RES", 100)
ROWS, D, R, HW = 16, 0.85, 0.45, 18.0
NAVY, RED, CREAM = (0.004, 0.006, 0.016), (0.80, 0.055, 0.025), (0.90, 0.87, 0.80)

sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
    for d in list(coll):
        if d.users == 0: coll.remove(d)

# ---------- geometri ----------
class MB:
    def __init__(s): s.v, s.f, s.cols = [], [], {}
    def box(s, x0, x1, y0, y1, z0, z1, **cols):
        b = len(s.v)
        s.v += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        s.f += [(b, b+3, b+2, b+1), (b+4, b+5, b+6, b+7), (b, b+1, b+5, b+4), (b+1, b+2, b+6, b+5), (b+2, b+3, b+7, b+6), (b+3, b, b+4, b+7)]
        for k, c in cols.items(): s.cols.setdefault(k, []).extend([c] * 6)
    def obj(s, name):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.update()
        for k, cl in s.cols.items():
            a = me.attributes.new(k, 'FLOAT_COLOR', 'FACE'); a.data.foreach_set('color', [x for c in cl for x in (*c, 1.0)])
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o

st = MB()
for r in range(ROWS): st.box(-HW, HW, r * D, (r + 1) * D, -0.6, (r + 1) * R)
st.box(-HW - 2, HW + 2, ROWS * D, ROWS * D + 0.4, -0.6, ROWS * R + 5.4)        # dinding belakang
st.box(-HW - 2, HW + 2, 3.5, ROWS * D + 0.4, ROWS * R + 5.0, ROWS * R + 5.4)   # atap
st.box(-HW, HW, -0.4, 0.0, -0.6, 1.2)                                          # dinding depan
for x in (-HW - 0.3, HW):                                                      # dinding samping
    st.box(x, x + 0.3, -0.4, ROWS * D, -0.6, ROWS * R + 5.0)
stand = st.obj("Tribun")

fe = MB()
x = -HW
while x < HW: fe.box(x, x + 0.045, -0.26, -0.22, 1.2, 3.5); x += 0.24
for z in (2.3, 3.45): fe.box(-HW, HW, -0.27, -0.21, z, z + 0.06)
fence = fe.obj("Pagar")

rnd = random.Random(7)
SHIRT = [(0.02, 0.025, 0.05), (0.55, 0.05, 0.03), (0.75, 0.75, 0.72), (0.03, 0.03, 0.03), (0.25, 0.27, 0.3), (0.06, 0.12, 0.35)]
def koreo(u, v):   # u 0..1 kiri-kanan, v 0..1 bawah-atas: merah, lingkaran krem besar berisi navy, pita krem atas, pita navy bawah
    du, dv = (u - 0.5) * 3.2, (v - 0.52) * 1.0
    d = math.hypot(du, dv)
    if v < 0.10: return NAVY
    if v > 0.88: return CREAM
    if d < 0.22: return NAVY
    if d < 0.36: return CREAM
    return RED
fa = MB(); FAN = []; SKIN = (0.45, 0.28, 0.18)
for r in range(ROWS):
    x = -HW + 0.35
    while x < HW - 0.3:
        if abs(((x + HW) % 9.0) - 4.5) < 0.45: x += 0.55; continue        # tangga
        jx, h = rnd.uniform(-0.06, 0.06), rnd.uniform(0.9, 1.1)
        z0, y = (r + 1) * R, r * D + 0.42 + rnd.uniform(-0.05, 0.05)
        sh = rnd.choice(SHIRT); kc = koreo((x + HW) / (2 * HW), r / (ROWS - 1))
        k2 = tuple(c * rnd.uniform(0.85, 1.05) for c in kc)
        FAN.append((x + jx, r, y, z0 + 1.0 * h))
        # badan & kepala tetap warna baju; mosaik koreo hanya dari kartu (kartu naik = koreo terbentang)
        fa.box(x + jx - 0.21, x + jx + 0.21, y - 0.14, y + 0.14, z0, z0 + 0.75 * h, biasa=sh, koreo=sh)
        fa.box(x + jx - 0.12, x + jx + 0.12, y - 0.12, y + 0.12, z0 + 0.75 * h, z0 + 1.0 * h, biasa=SKIN, koreo=SKIN)
        if STAGE >= 5: fa.box(x + jx - 0.27, x + jx + 0.27, y - 0.22, y - 0.18, z0 + 0.85 * h, z0 + 1.8 * h, biasa=sh, koreo=k2)  # kartu koreo
        x += 0.55
fans = fa.obj("Suporter")
SC = []   # syal diputar di atas kepala (langkah 6-7), tiap suporter kedua. Dimatikan atas permintaan user (8 Des 2026); SYAL=True untuk menyalakan.
if globals().get("SYAL", False) and STAGE >= 6:
    sm = MB()
    for j, (fx, r, y, zt) in enumerate(FAN):
        if j % 2 or r < 1: continue
        SC.append(j); sm.box(0.0, 1.3, -0.03, 0.03, -0.08, 0.08, c=(CREAM if (j // 2) % 3 else NAVY))   # poros di ujung = tangan
    scarf = sm.obj("Syal")

bpy.ops.mesh.primitive_plane_add(size=200, location=(0, -60, -0.6)); pitch = bpy.context.object; pitch.name = "Lapangan"

flags = []; FLAGS = []; FLARES = []
def flag_co(fx, u, w, k, t):
    return (fx + (u - 0.5) * 6.0, 2.5 + w * 3.5 + 0.35 * math.sin(u * 7 + k - t * 3.0),
            3.0 + w * 3.2 + 0.45 * math.sin(u * 5.5 + w * 3 + k * 2 - t * 3.6))
if STAGE >= 3:   # spanduk di dinding depan
    sp = MB(); x = -HW; i = 0
    while x < HW - 0.1:
        w = 4.2 if i % 2 == 0 else 3.0
        sp.box(x + 0.1, min(x + w, HW) - 0.1, -0.47, -0.42, 0.0, 1.1, c=(RED, CREAM, NAVY)[i % 3]); x += w; i += 1
    flags.append(sp.obj("Spanduk"))
if STAGE >= 5:   # dua bendera raksasa melambai di atas tribun
    for k, (fx, col) in enumerate(((-7.5, CREAM), (8.0, RED))):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=20, size=1, location=(0, 0, 0))
        g = bpy.context.object; g.name = f"Bendera{k}"
        uv = [(v.co.x + 0.5, v.co.y + 0.5) for v in g.data.vertices]; FLAGS.append((g, fx, k, uv))
        for v, (u, w) in zip(g.data.vertices, uv): v.co = Vector(flag_co(fx, u, w, k, 0.0))
        a = g.data.attributes.new("c", 'FLOAT_COLOR', 'FACE'); a.data.foreach_set('color', [x for _ in g.data.polygons for x in (*col, 1)])
        bpy.ops.object.shade_smooth(); flags.append(g)

# ---------- material ----------
def mat(name, col=(0.6, 0.6, 0.6), rough=0.8, metal=0.0, attr=None, sheen=0.0, bump=0.0, vary=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if "Sheen Weight" in b.inputs: b.inputs["Sheen Weight"].default_value = sheen
    src = None
    if attr:
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = attr; src = at.outputs["Color"]
    if vary or bump:
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 8.0
        if vary:
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = vary
            mx.inputs[6].default_value = (*col, 1) if src is None else (1, 1, 1, 1)
            if src is not None: nt.links.new(src, mx.inputs[6])
            nt.links.new(nz.outputs["Color"], mx.inputs[7]); src = mx.outputs[2]
        if bump:
            bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump
            nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    if src is not None: nt.links.new(src, b.inputs["Base Color"])
    return m
def assign(o, m): o.data.materials.clear(); o.data.materials.append(m)
if STAGE == 1:
    clay = mat("Clay")
    for o in (stand, fence, fans, pitch, *flags): assign(o, clay)
elif STAGE == 2:
    assign(stand, mat("Beton", (0.5, 0.5, 0.5), 0.6)); assign(fence, mat("Besi", (0.25, 0.26, 0.28), 0.6))
    assign(fans, mat("Baju", attr="biasa", rough=0.6)); assign(pitch, mat("Rumput", (0.06, 0.25, 0.05), 0.7))
    for f in flags: assign(f, mat("Kain", attr="c", rough=0.6))
else:
    assign(stand, mat("Beton", (0.42, 0.41, 0.39), 0.9, bump=0.35, vary=0.45))
    assign(fence, mat("Besi", (0.55, 0.56, 0.58), 0.32, metal=1.0))
    assign(fans, mat("Baju", attr="koreo" if STAGE >= 5 else "biasa", rough=0.75, sheen=0.6, vary=0.15))
    assign(pitch, mat("Rumput", (0.04, 0.2, 0.04), 0.85, bump=0.2, vary=0.3))
    for f in flags: assign(f, mat("Kain", attr="c", rough=0.7, sheen=0.8, bump=0.1))
    if SC: assign(scarf, mat("Syal", attr="c", rough=0.7, sheen=0.8))

# ---------- dunia & cahaya ----------
w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
def aim(o, tgt): o.rotation_euler = (Vector(tgt) - o.location).to_track_quat('-Z', 'Y').to_euler()
def light(kind, name, loc, tgt, power, col=(1, 1, 1), size=None, spot=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = power; ld.color = col
    if size is not None:
        if kind == 'AREA': ld.size = size
        else: ld.shadow_soft_size = size
    if spot: ld.spot_size, ld.spot_blend = spot
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
    if tgt: aim(o, tgt)
    return o
def volume(name, loc, scale, density, noise=False, col=(0.8, 0.8, 0.8), emit=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); c = bpy.context.object; c.name = name; c.scale = scale
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED": nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (*col, 1); v.inputs["Anisotropy"].default_value = 0.45
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    if emit: v.inputs["Emission Color"].default_value = (*emit[0], 1); v.inputs["Emission Strength"].default_value = emit[1]
    if noise:
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.22; nz.inputs["Detail"].default_value = 6
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.48; cr.color_ramp.elements[1].position = 0.78
        mu = nt.nodes.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = density
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], mu.inputs[0]); nt.links.new(mu.outputs[0], v.inputs["Density"])
    else: v.inputs["Density"].default_value = density
    c.data.materials.append(m); return c

if STAGE <= 3:
    bg.inputs["Color"].default_value = (0.5, 0.5, 0.5, 1) if STAGE == 1 else (0.35, 0.5, 0.75, 1); bg.inputs["Strength"].default_value = 0.6
    light('SUN', "Matahari", (0, -10, 20), (0.5, 6, 0), 3.5, (1, 0.96, 0.9), size=None)
    bpy.data.lights["Matahari"].angle = math.radians(3)
else:
    bg.inputs["Color"].default_value = (*NAVY, 1); bg.inputs["Strength"].default_value = 1.0
    key = 6000 if STAGE >= 6 else 14000
    light('AREA', "Menara", (6, -40, 28), (0, 6, 4), key * 4, (0.85, 0.9, 1.0), size=12)
    for i, x in enumerate((-14, -7, 0, 7, 14)):
        light('SPOT', f"Sorot{i}", (x, 3.6, ROWS * R + 4.8), (x * 0.6 + 2, -6 - (i % 2) * 6, -0.6), 9000, (0.92, 0.95, 1.0), size=0.25, spot=(math.radians(18), 0.25))
    volume("Kabut", (0, -6, 6), (60, 50, 16), 0.012)
if STAGE >= 6:
    rf = random.Random(3)
    for i in range(14):
        r = rf.randint(2, 13); x = rf.uniform(-16, 16); z = (r + 1) * R + 1.5
        FLARES.append(light('POINT', f"Flare{i}", (x, r * D + 0.2, z), None, rf.uniform(5000, 9000), (1.0, 0.22, 0.06), size=0.08))
        FLARES[-1].data.use_shadow = False   # 14 flare bayangan penuh -> "Shadow buffer full"
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(x, r * D + 0.2, z)); s = bpy.context.object
        em = bpy.data.materials.new("FlareCore"); em.use_nodes = True
        b = next(n for n in em.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Emission Color"].default_value = (1, 0.12, 0.03, 1); b.inputs["Emission Strength"].default_value = 14; s.data.materials.append(em)
    if STAGE >= 7:   # asap ditipiskan & dinaikkan ke bawah atap supaya koreo terbaca; sorot tengah menerangi lingkaran koreo
        volume("Asap", (0, 9, 11.5), (40, 10, 5), 0.18, noise=True, col=(0.75, 0.72, 0.7), emit=((1, 0.3, 0.1), 0.015))
        light('SPOT', "SorotKoreo", (0, -12, 16), (0, 7, 4.5), 60000, (1.0, 0.95, 0.9), size=0.5, spot=(math.radians(28), 0.4))
    else:
        volume("Asap", (0, 7, 9.5), (40, 14, 9), 0.35, noise=True, col=(0.75, 0.72, 0.7), emit=((1, 0.3, 0.1), 0.05))

# ---------- kamera & render ----------
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.lens = 26
if STAGE >= 7:
    cam.location = (2.6, -10.5, 2.6); aim(cam, (-0.8, 7, 6.2))
    cd.dof.use_dof = True; cd.dof.focus_distance = 15.0; cd.dof.aperture_fstop = 1.6
else:
    cam.location = (4.0, -16.0, 2.2); aim(cam, (-1.0, 7, 5.6))
r = sc.render
try: r.engine = 'BLENDER_EEVEE'
except TypeError as e: print("engine:", e)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, RES
try: sc.eevee.taa_render_samples = 48; sc.eevee.volumetric_tile_size = '4'; sc.eevee.volumetric_samples = 96
except Exception as e: print("eevee:", e)
try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("look:", e)
print("faces suporter:", len(fans.data.polygons))

# ---------- animasi suporter: animate(t) dipanggil per frame oleh anim.py / push.py (deterministik dari t) ----------
import numpy as np
_me = fans.data; PER = 24 if STAGE >= 5 else 16
_B = np.empty(len(_me.vertices) * 3, np.float32); _me.vertices.foreach_get('co', _B); _B = _B.reshape(-1, PER, 3)
_FX = np.array([f[0] for f in FAN], np.float32); _FR = np.array([f[1] for f in FAN], np.float32)
_U = (_FX + HW) / (2 * HW); _PH = (np.abs(np.sin(np.arange(len(FAN)) * 127.1 + 311.7)) * 43758.5453) % 1.0
_FLE = [(o, o.data.energy) for o in FLARES]
if SC:
    _sme = scarf.data; _SJ = np.array(SC)
    _SL = np.empty(len(_sme.vertices) * 3, np.float32); _sme.vertices.foreach_get('co', _SL); _SL = _SL.reshape(-1, 8, 3)
    _SCC = np.array([(FAN[j][0], FAN[j][2] - 0.1, FAN[j][3] + 0.95) for j in SC], np.float32)   # di atas kartu koreo
    _SP = _PH[_SJ]
def _ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def animate(t):
    co = _B.copy(); rip = 0.0; lift = None
    if STAGE == 5:     # kartu dibentangkan: gelombang kiri -> kanan, lalu ombak kecil di mosaik
        form = _ss((t - 0.25 - _U * 1.3) / 0.45)
        band = np.exp(-((_U - ((t - 2.2) * 0.55)) / 0.07) ** 2) * (t > 2.0)     # ombak kartu: pita turun-naik melintas kiri -> kanan
        lift = form * (1 - 0.9 * band)
        rip = 0.18 * np.sin(2 * np.pi * (t * 0.9 - _U * 1.6)) * form
        jump = 0.06 * np.abs(np.sin(np.pi * (t * 1.3 + _PH))) + 0.25 * band
    elif STAGE >= 6:   # satu tribun lompat, baris demi baris
        lift = np.ones_like(_U)
        rip = 0.12 * np.sin(2 * np.pi * (t * 0.9 - _U * 1.6))
        jump = 0.38 * np.abs(np.sin(np.pi * (t * 1.7 + _FR * 0.12 + _PH * 0.35)))
    else:
        jump = 0.015 * np.abs(np.sin(np.pi * (t * 0.8 + _PH)))
    co[:, :, 2] += jump[:, None]
    if PER == 24:
        H = _B[:, 20, 2] - _B[:, 16, 2]
        bot = co[:, 16:20, 2] + np.asarray(rip)[..., None] if np.ndim(rip) else co[:, 16:20, 2]
        co[:, 16:20, 2] = bot
        co[:, 20:24, 2] = bot + (H * np.maximum(lift, 0.02))[:, None]
    _me.vertices.foreach_set('co', co.ravel()); _me.update()
    if SC:   # syal berputar ±1,5 putaran/dtk, bidang putar dimiringkan supaya terbaca dari depan
        a = (t * 1.5 + _SP) * 2 * np.pi; ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]
        lx, ly, lz = _SL[..., 0], _SL[..., 1], _SL[..., 2]
        X = lx * ca + _SCC[:, 0:1]
        Y = ly + lx * sa * 0.35 + _SCC[:, 1:2]
        Z = lz + lx * sa * 0.85 + _SCC[:, 2:3] + 0.35 + np.asarray(jump)[_SJ][:, None]
        _sme.vertices.foreach_set('co', np.stack([X, Y, Z], -1).astype(np.float32).ravel()); _sme.update()
    for g, fx, k, uv in FLAGS:
        g.data.vertices.foreach_set('co', [c for (u, w) in uv for c in flag_co(fx, u, w, k, t)]); g.data.update()
    for i, (o, e) in enumerate(_FLE):
        o.data.energy = e * (0.7 + 0.3 * math.sin(t * 21 + i * 7.3) * math.sin(t * 13.7 + i * 2.1))
if OUT:
    r.filepath = OUT; r.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True); print("render ->", OUT)
