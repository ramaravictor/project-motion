# Ep 2 "Mesin uang klub Liga Indonesia": dunia 3D yang BERGERAK (bukan frame diam).
# Tiap shot dirender sebagai sekuens JPG; semua gerak = fungsi murni dari waktu (deterministik).
#   Blender -b --factory-startup --python ep2.py -- <out> <RES%> [shot,..|''] malam <fps|probe> [samples]
#   timing.json (opsional, di folder ini): {"s07": {"D": 6.2, "b": [0.5, 1.9, 3.3]}, ...} untuk mengunci gerak ke kata VO.
import bpy, bmesh, os, sys, math, time, json
HERE = os.path.dirname(os.path.abspath(__file__))
EP1 = os.path.join(HERE, '..', '..', 'blender')
ASSET = os.path.join(HERE, '..', 'assets')
_src = open(os.path.join(EP1, 'stadion.py')).read().split('# ---------- daftar sudut kamera')[0]
exec(compile(_src, 'stadion.py', 'exec'))
from bpy_extras.object_utils import world_to_camera_view
PROBE = len(argv) > 4 and argv[4] == 'probe'
FPS = 30.0 if PROBE or len(argv) <= 4 else float(argv[4])
SAMP = int(argv[5]) if len(argv) > 5 else 64

# ---------- bantu ----------
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def mat(name, col, rough=.5, metal=0., emit=0., alpha=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = bsdf(m)
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        try: m.surface_render_method = 'DITHERED'
        except Exception: pass
    return m
MPL = mat_attr("PlastikProp", rough=.32, vary=.05, nscale=3, spec=.5, coat=.25)
MGOLD = mat_attr("Emas", rough=.2, metal=1.0, vary=.05, nscale=6)
MSTEEL = mat_attr("BajaProp", rough=.28, metal=.85, vary=.04, nscale=3)
MFLOOR = mat_attr("Lantai", rough=.22, vary=.06, nscale=.4, spec=.6)
X1, Y1 = np.array([[1., 0, 0]]), np.array([[0, 1., 0]])
def ab(m, x0, x1, y0, y1, z0, z1, col):
    m.boxes(np.array([[(x0 + x1) / 2, (y0 + y1) / 2, min(z0, z1)]]), X1, Y1, abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), col)
def bar(m, p, q, th, col): m.bars(np.array([p], float), np.array([q], float), th, col)
def cbox(m, c, w, d, h, col): ab(m, c[0] - w / 2, c[0] + w / 2, c[1] - d / 2, c[1] + d / 2, c[2], c[2] + h, col)
def part(name, material, fn):
    m = Mesh(); fn(m); return m.obj(name, material)
def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc; return o
def child(o, p): o.parent = p; return o
def inst(data, name):
    o = bpy.data.objects.new(name, data); sc.collection.objects.link(o); o.location = HIDE; return o
def proto(name, material, fn):
    o = part(name, material, fn); o.location = HIDE; return o.data
def sphere(name, r, material, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=HIDE); o = bpy.context.object; o.name = name
    o.data.materials.append(material); bpy.ops.object.shade_smooth(); return o
HIDE = (0, 0, -9000)
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ss(a, b, t): u = cl((t - a) / (b - a)); return u * u * (3 - 2 * u)
def eo(u): u = cl(u); return 1 - (1 - u) ** 3
def eback(u): u = cl(u); c = 1.7; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
def lerp(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))
def H(i): return float(hsh(i))
def bez(p0, p1, p2, u): return tuple((1 - u) ** 2 * a + 2 * (1 - u) * u * b + u * u * c for a, b, c in zip(p0, p1, p2))
def bez3(p0, p1, p2, p3, u):
    k = ((1 - u) ** 3, 3 * (1 - u) ** 2 * u, 3 * (1 - u) * u * u, u ** 3)
    return tuple(k[0] * a + k[1] * b + k[2] * c + k[3] * d for a, b, c, d in zip(p0, p1, p2, p3))

# ---------- waktu shot (default estimasi; timing.json mengunci ke VO) ----------
SHOTS = [  # (nama, set, durasi, beat relatif awal shot)
    ('s01-mesin-pl', 'mesin', 5.2, []),
    ('s02-whip', 'mesin', 2.8, [.35, .8, 2.0]),       # whip mulai, whip selesai, batuk koin
    ('s03-kebalik', 'mesin', 2.4, [.3]),              # mulai terguling
    ('s04-pipa', 'pipa', 6.0, [.6]),                  # denyut pertama
    ('s05-pilar', 'pilar', 6.4, [.5, 2.0, 3.6]),      # pilar 2022, 25/26, 26/27
    ('s06-kaca', 'kaca', 4.6, [.8]),                  # 27 gepok mulai jatuh ke TETAP
    ('s07-tuas', 'kaca', 6.6, [.6, 2.0, 3.4]),        # tuas peringkat, rating TV, pemain muda
    ('s08-timbangan', 'timbangan', 7.0, [1.0]),       # tagihan jatuh
    ('s09-sponsor', 'sponsor', 5.6, [.9, 1.35, 1.8, 2.25, 3.0]),  # 4 patch menempel, tiket mulai
    ('s10-brankas', 'brankas', 5.0, [.4, 1.3]),       # pintu membuka, koin mengalir
    ('s11-kw', 'kw', 8.0, [.5, 1.5, 2.4]),            # belah, koin ORI, koin KW
    ('s12-stadion', 'stadion', 9.5, []),
]
TF = os.path.join(HERE, 'timing.json')
if os.path.exists(TF):
    tj = json.load(open(TF))
    SHOTS = [(n, s, tj.get(n, {}).get('D', D), tj.get(n, {}).get('b', b)) for n, s, D, b in SHOTS]
OFF, BEAT, _acc = {}, {}, {}
for n, s, D, b in SHOTS: OFF[n] = _acc.get(s, 0.); _acc[s] = OFF[n] + D; BEAT[n] = b
def sb(n, i): return OFF[n] + BEAT[n][i]   # beat dalam waktu set

