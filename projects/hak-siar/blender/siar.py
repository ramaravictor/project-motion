# Dunia "Hak Siar": 3 lokasi dalam satu file Blender.
#   1) stadion malam (stadion.py) + spidercam 4 kabel + kamera broadcast + pemain      (z = 0)
#   2) panggung studio gelap: jersey asli (foto user), koin+brankas, pie, batang, koper,
#      timbangan, TV                                                                      (z = -2500)
#   3) globe bertekstur NASA (domain publik) + satelit + pancaran                        (z = -5000)
#   Blender -b --factory-startup --python siar.py -- <out> <RES%> [kamera,..|''] malam
import bpy, os, sys, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, '..', 'assets')
_src = open(os.path.join(HERE, 'stadion.py')).read().split('# ---------- daftar sudut kamera')[0]
exec(compile(_src, 'stadion.py', 'exec'))
from bpy_extras.object_utils import world_to_camera_view

def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def mat(name, col, rough=.5, metal=0., emit=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = bsdf(m)
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m
MPL = mat_attr("PlastikProp", rough=.32, vary=.05, nscale=3, spec=.5, coat=.25)
MGOLD = mat_attr("Emas", rough=.2, metal=1.0, vary=.05, nscale=6)
MSTEEL = mat_attr("BajaProp", rough=.28, metal=.85, vary=.04, nscale=3)
MFLOOR = mat_attr("Lantai", rough=.22, vary=.06, nscale=.4, spec=.6)
st, gd, sl, em, ppl, fl = Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh()
X1, Y1 = np.array([[1., 0, 0]]), np.array([[0, 1., 0]])
def ab(m, x0, x1, y0, y1, z0, z1, col):
    m.boxes(np.array([[(x0 + x1) / 2, (y0 + y1) / 2, min(z0, z1)]]), X1, Y1, abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), col)
def bar(m, p, q, th, col): m.bars(np.array([p], float), np.array([q], float), th, col)
def cbox(m, c, w, d, h, col): ab(m, c[0] - w / 2, c[0] + w / 2, c[1] - d / 2, c[1] + d / 2, c[2], c[2] + h, col)

# ---------- orang low-poly orisinal (dari var.py) ----------
SKIN = (.62, .42, .3)
def person(x, y, yaw, pose='down', shirt=(.95, .72, .08), shorts=(.03, .03, .03), z=0.):
    c, s_ = math.cos(yaw), math.sin(yaw)
    P = lambda a, f, h: (x + a * c - f * s_, y + a * s_ + f * c, z + h)
    feet = {'walk': (.22, -.18), 'run': (.35, -.3)}.get(pose, (0, 0))
    for a, f in ((.1, feet[0]), (-.1, feet[1])):
        bar(ppl, P(a, f, 0), P(a, f * .5, .42), .13, (.03, .03, .03)); bar(ppl, P(a, f * .5, .42), P(a, 0, .78), .13, SKIN)
    bar(ppl, P(0, 0, .68), P(0, 0, .88), .36, shorts); bar(ppl, P(0, 0, .88), P(0, 0, 1.45), .38, shirt)
    bar(ppl, P(0, 0, 1.45), P(0, 0, 1.52), .1, SKIN); bar(ppl, P(0, 0, 1.52), P(0, 0, 1.78), .22, SKIN)
    bar(ppl, P(0, -.01, 1.72), P(0, -.01, 1.8), .235, (.04, .03, .03)); bar(ppl, P(0, -.09, 1.56), P(0, -.09, 1.76), .2, (.04, .03, .03))
    arms = {'down': [((.32, 0, 1.15), (.3, 0, .92))] * 2,
            'cam': [((.32, .25, 1.3), (.2, .45, 1.45))] * 2,
            'run': [((.3, .2, 1.15), (.28, .35, 1.25)), ((.3, -.2, 1.15), (.28, -.3, .95))],
            'walk': [((.3, .1, 1.15), (.28, .22, .95)), ((.3, -.1, 1.15), (.28, -.2, .95))]}[pose]
    for sgn, (el, ha) in zip((1, -1), arms):
        sh = P(sgn * .24, 0, 1.4); e = P(sgn * el[0], el[1], el[2]); h = P(sgn * ha[0], ha[1], ha[2])
        bar(ppl, sh, e, .1, shirt); bar(ppl, e, h, .085, SKIN)

# =====================================================================================
# 1) STADION: spidercam + kamera broadcast + pemain
# =====================================================================================
SPC = (6.0, -8.0, 15.0)
ANCH = [(sx * 59.0, sy * 41.0, 31.5) for sx in (1, -1) for sy in (1, -1)]
cbox(sl, (SPC[0], SPC[1], SPC[2] - .2), .9, .9, .45, (.08, .085, .09))                  # badan spidercam
for dx in (-.45, .45):
    for dy in (-.45, .45): bar(sl, (SPC[0] + dx, SPC[1] + dy, SPC[2] - .2), (SPC[0] + dx * .6, SPC[1] + dy * .6, SPC[2] + .45), .06, (.5, .52, .55))
