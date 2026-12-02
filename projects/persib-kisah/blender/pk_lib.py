# Helper diorama clay Persib (dipakai lewat exec di Blender MCP).
import bpy, bmesh, math
from mathutils import Vector, Matrix

OUT = "/Users/ramaravictor/rvctr_remotion_demo/projects/persib-kisah/assets/"

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

MATS = {}
def mat(key, hexc, rough=.78, metal=0, emit=0):
    name = "PK " + key
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*srgb(hexc), 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if emit:
            b.inputs["Emission Color"].default_value = (*srgb(hexc), 1)
            b.inputs["Emission Strength"].default_value = emit
    MATS[key] = m; return m

PAL = dict(base="#EFE3CB", ground="#C9B48E", pitch="#4E9A55", stripe="#5BAA62", line="#F7F3EA", stand="#D9CDB6",
           blue="#1E50A0", white="#F4F1EA", navy="#12274D", green="#2B8A3E", wood="#9C6B43", leaf="#5E9B4F",
           road="#8D8A84", houseA="#E8D2B0", houseB="#D98E62", roof="#B5533A", glass="#BFD6EA", yellow="#F2C14E",
           sky="#7FB0FF", red="#C8372D")
for k, v in PAL.items(): mat(k, v)
mat("gold", "#E8B84A", rough=.28, metal=1); mat("lamp", "#FFF3D0", emit=6); mat("flare", "#FF7A3A", emit=5)
mat("glow", "#9CC2FF", emit=3)

def new_scene(name):
    if name in bpy.data.scenes: bpy.data.scenes.remove(bpy.data.scenes[name])
    sc = bpy.data.scenes.new(name); sc.render.film_transparent = True
    try: sc.render.engine = 'BLENDER_EEVEE'
    except TypeError as e: print(e)
    w = bpy.data.worlds.new(name + " W"); sc.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (*srgb("#B9CBE6"), 1); bg.inputs[1].default_value = 0.9
    sun = bpy.data.lights.new(name + " Sun", 'SUN'); sun.energy = 3.2; sun.angle = 0.35; sun.color = srgb("#FFE6C4")
    so = bpy.data.objects.new(name + " Sun", sun); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), 0, math.radians(35))
    return sc