# =====================================================================================
# STUDIO (z = SZ): satu set per podium, x = -160 + 40·i
# =====================================================================================
SZ = -2500.0; Z0 = SZ + .3
st, gd, sl, em, fl = Mesh(), Mesh(), Mesh(), Mesh(), Mesh()
NAMES = ['mesin', 'pipa', 'pilar', 'kaca', 'timbangan', 'sponsor', 'brankas', 'kw']
SET = {k: -160.0 + 40.0 * i for i, k in enumerate(NAMES)}
PODR = {'mesin': 7.0, 'pipa': 5.8}
ab(fl, -400, 400, -400, 400, SZ - .2, SZ, (.035, .04, .05))
for k, gx in SET.items():
    ab(fl, gx - 30, gx + 30, 9, 9.4, SZ, SZ + 18, (.05, .055, .07))
    R = PODR.get(k, 3.4)
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=R, depth=.3, location=(gx, 0, SZ + .15)); pod = bpy.context.object
    pod.data.materials.append(mat("Podium" + k, (.06, .065, .08), .25)); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_torus_add(major_radius=R + .02, minor_radius=.025, location=(gx, 0, Z0)); bpy.context.object.data.materials.append(mat("Cincin" + k, (1, .78, .35), .3, emit=6))
LGRP = {}
def studio_lights(k, cx, key=900, tag=''):
    for o in (lamp('AREA', f"Key{k}{tag}", (cx - 4.5, -6.5, SZ + 6.5), (cx, 0, SZ + 1.2), key, (1, .95, .88), size=3.5),
              lamp('AREA', f"Fill{k}{tag}", (cx + 6, -5, SZ + 3), (cx, 0, SZ + 1.2), key * .28, (.75, .85, 1), size=5, shadow=False),
              lamp('SPOT', f"Rim{k}{tag}", (cx + 2.5, 6.5, SZ + 7), (cx, 0, SZ + 1.2), key * 3.5, (1, .9, .75), size=.3, spot=(math.radians(42), .4))):
        LGRP[o.name] = k
for k, gx in SET.items():
    if k == 'mesin': studio_lights(k, gx - 2.6, tag='a'); studio_lights(k, gx + 3.2, 700, tag='b')
    elif k == 'pipa': studio_lights(k, gx, 1300)
    else: studio_lights(k, gx)

bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.11, depth=.024, location=HIDE); COIN = bpy.context.object.data
COIN.materials.append(mat("Koin", (1, .7, .25), .22, 1.)); bpy.context.object.name = 'KoinInduk'
def coins(n, r=1.):
    out = []
    for i in range(n):
        o = inst(COIN, 'Koin'); o.scale = (r, r, r); out.append(o)
    return out
def bundle_fn(m):
    cbox(m, (0, 0, 0), .34, .17, .09, (.16, .42, .26)); cbox(m, (0, 0, -.002), .06, .175, .094, (.92, .88, .74))
BUNDLE = proto("GepokInduk", MPL, bundle_fn)
TICKET = proto("TiketInduk", MPL, lambda m: (cbox(m, (0, 0, 0), .3, .14, .006, (.93, .87, .64)), cbox(m, (.1, 0, .0005), .04, .142, .007, (.72, .14, .14))))
def ballistic(p0, v, age, zf):
    vz = v[2]; dz = p0[2] - zf; Tl = (vz + math.sqrt(vz * vz + 2 * 9.8 * max(dz, 0))) / 9.8
    if age < Tl: return (p0[0] + v[0] * age, p0[1] + v[1] * age, p0[2] + vz * age - 4.9 * age * age), False
    return (p0[0] + v[0] * Tl, p0[1] + v[1] * Tl, zf), True
def glowmat(name, col, emit=0.): m = mat(name, col, .3, emit=emit); return m, bsdf(m)