for a in ANCH: bar(sl, (SPC[0] + math.copysign(.4, a[0] - SPC[0]), SPC[1] + math.copysign(.4, a[1] - SPC[1]), SPC[2] + .35), a, .07, (.72, .74, .78))
cbox(st, (SPC[0], SPC[1], SPC[2] - .3), .7, .7, .06, (.9, .38, .06))                     # aksen oranye (tanpa merek)
bar(sl, (SPC[0], SPC[1], SPC[2] - .3), (SPC[0], SPC[1], SPC[2] - .75), .08, (.2, .2, .22)) # gimbal
cbox(sl, (SPC[0], SPC[1], SPC[2] - 1.05), .3, .42, .3, (.1, .1, .11))
bar(sl, (SPC[0], SPC[1] - .2, SPC[2] - .9), (SPC[0], SPC[1] - .48, SPC[2] - .95), .2, (.05, .05, .055))
cbox(em, (SPC[0], SPC[1] - .49, SPC[2] - 1.03), .1, .02, .1, (2.5, .2, .15))            # lampu tally
# kamera broadcast pinggir lapangan (barat-daya), menghadap +y
BC = (-6.0, -37.4)
for k in range(3):
    g = k * 2 * math.pi / 3
    bar(sl, (BC[0], BC[1], 1.1), (BC[0] + .55 * math.cos(g), BC[1] + .55 * math.sin(g), 0), .05, (.15, .15, .16))
cbox(sl, (BC[0], BC[1], 1.1), .35, .35, .12, (.2, .2, .22))
cbox(st, (BC[0], BC[1] - .05, 1.22), .32, .62, .34, (.12, .12, .13))                     # badan
bar(st, (BC[0], BC[1] + .26, 1.4), (BC[0], BC[1] + .92, 1.4), .24, (.86, .86, .84))      # lensa tele putih
bar(st, (BC[0], BC[1] + .92, 1.4), (BC[0], BC[1] + 1.0, 1.4), .28, (.08, .08, .09))
cbox(em, (BC[0], BC[1] + 1.0, 1.31), .18, .01, .18, (.05, .09, .16))                       # kaca depan
cbox(st, (BC[0] - .24, BC[1] - .25, 1.5), .16, .2, .14, (.07, .07, .08))                   # viewfinder
cbox(em, (BC[0] + .17, BC[1] + .1, 1.52), .02, .05, .05, (3, .2, .1))
person(BC[0], BC[1] - .75, 0, 'cam', shirt=(.08, .09, .12), shorts=(.1, .1, .12))
# pemain + bola
TEAM = [(.85, .1, .12), (.95, .95, .95)]
for i, (x, y, yaw) in enumerate([(4, -6, .4), (10, -2, 2.5), (-3, -12, 1.2), (14, -14, -.6), (0, 4, 3.0), (18, -4, -2.0), (-9, -2, .9), (7, -17, 2.2)]):
    person(x, y, yaw, 'run' if i % 3 else 'walk', shirt=TEAM[i % 2], shorts=(.9, .9, .9) if i % 2 == 0 else (.08, .1, .3))
bpy.ops.mesh.primitive_uv_sphere_add(radius=.11, location=(6.5, -7.5, .11)); bpy.context.object.data.materials.append(mat("Bola", (.9, .9, .9), .4))

# =====================================================================================
# 2) STUDIO: panggung gelap, tiap set di podiumnya sendiri (x = -160 + 40·i)
# =====================================================================================
SZ = -2500.0
SET = {k: -160.0 + 40.0 * i for i, k in enumerate(['jersey', 'belah', 'brankas', 'pie', 'batang', 'koper', 'timbangan', 'tv'])}
ab(fl, -400, 400, -400, 400, SZ - .2, SZ, (.035, .04, .05))
for k, gx in SET.items():
    ab(fl, gx - 30, gx + 30, 9, 9.4, SZ, SZ + 18, (.05, .055, .07))                    # dinding belakang
    if k != 'tv':
        bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=3.4, depth=.3, location=(gx, 0, SZ + .15)); pod = bpy.context.object
        pod.data.materials.append(mat("Podium" + k, (.06, .065, .08), .25)); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_torus_add(major_radius=3.42, minor_radius=.025, location=(gx, 0, SZ + .3)); bpy.context.object.data.materials.append(mat("Cincin" + k, (1, .78, .35), .3, emit=6))
