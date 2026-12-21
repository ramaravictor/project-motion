# Animasi 30 fps per shot (18 shot) untuk video Persik Kediri, gaya "Blok kasta".
# Satu adegan berisi semuanya: Stadion Brawijaya + lift kasta (tengah lapangan) + properti (gerbang, podium,
# papan skor, peta Asia, macan). Tiap shot = fungsi state(u), u 0..1 sepanjang shot.
# Keluaran: <out>/<id>/f0000.jpg … + pins.json (proyeksi titik 3D → piksel 1080×1920 per frame, untuk label HTML).
#   Blender -b --factory-startup --python anim.py -- <out> [RES%] [id,id,..] [langkah]
#   langkah > 1 hanya merender tiap n frame (cek cepat).
import bpy, sys, os, math, time, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'kit.py')).read())
T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/anim"
RES = int(argv[1]) if len(argv) > 1 else 50
ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
FSTEP = int(argv[3]) if len(argv) > 3 else 1   # bukan STEP: props.py memakai nama STEP
FPS = 30
SHOTS_JSON = json.load(open(os.path.join(os.path.dirname(HERE), 'shots.json')))

clear()
BRAWIJAYA_LIB = True
exec(open(os.path.join(HERE, 'brawijaya.py')).read())
before = set(bpy.data.objects)
LIFT_LIB = True
exec(open(os.path.join(HERE, 'lift.py')).read())
LIFT_OBJS = [o for o in bpy.data.objects if o not in before]
before = set(bpy.data.objects)
PROPS_LIB = True; PROPS_BUILD = True
exec(open(os.path.join(HERE, 'props.py')).read())
PROP_LAMPS = {"Gerbang": ["IsiGerbang", "SorotGerbang"], "Podium": ["SorotTrofi", "RimTrofi"], "Macan": ["SorotMacan"]}
OB = bpy.data.objects

# ---------- tambahan khusus animasi ----------
# atap pecah 4 keping (shot 2)
ROOF.hide_render = True
ROOF_P = []
for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)]):
    m_ = Mesh(); m_.box((0, 0, -.25), (7.2, 7.2, .5), (.12, .11, .14))
    o = m_.obj(f"AtapKeping{i}", MROOF); o["home"] = (sx * 3.65, sy * 3.65, TOPZ); o["dir"] = (sx, sy); ROOF_P.append(o)
# macan kecil menunggang blok (shot 15-18)
MB_T = tiger("MacanBlok"); MB_T.parent = blok; MB_T.location = (0, 0, 2.42); MB_T.scale = (.58, .58, .58)
MB_T.rotation_euler = (0, 0, -math.pi / 2)
# mata macan utama bisa menyala bertahap (shot 14)
EYE_M = mat_emit("MataMacan", (1, .72, .2), 0.0)
eye_o = OB["Macan_Mata"]; eye_o.data.materials.clear(); eye_o.data.materials.append(EYE_M)
T1950 = OB["Tahun1950"]; M1950 = T1950.data.materials[0]
TR06 = OB["Trofi2006"]; SKOR = OB["Skor_Angka"]
GOLDL = lin('#F2C14E')

# ---------- alat bantu ----------
cl = lambda x: max(0.0, min(1.0, x))
def ramp(u, a, b): return cl((u - a) / (b - a)) if b > a else float(u >= a)
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def ein(x): x = cl(x); return x ** 3
def lerp(a, b, k): return tuple(np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * k)
def bounce(x):  # jatuh lalu memantul kecil (0→1)
    x = cl(x)
    if x < .7: return (x / .7) ** 2
    y = (x - .7) / .3; return 1 - .08 * math.sin(math.pi * y)
def shake(t, amp): return np.array([math.sin(t * 47.0) + .5 * math.sin(t * 91.3), math.sin(t * 53.1 + 1) + .5 * math.sin(t * 77.7), .6 * math.sin(t * 61.7 + 2)]) * amp
def orbit(c, r, z, ang): return (c[0] + r * math.cos(ang), c[1] + r * math.sin(ang), z)

