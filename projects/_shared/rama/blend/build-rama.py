# Rama 3D (Blender -> glTF) untuk Three.js. Karakter: wajah oval, kulit sawo, poni curtain, kacamata tebal,
# alis tebal, kumis tipis; jersey putih + strip bahu emas, kerah navy, lencana emas di dada kiri (AGENTS.md bagian 4).
# Mulut & gigi punya shape key v1..v5 + senyum (lip-sync). Node: Badan, Kepala, Mata_*, Alis_*, Bahu/Siku/Tangan_*.
# Pakai: blender -b --factory-startup -P build-rama.py -- <outdir> [preview]
import bpy, bmesh, math, sys, os, base64
from mathutils import Vector, Matrix

A = sys.argv[sys.argv.index("--") + 1:]
OUT = A[0]; PREVIEW = len(A) > 1 and A[1] == "preview"
tau = math.tau
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection

def lin(hexs):
    c = [int(hexs[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def mat(name, hexs, rough=0.55, metal=0.0, alpha=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(hexs), 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if alpha is not None:
        b.inputs["Alpha"].default_value = alpha
        for k, v in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try: setattr(m, k, v)
            except Exception: pass
    return m
M = dict(skin=mat("Kulit", "DDA27C", 0.6), skinD=mat("Kulit gelap", "C98B66", 0.65), hair=mat("Rambut", "18161A", 0.42),
         frame=mat("Bingkai", "17120F", 0.28), lens=mat("Lensa", "C9D8E6", 0.05, alpha=0.16), white=mat("Jersey", "F3F2EE", 0.72),
         gold=mat("Emas", "C9A24B", 0.32, 0.65), navy=mat("Navy", "1B2650", 0.5), sclera=mat("Putih mata", "F4F1EC", 0.35),
         iris=mat("Iris", "2A1A12", 0.25), shine=mat("Kilau", "FFFFFF", 0.1), mouth=mat("Mulut", "6B2328", 0.6), teeth=mat("Gigi", "F2EFE8", 0.35))

def empty(name, parent, loc):
    o = bpy.data.objects.new(name, None); col.objects.link(o); o.parent = parent; o.location = loc; return o
def mk(name, bm, m, parent, loc=(0, 0, 0), smooth=True, mods=()):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth = smooth
    o.parent = parent; o.location = loc
    for kind, kw in mods:
        md = o.modifiers.new(kind, kind)
        for k, v in kw.items(): setattr(md, k, v)
    return o
def ell(r, s=(1, 1, 1), u=32, v=16):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    for q in bm.verts: q.co = Vector((q.co.x * s[0], q.co.y * s[1], q.co.z * s[2]))
    return bm
def cube(sx, sy, sz):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((sx, sy, sz, 1))); return bm
def cyl(r, h, seg=28, r2=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r2 or r, depth=h); return bm
def sup(w, h, n=28, p=4.0):
    out = []
    for k in range(n):
        th = k / n * tau; c, s = math.cos(th), math.sin(th)
        out.append((w / 2 * math.copysign(abs(c) ** (2 / p), c), h / 2 * math.copysign(abs(s) ** (2 / p), s)))
    return out
BEV = lambda w, seg=4: ("BEVEL", dict(width=w, segments=seg))
SUB = lambda l=1: ("SUBSURF", dict(levels=l, render_levels=l))

root = empty("Rama", None, (0, 0, 0))
body = empty("Badan", root, (0, 0, 0))

# ---------- badan & jersey ----------
bm = cube(1.5, 0.82, 1.35)
for q in bm.verts:
    if q.co.z > 0: q.co.x *= 0.93
mk("Jersey badan", bm, M["white"], body, (0, 0, 0.68), mods=(BEV(0.26), SUB(1)))
mk("Leher", cyl(0.2, 0.42, r2=0.19), M["skinD"], body, (0, 0.02, 1.42), mods=(SUB(1),))
bpy.ops.mesh.primitive_torus_add(major_radius=0.25, minor_radius=0.055, major_segments=40, minor_segments=12)
kerah = bpy.context.active_object; kerah.name = "Kerah"; kerah.data.materials.append(M["navy"])
kerah.parent = body; kerah.location = (0, 0.0, 1.36); kerah.scale = (1.0, 0.86, 0.7)
for p in kerah.data.polygons: p.use_smooth = True
bm = cube(0.15, 0.03, 0.18)   # lencana emas di dada kiri Rama (kanan layar)
for q in bm.verts:
    if q.co.z < 0: q.co.x *= 0.55
mk("Lencana", bm, M["gold"], body, (0.36, -0.414, 1.0), mods=(BEV(0.02, 2),))

# ---------- kepala ----------
head = empty("Kepala", body, (0, 0, 1.5))
RX, RY, RZ, HC = 0.6, 0.558, 0.672, 0.6
bm = ell(1, (RX, RY, RZ), 48, 24)
for q in bm.verts:
    if q.co.z < 0:
        f = (-q.co.z / RZ) ** 1.5; q.co.x *= 1 - 0.2 * f; q.co.y *= 1 - 0.06 * f
mk("Kepala kulit", bm, M["skin"], head, (0, 0, HC))
for s in (-1, 1):
    mk("Telinga", ell(0.12, (0.5, 0.9, 1.3)), M["skin"], head, (s * 0.58, 0.03, 0.6))
mk("Hidung", ell(0.07, (0.95, 1.1, 1.45)), M["skin"], head, (0, -0.565, 0.52))

# mata (node Mata_* diskalakan untuk kedip)
for side, s in (("R", -1), ("L", 1)):
    e = empty("Mata_" + side, head, (s * 0.21, -0.5, 0.65))
    mk("Putih mata " + side, ell(0.08, (1.2, 0.55, 0.85)), M["sclera"], e)
    mk("Iris " + side, ell(0.05, (1.0, 0.35, 1.05)), M["iris"], e, (0, -0.035, -0.003))
    mk("Kilau " + side, ell(0.012), M["shine"], e, (0.018, -0.056, 0.02))
    b = empty("Alis_" + side, head, (s * 0.215, -0.5, 0.835))
    o = mk("Alis " + side, cube(0.22, 0.05, 0.058), M["hair"], b, mods=(BEV(0.022, 3),)); o.rotation_euler.y = s * 0.12

# kacamata: dua bingkai superellipse tebal, jembatan, gagang
def ring(w, h, t):
    bm = bmesh.new(); o_ = [bm.verts.new((x, 0, z)) for x, z in sup(w, h)]; i_ = [bm.verts.new((x, 0, z)) for x, z in sup(w - 2 * t, h - 2 * t)]
    n = len(o_)
    for k in range(n): bm.faces.new((o_[k], o_[(k + 1) % n], i_[(k + 1) % n], i_[k]))
    return bm
def disc(w, h):
    bm = bmesh.new(); bm.faces.new([bm.verts.new((x, 0, z)) for x, z in sup(w, h)]); return bm
gl = empty("Kacamata", head, (0, -0.615, 0.645))
for s in (-1, 1):
    mk("Bingkai", ring(0.38, 0.3, 0.045), M["frame"], gl, (s * 0.215, 0, 0), mods=(("SOLIDIFY", dict(thickness=0.04, offset=0)), BEV(0.008, 2)))
    mk("Lensa", disc(0.3, 0.22), M["lens"], gl, (s * 0.215, 0.004, 0))
    mk("Gagang", cube(0.03, 0.62, 0.035), M["frame"], gl, (s * 0.405, 0.3, 0.03))
mk("Jembatan", cube(0.07, 0.035, 0.04), M["frame"], gl, (0, 0, 0.045))

# kumis tipis: pita melengkung
bm = bmesh.new(); top, bot = [], []
for i in range(15):
    x = -0.13 + 0.26 * i / 14; e_ = 1 - abs(x) / 0.13
    y = x * x * 1.4; zt = 0.012 * (0.4 + e_); zb = -0.012 * (0.4 + e_) - 0.008 * abs(x) / 0.13
    top.append(bm.verts.new((x, y, zt))); bot.append(bm.verts.new((x, y, zb)))
for i in range(14): bm.faces.new((bot[i], bot[i + 1], top[i + 1], top[i]))
mk("Kumis", bm, M["hair"], head, (0, -0.542, 0.405), mods=(("SOLIDIFY", dict(thickness=0.012, offset=0)),))

# mulut + gigi dengan shape key (atas mulut tetap, rahang turun)
MTOP, MY = 0.345, -0.52
VIS = {"v1": (22, 7), "v2": (11, 8), "v3": (15, 12), "v4": (21, 15), "v5": (15, 21)}
def mpos(w, h, smile=0.0, teeth=False):
    pts = sup(w, h, 26, 2.6); zc = MTOP - h / 2; out = []
    for x, z in pts:
        z = zc + z
        if teeth: x *= 0.86; z = max(z, MTOP - 0.36 * h) if h > 0.03 else MTOP
        z += smile * (0.03 * (2 * x / max(w, 1e-3)) ** 2 - 0.006)
        out.append(Vector((x, x * x * 1.3 - (0.003 if teeth else 0), z)))
    return out
def mouth_obj(name, m, teeth):
    BW, BH = 0.22, 0.018
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in mpos(BW, BH, teeth=teeth)])
    o = mk(name, bm, m, head, (0, MY, 0), smooth=False)
    o.shape_key_add(name="Basis")
    for k, (w, h) in VIS.items():
        sk = o.shape_key_add(name=k, from_mix=False)
        for i, p in enumerate(mpos(0.011 * w, 0.016 + 0.0085 * h, teeth=teeth)): sk.data[i].co = p
    sk = o.shape_key_add(name="senyum", from_mix=False)
    for i, p in enumerate(mpos(BW * 1.08, BH, smile=1.0, teeth=teeth)): sk.data[i].co = p
    for kb in o.data.shape_keys.key_blocks[1:]: kb.value = 0.0   # default tertutup; Three.js mengatur bobotnya
    return o
mouth_obj("Mulut", M["mouth"], False); mouth_obj("Gigi", M["teeth"], True)

# rambut: tempurung dipotong mengikuti garis rambut + poni curtain
CX, CY, CZ, CC = 0.659, 0.621, 0.704, 0.66
bm = ell(1, (CX, CY, CZ), 48, 24)
cut = []
for q in bm.verts:
    yn = q.co.y / CY; f = min(1, max(0, -yn / 0.8))
    if q.co.z < -0.40 + 0.62 * f: cut.append(q)
bmesh.ops.delete(bm, geom=cut, context="VERTS")
mk("Rambut", bm, M["hair"], head, (0, 0.015, CC), mods=(("SOLIDIFY", dict(thickness=0.05, offset=1)), SUB(1)))
for x, z, rol, sx in ((-0.36, 0.9, -0.55, 1.0), (-0.2, 0.93, -0.35, 1.1), (-0.05, 0.95, -0.18, 1.0), (0.13, 0.95, 0.2, 1.0), (0.29, 0.93, 0.4, 1.1), (0.42, 0.88, 0.6, 0.9)):
    yv = -CY * math.sqrt(max(0.05, 1 - ((z - CC) / CZ) ** 2 - (x / CX) ** 2)) - 0.01
    o = mk("Poni", ell(0.1, (1.45 * sx, 0.42, 1.55)), M["hair"], head, (x, yv, z)); o.rotation_euler = (0.25, rol, 0)

# ---------- lengan & tangan (ukuran = voxel x 0.47; tangan: jari ke -Z, telapak menghadap depan -Y) ----------
for side, s in (("R", -1), ("L", 1)):
    sh = empty("Bahu_" + side, body, (s * 0.84, 0, 1.26))
    mk("Lengan baju " + side, cyl(0.19, 0.42, r2=0.17), M["white"], sh, (0, 0, -0.12), mods=(BEV(0.07, 3),))
    mk("Manset " + side, cyl(0.175, 0.045), M["gold"], sh, (0, 0, -0.34))
    for yy in (-0.065, 0, 0.065):
        xx = math.sqrt(0.18 ** 2 - yy ** 2) + 0.004
        o = mk("Strip emas " + side, cube(0.012, 0.03, 0.34), M["gold"], sh, (s * xx, yy, -0.13)); o.rotation_euler.y = -s * 0.05
    mk("Lengan atas " + side, cyl(0.105, 0.2), M["skin"], sh, (0, 0, -0.42))
    el = empty("Siku_" + side, sh, (0, 0, -0.48))
    mk("Siku " + side, ell(0.105), M["skin"], el)
    mk("Lengan bawah " + side, cyl(0.1, 0.36, r2=0.085), M["skin"], el, (0, 0, -0.18), mods=(BEV(0.03, 2),))
    hd = empty("Tangan_" + side, el, (0, 0, -0.37))
    mk("Telapak " + side, cube(0.2, 0.1, 0.17), M["skin"], hd, (0, 0, -0.085), mods=(BEV(0.035, 3),))
    jr = empty("Jari_" + side, hd, (0, 0, 0))
    for k, x in enumerate((-0.075, -0.025, 0.025, 0.075)):
        mk("Jari", ell(0.026, (1, 1.05, 3.0 if k in (1, 2) else 2.7)), M["skin"], jr, (x, 0, -0.235))
    mk("Kepal_" + side, cube(0.2, 0.14, 0.09), M["skin"], hd, (0, -0.02, -0.2), mods=(BEV(0.035, 3),))
    mk("Tiga_" + side, cube(0.15, 0.14, 0.09), M["skin"], hd, (-s * 0.028, -0.02, -0.2), mods=(BEV(0.035, 3),))
    ix = empty("Telunjuk_" + side, hd, (s * 0.08, 0, -0.17))
    mk("Telunjuk", ell(0.028, (1, 1.05, 3.0)), M["skin"], ix, (0, 0, -0.08))
    th = empty("Jempol_" + side, hd, (s * 0.118, -0.02, -0.05))
    mk("Jempol", ell(0.032, (1, 1.05, 2.3)), M["skin"], th, (0, 0, -0.06))

os.makedirs(OUT, exist_ok=True)
if PREVIEW:   # render cek dari depan (EEVEE)
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try: sc.render.engine = eng; break
        except TypeError: pass
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (0.12, 0.13, 0.16, 1)
    for loc, e in (((2.5, -5, 4), 900), ((-3, -3, 2), 350), ((0, 4, 3), 500)):
        L_ = bpy.data.lights.new("L", "AREA"); L_.energy = e; L_.size = 3; lo = bpy.data.objects.new("L", L_); col.objects.link(lo); lo.location = loc
        lo.rotation_euler = (Vector((0, 0, 1.6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    for name, loc, tgt, lens in (("depan", (0, -6.6, 1.5), (0, 0, 1.45), 55), ("wajah", (0.9, -3.2, 2.25), (0, 0, 2.1), 70)):
        cam = bpy.data.cameras.new(name); co = bpy.data.objects.new(name, cam); col.objects.link(co); sc.camera = co
        co.location = loc; cam.lens = lens; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x = sc.render.resolution_y = 700; sc.render.filepath = os.path.join(OUT, f"cek-{name}.png")
        bpy.ops.render.render(write_still=True)
    print("PREVIEW_OK")
else:
    props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    kw = {k: v for k, v in dict(export_format="GLB", use_selection=False, export_apply=True, export_morph=True, export_yup=True,
                                export_morph_normal=False, export_animations=False, export_cameras=False, export_lights=False).items() if k in props}
    glb = os.path.join(OUT, "rama-blend.glb")
    bpy.ops.export_scene.gltf(filepath=glb, **kw)
    data = open(glb, "rb").read()
    open(os.path.join(OUT, "rama-blend-model.js"), "w").write("window.RAMA_BLEND_GLB = '" + base64.b64encode(data).decode() + "';\n")
    print("EXPORT_OK", len(data), "bytes", sorted(kw))