# ---------- set 1: mesin uang PL (besar) vs Liga Indonesia (kecil) ----------
def gear_fn(R, n, col):
    def f(m):
        ang = np.linspace(0, 2 * math.pi, n, endpoint=False)
        P = np.stack([R * np.cos(ang), np.zeros(n), R * np.sin(ang)], 1); Q = np.roll(P, -1, 0)
        m.bars(P, Q, R * .26, col)
        m.bars(P * .98, np.stack([R * 1.22 * np.cos(ang), np.zeros(n), R * 1.22 * np.sin(ang)], 1), R * .22, col)
        for a in ang[::max(1, n // 4)]: bar(m, (0, 0, 0), (R * math.cos(a), 0, R * math.sin(a)), R * .15, col)
        bar(m, (0, -.06, 0), (0, .06, 0), R * .45, col)
    return f
def machine(name, cx, cy, s):
    Hm = 3.2; root = empty(name, (cx, cy, Z0 + Hm / 2 * s)); root.scale = (s, s, s)
    def body(b):
        cbox(b, (0, 0, -Hm / 2), 2.4, 1.6, Hm, (.05, .1, .075)); cbox(b, (0, -.81, -1.3), 1.9, .03, 2.0, (.03, .06, .045))
        cbox(b, (0, 0, Hm / 2), 2.0, 1.3, .35, (.04, .08, .06)); cbox(b, (0, 0, Hm / 2 + .35), 1.2, .9, .5, (.06, .11, .08))
        cbox(b, (0, -1.0, -1.05), 1.0, .5, .45, (.04, .07, .05)); cbox(b, (0, -1.26, -1.0), .8, .02, .3, (.005, .005, .005))
        for x in (-1.0, 1.0): cbox(b, (x, 0, -Hm / 2 - .02), .3, 1.4, .06, (.02, .02, .02))
        cbox(b, (1.22, 0, -.2), .08, .3, .9, (.04, .07, .05))                                   # tuas samping
    def trim(g):
        G = (1, .72, .3)
        cbox(g, (0, 0, Hm / 2 - .04), 2.46, 1.66, .08, G); cbox(g, (0, 0, -Hm / 2), 2.46, 1.66, .1, G)
        cbox(g, (0, 0, Hm / 2 + .82), 1.26, .96, .05, G); cbox(g, (0, -1.25, -1.08), 1.04, .06, .06, G)
        bar(g, (1.26, 0, .3), (1.26, -.35, .75), .07, G); cbox(g, (1.26, -.38, .72), .14, .14, .14, G)
    child(part(name + 'Badan', MPL, body), root); child(part(name + 'Emas', MGOLD, trim), root)
    child(part(name + 'Layar', ME, lambda e: cbox(e, (0, -.83, .8), 1.3, .02, .42, (1.6, 1.1, .3))), root)
    g1 = child(part(name + 'Gir1', MGOLD, gear_fn(.42, 14, (1, .72, .3))), root); g1.location = (-.58, -.9, .05)
    g2 = child(part(name + 'Gir2', MGOLD, gear_fn(.28, 10, (1, .72, .3))), root); g2.location = (.2, -.9, -.02)
    return root, g1, g2
gx = SET['mesin']; BX, BY, SXm, SYm = gx - 2.6, .2, gx + 3.2, .5; SS = .42
BIG, BG1, BG2 = machine('MesinPL', BX, BY, 1.0)
SMALL, SG1, SG2 = machine('MesinID', SXm, SYm, SS)
SPEW = coins(120, 1.45); COUGH = coins(3, 1.0); FALLIN = coins(6, 1.0)
CH_BIG = (BX, BY - 1.3, Z0 + 1.6 - .95)
def anim_mesin(T):
    BG1.rotation_euler = (0, T * 2.4, 0); BG2.rotation_euler = (0, -T * 2.4 * .42 / .28 + .2, 0)
    for i, o in enumerate(SPEW):
        te = .25 + i * .045; age = T - te
        if age < 0: o.location = HIDE; continue
        v = (1.9 * (H(i + 11) - .5), -1.5 - 1.0 * H(i + 12), 1.4 + .9 * H(i + 13))
        p, landed = ballistic(CH_BIG, v, age, Z0 + .015 + .028 * int(H(i + 14) * 3))
        o.location = p
        o.rotation_euler = (math.pi / 2 * (0 if landed else 1) + (0 if landed else age * 9), 0 if landed else age * 5, H(i + 15) * 6)
    # mesin kecil: diam, batuk 2 koin, lalu terguling 180° (koin justru masuk ke corongnya)
    n2, n3 = 's02-whip', 's03-kebalik'
    SG1.rotation_euler = (0, T * .5, 0); SG2.rotation_euler = (0, -T * .75, 0)
    tf = sb(n3, 0); u = cl((T - tf) / .75)
    SMALL.rotation_euler = (0, math.pi * eback(u), 0)
    SMALL.location = (SXm, SYm, Z0 + 1.6 * SS + .75 * math.sin(math.pi * cl(u)))
    chs = (SXm, SYm - 1.3 * SS, Z0 + (1.6 - .95) * SS)
    for i, o in enumerate(COUGH[:2]):
        age = T - (sb(n2, 2) + i * .3)
        if age < 0 or T > tf: o.location = HIDE; continue
        p, landed = ballistic(chs, (.12 * (i - .5), -.55, .35), age, Z0 + .012); o.location = p
        o.rotation_euler = (0 if landed else age * 8, 0, i * 1.7)
    top = (SXm, SYm - 1.3 * SS, Z0 + 1.6 * SS + .95 * SS)          # corong setelah terbalik ada di atas
    for i, o in enumerate(FALLIN):
        age = T - (tf + 1.0 + i * .14)
        if age < 0 or age > .5: o.location = HIDE; continue
        k = age / .5; o.location = (top[0] + .25 * (H(i + 40) - .5) * (1 - k), top[1] + .1, top[2] + 2.6 * (1 - k * k)); o.rotation_euler = (age * 7, age * 4, 0)

# ---------- set 2: pipa dana dari I.League ke stadion-stadion mini ----------
gx = SET['pipa']; NS = 12; RSt = 4.1
cbox(sl, (gx, 0, Z0), .5, .5, 1.25, (.2, .21, .23)); bar(sl, (gx, 0, Z0), (gx, 0, Z0 + 1.6), .22, (.3, .31, .33))
cbox(st, (gx, 0, Z0 + 1.55), 1.15, 1.15, 1.1, (.05, .09, .07));
for z in (Z0 + 1.55, Z0 + 2.62): cbox(gd, (gx, 0, z), 1.2, 1.2, .05, (1, .72, .3))
cbox(em, (gx, -.58, Z0 + 2.06), .9, .01, .06, (4, 2.6, .8))
STAD, PIPE = [], []
for i in range(NS):
    a = -math.pi / 2 + 2 * math.pi * i / NS; c, s_ = math.cos(a), math.sin(a)
    P = (gx + RSt * c, RSt * s_ * .92, Z0); STAD.append(P)
    p0, p1, p2 = (gx + .3 * c, .3 * s_, Z0 + 1.5), (gx + 1.6 * c, 1.6 * s_ * .92, Z0 + .3), (P[0] - .75 * c, P[1] - .75 * s_ * .92, Z0 + .28)
    pts = [bez(p0, p1, p2, k / 22) for k in range(23)]
    for k in range(22): bar(sl, pts[k], pts[k + 1], .09, (.22, .23, .25))
    PIPE.append((p0, p1, p2))
    def stad(m, c=c, s_=s_):
        for k in range(18):
            g = 2 * math.pi * k / 18; ex, ey = .62 * math.cos(g), .45 * math.sin(g)
            cbox(m, (ex, ey, 0), .26, .26, .22 + .08 * (k % 2), (.78, .76, .7) if k % 3 else (.55, .55, .55))
        cbox(m, (0, 0, 0), .78, .5, .04, (.1, .42, .14))
    o = part(f'Stadion{i}', MPL, stad); o.location = P; o.rotation_euler = (0, 0, a + math.pi / 2)
    bpy.ops.mesh.primitive_torus_add(major_radius=.68, minor_radius=.035, location=(P[0], P[1], Z0 + .34)); tr = bpy.context.object
    tr.scale = (1, .72, 1); tr.rotation_euler = (0, 0, a + math.pi / 2)
    gm, gb = glowmat(f'StadGlow{i}', (1, .72, .28)); tr.data.materials.append(gm); STAD[-1] = (P, gb)
PULSE_M = mat("Denyut", (1, .75, .3), .3, emit=14)
PULSE = [[sphere(f'Denyut{i}{k}', .09, PULSE_M, 12) for k in range(3)] for i in range(NS)]
def anim_pipa(T):
    t0 = sb('s04-pipa', 0)
    for i in range(NS):
        ti = t0 + i * .26
        for k, o in enumerate(PULSE[i]):
            u = (T - ti - k * .3) / .9
            o.location = bez(*PIPE[i], u) if 0 <= u <= 1 else HIDE
        STAD[i][1].inputs["Emission Strength"].default_value = 9 * ss(ti + .9, ti + 1.25, T) * (1 + .15 * math.sin(T * 6 + i))

# ---------- set 3: tiga pilar dana kontribusi ----------
gx = SET['pilar']; PX = (-1.75, 0., 1.75); PH = (5 / 27 * 4.0, 19 / 27 * 4.0, 4.0)
PCOL = ((.55, .36, .18), (.82, .58, .25), (1, .74, .3))
PIL, CAP = [], []
for i, x in enumerate(PX):
    cbox(st, (gx + x, 0, Z0), 1.2, 1.2, .12, (.08, .09, .1))
    o = part(f'Pilar{i}', MGOLD, lambda m, c=PCOL[i]: cbox(m, (0, 0, 0), .95, .95, 1.0, c)); o.location = (gx + x, 0, Z0 + .12); PIL.append(o)
    c_ = part(f'Tutup{i}', ME, lambda m: cbox(m, (0, 0, 0), 1.0, 1.0, .03, (3.5, 2.4, .8))); CAP.append(c_)
def pil_h(i, T): return PH[i] * max(eback((T - sb('s05-pilar', i)) / .9), 0) if T >= sb('s05-pilar', i) else 0.
def anim_pilar(T):
    gx = SET['pilar']
    for i in range(3):
        h = pil_h(i, T); PIL[i].scale = (1, 1, max(h, 1e-4)); CAP[i].location = (gx + PX[i], 0, Z0 + .12 + h) if h > .01 else HIDE

# ---------- set 4: kotak kaca TETAP | VARIABEL + 3 tuas bonus ----------
gx = SET['kaca']; GX0, GX1, GDIV, GY, GZ1 = -1.5, 1.5, .25, .8, 1.4
MGLASS = mat("Kaca", (.75, .92, .85), .04, alpha=.13)
def glass(m):
    for x in (GX0, GDIV, GX1): ab(m, gx + x - .01, gx + x + .01, -GY, GY, Z0, Z0 + GZ1, (.8, .95, .9))
    for y in (-GY, GY): ab(m, gx + GX0, gx + GX1, y - .01, y + .01, Z0, Z0 + GZ1, (.8, .95, .9))
part("KotakKaca", MGLASS, glass)
ab(st, gx + GX0, gx + GX1, -GY, GY, Z0, Z0 + .02, (.04, .06, .05))
E = [((GX0, -GY), (GX1, -GY)), ((GX0, GY), (GX1, GY)), ((GX0, -GY), (GX0, GY)), ((GX1, -GY), (GX1, GY)), ((GDIV, -GY), (GDIV, GY))]
for (a0, b0), (a1, b1) in E:
    for z in (Z0, Z0 + GZ1): bar(gd, (gx + a0, b0, z), (gx + a1, b1, z), .035, (1, .72, .3))
for x in (GX0, GDIV, GX1):
    for y in (-GY, GY): bar(gd, (gx + x, y, Z0), (gx + x, y, Z0 + GZ1), .035, (1, .72, .3))
TET = [inst(BUNDLE, f'Tetap{k}') for k in range(27)]; VAR = [inst(BUNDLE, f'Var{k}') for k in range(12)]
for o in TET + VAR: o.scale = (1.5, 1.5, 1.5)
def tet_pos(k): return (SET['kaca'] - 1.15 + (k % 3) * .52, -.3 + ((k // 3) % 3) * .3, Z0 + .02 + (k // 9) * .135)
def var_pos(k): return (SET['kaca'] + .55 + (k % 2) * .52, -.3 + ((k // 2) % 3) * .3, Z0 + .02 + (k // 6) * .135)
cbox(st, (gx + .85, -1.22, Z0), 1.3, .4, .42, (.05, .08, .065)); cbox(gd, (gx + .85, -1.22, Z0 + .42), 1.34, .44, .03, (1, .72, .3))
LEV, LAMP = [], []
for j, x in enumerate((.45, .85, 1.25)):
    o = part(f'Tuas{j}', MGOLD, lambda m: (bar(m, (0, 0, 0), (0, 0, .42), .05, (.85, .85, .87)), cbox(m, (0, 0, .4), .11, .11, .11, (1, .72, .3))))
    o.location = (gx + x, -1.25, Z0 + .45); LEV.append(o)
    lm, lb = glowmat(f'Lampu{j}', (1, .75, .3)); s_ = sphere(f'LampuTuas{j}', .065, lm, 16); s_.location = (gx + x, -1.07, Z0 + .52); LAMP.append(lb)
def drop(o, tgt, t0, T, h=2.2, dur=.42, jit=0.):
    u = (T - t0) / dur
    if u < 0: o.location = HIDE; return
    if u >= 1: o.location = tgt; o.rotation_euler = (0, 0, 0); return
    o.location = (tgt[0] + jit * (1 - u), tgt[1], tgt[2] + h * (1 - u * u)); o.rotation_euler = (0, .6 * (1 - u) * jit, 0)
def anim_kaca(T):
    gx = SET['kaca']
    t6 = sb('s06-kaca', 0)
    for k, o in enumerate(TET): drop(o, tet_pos(k), t6 + k * .055, T, jit=.35 * (H(k + 70) - .5))
    for j in range(3):
        tj = sb('s07-tuas', j); u = ss(tj, tj + .25, T)
        LEV[j].rotation_euler = (-.55 + 1.25 * u, 0, 0)
        LAMP[j].inputs["Emission Strength"].default_value = 12 * u
        for q in range(4): drop(VAR[4 * j + q], var_pos(4 * j + q), tj + .3 + q * .12, T, h=1.9, jit=.3 * (H(j * 4 + q + 90) - .5))

# ---------- set 5: timbangan (dana liga vs gaji & operasional) ----------
gx = SET['timbangan']; PV = (gx, 0, Z0 + 3.3); LB, DR = 2.2, 1.5
cbox(sl, (gx, 0, Z0), 1.0, 1.0, .2, (.3, .3, .32)); bar(gd, (gx, 0, Z0 + .2), PV, .16, (1, .72, .3)); cbox(gd, (PV[0], 0, PV[2] - .15), .3, .3, .3, (1, .72, .3))
BEAM = part("Lengan", MGOLD, lambda m: (bar(m, (-LB, 0, 0), (LB, 0, 0), .12, (1, .72, .3)), cbox(m, (-LB, 0, -.06), .14, .14, .14, (1, .72, .3)), cbox(m, (LB, 0, -.06), .14, .14, .14, (1, .72, .3))))
BEAM.location = PV
def pan_fn(m):
    for k in range(3):
        g = k * 2 * math.pi / 3 + .3; bar(m, (0, 0, DR), (.72 * math.cos(g), .72 * math.sin(g), .08), .02, (.85, .85, .87))
PANS = []
for nm in ('Kiri', 'Kanan'):
    e = empty('Piring' + nm); child(part('Tali' + nm, MSTEEL, pan_fn), e)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.82, depth=.08, location=(0, 0, .04)); pl = bpy.context.object; pl.data.materials.append(MGOLD); child(pl, e)
    PANS.append(e)
for k in range(12):
    o = child(inst(BUNDLE, f'Dana{k}'), PANS[0]); o.scale = (1.25, 1.25, 1.25); o.location = (-.43 + (k % 3) * .43, -.12 + ((k // 3) % 2) * .24, .08 + (k // 6) * .113)
def bill_fn(m):
    cbox(m, (0, 0, 0), .82, .58, .44, (.95, .92, .83))
    for k in range(5): cbox(m, (-.05, 0, .1 + k * .06), .66, .585, .012, (.75, .12, .1) if k == 0 else (.35, .35, .38))
    cbox(m, (0, -.1, .44), .5, .3, .02, (.9, .88, .8)); cbox(m, (-.2, -.1, .46), .06, .2, .03, (.75, .12, .1))
BILL = part("Tagihan", MPL, bill_fn)
def theta(T):
    tl = sb('s08-timbangan', 0) + .45
    if T < tl: return math.radians(-10 + .6 * math.sin(T * 1.7))
    u = T - tl; return math.radians(17 - 27 * math.exp(-3.0 * u) * math.cos(6.5 * u))
def pan_pos(i, T):
    th = theta(T); sgn = -1 if i == 0 else 1
    return (PV[0] + sgn * LB * math.cos(th), 0, PV[2] - sgn * LB * math.sin(th) - DR)
def anim_timbangan(T):
    BEAM.rotation_euler = (0, theta(T), 0)
    for i in range(2): PANS[i].location = pan_pos(i, T)
    tb = sb('s08-timbangan', 0); u = (T - tb) / .45; pp = pan_pos(1, T)
    BILL.location = HIDE if u < 0 else (pp[0], pp[1], pp[2] + .08 + 4.2 * (1 - min(u, 1) ** 2))
    BILL.rotation_euler = (0, 0, .25 * (1 - cl(u)))

# ---------- set 6: jersey Persib asli, patch sponsor terbang menempel ----------
gx = SET['sponsor']
def imat(name, path, rough=.55):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = bsdf(m)
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path)
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"]); nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = rough
    try: b.inputs["Sheen Weight"].default_value = .3
    except Exception: pass
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m, tx.image.size[0] / tx.image.size[1]
def panel(name, m, w, h, u0=0., u1=1., v0=0., v1=1., off=0., nx=28, curve=.09, center=False):
    V, UV, F = [], [], []
    for u in np.linspace(u0, u1, nx + 1):
        for v in np.linspace(v0, v1, 3):
            V.append(((u - .5) * w, -curve * w * ((u - .5) * 2) ** 2 + curve * w * .5 * math.sin(v * math.pi) * .3 + off, v * h))
            UV.append(((u - u0) / (u1 - u0), (v - v0) / (v1 - v0)))
    for i in range(nx):
        for j in range(2): a = i * 3 + j; F.append((a, a + 3, a + 4, a + 1))
    V = np.array(V); c = V.mean(0) if center else np.zeros(3); V = V - c
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in V], [], F); me.update()
    uvl = me.uv_layers.new()
    for poly in me.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices: uvl.data[li].uv = UV[me.loops[li].vertex_index]
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m); return o, tuple(c)
JROOT = empty('JerseyPersib', (gx, 0, Z0 + .75))
mj, asp = imat('JerseyPolos', os.path.join(ASSET, 'sponsor', 'jersey-persib-polos.png')); JH = 1.6; JW = JH * asp
child(panel('JerseyBadan', mj, JW, JH)[0], JROOT)
hg = Mesh(); bar(hg, (0, .02, JH + .14), (0, .02, JH + .02), .015, (.75, .75, .77)); bar(hg, (-.36, .02, JH - .06), (0, .02, JH + .02), .015, (.75, .75, .77)); bar(hg, (.36, .02, JH - .06), (0, .02, JH + .02), .015, (.75, .75, .77))
child(hg.obj('Gantungan', MSTEEL), JROOT)
ab(sl, gx - 1.6, gx + 1.6, -.03, .03, Z0 + .75 + JH + .14, Z0 + .75 + JH + .19, (.6, .6, .62))
for x in (-1.6, 1.6): bar(sl, (gx + x, 0, Z0), (gx + x, 0, Z0 + .75 + JH + .19), .06, (.6, .6, .62))
META = json.load(open(os.path.join(ASSET, 'sponsor', 'patch.json')))
PATCH = []
for i, k in enumerate(['minerale', 'indofood', 'bjb', 'combiphar']):
    mm, _ = imat('Patch-' + k, os.path.join(ASSET, 'sponsor', f'patch-{k}.png'), .45); q = META[k]
    o, c = panel('Patch-' + k, mm, JW, JH, q['u0'], q['u1'], q['v0'], q['v1'], off=-.012, nx=10, center=True); child(o, JROOT)
    PATCH.append((o, c, (2.2 * (1 if i % 2 else -1), -2.4 - .4 * i, .9 * (H(i + 120) - .3))))
TICK = [inst(TICKET, f'Tiket{i}') for i in range(30)]
def anim_sponsor(T):
    gx = SET['sponsor']
    JROOT.rotation_euler = (0, 0, .85 * math.exp(-.55 * T) * math.cos(1.5 * T) + .05 * math.sin(.8 * T))
    for i, (o, c, d) in enumerate(PATCH):
        u = (T - sb('s09-sponsor', i)) / .45; e = eo(u); f = 1 - e
        o.location = (c[0] + d[0] * f, c[1] + d[1] * f, c[2] + d[2] * f) if u >= 0 else HIDE
        o.rotation_euler = (1.2 * f, 2.4 * f * (1 if i % 2 else -1), .8 * f)
        s_ = 1 + .12 * math.sin(math.pi * cl((u - 1) / .4)) if u > 1 else 1; o.scale = (s_, s_, s_)
    for i, o in enumerate(TICK):
        age = T - (sb('s09-sponsor', 4) + i * .07)
        if age < 0: o.location = HIDE; continue
        side = 1 if i % 2 else -1; x = gx + side * (.95 + 1.6 * H(i + 140)); y = .3 + 1.8 * H(i + 141)
        z = max(Z0 + .01 + .007 * (i % 4), Z0 + 4.6 - 4.9 * age * age * .55)
        o.location = (x + .3 * math.sin(age * 3 + i), y, z); fl_ = z <= Z0 + .04
        o.rotation_euler = (0 if fl_ else age * 6, 0 if fl_ else age * 3.5, H(i + 142) * 6 + (0 if fl_ else age * 2))

# ---------- set 7: brankas KLUB (callback Ep 1), pintu membuka, koin masuk utuh ----------
gx = SET['brankas']; VW, VD, VH = 1.8, 1.5, 2.0
for x0, x1, y0, y1, z0, z1 in ((-VW / 2, VW / 2, VD / 2 - .1, VD / 2, 0, VH), (-VW / 2, -VW / 2 + .1, -VD / 2, VD / 2, 0, VH), (VW / 2 - .1, VW / 2, -VD / 2, VD / 2, 0, VH),
                               (-VW / 2, VW / 2, -VD / 2, VD / 2, VH - .1, VH), (-VW / 2, VW / 2, -VD / 2, VD / 2, 0, .1)):
    ab(sl, gx + x0, gx + x1, y0, y1, Z0 + z0, Z0 + z1, (.16, .17, .19))
ab(em, gx - .7, gx + .7, VD / 2 - .12, VD / 2 - .11, Z0 + .3, Z0 + 1.7, (1.4, .95, .35))
for z in (Z0 + .7, Z0 + 1.2): ab(gd, gx - .8, gx + .8, -.5, .6, z, z + .04, (1, .72, .3))
cbox(gd, (gx, -VD / 2 - .01, Z0 + VH + .02), .9, .04, .22, (1, .72, .3))
def door_fn(m):
    cbox(m, (VW / 2, -.07, .06), VW - .04, .14, VH - .1, (.12, .13, .15)); cbox(m, (VW / 2, -.15, .2), VW - .3, .02, VH - .4, (.09, .095, .11))
    for k in range(4): bar(m, (VW / 2, -.17, VH / 2), (VW / 2 + .36 * math.cos(k * math.pi / 2), -.17, VH / 2 + .36 * math.sin(k * math.pi / 2)), .05, (.75, .75, .77))
    for z in (.4, VH - .4): cbox(m, (.06, -.08, z), .1, .12, .2, (.5, .5, .52))
DOOR = part("PintuBrankas", MSTEEL, door_fn); DOOR.location = (gx - VW / 2, -VD / 2, Z0)
bpy.ops.mesh.primitive_torus_add(major_radius=.36, minor_radius=.05, location=(VW / 2, -.18, VH / 2), rotation=(math.pi / 2, 0, 0)); child(bpy.context.object, DOOR).data.materials.append(MGOLD)
VCOIN = coins(64, 1.1)
def anim_brankas(T):
    gx = SET['brankas']
    DOOR.rotation_euler = (0, 0, -1.95 * eo((T - sb('s10-brankas', 0)) / 1.1))
    for i, o in enumerate(VCOIN):
        age = T - (sb('s10-brankas', 1) + i * .065); u = age / .8
        if u < 0: o.location = HIDE; continue
        p0 = (gx + 2.6 + .4 * H(i + 160), -1.6 - .3 * H(i + 161), Z0 + 3.3 + .4 * H(i + 162))
        p2 = (gx - .5 + 1.0 * H(i + 163), -.3 + .9 * H(i + 164), Z0 + .12 + .026 * (i % 6))
        if u >= 1: o.location = p2; o.rotation_euler = (0, 0, H(i + 165) * 6); continue
        o.location = bez(p0, (gx + .6, -1.4, Z0 + 2.6), p2, u); o.rotation_euler = (age * 8, age * 5, 0)

# ---------- set 8: jersey generik ORI | KW ----------
gx = SET['kw']; SH = 1.5
HALF = [(0, .88), (-.13, .98), (-.34, .92), (-.58, .64), (-.44, .52), (-.33, .62), (-.33, 0), (0, 0)]
def prism(name, pts, th, m):
    bm = bmesh.new(); vs = [bm.verts.new((x * SH, -th / 2, z * SH)) for x, z in pts]; f = bm.faces.new(vs)
    r_ = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, th, 0), verts=[e for e in r_['geom'] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m); return o
KROOT = empty('JerseyKW', (gx, 0, Z0 + .85))
bar(sl, (gx, .2, Z0), (gx, .2, Z0 + .85 + .5), .06, (.55, .55, .57))
ORI = empty('Ori'); child(ORI, KROOT); KW = empty('Kw'); child(KW, KROOT)
child(prism('OriBadan', HALF, .07, mat('OriHijau', (.05, .26, .16), .45)), ORI)
child(prism('KwBadan', [(-x, z) for x, z in HALF[::-1]], .07, mat('KwPudar', (.26, .32, .28), .8)), KW)
child(part('OriLis', MGOLD, lambda m: (cbox(m, (-.2 * SH, -.05, 0), .07, .02, .86 * SH, (1, .72, .3)), cbox(m, (-.11 * SH, -.05, .87 * SH), .22, .02, .06, (1, .72, .3)))), ORI)
child(part('KwLis', MPL, lambda m: (cbox(m, (.25 * SH, -.05, .05), .07, .02, .7 * SH, (.62, .55, .3)), cbox(m, (.13 * SH, -.05, .84 * SH), .2, .02, .05, (.55, .5, .3)))), KW)
VB2 = (gx - 1.45, .9)
cbox(sl, (VB2[0], VB2[1], Z0), .9, .8, .85, (.16, .17, .19)); cbox(gd, (VB2[0], VB2[1], Z0 + .85), .94, .84, .04, (1, .72, .3)); cbox(em, (VB2[0], VB2[1], Z0 + .89), .5, .12, .01, (2, 1.3, .4))
OCOIN = coins(26, 1.0); KCOIN = coins(14, 1.0)
PUFF = []
for i in range(14):
    pm, pb = glowmat(f'Asap{i}', (.9, .1, .07)); pm.blend_method = 'BLEND' if hasattr(pm, 'blend_method') else None
    try: pm.surface_render_method = 'DITHERED'
    except Exception: pass
    PUFF.append((sphere(f'Asap{i}', 1.0, pm, 20), pb))
def anim_kw(T):
    gx = SET['kw']
    n = 's11-kw'; gap = .45 * eo((T - sb(n, 0)) / .7)
    ORI.location = (-gap, 0, 0); KW.location = (gap, 0, -.04 * ss(sb(n, 0), sb(n, 0) + 1, T)); KW.rotation_euler = (0, .07 * ss(sb(n, 0), sb(n, 0) + 1, T) + .02 * math.sin(T * 2), 0)
    for i, o in enumerate(OCOIN):
        u = (T - (sb(n, 1) + i * .13)) / .7
        if u < 0: o.location = HIDE; continue
        p0 = (gx - gap - .3, -.15, Z0 + .85 + .75); p2 = (VB2[0] + .1 * (H(i + 180) - .5), VB2[1], Z0 + .9)
        o.location = bez(p0, (gx - gap - 1.0, -.2, Z0 + 2.6), p2, u) if u < 1 else HIDE; o.rotation_euler = (u * 9, u * 5, 0)
    for i, (o, (pu, pb)) in enumerate(zip(KCOIN, PUFF)):
        age = T - (sb(n, 2) + i * .28)
        if age < 0: o.location = HIDE; pu.location = HIDE; continue
        p = (gx + gap + .3 + .35 * age + .15 * (H(i + 190) - .5), -.18 - .1 * age, Z0 + .85 + .75 + .75 * age - .08 * age * age)
        k = 1 - ss(.85, 1.35, age); o.location = p if k > 0 else HIDE; o.scale = (k, k, k); o.rotation_euler = (age * 6, age * 3, 0)
        a = ss(.8, 1.1, age) * (1 - ss(1.1, 2.2, age)); r_ = .08 + .5 * ss(.8, 2.2, age)
        pu.location = (p[0] + .1 * age, p[1], p[2] + .25 * ss(.8, 2.2, age)) if a > .01 else HIDE; pu.scale = (r_, r_, r_)
        pb.inputs["Alpha"].default_value = .55 * a; pb.inputs["Emission Strength"].default_value = 3 * a

# ---------- set 9: stadion malam penuh suporter (stadion.py) ----------
def fans(d0, z0, rows, D, R, occ, vom=()):
    C, T3, N3, K = [], [], [], []
    for r_ in range(rows):
        d, z = d0 + r_ * D, z0 + r_ * R
        P, N, AX, CO, rc = path(d + D * .45, sp=.52)
        keep = ~aisle_mask(AX, CO, rc)
        if r_ in vom: keep &= ~vom_mask(AX, CO)
        idx = np.arange(len(P)); keep &= hsh(idx + r_ * 331 + d0 * 7) < occ
        P, N = P[keep], N[keep]
        C.append(to3(P - N * .05, z)); T3.append(t3(N)); N3.append(n3(N)); K.append(np.arctan2(P[:, 1], P[:, 0]))
    return np.concatenate(C), np.concatenate(T3), np.concatenate(N3), np.concatenate(K)
Cl, Tl_, Nl, Kl = fans(L_D0, L_Z0, L_ROWS, L_D, L_R, .82, range(6, 14))
Cu, Tu, Nu, Ku = fans(U_D0, U_Z0, U_ROWS, U_D, U_R, .74)
FC = np.concatenate([Cl, Cu]); FT_ = np.concatenate([Tl_, Tu]); FN = np.concatenate([Nl, Nu]); FK = np.concatenate([Kl, Ku]); NF = len(FC)
SEC = np.floor((FK + math.pi) / (2 * math.pi) * 10).astype(int)
JERS = np.array([[.06, .16, .62], [.08, .45, .14], [.85, .25, .05], [.9, .9, .9], [.06, .16, .62], [.65, .08, .08], [.08, .45, .14], [.9, .78, .1], [.06, .16, .62], [.85, .25, .05]])
colt = JERS[SEC % 10] * (.8 + .3 * hsh(np.arange(NF) + 5)[:, None]); colt[hsh(np.arange(NF) + 9) < .12] = (.92, .92, .9)
crowd = Mesh()
crowd.boxes(FC + np.array([0, 0, .5]), FT_, FN, .42, .26, .66, colt)
crowd.boxes(FC + np.array([0, 0, 1.18]), FT_, FN, .21, .21, .23, np.array([[.55, .38, .27]]) * (.85 + .3 * hsh(np.arange(NF) + 3))[:, None])
CROWD = crowd.obj("Suporter", MS); CV0 = np.empty(len(CROWD.data.vertices) * 3, np.float32); CROWD.data.vertices.foreach_get('co', CV0); CV0 = CV0.reshape(-1, 3)
JUMP = hsh(np.arange(NF) + 77) < .7; PH_ = SEC * 1.3 + hsh(np.arange(NF) + 21) * .7
SWEEP = [lamp('SPOT', f"Sapu{i}", (sx * 52, sy * 38, 33), (0, 0, 0), 9e5, (1, .93, .78) if i % 2 else (.85, .92, 1), size=.4, spot=(math.radians(11), .35), shadow=False)
         for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))]
def anim_stadion(T):
    dz = np.where(JUMP, .32 * np.maximum(0, np.sin(2 * math.pi * 1.9 * T + PH_)), .04 * np.sin(2 * math.pi * .9 * T + PH_)).astype(np.float32)
    V = CV0.copy(); V[:, 2] += np.concatenate([np.repeat(dz, 8), np.repeat(dz, 8)])
    CROWD.data.vertices.foreach_set('co', V.ravel()); CROWD.data.update()
    for i, L in enumerate(SWEEP):
        a = .55 * T + i * math.pi / 2; aim(L, (34 * math.cos(a), 22 * math.sin(a * 1.3), 0))

st.obj("Prop", MPL); gd.obj("PropEmas", MGOLD); sl.obj("PropBaja", MSTEEL); em.obj("PropCahaya", ME); fl.obj("Studio", MFLOOR)
ANIM = {'mesin': anim_mesin, 'pipa': anim_pipa, 'pilar': anim_pilar, 'kaca': anim_kaca, 'timbangan': anim_timbangan,
        'sponsor': anim_sponsor, 'brankas': anim_brankas, 'kw': anim_kw, 'stadion': anim_stadion}

# =====================================================================================
# KAMERA per shot: fungsi waktu lokal t → (lokasi, target, lensa)
# =====================================================================================
def S(k, x, y, z): return (SET[k] + x, y, Z0 + z)
DUR = {n: D for n, s, D, b in SHOTS}
def c01(t):
    u = ss(0, DUR['s01-mesin-pl'], t)
    return lerp((BX + 1.5, BY - 6.2, Z0 + .25), (BX + 1.9, BY - 5.5, Z0 + 1.6), u), lerp((BX, BY, Z0 + 2.6), (BX, BY, Z0 + 2.2), u), 22
def c02(t):
    b = BEAT['s02-whip']; u = ss(b[0], b[1], t); l0, t0, _ = c01(DUR['s01-mesin-pl'])
    return lerp(l0, (SXm + .9, SYm - 3.5, Z0 + .85), u), lerp(t0, (SXm, SYm, Z0 + .6), u), 22 + 8 * u
def c03(t):
    u = ss(0, DUR['s03-kebalik'], t); tl = BEAT['s03-kebalik'][0] + .75; d = t - tl
    sh = .07 * math.exp(-d * 7) * math.sin(d * 60) if d > 0 else 0
    loc = lerp((SXm + .9, SYm - 3.5, Z0 + .85), (SXm + .7, SYm - 3.1, Z0 + .95), u)
    return (loc[0] + sh, loc[1], loc[2] + sh * .7), (SXm, SYm, Z0 + .75 + .25 * u), 30
def c04(t):
    u = ss(0, DUR['s04-pipa'], t)
    return lerp(S('pipa', 0, -1.0, 13.0), S('pipa', .8, -8.6, 4.3), u), lerp(S('pipa', 0, 0, 0), S('pipa', 0, .4, .5), u), 26
def c05(t):
    T = OFF['s05-pilar'] + t; top = max(pil_h(i, T) for i in range(3)); u = ss(0, DUR['s05-pilar'], t)
    return lerp(S('pilar', .5, -6.4, 1.1), S('pilar', .3, -6.0, 1.5), u), S('pilar', .2, 0, .5 + .5 * top), 30
def ckaca(t):
    Tt = DUR['s06-kaca'] + DUR['s07-tuas']; a = math.radians(-112 + 44 * ss(0, Tt, t)); r_ = 6.4 - .5 * ss(0, Tt, t)
    return (SET['kaca'] + .1 + r_ * math.cos(a), r_ * math.sin(a), Z0 + 2.5), S('kaca', .1, 0, .75), 29
def c08(t):
    u = ss(0, DUR['s08-timbangan'], t); return lerp(S('timbangan', 0, -9.6, 2.3), S('timbangan', 0, -8.8, 2.2), u), S('timbangan', 0, 0, 2.1), 26
def c09(t):
    u = ss(0, DUR['s09-sponsor'], t); return lerp(S('sponsor', .4, -4.4, 1.5), S('sponsor', .2, -3.7, 1.45), u), S('sponsor', 0, 0, 1.4), 32
def c10(t):
    u = ss(0, DUR['s10-brankas'], t); return lerp(S('brankas', 1.6, -7.2, 1.7), S('brankas', .8, -4.9, 1.35), u), S('brankas', 0, 0, 1.0), 28
def c11(t):
    u = ss(0, DUR['s11-kw'], t); return lerp(S('kw', -.2, -6.6, 1.5), S('kw', -.3, -4.9, 1.4), u), S('kw', -.3, 0, 1.25), 30
def c12(t):
    u = ss(0, DUR['s12-stadion'], t); u = u * u * (3 - 2 * u)
    return bez3((6, -26, 3.5), (10, -10, 30), (60, -110, 90), (120, -175, 135), u), lerp((0, -58, 7), (0, -5, 0), ss(.05, .75, u)), 24
CAM = {'s01-mesin-pl': c01, 's02-whip': c02, 's03-kebalik': c03, 's04-pipa': c04, 's05-pilar': c05, 's06-kaca': lambda t: ckaca(t),
       's07-tuas': lambda t: ckaca(DUR['s06-kaca'] + t), 's08-timbangan': c08, 's09-sponsor': c09, 's10-brankas': c10, 's11-kw': c11, 's12-stadion': c12}
# titik yang ditempeli label HTML (diproyeksikan tiap frame)
PIN = {
    's01-mesin-pl': {'pl': lambda T: (BX, BY, Z0 + 4.2)},
    's02-whip': {'id': lambda T: (SXm, SYm, Z0 + 1.75)},
    's03-kebalik': {'id': lambda T: (SXm, SYm, SMALL.location[2] + .75)},
    's04-pipa': {'ileague': lambda T: S('pipa', 0, 0, 2.7)},
    's05-pilar': {f'p{i}': (lambda T, i=i: (SET['pilar'] + PX[i], 0, Z0 + .12 + pil_h(i, T))) for i in range(3)},
    's06-kaca': {'tetap': lambda T: S('kaca', -.6, -GY, GZ1), 'variabel': lambda T: S('kaca', .85, -GY, GZ1)},
    's07-tuas': {'tetap': lambda T: S('kaca', -.6, -GY, GZ1), 'variabel': lambda T: S('kaca', .85, -GY, GZ1), **{f'l{j}': (lambda T, j=j: S('kaca', (.45, .85, 1.25)[j], -1.07, .6)) for j in range(3)}},
    's08-timbangan': {'kiri': lambda T: tuple(np.add(pan_pos(0, T), (0, 0, .5))), 'kanan': lambda T: tuple(np.add(pan_pos(1, T), (0, 0, .6)))},
    's09-sponsor': {'jersey': lambda T: S('sponsor', 0, 0, .75 + JH)},
    's10-brankas': {'klub': lambda T: S('brankas', 0, -VD / 2, VH + .2)},
    's11-kw': {'ori': lambda T: S('kw', -.55 - .45 * eo((T - sb('s11-kw', 0)) / .7), 0, 1.75), 'kw': lambda T: S('kw', .55 + .45 * eo((T - sb('s11-kw', 0)) / .7), 0, 1.75)},
}

# =====================================================================================
# RENDER
# =====================================================================================
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_end = 3000; cd.clip_start = .05
try: sc.eevee.taa_render_samples = SAMP
except Exception: pass
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
print(f"bangun {time.time() - T0:.1f} dtk · {NF} suporter", flush=True)
for name, setk, D, _b in SHOTS:
    if ONLY and name not in ONLY and name[:3] not in ONLY: continue
    for o in sc.objects:
        if o.type != 'LIGHT': continue
        o.hide_render = (LGRP.get(o.name) != setk) if o.name in LGRP else setk != 'stadion'
    if "Kabut" in sc.objects: sc.objects["Kabut"].hide_render = setk != 'stadion'
    od = os.path.join(OUT, name); os.makedirs(od, exist_ok=True)
    n = int(round(D * FPS)); frames = [0, n // 2, n - 1] if PROBE else (range(n) if not os.environ.get('EP2_N') else range(int(os.environ['EP2_N'])))
    pj = {}; t1 = time.time()
    for f in frames:
        t = f / FPS; Tset = OFF[name] + t if setk != 'stadion' else t
        ANIM[setk](Tset); loc, tgt, lens = CAM[name](t)
        cam.location = loc; aim(cam, tgt); cd.lens = lens; bpy.context.view_layer.update()
        for k, fn in PIN.get(name, {}).items():
            v_ = world_to_camera_view(sc, cam, Vector(fn(Tset))); pj.setdefault(k, []).append([round(v_.x * 1080, 1), round((1 - v_.y) * 1920, 1)])
        r.filepath = os.path.join(od, f"{f:04d}.jpg")
        if os.environ.get('EP2_SKIP') and os.path.exists(r.filepath): continue
        bpy.ops.render.render(write_still=True)
    json.dump({'fps': FPS, 'n': n, 'D': D, 'frames': list(frames), 'pins': pj}, open(os.path.join(od, 'proj.json'), 'w'))
    print(f"{name}: {len(frames)} frame {time.time() - t1:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