def show_lift(v):
    for o in LIFT_OBJS + ROOF_P + [MB_T] + list(MB_T.children_recursive): o.hide_render = not v
    ROOF.hide_render = True
def show_props(names):
    for g in GROUPS:
        hide_group(g, g not in names)
        for ln in PROP_LAMPS.get(g, []): OB[ln].hide_render = g not in names
def spots(f, col):
    for s in SPOTS: s.data.energy = 2.2e4 * f; s.data.color = col
P = PURPLE_LIT
def lit(k, bz, col=P, on=1.0, off=.18): return (col, on if bz >= FZ[k] - .6 else off)

def base(lift=True, props=(), fl=.6, crowd=False, roof=False, tiger_on=False, col=P):
    show_lift(lift); show_props(set(props)); floods(fl)
    OBJ['penonton'].hide_render = not crowd
    for o in ROOF_P:
        o.hide_render = not (lift and roof); o.location = o["home"]; o.rotation_euler = (0, 0, 0)
    for o in [MB_T] + list(MB_T.children_recursive): o.hide_render = not (lift and tiger_on)
    blok.rotation_euler = (0, 0, 0); BLOCK_LAMP.data.color = col; BLOCK_LAMP.data.energy = 120
    spots(1.0 if col == P else .3, col)

# ---------- state per shot: kembalikan (lokasi kamera, target, lensa) ----------
def s01(u, t):
    base(roof=True); bz = 15 * eio(u * 1.05)
    blok.location = (0, 0, bz); floors([lit(0, bz), lit(1, bz), lit(2, bz)])
    return lerp((3.2, -4.4, .2), (3.0, -4.2, .8), u), (0, 0, 22), 15
def s02(u, t):
    base(roof=True); k = eout(ramp(u, 0, .42)); bz = 15 + 14 * k
    blok.location = (0, 0, bz); floors([(P, 1), (P, 1), (P, 1)])
    fly = ramp(u, .30, 1.0)
    for o in ROOF_P:
        hx, hy, hz = o["home"]; dx, dy = o["dir"]; s = fly * 6
        o.location = (hx + dx * s, hy + dy * s, hz + 18 * fly - 5 * fly * fly); o.rotation_euler = (dy * fly * 2.4, -dx * fly * 2.0, fly * .8)
    BLOCK_LAMP.data.color = GOLDL; BLOCK_LAMP.data.energy = 120 + 2600 * math.exp(-((u - .42) / .1) ** 2)
    sh = shake(t, .25 * math.exp(-max(0, u - .42) * 8) * (u > .38))
    return tuple(np.array(lerp((19, -25, 21), (15, -20, 25), eio(u))) + sh), (0, 0, 25), 24
def s03(u, t):
    base(fl=.55); blok.location = (0, 0, 18); floors([(P, 1), (P, 1), (P, 1)])
    k = eio(u); return lerp((150, -175, 115), (46, -62, 33), k), lerp((0, 8, 0), (0, 0, 15), k), 26 - 4 * k
def s04(u, t):
    base(lift=False, props=["Gerbang"], fl=.4)
    set_emit(M1950, GOLDL, 2.5 * eout(ramp(u, .12, .5)))
    k = eio(u); return lerp((0, -129, 2.2), (0, -113, 3.6), k), lerp((0, -94, 5.5), (0, -94, 6.2), k), 24
def s05(u, t):
    base(fl=.3); hop = .9 * abs(math.sin(math.pi * 2.0 * u)) * (1 - .3 * u)
    blok.location = (0, 0, hop); flick = .25 + .15 * math.sin(t * 23)
    floors([(P, flick), (P, 0), (P, 0)]); spots(.25, P)
    return orbit((0, 0, 0), 47, 4 + u, math.radians(-50 - 10 * u)), (0, 0, 2.5), 55