class Builder:
    def __init__(s, sc): s.sc = sc; s.bm = {}
    def b(s, key):
        if key not in s.bm: s.bm[key] = bmesh.new()
        return s.bm[key]
    def box(s, key, c, sz, rotz=0):
        r = bmesh.ops.create_cube(s.b(key), size=1)
        M = Matrix.Translation(c) @ Matrix.Rotation(rotz, 4, 'Z')
        for v in r['verts']: v.co = M @ Vector((v.co.x * sz[0], v.co.y * sz[1], v.co.z * sz[2]))
    def cyl(s, key, r1, r2, h, c, seg=48, sx=1, sy=1):
        r = bmesh.ops.create_cone(s.b(key), cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
        for v in r['verts']: v.co = Vector((v.co.x * sx + c[0], v.co.y * sy + c[1], v.co.z + c[2]))
    def star(s, key, c, r=.5, depth=.15, rotx=math.pi / 2):
        bm = s.b(key); pts = []
        for k in range(10):
            rr = r if k % 2 == 0 else r * .45; a = k / 10 * math.tau + math.pi / 2
            pts.append((math.cos(a) * rr, math.sin(a) * rr))
        M = Matrix.Translation(c) @ Matrix.Rotation(rotx, 4, 'X')
        top = [bm.verts.new(M @ Vector((x, y, depth / 2))) for x, y in pts]
        bot = [bm.verts.new(M @ Vector((x, y, -depth / 2))) for x, y in pts]
        bm.faces.new(top); bm.faces.new(list(reversed(bot)))
        for i in range(10):
            j = (i + 1) % 10; bm.faces.new((top[i], bot[i], bot[j], top[j]))
    def done(s):
        objs = {}
        for k, bm in s.bm.items():
            me = bpy.data.meshes.new(s.sc.name + " " + k); bm.to_mesh(me); bm.free()
            o = bpy.data.objects.new(s.sc.name + " " + k, me); s.sc.collection.objects.link(o)
            o.data.materials.append(MATS[k.split('#')[0]]); objs[k] = o
        return objs

def hsh(*a):
    x = math.sin(sum(v * (12.9898 + i * 7.1) for i, v in enumerate(a))) * 43758.5453
    return x - math.floor(x)

def base_and_pitch(B, r=9, pitch=True):
    B.cyl('ground', r, r, 1.2, (0, 0, -0.6), seg=96); B.cyl('base', r + .05, r + .05, .12, (0, 0, .02), seg=96)
    if not pitch: return
    B.box('pitch', (0, 0, .12), (10.4, 6.6, .1))
    for i in range(0, 10, 2): B.box('stripe', (-5.2 + 1.04 * i + .52, 0, .175), (1.04, 6.6, .012))
    W, H, t = 5.0, 3.1, .06
    for y in (-H, H): B.box('line', (0, y, .19), (2 * W, t, .01))
    for x in (-W, 0, W): B.box('line', (x, 0, .19), (t, 2 * H, .01))
    for sx in (-1, 1):
        for y in (1.6, -1.6): B.box('line', (sx * (W - .8), y, .19), (1.6, t, .01))
        B.box('line', (sx * (W - 1.6), 0, .19), (t, 3.2, .01)); B.box('white', (sx * (W + .15), 0, .4), (.06, 1.4, .5))
    for i in range(40):
        a = i / 40 * math.tau; B.box('line', (.9 * math.cos(a), .9 * math.sin(a), .19), (.08, .08, .01))

def bowl(B, tiers, crowd, lights=True, roof=False, a0=6.5, b0=4.4):
    for k in range(tiers):
        a = a0 + k * .42; b = b0 + k * .42; z = .3 + k * .3
        n = int(2 * math.pi * math.sqrt((a * a + b * b) / 2) / .23)
        for i in range(n):
            th = i / n * math.tau; x, y = a * math.cos(th), b * math.sin(th)
            tz = math.atan2(b * math.cos(th), -a * math.sin(th))
            B.box('stand', (x, y, z / 2), (.25, .44, z), tz)
            key = crowd(th, k, i)
            if key: B.box(key + '#' + str(int(th / math.tau * 24) % 24), (x, y, z + .11), (.13, .13, .22), tz)
    top = .3 + tiers * .3
    if roof:
        a = a0 + tiers * .42 + .1; b = b0 + tiers * .42 + .1; n = 110
        for i in range(n):
            th = i / n * math.tau; tz = math.atan2(b * math.cos(th), -a * math.sin(th))
            B.box('white', (a * math.cos(th) * .96, b * math.sin(th) * .94, top + 1.2), (.7, 1.5, .08), tz)
            if i % 4 == 0: B.box('blue', (a * math.cos(th), b * math.sin(th), (top + 1.2) / 2), (.12, .12, top + 1.2))
    if lights:
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * (a0 + tiers * .42 + .6) * .72, sy * (b0 + tiers * .42 + .6) * .72
                B.box('navy', (x, y, 2.4), (.12, .12, 4.8)); B.box('lamp', (x, y, 4.9), (.8, .2, .45), math.atan2(y, x) + math.pi / 2)

def players(B, pts, key, head='houseA'):
    for (x, y) in pts: B.box(key, (x, y, .42), (.16, .12, .46)); B.box(head, (x, y, .75), (.12, .12, .12))

def cam(sc, name, loc, look, lens=50, res=(1600, 1300)):
    c = bpy.data.cameras.new(name); c.lens = lens; o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); sc.camera = o
    o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100

def render(sc, fn):
    sc.render.filepath = OUT + fn; bpy.ops.render.render(write_still=True, scene=sc.name); print("render", fn)

STD = ((0, -25, 21), (0, .6, -.5))

# ---------- animasi (loop 48 frame, semua periodik supaya bisa diputar berulang) ----------
NF = 48
def mk_obj(sc, name, key, fn):
    bm = bmesh.new(); fn(bm); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(MATS[key]); return o

def _box(bm, c, s):
    r = bmesh.ops.create_cube(bm, size=1)
    for v in r['verts']: v.co = Vector((v.co.x * s[0] + c[0], v.co.y * s[1] + c[1], v.co.z * s[2] + c[2]))