LGRP = {}   # nama lampu -> set studio (gx); dipakai untuk mematikan lampu set yang tidak terlihat kamera
def studio_lights(gx, z=SZ, key=900):
    for o in (lamp('AREA', f"Key{gx}", (gx - 4.5, -6.5, z + 6.5), (gx, 0, z + 1.2), key, (1, .95, .88), size=3.5),
              lamp('AREA', f"Fill{gx}", (gx + 6, -5, z + 3), (gx, 0, z + 1.2), key * .28, (.75, .85, 1), size=5, shadow=False),
              lamp('SPOT', f"Rim{gx}", (gx + 2.5, 6.5, z + 7), (gx, 0, z + 1.2), key * 3.5, (1, .9, .75), size=.3, spot=(math.radians(38), .4))):
        LGRP[o.name] = gx
for gx in SET.values(): studio_lights(gx)

# ---------- jersey: bidang melengkung bertekstur foto asli (alpha), bisa dipotong per kolom u ----------
JMAT = {}
def jmat(key):
    if key in JMAT: return JMAT[key]
    m = bpy.data.materials.new("Jersey-" + key); m.use_nodes = True; nt = m.node_tree; b = bsdf(m)
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(ASSET, 'jersey', f'jersey-{key}.png'))
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"]); nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = .55
    try: b.inputs["Sheen Weight"].default_value = .3
    except Exception: pass
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    JMAT[key] = (m, tx.image.size[0] / tx.image.size[1]); return JMAT[key]
def jersey(key, loc, h=.85, yaw=0., u0=0., u1=1., curve=.09, tilt=0., name=None):
    m, asp = jmat(key); w = h * asp; nx = 32
    us = np.linspace(u0, u1, nx + 1); V, UV, F = [], [], []
    for u in us:
        for v in (0., .5, 1.):
            x = (u - .5) * w; V.append((x, -curve * w * ((u - .5) * 2) ** 2 + curve * w * .5 * math.sin(v * math.pi) * .3, v * h)); UV.append((u, v))
    for i in range(nx):
        for j in range(2): a = i * 3 + j; F.append((a, a + 3, a + 4, a + 1))
    me = bpy.data.meshes.new(name or key); me.from_pydata(V, [], F); me.update()
    uvl = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices: uvl.data[li].uv = UV[me.loops[li].vertex_index]
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name or key, me); sc.collection.objects.link(o); me.materials.append(m)
    o.location = loc; o.rotation_euler = (tilt, 0, yaw); return o, w

# set 1: rak 4 jersey asli + tiket & uang kertas melayang
gx = SET['jersey']
RACK = [('bali', -2.25, .18), ('persib', -.75, .06), ('mu', .75, -.06), ('barca', 2.25, -.18)]
ab(sl, gx - 3.1, gx + 3.1, -.03, .03, SZ + 2.55, SZ + 2.6, (.6, .6, .62))                   # palang gantungan
for x in (-3.0, 3.0): bar(sl, (gx + x, 0, SZ + .3), (gx + x, 0, SZ + 2.6), .06, (.6, .6, .62))
for key, x, yaw in RACK:
    o, w = jersey(key, (gx + x, .05, SZ + 1.45), h=1.05, yaw=yaw, name='J-' + key)
    bar(sl, (gx + x, .02, SZ + 2.58), (gx + x, .02, SZ + 2.42), .015, (.7, .7, .72))
    bar(sl, (gx + x - .3, .02, SZ + 2.3), (gx + x, .02, SZ + 2.42), .015, (.7, .7, .72)); bar(sl, (gx + x + .3, .02, SZ + 2.3), (gx + x, .02, SZ + 2.42), .015, (.7, .7, .72))
for i in range(26):
    h1, h2, h3 = float(hsh(i * 3 + 1)), float(hsh(i * 3 + 2)), float(hsh(i * 3 + 3))
    c = np.array([[gx - 3.6 + 7.2 * h1, -1.6 - 1.6 * h2, SZ + .7 + 2.6 * h3]])
    if np.linalg.norm(c[0] - np.array([gx + 1.6, -2.4, SZ + 1.6])) < 1.4: continue     # jangan menempel lensa t01b
    T =np.array([[math.cos(h2 * 6), math.sin(h2 * 6), .4 * (h1 - .5)]]); T /= np.linalg.norm(T); N = np.cross(T, [[.3 * h3, .2, 1]]); N /= np.linalg.norm(N)
    if i % 2: st.boxes(c, T, N, .34, .16, .004, (.85, .78, .55))                        # tiket
    else: st.boxes(c, T, N, .3, .15, .004, (.2, .45, .28) if i % 4 else (.55, .14, .2))  # uang kertas