def s06(u, t):
    base(fl=.25 + .45 * eio(u)); blok.location = (0, 0, 0); floors([(P, .5), (P, 0), (P, 0)])
    k = eio(u); return orbit((0, 0, 0), 170, 85 - 25 * k, math.radians(-125 + 75 * k)), (0, 0, 8), 24
def s07(u, t):
    base(fl=.6); bz = 9 * eout(ramp(u, .12, .36)) + 9 * eout(ramp(u, .52, .76))
    blok.location = (0, 0, bz); floors([lit(0, bz), lit(1, bz), lit(2, bz)])
    BLOCK_LAMP.data.energy = 120 + 900 * (math.exp(-((u - .36) / .05) ** 2) + math.exp(-((u - .76) / .05) ** 2))
    return lerp((20, -26, 13), (16, -22, 19), eio(u)), (0, 0, 4 + 9 * eio(u)), 22
def s08(u, t):
    base(lift=False, props=["Podium"], fl=.45)
    TR06.location = (0, 0, -2.6 * (1 - eout(ramp(u, .5, .72))))
    return orbit((0, 0, 0), 8.5, 3.0 + .6 * u, math.radians(-50 + 38 * eio(u))), (0, 0, 2.2), 30
def s09(u, t):
    base(lift=False, props=["PapanSkor"], fl=.6)
    s = eout(ramp(u, .3, .48)); s = s * (1 + .18 * math.sin(math.pi * ramp(u, .3, .6)))
    SKOR.scale = (max(s, .001),) * 3
    k = eio(u); return lerp((66, -10, 6), (80, -6, 10.5), k), (105, 0, 16.5), 34
def s10(u, t):
    base(lift=False, props=["PetaAsia"], fl=.2)
    k = eio(u); return lerp((0, -58, 40), (0, -41, 55), k), lerp((0, 0, 24), (0, 2, 25), k), 26
def s11(u, t):
    base(fl=.2, col=RED); blok.location = (0, 0, 18)
    fl_ = .9 if math.sin(t * 31) + math.sin(t * 13.7) > -.4 else .08
    floors([OFF, OFF, (RED, fl_ * (1 - .5 * u))]); spots(.2, RED)
    blok.rotation_euler = (0, 0, math.sin(t * 40) * .02 * u)
    return tuple(np.array(lerp((5.6, -5.6, 19.6), (6.4, -6.2, 20.4), u)) + shake(t, .05 + .12 * u)), (0, 0, 18.8), 17
def s12(u, t):
    base(fl=.15, col=RED); bz = 18 - 9 * bounce(ramp(u, .05, .38)) - 6 * bounce(ramp(u, .55, .85))
    blok.location = (0, 0, bz); floors([(RED, .3), OFF, OFF]); spots(.3, RED)
    hit = math.exp(-max(0, u - .32) * 14) * (u > .32) + math.exp(-max(0, u - .82) * 14) * (u > .82)
    return tuple(np.array((1.2, -2.0, 34 - 2 * u)) + shake(t, .12 * hit)), (0, 0, 8), 30
def s13(u, t):
    base(fl=.1, col=RED); bz = 3 * (1 - bounce(ramp(u, 0, .3))); blok.location = (0, 0, bz)
    hit = math.exp(-max(0, u - .21) * 9) * (u > .21)
    floors([(RED, .2 + .8 * hit), OFF, OFF]); spots(.15, RED)
    return tuple(np.array(lerp((14, -16, 2.5), (12, -14, 3.2), u)) + shake(t, .3 * hit)), (0, 0, 2.5), 30
def s14(u, t):
    base(lift=False, props=["Macan"], fl=.3)
    set_emit(EYE_M, (1, .72, .2), 9 * eout(ramp(u, .1, .45)))
    OB["SorotMacan"].data.energy = 1200 + 2300 * eio(u)
    return orbit((.6, 0, 0), 6.7, 1.1 + .5 * eio(u), math.radians(-51 + 25 * eio(u))), (.6, 0, 1.2), 28