def player(sc, name, key, x, y, gk=False):
    def fn(bm):
        _box(bm, (0, 0, .42), (.18, .13, .48)); _box(bm, (0, 0, .78), (.13, .13, .13))
        if gk: _box(bm, (0, 0, .55), (.42, .08, .06))
    o = mk_obj(sc, name, key, fn); o.location = (x, y, 0); return o

def ball(sc, name):
    def fn(bm): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.09)
    o = mk_obj(sc, name, 'white', fn); return o

def sectors(sc):
    return [(o, int(o.name.split('#')[1].split('.')[0])) for o in sc.objects if '#' in o.name]

def ease(x): return x * x * (3 - 2 * x)

def orbit(sc, tag, R=25, H=21, look=(0, .6, -.5), pose=None, swing=12, res=(1200, 975), wave='wave'):
    """Render 48 frame loop: kamera berayun periodik, penonton bergelombang, pose(i) menggerakkan pemain/bola."""
    import os
    try: sc.eevee.taa_render_samples = 24
    except Exception as e: print(e)
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    os.makedirs(OUT + "o-" + tag, exist_ok=True)
    co = sc.camera; lk = Vector(look); secs = sectors(sc)
    for i in range(NF):
        ph = i / NF
        a = math.radians(swing * math.sin(2 * math.pi * ph))
        co.location = (R * math.sin(a), -R * math.cos(a), H + .6 * math.sin(4 * math.pi * ph))
        co.rotation_euler = (lk - co.location).to_track_quat('-Z', 'Y').to_euler()
        for o, k in secs:
            if wave == 'wave': o.location.z = .16 * max(0, math.sin(2 * math.pi * (ph - k / 24) * 1)) ** 3
            else: o.location.z = .12 * abs(math.sin(2 * math.pi * (ph * 3 + k * .37)))
        if pose: pose(i, ph)
        sc.render.filepath = OUT + f"o-{tag}/f{i:02d}.png"
        bpy.ops.render.render(write_still=True, scene=sc.name)
    print("orbit", tag)

def pass_play(pl, bl, route):
    """Pemain jogging kecil; bola dioper berurutan antar pemain di route (indeks pemain), satu putaran per loop."""
    base = [(o, o.location.x, o.location.y, j) for j, o in enumerate(pl)]
    def pose(i, ph):
        for o, x, y, j in base:
            o.location.x = x + .35 * math.sin(2 * math.pi * (ph + j * .21)); o.location.y = y + .25 * math.cos(2 * math.pi * (ph * 2 + j * .13))
            o.rotation_euler.z = math.sin(2 * math.pi * (ph + j * .3)) * .6
        n = len(route); s = ph * n; k = int(s) % n; u = ease(s - int(s))
        A = pl[route[k]].location; Bp = pl[route[(k + 1) % n]].location
        bl.location = (A.x + (Bp.x - A.x) * u, A.y + (Bp.y - A.y) * u, .12 + .5 * math.sin(math.pi * u))
    return pose

def penalty_play(kicker, keeper, bl, gx=4.9, side=1, celeb=None):
    """Loop: ancang-ancang -> tendang -> bola masuk, kiper salah arah -> selebrasi."""
    kx, ky = gx - 1.6 * side, 0
    def pose(i, ph):
        if ph < .4: u = ease(ph / .4); kicker.location = (kx - 1.4 * side * (1 - u) - .2 * side, -.9 * (1 - u), 0); bl.location = (kx, ky, .12)
        elif ph < .55:
            u = (ph - .4) / .15; kicker.location = (kx - .2 * side, 0, 0)
            bl.location = (kx + (gx + .1 * side - kx) * u, .5 * u, .12 + .35 * math.sin(math.pi * u * .9))
        else: bl.location = (gx + .15 * side, .5, .15); kicker.location = (kx - .2 * side + .3 * side * ease(min(1, (ph - .55) / .2)), 0, .25 * abs(math.sin(2 * math.pi * ph * 6)) if ph > .6 else 0)
        d = ease(min(1, max(0, (ph - .42) / .12)))
        keeper.location = (gx - .3 * side, -.6 * d, .05); keeper.rotation_euler.x = -1.2 * d if ph < .9 else -1.2 * (1 - (ph - .9) / .1)
        if celeb:
            for j, o in enumerate(celeb): o.location.z = .3 * abs(math.sin(2 * math.pi * (ph * 6 + j * .2))) if ph > .58 else 0
    return pose
