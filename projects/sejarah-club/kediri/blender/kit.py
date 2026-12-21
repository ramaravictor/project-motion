# Alat bersama untuk semua dunia video Persik Kediri (diambil dari skill blender-video-3d/scripts/stadion.py).
# Dipakai lewat exec(open(kit.py).read()) dari builder dunia (lift.py, brawijaya.py, ...).
import bpy, math, numpy as np
from mathutils import Vector

sc = bpy.context.scene
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

def hsh(i): x = np.sin(np.asarray(i, float) * 12.9898 + 78.233) * 43758.5453; return x - np.floor(x)
def lin(h):  # hex sRGB -> linear
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

SG = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float)
FT = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
Z3 = np.array([0, 0, 1.0])
class Mesh:
    def __init__(s): s.V, s.F, s.C, s.n = [], [], [], 0
    def _col(s, col, k): return np.broadcast_to(np.asarray(col, float).reshape(-1, 3), (k, 3))
    def box8(s, V8, col):
        k = len(V8)
        if not k: return
        s.V.append(V8.reshape(-1, 3)); s.F.append((FT[None] + (s.n + 8 * np.arange(k))[:, None, None]).reshape(-1, 4))
        s.C.append(np.repeat(s._col(col, k), 6, 0)); s.n += 8 * k
    def boxes(s, C, T, N, w, d, h, col):   # C = tengah alas; w sepanjang T, d sepanjang N
        C = np.asarray(C, float).reshape(-1, 3); k = len(C)
        T = np.broadcast_to(np.asarray(T, float).reshape(-1, 3), (k, 3)); N = np.broadcast_to(np.asarray(N, float).reshape(-1, 3), (k, 3))
        w, d, h = [np.broadcast_to(np.asarray(x, float).reshape(-1), (k,)).reshape(-1, 1, 1) for x in (w, d, h)]
        s.box8(C[:, None, :] + SG[None, :, 0:1] * T[:, None, :] * w / 2 + SG[None, :, 1:2] * N[:, None, :] * d / 2 + SG[None, :, 2:3] * Z3 * h, col)
    def box(s, c, size, col):  # kotak sumbu (tengah alas, (w,d,h))
        s.boxes([c], [1, 0, 0], [0, 1, 0], size[0], size[1], size[2], col)
    def bars(s, P, Q, th, col):
        P = np.asarray(P, float).reshape(-1, 3); Q = np.asarray(Q, float).reshape(-1, 3)
        u = Q - P; u = u / np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-6)
        ref = np.where(np.abs(u[:, 2:3]) > .9, np.array([[1., 0, 0]]), np.array([[0, 0, 1.]]))
        v = np.cross(u, ref); v /= np.linalg.norm(v, axis=1, keepdims=True); w = np.cross(u, v); r = th / 2
        cn = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        s.box8(np.stack([P + (a * v + b * w) * r for a, b in cn] + [Q + (a * v + b * w) * r for a, b in cn], 1), col)
    def quads(s, Q, col):
        Q = np.asarray(Q, float); k = len(Q)
        if not k: return
        s.V.append(Q.reshape(-1, 3)); s.F.append(np.arange(4)[None] + s.n + 4 * np.arange(k)[:, None]); s.C.append(s._col(col, k)); s.n += 4 * k
    def obj(s, name, mat):
        V = np.concatenate(s.V).astype(np.float32); F = np.concatenate(s.F).astype(np.int32); C = np.concatenate(s.C).astype(np.float32)
        me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
        me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
        me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32))
        try: me.polygons.foreach_set('loop_total', np.full(len(F), 4, np.int32))
        except Exception: pass
        me.update(calc_edges=True)
        a = me.attributes.new('c', 'FLOAT_COLOR', 'FACE'); a.data.foreach_set('color', np.hstack([C, np.ones((len(C), 1), np.float32)]).ravel())
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat)
        print(f"{name}: {len(F)} face", flush=True); return o