# set 2: jersey MU dibelah 85 | 15, sinar laser di celah
gx = SET['belah']
_, wj = jersey('mu', (gx - .25, 0, SZ + .9), h=1.6, u0=0., u1=.85, name='J-belah-85')
jersey('mu', (gx + .45, -.15, SZ + .82), h=1.6, u0=.85, u1=1., yaw=-.25, tilt=.05, name='J-belah-15')
xc = gx - .25 + (.85 - .5) * wj
cbox(em, (xc + .1, -.05, SZ + .4), .025, .025, 2.6, (12, 1.2, .8))
for k in range(18):
    h = float(hsh(k + 300)); cbox(em, (xc + .1 + .25 * (h - .5), -.1 - .2 * float(hsh(k + 301)), SZ + .7 + 1.8 * float(hsh(k + 302))), .02, .02, .02, (8, 2.5, .6))
# set 3: koin mengalir ke brankas PRODUSEN, sedikit ke kotak KLUB
gx = SET['brankas']
VB = (gx - .9, .3)
cbox(sl, (VB[0], VB[1], SZ + .3), 2.2, 1.8, 2.3, (.16, .17, .19))                           # brankas
cbox(st, (VB[0], VB[1] - .91, SZ + .55), 1.7, .04, 1.8, (.1, .105, .12))
bpy.ops.mesh.primitive_torus_add(major_radius=.32, minor_radius=.05, location=(VB[0], VB[1] - .97, SZ + 1.45), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(MSTEEL)
for k in range(4): bar(sl, (VB[0], VB[1] - .97, SZ + 1.45), (VB[0] + .32 * math.cos(k * .785 * 2), VB[1] - .97, SZ + 1.45 + .32 * math.sin(k * .785 * 2)), .04, (.7, .7, .72))
cbox(sl, (VB[0], VB[1], SZ + 2.6), 1.4, .25, .03, (.02, .02, .02))                          # celah masuk koin
KB = (gx + 1.7, -.3)
cbox(st, (KB[0], KB[1], SZ + .3), .7, .6, .45, (.45, .32, .18))                             # kotak KLUB
cbox(st, (KB[0], KB[1], SZ + .75), .74, .64, .04, (.35, .24, .13))
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.11, depth=.022, location=(0, 0, -9000)); COIN = bpy.context.object.data; COIN.materials.append(mat("Koin", (1, .7, .25), .22, 1.))
bpy.context.object.name = 'KoinInduk'
def coin(p, r=(0, 0, 0)):
    o = bpy.data.objects.new('Koin', COIN); sc.collection.objects.link(o); o.location = p; o.rotation_euler = r
for i in range(70):                                       # arus utama: busur dari kanan atas ke celah brankas
    u = i / 69; j = float(hsh(i + 500))
    p = (gx + 3.2 - 4.1 * u + .2 * (j - .5), -.6 + .5 * float(hsh(i + 501)) - .25, SZ + 4.4 - 1.6 * u * u + 1.0 * math.sin(u * math.pi) * .6)
    coin(p, (j * 6, float(hsh(i + 502)) * 6, 0))
for i in range(5):
    u = i / 4; coin((KB[0] + .1 * math.sin(i * 2), KB[1] - .05, SZ + 1.2 + .5 * u), (i, i * 2, 0))
for i in range(40):                                       # tumpukan koin di depan brankas + di kotak klub
    a = i * 2.4; rr = .5 + .5 * float(hsh(i + 600))
    coin((VB[0] + rr * math.cos(a) * .8, VB[1] - 1.4 + rr * math.sin(a) * .4, SZ + .31 + .022 * (i % 5)))
for i in range(6): coin((KB[0] + .15 * math.cos(i), KB[1] + .1 * math.sin(i), SZ + .8 + .022 * i))
# set 4: pie 3D (hak siar 38 % emas terangkat, tiket 18 %, sisanya komersial/lainnya)
gx = SET['pie']
def wedge(m, cx, cy, a0, a1, r, z0, z1, col, n=48):
    ang = np.linspace(a0, a1, n + 1); P = np.stack([cx + r * np.cos(ang), cy + r * np.sin(ang)], 1)
    for k in range(n):
        p, q = P[k], P[k + 1]
        m.quads(np.array([[[cx, cy, z1], [p[0], p[1], z1], [q[0], q[1], z1], [cx, cy, z1]]]), col)
        m.quads(np.array([[[p[0], p[1], z0], [q[0], q[1], z0], [q[0], q[1], z1], [p[0], p[1], z1]]]), col)
    for p in (P[0], P[-1]): m.quads(np.array([[[cx, cy, z0], [p[0], p[1], z0], [p[0], p[1], z1], [cx, cy, z1]]]), col)