def s15(u, t):
    base(fl=.6, tiger_on=True); bz = 9 * eout(ramp(u, .1, .38)) + 9 * eout(ramp(u, .56, .84))
    blok.location = (0, 0, bz); floors([lit(0, bz), lit(1, bz), lit(2, bz)])
    BLOCK_LAMP.data.energy = 120 + 900 * (math.exp(-((u - .38) / .05) ** 2) + math.exp(-((u - .84) / .05) ** 2))
    return (13 - 2 * u, -17 + 2 * u, bz + 4.5), (0, 0, bz + 2.4), 24
def s16(u, t):
    base(fl=.6 + .6 * eio(u), tiger_on=True); blok.location = (0, 0, 18); floors([(P, 1), (P, 1), (P, 1.3)])
    spots(1.0 + .4 * eio(u), P)
    return orbit((0, 0, 0), 18.6, 23 + 2 * eio(u), math.radians(-36 - 30 * eio(u))), (0, 0, 19.6), 22
def s17(u, t):
    base(fl=1.0, crowd=True, tiger_on=True); blok.location = (0, 0, 18); floors([(P, 1), (P, 1), (P, 1.2)])
    k = eio(u); return lerp((72, -96, 20), (56, -80, 42), k), lerp((0, 0, 16), (0, 0, 12), k), 22
def s18(u, t):
    base(fl=1.0, crowd=True, tiger_on=True); blok.location = (0, 0, 18); floors([(P, 1), (P, 1), (P, 1.2)])
    return orbit((0, 0, 0), 150, 92, math.radians(-40 + 22 * eio(u))), (0, 0, 10), 24
STATE = {k: v for k, v in globals().items() if len(k) == 3 and k[0] == 's' and k[1:].isdigit()}

def pins(sid):
    if sid in ('s01', 's02', 's05', 's07', 's11', 's12', 's13', 's15', 's16'):
        d = {f"lantai{k}": project(cam, (0, -HW - .2, z + 6.42)) for k, z in enumerate(FZ)}
        d["blok"] = project(cam, tuple(np.array(blok.location) + [0, -1.8, 1.2])); return d
    if sid == 's10': return {k: project(cam, v) for k, v in MAPPIN.items()}
    if sid == 's08': return {'t2003': project(cam, (-1, 0, 3.7)), 't2006': project(cam, (1, 0, 3.7 + TR06.location.z))}
    if sid == 's09': return {'persik': project(cam, (SX0 - .8, 7.4, 15.4)), 'psis': project(cam, (SX0 - .8, -7.4, 15.4))}
    return {}

setup_render(RES, 24, 'JPEG')
sc.render.image_settings.quality = 88
cam, cd = camera()
print(f"bangun {time.time() - T0:.1f} dtk", flush=True)
for sh in SHOTS_JSON:
    sid, dur = sh['id'], sh['dur']
    if ONLY and sid not in ONLY: continue
    n = max(2, round(dur * FPS)); od = os.path.join(OUT, sid); os.makedirs(od, exist_ok=True)
    P_ = []; ts = time.time()
    for f in range(n):
        u = f / (n - 1); t = f / FPS
        loc, tgt, lens = STATE[sid](u, t)
        cam.location = loc; cd.lens = lens; aim(cam, tgt); bpy.context.view_layer.update()
        P_.append(pins(sid))
        if f % FSTEP and f != n - 1: continue
        fp = os.path.join(od, f"f{f:04d}.jpg")
        if os.path.exists(fp) and FSTEP == 1: continue
        sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
    json.dump({'n': n, 'fps': FPS, 'pins': P_}, open(os.path.join(od, 'pins.json'), 'w'))
    print(f"{sid} {n} frame {time.time() - ts:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