def mat_attr(name, rough=.75, emit_=False, metal=0.0, vary=0.0, bump=0.0, nscale=1.0, spec=0.5, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = 'c'
    if emit_:
        b.inputs["Base Color"].default_value = (0, 0, 0, 1); nt.links.new(at.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.0
        return m
    src = at.outputs["Color"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs: b.inputs[k].default_value = spec; break
    if coat and "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = coat
    if vary or bump:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = nscale; nz.inputs["Detail"].default_value = 10; nz.inputs["Roughness"].default_value = .6
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        if vary:
            cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (1 - vary, 1 - vary, 1 - vary, 1); cr.color_ramp.elements[1].color = (1, 1, 1, 1)
            nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
            nt.links.new(src, mx.inputs[6]); nt.links.new(cr.outputs["Color"], mx.inputs[7]); src = mx.outputs[2]
        if bump:
            bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump; bm.inputs["Distance"].default_value = .02
            nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(src, b.inputs["Base Color"])
    return m

def mat_emit(name, col, strength=1.0):
    """Material cahaya polos; warna/kuat diubah lewat set_emit (dipakai untuk lampu lantai yang berganti)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = strength
    return m
def set_emit(m, col, strength):
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = strength

def mat_solid(name, col, rough=.5, metal=0.0, spec=.5, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs: b.inputs[k].default_value = spec; break
    if coat and "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = coat
    return m

def aim(o, t): o.rotation_euler = (Vector(t) - o.location).to_track_quat('-Z', 'Y').to_euler()
def lamp(kind, name, loc, tgt, power, col=(1, 1, 1), size=None, spot=None, shadow=True):
    ld = bpy.data.lights.new(name, kind); ld.energy = power; ld.color = col; ld.use_shadow = shadow
    if size is not None:
        if kind == 'AREA': ld.size = size
        elif kind != 'SUN': ld.shadow_soft_size = size
    if spot: ld.spot_size, ld.spot_blend = spot
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
    if tgt: aim(o, tgt)
    return o
def haze(density, col, size=(700, 700, 80), loc=(0, 0, 40)):
    me = bpy.data.meshes.new("Kabut"); c = bpy.data.objects.new("Kabut", me); sc.collection.objects.link(c)
    me.from_pydata([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)], [],
                   [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    c.location, c.scale = loc, size
    m = bpy.data.materials.new("Kabut"); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED": nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (*col, 1); v.inputs["Density"].default_value = density; v.inputs["Anisotropy"].default_value = .5
    nt.links.new(v.outputs[0], out.inputs["Volume"]); me.materials.append(m); return c

def text3d(name, body, size, extrude, mat, loc, rot=(math.pi / 2, 0, 0), font_bold=True):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    cu.materials.append(mat); return o

def world(col, strength=1.0):
    w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (*col, 1); bg.inputs["Strength"].default_value = strength

def setup_render(res=100, samples=64, fmt='PNG'):
    r = sc.render
    try: r.engine = 'BLENDER_EEVEE'
    except TypeError as e: print("engine:", e)
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, res
    ee = sc.eevee
    for k, v in (("taa_render_samples", samples), ("use_raytracing", True), ("ray_tracing_method", 'SCREEN'), ("use_shadows", True), ("shadow_ray_count", 2),
                 ("shadow_step_count", 8), ("use_fast_gi", True), ("fast_gi_method", 'GLOBAL_ILLUMINATION'), ("fast_gi_distance", 6.0),
                 ("volumetric_tile_size", '8'), ("volumetric_samples", 64), ("volumetric_end", 400.0), ("use_volumetric_shadows", True)):
        try: setattr(ee, k, v)
        except Exception as e: print("eevee", k, e)
    try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception as e: print("look:", e)
    r.image_settings.file_format = fmt
    if fmt == 'JPEG': r.image_settings.quality = 90

def camera():
    cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    cd.clip_start, cd.clip_end = .05, 3000
    return cam, cd

def project(cam, p):
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(sc, cam, Vector(p)); return [round(v.x * 1080), round((1 - v.y) * 1920)]