SL = [(.38, (1.0, .66, .12), .55, .45), (.18, (.3, .42, .62), .0, 0), (.44, (.16, .17, .2), .0, 0)]
a = math.pi / 2
for frac, col, lift, push in SL:
    a1 = a - frac * 2 * math.pi; mid = (a + a1) / 2
    tgt = gd if col[0] > .9 else st
    wedge(tgt, gx + push * math.cos(mid), push * math.sin(mid), a1, a, 2.3, SZ + .6 + lift * .3, SZ + 1.0 + lift, col); a = a1
# set 5: batang Premier League (20 hampir rata) vs liga lain (curam), skala ilustratif
gx = SET['batang']
PL = [175.9 + (109.7 - 175.9) * (i / 19) ** .8 for i in range(20)]
for i, v in enumerate(PL):
    x = gx - 6.0 + i * .63; hgt = v / 175.9 * 3.2
    ab(gd if i in (0, 19) else st, x - .24, x + .24, -1.2, -.72, SZ + .3, SZ + .3 + hgt, (1, .7, .2) if i in (0, 19) else (.8, .78, .72))
for i in range(20):
    x = gx - 6.0 + i * .63; hgt = 3.2 * math.exp(-i / 4.2) + .25
    ab(st, x - .24, x + .24, 1.0, 1.48, SZ + .3, SZ + .3 + hgt, (.36, .4, .48))
ab(st, gx - 6.5, gx + 6.5, -1.4, -.5, SZ + .3, SZ + .32, (.2, .2, .24)); ab(st, gx - 6.5, gx + 6.5, .8, 1.7, SZ + .3, SZ + .32, (.2, .2, .24))
# set 6: koper uang terbuka
gx = SET['koper']
cbox(st, (gx, 0, SZ + .3), 1.6, 1.0, .22, (.08, .07, .06))                                    # badan koper
for x0, x1, y0, y1 in ((-.8, .8, -.5, -.46), (-.8, .8, .46, .5), (-.8, -.76, -.5, .5), (.76, .8, -.5, .5)):
    ab(st, gx + x0, gx + x1, y0, y1, SZ + .52, SZ + .58, (.08, .07, .06))
o_lid = Mesh(); cbox(o_lid, (0, 0, 0), 1.6, .08, 1.0, (.08, .07, .06)); cbox(o_lid, (0, -.05, .05), 1.5, .02, .9, (.35, .05, .07))
for x in (-.5, .5): bar(sl, (gx + x, -.05, SZ + .52), (gx + x, -.05, SZ + .6), .05, (.8, .65, .3))
for i in range(5):                                   # gepokan uang kertas: tepi kertas + lembar atas + pita
    for j in range(3):
        for k in range(2):
            x, y, z = gx - .6 + i * .3, -.3 + j * .3, SZ + .34 + k * .11
            cbox(st, (x, y, z), .27, .135, .1, (.78, .74, .62))
            cbox(st, (x, y, z + .1), .27, .135, .006, (.62, .2, .22) if (i + j) % 2 else (.42, .2, .45))
            cbox(st, (x, y, z - .003), .05, .14, .11, (.95, .93, .86))
lid = o_lid.obj("KoperTutup", MPL); lid.location = (gx, .5, SZ + .55); lid.rotation_euler = (math.radians(-18), 0, 0)
for i in range(12):
    h1, h2 = float(hsh(i + 700)), float(hsh(i + 701))
    st.boxes(np.array([[gx - 1 + 2 * h1, -.6 - h2, SZ + .9 + 1.4 * float(hsh(i + 702))]]), np.array([[math.cos(h1 * 5), math.sin(h1 * 5), .3]]) / 1.05, np.array([[0, .3, 1.]]) / 1.05, .3, .15, .004, (.55, .14, .2))
