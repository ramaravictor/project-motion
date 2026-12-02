# Tambah lingkungan di luar stadion: rumput bertekstur (strip potong + petak alami) + cincin pohon.
# Latar bawah tidak lagi satu bidang datar polos. Pelataran tanah di sekitar stadion tetap ada.
#
# Latar belakang:  blender -b stadion-babN.blend -P perbaiki_latar.py -P export_render.py -- "Stadion Bab N"
# Di Blender hidup: SCENE = "Stadion Bab 2"; exec(open(path).read())
import bpy, bmesh, math, sys
from mathutils import Matrix, Vector

if "SCENE" not in globals():
    SCENE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else None
sc = bpy.data.scenes[SCENE]
col = sc.collection
tau = math.tau
PFX = "LATAR "

# hapus versi sebelumnya (boleh dijalankan ulang)
for o in [o for o in sc.objects if o.name.startswith(PFX)]:
    bpy.data.objects.remove(o, do_unlink=True)

def get_mat(name, build):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name); m.use_nodes = True; build(m)
    return m

def build_grass(m):
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 0.85
    tc = N.new("ShaderNodeTexCoord")
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 0.18; noise.inputs["Detail"].default_value = 4
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.10, 0.36, 0.12, 1)
    ramp.color_ramp.elements[1].color = (0.30, 0.55, 0.16, 1)
    wave = N.new("ShaderNodeTexWave"); wave.inputs["Scale"].default_value = 0.09
    try: wave.wave_profile = "SAW"
    except Exception: pass
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.22
    gain = N.new("ShaderNodeValToRGB")
    gain.color_ramp.elements[0].color = (0.82, 0.82, 0.82, 1); gain.color_ramp.elements[1].color = (1, 1, 1, 1)
    L.new(tc.outputs["Object"], noise.inputs["Vector"]); L.new(tc.outputs["Object"], wave.inputs["Vector"])
    L.new(noise.outputs["Fac"], ramp.inputs["Fac"]); L.new(wave.outputs["Fac"], gain.inputs["Fac"])
    L.new(ramp.outputs["Color"], mix.inputs["A"]); L.new(gain.outputs["Color"], mix.inputs["B"])
    L.new(mix.outputs["Result"], b.inputs["Base Color"])

def simple(c, rough=0.8):
    def f(m):
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough
    return f

m_grass = get_mat("Latar Rumput", build_grass)
m_leaf = [get_mat("Latar Daun A", simple((0.08, 0.32, 0.12))), get_mat("Latar Daun B", simple((0.16, 0.42, 0.14))),
          get_mat("Latar Daun C", simple((0.05, 0.26, 0.15)))]
m_trunk = get_mat("Latar Batang", simple((0.36, 0.22, 0.12)))
m_path = get_mat("Latar Jalan", simple((0.72, 0.70, 0.66), 0.9))

def mesh_obj(name, bm, mats):
    me = bpy.data.meshes.new(PFX + name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(PFX + name, me); col.objects.link(ob); return ob

# cincin rumput: dari tepi pelataran (elips 12.5 x 10.5) sampai 60 m
def annulus(name, ai, bi, ao, bo, z, mat, n=128):
    bm = bmesh.new(); inner, outer = [], []
    for k in range(n):
        th = k / n * tau
        inner.append(bm.verts.new((ai * math.cos(th), bi * math.sin(th), z)))
        outer.append(bm.verts.new((ao * math.cos(th), bo * math.sin(th), z)))
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((inner[k], outer[k], outer[j], inner[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, [mat])

annulus("Rumput", 12.5, 10.5, 45, 45, 0.004, m_grass)   # ≤45 m: diorama bab 4 ada di y = -60
annulus("Jalan", 11.6, 9.6, 12.5, 10.5, 0.006, m_path)     # jalan setapak keliling

# pohon: posisi deterministik (tanpa random)
def h(n):
    x = math.sin(n * 127.1) * 43758.5453
    return x - math.floor(x)

def tree(k, x, y, s):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.12 * s, radius2=0.1 * s, depth=0.7 * s,
                          matrix=Matrix.Translation((0, 0, 0.35 * s)))
    t = mesh_obj(f"Batang {k}", bm, [m_trunk]); t.location = (x, y, 0)
    bm = bmesh.new()
    if k % 3 == 0:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.75 * s, radius2=0, depth=1.9 * s,
                              matrix=Matrix.Translation((0, 0, 1.55 * s)))
    else:
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.7 * s, matrix=Matrix.Translation((0, 0, 1.25 * s)))
    for f in bm.faces: f.smooth = True
    c = mesh_obj(f"Daun {k}", bm, [m_leaf[k % 3]]); c.location = (x, y, 0)

n = 0
for ring, (a, b, count) in enumerate([(14.5, 12.5, 34), (18.0, 16.0, 44), (23.0, 21.0, 52)]):
    for j in range(count):
        th = (j + 0.5 * ring + 0.35 * h(n)) / count * tau
        r = 1 + (h(n + 50) - 0.5) * 0.12
        tree(n, a * r * math.cos(th), b * r * math.sin(th), 0.85 + h(n + 99) * 0.6)
        n += 1

# bab 1: potongan samping ortho (f 336-465) melihat sepanjang sumbu x, pohon akan jadi siluet di belakang diagram
HIDE = {"Stadion Bab 1": (336, 466)}
if SCENE in HIDE:
    f0, f1 = HIDE[SCENE]
    for o in [o for o in sc.objects if o.name.startswith(PFX)]:
        for f, show in [(0, True), (f0, False), (f1, True)]:
            o.hide_render = not show; o.keyframe_insert("hide_render", frame=f)

print("LATAR_OK", SCENE, "pohon", n)