# set 7: timbangan (kiri = papan bawah Inggris, turun penuh emas; kanan terangkat)
gx = SET['timbangan']
cbox(sl, (gx, 0, SZ + .3), 1.0, 1.0, .2, (.3, .3, .32)); bar(gd, (gx, 0, SZ + .5), (gx, 0, SZ + 3.4), .16, (1, .72, .3))
TIL = math.radians(14); L = 2.3
PA = (gx - L * math.cos(TIL), 0, SZ + 3.4 - L * math.sin(TIL)); PB = (gx + L * math.cos(TIL), 0, SZ + 3.4 + L * math.sin(TIL))
bar(gd, PA, PB, .12, (1, .72, .3)); cbox(gd, (gx, 0, SZ + 3.3), .3, .3, .3, (1, .72, .3))
for P_, drop, n_gold in ((PA, 1.6, 14), (PB, 1.6, 1)):
    base = (P_[0], 0, P_[2] - drop)
    for k in range(3):
        g = k * 2 * math.pi / 3 + .3; bar(sl, P_, (base[0] + .75 * math.cos(g), .75 * math.sin(g), base[2] + .1), .02, (.8, .8, .82))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.85, depth=.1, location=(base[0], 0, base[2] + .05)); bpy.context.object.data.materials.append(MGOLD if False else mat("Piring", (1, .74, .35), .25, 1.))
    for i in range(n_gold):
        lay, idx = divmod(i, 5); x = base[0] - .4 + (idx % 3) * .4 + (.2 if lay % 2 else 0); y = -.2 + (idx // 3) * .4
        cbox(gd, (x, y, base[2] + .1 + lay * .14), .34, .17, .13, (1, .72, .25))
# set 8: TV di ruang tamu gelap, layar menayangkan laga
gx = SET['tv']
ab(fl, gx - 20, gx + 20, -20, 9, SZ, SZ + .01, (.06, .05, .045))
cbox(st, (gx, .6, SZ), 2.2, .45, .5, (.12, .1, .09))                                          # meja TV
TW, TH, TZ = 1.9, 1.07, SZ + 1.25
cbox(st, (gx, .55, TZ - TH / 2 - .04), TW + .06, .05, TH + .08, (.02, .02, .025))
bar(st, (gx, .62, SZ + .5), (gx, .62, TZ - TH / 2), .08, (.05, .05, .05))
def scr(x0, x1, z0, z1, y):
    n = 8; du = (x1 - x0) / n
    for k in range(n): ab(em, x0 + k * du, x0 + (k + 1) * du, y, y + .002, z0, z1, (.12, .7, .2) if k % 2 else (.09, .55, .15))
    W = (2.4, 2.4, 2.3); th = .006; xm = (x0 + x1) / 2
    ab(em, xm - th, xm + th, y - .001, y + .003, z0, z1, W)
    for j in range(10):
        px = x0 + (x1 - x0) * (.15 + .7 * float(hsh(j + 800))); pz = z0 + (z1 - z0) * (.2 + .6 * float(hsh(j + 801))); r_ = .018
        ab(em, px - r_, px + r_, y - .002, y + .004, pz - r_, pz + r_ * 1.6, (3, .3, .3) if j % 2 else (2.6, 2.6, 2.6))
    ab(em, x0, x1, y - .003, y + .005, z1 - (z1 - z0) * .1, z1 - (z1 - z0) * .04, (.05, .05, .08))
    ab(em, x0 + (x1 - x0) * .04, x0 + (x1 - x0) * .25, y - .004, y + .006, z1 - (z1 - z0) * .095, z1 - (z1 - z0) * .045, (2.5, 2.5, 2.4))
scr(gx - TW / 2, gx + TW / 2, TZ - TH / 2, TZ + TH / 2, .52)
cbox(st, (gx, -3.6, SZ), 2.8, .95, .45, (.16, .12, .1)); cbox(st, (gx, -3.2, SZ + .45), 2.8, .22, .5, (.16, .12, .1))   # sofa
for x in (-1.45, 1.45): cbox(st, (gx + x, -3.6, SZ + .45), .2, .95, .25, (.14, .1, .09))
lamp('AREA', "LayarGlow", (gx, -.2, TZ), (gx, -3, TZ - .5), 260, (.5, 1, .6), size=1.6, shadow=False)

# =====================================================================================
# 3) GLOBE: tekstur NASA dipetakan equirectangular (lon/lat dihitung di shader) + satelit
# =====================================================================================
GZ, GR = -5000.0, 20.0
GC = (0., 0., GZ)
def ll(lon, lat, r=GR):
    lo, la = math.radians(lon), math.radians(lat)
    return (GC[0] + r * math.cos(la) * math.cos(lo), GC[1] + r * math.cos(la) * math.sin(lo), GC[2] + r * math.sin(la))
bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=GR, location=GC); globe = bpy.context.object; globe.name = "Bumi"; bpy.ops.object.shade_smooth()
mb = bpy.data.materials.new("Bumi"); mb.use_nodes = True; nt = mb.node_tree; b = bsdf(mb)
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
def mnode(op, a, b_=None, c=None):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b_, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]
u = mnode('MULTIPLY_ADD', mnode('ARCTAN2', sep.outputs[1], sep.outputs[0]), 1 / (2 * math.pi), .5)
ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; nt.links.new(tc.outputs["Object"], ln.inputs[0])
v = mnode('MULTIPLY_ADD', mnode('ARCSINE', mnode('DIVIDE', sep.outputs[2], ln.outputs["Value"])), 1 / math.pi, .5)
cmb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(u, cmb.inputs[0]); nt.links.new(v, cmb.inputs[1])
tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(ASSET, 'bumi', 'bumi.jpg')); tx.interpolation = 'Cubic'
nt.links.new(cmb.outputs[0], tx.inputs["Vector"]); nt.links.new(tx.outputs["Color"], b.inputs["Base Color"]); nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
b.inputs["Emission Strength"].default_value = .55; b.inputs["Roughness"].default_value = .6
globe.data.materials.append(mb)
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=GR * 1.025, location=GC); atm = bpy.context.object; atm.name = "Atmosfer"; bpy.ops.object.shade_smooth()
ma = bpy.data.materials.new("Atmosfer"); ma.use_nodes = True; nt = ma.node_tree
for n in list(nt.nodes):
    if n.type == "BSDF_PRINCIPLED": nt.nodes.remove(n)
out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .25
pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; nt.links.new(lw.outputs["Facing"], pw.inputs[0]); pw.inputs[1].default_value = 3.0
es = nt.nodes.new("ShaderNodeEmission"); es.inputs["Color"].default_value = (.35, .65, 1, 1)
ml = nt.nodes.new("ShaderNodeMath"); ml.operation = 'MULTIPLY'; nt.links.new(pw.outputs[0], ml.inputs[0]); ml.inputs[1].default_value = 6
nt.links.new(ml.outputs[0], es.inputs["Strength"])
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ad = nt.nodes.new("ShaderNodeAddShader")
nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(es.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs["Surface"])
try: ma.surface_render_method = 'BLENDED'
except Exception: pass
atm.data.materials.append(ma)
# satelit di atas Asia Tenggara + pancaran ke kota-kota
SAT = ll(100, 8, GR * 1.55)
sat = Mesh(); cbox(sat, (0, 0, -.6), 1.0, 1.0, 1.2, (1, .72, .3))
for s in (-1, 1):
    bar(sat, (0, 0, 0), (s * 1.0, 0, 0), .08, (.7, .7, .72))
    for k in range(4): cbox(sat, (s * (1.25 + k * .62), 0, -.35), .58, .05, .7, (.08, .14, .42))
bar(sat, (0, 0, -.6), (0, 0, -1.2), .1, (.8, .8, .82)); cbox(sat, (0, 0, -1.45), .9, .9, .12, (.9, .9, .92))
so = sat.obj("Satelit", MPL); so.location = SAT; aim(so, (SAT[0] + 0, SAT[1] + 0, SAT[2] + 1)); so.rotation_euler = (Vector(GC) - Vector(SAT)).to_track_quat('-Z', 'Y').to_euler()
CITIES = {'Jakarta': (106.8, -6.2), 'Mumbai': (72.9, 19.1), 'Tokyo': (139.7, 35.7), 'Sydney': (151.2, -33.9), 'Shanghai': (121.5, 31.2), 'Bangkok': (100.5, 13.8)}
for k, (lo, la) in CITIES.items():
    p = ll(lo, la, GR * 1.01); bar(em, SAT, p, .05, (1.6, 2.4, 4))
    cbox(em, (p[0], p[1], p[2] - .1), .25, .25, .2, (6, 5, 2.5))
for i in range(1400):                                                          # bintang
    th, ph = 2 * math.pi * float(hsh(i + 900)), math.acos(2 * float(hsh(i + 901)) - 1); rr = 420
    q = (GC[0] + rr * math.sin(ph) * math.cos(th), GC[1] + rr * math.sin(ph) * math.sin(th), GC[2] + rr * math.cos(ph))
    s_ = .5 + 1.2 * float(hsh(i + 902)); b_ = 1.5 + 4 * float(hsh(i + 903)); cbox(em, q, s_, s_, s_, (b_, b_, b_ * 1.1))
lamp('SUN', "MatahariGlobe", (0, 0, GZ + 100), None, 0., (1, 1, 1))  # cadangan (energi 0: globe memakai emisi)
lamp('AREA', "SatLamp", (SAT[0] + 8, SAT[1] - 10, SAT[2] + 6), SAT, 9000, (1, .95, .9), size=6)

st.obj("Prop", MPL); gd.obj("PropEmas", MGOLD); sl.obj("PropBaja", MSTEEL); em.obj("PropCahaya", ME); ppl.obj("Orang", MS); fl.obj("Studio", MFLOOR)
print(f"bangun {time.time() - T0:.1f} dtk", flush=True)

# ---------- studi kamera ----------
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_end = 3000; cd.clip_start = .05
def S(k, x, y, z): return (SET[k] + x, y, SZ + z)
def G(lon, lat, d): return ll(lon, lat, d)
UK = ll(-2.5, 54.0)
CAMS = [  # (nama, lokasi, target, lensa, pin)
    ("t01-rak-jersey",   S('jersey', -.6, -7.2, 1.25), S('jersey', 0, 0, 1.75), 32, {"mu": S('jersey', .75, 0, 1.9), "barca": S('jersey', 2.25, 0, 1.9)}),
    ("t01b-jersey-dekat",S('jersey', 1.6, -2.4, 1.6), S('jersey', .85, 0, 1.95), 30, {}),
    ("t03-belah-orbit",  S('belah', -3.2, -3.6, 2.1), S('belah', 0, 0, 1.65), 30, {"85": S('belah', -.6, 0, 1.7), "15": S('belah', .5, -.15, 1.7)}),
    ("t04-brankas",      S('brankas', 3.2, -6.6, 2.4), S('brankas', -.1, 0, 1.7), 26, {"produsen": S('brankas', -.9, .3, 2.7), "klub": S('brankas', 1.7, -.3, .85)}),
    ("t07-pie",          S('pie', 2.6, -6.4, 5.2), S('pie', 0, 0, .9), 30, {"siar": S('pie', -1.2, .5, 1.7), "tiket": S('pie', 1.4, -.4, 1.1)}),
    ("t09-batang",       S('batang', 0, -15.5, 10.5), S('batang', 0, .3, 1.4), 22, {"pl1": S('batang', -6, -1, 3.6), "pl20": S('batang', 5.97, -1, 2.3), "lain": S('batang', -6, 1.2, 3.6)}),
    ("t10-batang-track", S('batang', 7.6, -3.2, 1.4), S('batang', 4.6, -.95, 1.6), 22, {"pl20": S('batang', 5.97, -1, 2.3)}),
    ("t10b-koper",       S('koper', 1.2, -2.6, 2.0), S('koper', 0, 0, .55), 28, {"koper": S('koper', 0, 0, .6)}),
    ("t11-timbangan",    S('timbangan', .4, -8.5, 1.4), S('timbangan', 0, 0, 2.4), 28, {"inggris": S('timbangan', -2.2, 0, 2.6), "lain": S('timbangan', 2.2, 0, 3.6)}),
    ("t12-tv-sofa",      S('tv', 0, -2.5, 1.2), S('tv', 0, .5, 1.22), 28, {"layar": S('tv', 0, .5, 1.25)}),
    ("s05-spidercam",    (1.5, -16.5, 1.6), (SPC[0], SPC[1], SPC[2] + 1.5), 18, {"spider": SPC}),
    ("s05b-spider-dekat",(9.8, -11.6, 13.2), (SPC[0], SPC[1], SPC[2] - .6), 40, {"spider": SPC}),
    ("s06a-lensa",       (BC[0] + .35, BC[1] + 2.6, 1.42), (BC[0], BC[1] + .9, 1.4), 32, {"lensa": (BC[0], BC[1] + 1.0, 1.4)}),
    ("s06b-drone",       (120, -175, 135), (0, -5, 0), 30, {"stadion": (0, 0, 0)}),
    ("g06-globe",        G(78, 18, GR * 3.6), G(95, 5, 0), 34, {"sat": SAT, "jakarta": ll(106.8, -6.2)}),
    ("g08a-eropa",       G(4, 45, GR * 1.9), ll(2, 49), 34, {"uk": UK}),
    ("g08b-inggris",     G(-2.5, 52.5, GR * 1.34), ll(-2.5, 54.0), 30, {"uk": UK, "london": ll(-.13, 51.5)}),
]
for name, loc, tgt, lens, pins in CAMS:
    if ONLY and name not in ONLY and name[:3] not in ONLY: continue
    t = time.time(); cam.location = loc; cd.lens = lens; aim(cam, tgt)
    # hanya lampu lokasi yang dilihat kamera yang menyala (24 lampu berbayangan sekaligus = render belasan menit)
    zone = name[0]; near_gx = min(SET.values(), key=lambda g: abs(g - loc[0]))
    for o in sc.objects:
        if o.type != 'LIGHT': continue
        if o.name in LGRP: on = zone == 't' and LGRP[o.name] == near_gx
        elif o.name == 'LayarGlow': on = zone == 't' and near_gx == SET['tv']
        elif o.name in ('SatLamp', 'MatahariGlobe'): on = zone == 'g'
        else: on = zone == 's'
        o.hide_render = not on
    if "Kabut" in sc.objects: sc.objects["Kabut"].hide_render = zone != 's'
    bpy.context.view_layer.update()
    for k, p in pins.items():
        v_ = world_to_camera_view(sc, cam, Vector(p)); print(f"PROJ {name} {k} [{v_.x * 1080:.0f}, {(1 - v_.y) * 1920:.0f}]")
    r.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)
    print(f"{name} {time.time() - t:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
