# Animasi latar 3D video PSIS Semarang (Kisah Klub #16), 19 shot sesuai shots.json.
# Babak asal-usul (s01–s10): Stadion Jatidiri senja, kosong, berkabut; s10 lampu menyala → malam.
# Babak liga (s11–s18): malam, tangga kasta di tengah lapangan + penanda PSIS yang naik-turun, trofi 1987 & 1999.
# s19: drone mundur di atas kota malam.
# Keluaran: <out>/<id>/f0000.jpg … + pins.json (proyeksi titik 3D → piksel 1080×1920 per frame).
#   Blender -b --factory-startup --python anim.py -- <out> [RES%] [id,id,..] [langkah]
import bpy, sys, os, math, time, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'kit.py')).read())
T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/psis-anim"
RES = int(argv[1]) if len(argv) > 1 else 50
ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
FSTEP = int(argv[3]) if len(argv) > 3 else 1
SHOTS = json.load(open(os.path.join(os.path.dirname(HERE), 'shots.json')))
FPS_OF = lambda sid: 10 if int(sid[1:]) <= 10 else 15       # babak asal-usul kamera pelan → 10 fps cukup

clear()
JATI_LIB = True
exec(open(os.path.join(HERE, 'jatidiri.py')).read())

# ---------- tangga kasta (tengah lapangan) ----------
BLUE, BLUE_L, RED_N, GOLD = lin('#1F4FB0'), lin('#3B7BFF'), lin('#FF1A0E'), lin('#E8B53A')
LOW, HIGH, OUTP = (-7.0, 0.0, 3.0), (7.0, 0.0, 8.0), (-19.0, 0.0, 0.0)
steps, edge = Mesh(), Mesh()
for (cx, h) in ((-7.0, 3.0), (7.0, 8.0)):
    steps.box((cx, 0, 0), (14, 14, h), (.13, .13, .16))
    for k in range(int(h // 1.0)):                                  # garis tipis tiap meter (tekstur beton)
        steps.box((cx, -7.02, k + .5), (14.02, .02, .04), (.08, .08, .1))
    for (x0, y0, x1, y1) in ((cx - 7, -7, cx + 7, -7), (cx + 7, -7, cx + 7, 7), (cx + 7, 7, cx - 7, 7), (cx - 7, 7, cx - 7, -7)):
        edge.bars([[x0, y0, h + .06]], [[x1, y1, h + .06]], .22, (1, 1, 1))
    edge.bars([[cx - 7, -7.05, h - .25]], [[cx + 7, -7.05, h - .25]], .16, (1, 1, 1))
STEPS = steps.obj("KastaTangga", mat_attr("KastaBeton", rough=.6, vary=.25, bump=.15, nscale=.8, spec=.4))
NEON = mat_emit("KastaNeon", BLUE_L, 6.0)
EDGE = edge.obj("KastaNeon", NEON)

mk = Mesh(); mk.box((0, 0, 0), (4.2, 4.2, 4.2), (1, 1, 1))
MK_M = mat_emit("PenandaPSIS", BLUE_L, 3.0)
MARK = mk.obj("PenandaPSIS", MK_M)
mkc = Mesh(); mkc.box((0, 0, -.02), (4.5, 4.5, .5), (.04, .05, .1)); mkc.box((0, 0, 3.92), (4.5, 4.5, .5), (.04, .05, .1))
MARKC = mkc.obj("PenandaRangka", mat_solid("PenandaRangkaM", (.03, .04, .08), rough=.3, metal=.6)); MARKC.parent = MARK
MK_L = lamp('POINT', "PenandaLampu", (0, 0, 6), None, 0, BLUE_L, size=1.0); MK_L.parent = MARK

def lathe(m, prof, col, seg=28):
    a = np.linspace(0, 2 * math.pi, seg + 1); Q = []
    for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
        for i in range(seg):
            c0, s0, c1, s1 = math.cos(a[i]), math.sin(a[i]), math.cos(a[i + 1]), math.sin(a[i + 1])
            Q.append([[r0 * c0, r0 * s0, z0], [r0 * c1, r0 * s1, z0], [r1 * c1, r1 * s1, z1], [r1 * c0, r1 * s0, z1]])
    m.quads(np.array(Q), col)
CUP = [(.9, 0), (.9, .35), (.35, .45), (.22, 1.1), (.3, 1.3), (.95, 1.55), (1.15, 2.5), (1.2, 3.1), (1.05, 3.1), (.95, 2.6), (.0, 1.75)]
GOLD_M = mat_solid("Emas", GOLD, rough=.22, metal=1.0, spec=.8)
TROPHY = {}
for key, pos in (('t87', (10.0, -3.6, 8.0)), ('t99', (10.0, 3.6, 8.0))):
    m_ = Mesh(); lathe(m_, CUP, GOLD); o = m_.obj(f"Trofi{key}", GOLD_M); o.location = pos; TROPHY[key] = o
    for sx in (-1, 1):                                              # pegangan
        h_ = Mesh(); h_.bars([[1.1 * sx, 0, 2.9], [1.75 * sx, 0, 2.6], [1.75 * sx, 0, 1.9]], [[1.75 * sx, 0, 2.6], [1.75 * sx, 0, 1.9], [.95 * sx, 0, 1.7]], .18, GOLD)
        hh = h_.obj(f"Pegangan{key}{sx}", GOLD_M); hh.parent = o
SPOT_T = lamp('SPOT', "SorotTrofi", (2, -14, 22), (10, 0, 9), 0, (1, .92, .75), size=1.5, spot=(math.radians(28), .4))

bpy.ops.mesh.primitive_uv_sphere_add(radius=.22, segments=24, ring_count=12, location=(0, 0, 0))
BALL = bpy.context.active_object; BALL.name = "Bola"; BALL.data.materials.append(mat_solid("BolaM", (.92, .92, .92), rough=.45))
LEAGUE = [STEPS, EDGE, MARK, MARKC, BALL] + list(TROPHY.values()) + [c for o in TROPHY.values() for c in o.children]

# ---------- alat bantu ----------
cl = lambda x: max(0.0, min(1.0, x))
def ramp(u, a, b): return cl((u - a) / (b - a)) if b > a else float(u >= a)
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def lerp(a, b, k): return tuple(np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * k)
def bounce(x):
    x = cl(x)
    if x < .7: return (x / .7) ** 2
    y = (x - .7) / .3; return 1 - .1 * math.sin(math.pi * y)
def shake(t, amp): return np.array([math.sin(t * 47.0) + .5 * math.sin(t * 91.3), math.sin(t * 53.1 + 1) + .5 * math.sin(t * 77.7), .6 * math.sin(t * 61.7 + 2)]) * amp
def orbit(c, r, z, ang): return (c[0] + r * math.cos(ang), c[1] + r * math.sin(ang), z)
def climb(a, b, k, h=5.0):   # naik: lengkung lompat
    p = np.array(lerp(a, b, eio(k))); p[2] += h * math.sin(math.pi * cl(k)); return tuple(p)
def drop(a, b, k):           # jatuh: geser keluar lalu jatuh memantul
    s = eio(ramp(k, 0, .35)); z = a[2] + (b[2] - a[2]) * bounce(ramp(k, .25, 1))
    return (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, z)

SENJA = dict(top=lin('#2A2340'), hor=lin('#E08A4C'), st=1.4, sun=2.2, sunc=(1, .62, .38), fill=3e4, fillc=(.95, .78, .7), hz=.0009, hzc=(1, .82, .66), win=.6)
MALAM = dict(top=lin('#050913'), hor=lin('#14213D'), st=1.0, sun=.05, sunc=(.6, .65, 1), fill=6e3, fillc=(.7, .75, 1.0), hz=.0005, hzc=(.85, .88, 1), win=3.0)
def mood_mix(k):
    g = lambda key: lerp(SENJA[key], MALAM[key], k) if isinstance(SENJA[key], tuple) else SENJA[key] + (MALAM[key] - SENJA[key]) * k
    sky(g('top'), g('hor'), g('st')); SUN.data.energy = g('sun'); SUN.data.color = g('sunc')
    FILL.data.energy = g('fill'); FILL.data.color = g('fillc'); HAZE_V.inputs["Density"].default_value = g('hz')
    HAZE_V.inputs["Color"].default_value = (*g('hzc'), 1); set_emit(WIN_MAT, (1, .75, .45), g('win'))

def base(night=0.0, led=0.0, league=False, crowd=False, neon=BLUE_L, mk_col=BLUE_L, mk_glow=0.0, trophies=(), t_scale=None):
    mood_mix(night); lights(led)
    for o in LEAGUE: o.hide_render = not league
    BALL.hide_render = True
    OBJ['penonton'].hide_render = OBJ['bendera'].hide_render = not crowd
    red_ = neon == RED_N; set_emit(NEON, neon, 2.2 if red_ else 6.0); set_emit(MK_M, mk_col, (1.2 + 3 * mk_glow) if mk_col == RED_N else (3.0 + 9 * mk_glow)); MK_L.data.energy = 4e3 * mk_glow; MK_L.data.color = mk_col
    MARK.rotation_euler = (0, 0, 0)
    for k, o in TROPHY.items():
        on = league and k in trophies; s = (t_scale or {}).get(k, 1.0) if on else 1.0
        for x in [o] + list(o.children): x.hide_render = not on
        o.scale = (max(s, .001),) * 3
    SPOT_T.data.energy = 9e4 if (league and trophies) else 0
    MARK.location = HIGH

# ---------- state per shot: kembalikan (lokasi kamera, target, lensa) ----------
def s01(u, t): base(); return lerp((150, -190, 120), (118, -150, 94), eio(u)), (0, 10, 0), 26
def s02(u, t): base(); return lerp((-260, -300, 60), (-228, -268, 50), eio(u)), lerp((0, 0, 10), (0, 0, 14), u), 40
def s03(u, t): base(); return lerp((8, -42, 1.6), (-8, -42, 1.9), eio(u)), lerp((-10, 40, 14), (-20, 40, 15), u), 18
def s04(u, t): base(); return lerp((-50, -36, 1.7), (-45, -29, 2.6), eio(u)), (20, 10, 4), 22
def s05(u, t): base(); k = eio(u); return lerp((-30, -52.5, 4.6), (-16, -52.5, 4.9), k), lerp((30, -48, 5.4), (44, -48, 5.6), k), 45
def s06(u, t): base(); return lerp((60, 0, 1.8), (47, 0, 2.3), eio(u)), (-20, 0, 3), 20
def s07(u, t):
    base(); a = math.radians(-90 + 40 * eio(u)); return (5 * math.cos(a), 5 * math.sin(a), 150 - 22 * eio(u)), (0, 0, 0), 24
def s08(u, t): base(); return (0, 0, 1.4), lerp((0, 40, 22), (6, 40, 27), eio(u)), 14
def s09(u, t): base(); return lerp((-20, 78, 26), (-4, 78, 27.5), eio(u)), lerp((20, -10, 8), (10, -10, 8), u), 20
def s10(u, t):
    k = eio(ramp(u, .45, .8)); f = eout(ramp(u, .5, .62))
    base(night=k, led=f); return lerp((0, -12, 3), (0, -22, 6.5), eio(u)), (0, 50, 14), 16

def s11(u, t):   # 1987: sundulan Saiful Amri → trofi pertama
    g = eout(ramp(u, .68, .84)) * (1 + .15 * math.sin(math.pi * ramp(u, .68, 1)))
    base(night=1, led=1, league=True, trophies=('t87',), t_scale={'t87': g}, mk_glow=.6 * math.exp(-((u - .76) / .08) ** 2))
    BALL.hide_render = False
    if u < .2:   b = climb((30, -24, .3), (44, -1, 2.2), ramp(u, 0, .2), 7)
    elif u < .34: b = lerp((44, -1, 2.2), (52.8, 1.6, 1.5), ramp(u, .2, .34))
    else:        b = lerp((52.8, 1.6, 1.5), (54.2, 1.9, .25), eout(ramp(u, .34, .45)))
    BALL.location = b
    k = eio(ramp(u, .45, .95))
    loc = lerp((36, -9.5, 2.3), (34, -32, 15), k); tgt = lerp((49, 0, 1.6), (6, 0, 6.5), k)
    hit = math.exp(-max(0, u - .34) * 18) * (u > .34)
    return tuple(np.array(loc) + shake(t, .06 * hit)), tgt, lerp((30,), (24,), k)[0]
def s12(u, t):   # 1999: trofi kedua, menit 89
    g = eout(ramp(u, .45, .62)) * (1 + .15 * math.sin(math.pi * ramp(u, .45, .8)))
    base(night=1, led=1, league=True, trophies=('t87', 't99'), t_scale={'t99': g}, mk_glow=.6 * math.exp(-((u - .55) / .08) ** 2))
    return orbit((4, 0, 0), 32, 11 + 4 * eio(u), math.radians(-70 + 45 * eio(u))), (5, 0, 7), 26
def s13(u, t):   # 2000: sang juara terdegradasi
    fl = 1.0 if u < .3 else (1.0 if math.sin(t * 31) + math.sin(t * 13.7) > -.3 else .12) * (1 - .4 * ramp(u, .3, 1))
    base(night=1, led=fl, league=True, trophies=('t87', 't99'), neon=RED_N if u > .3 else BLUE_L)
    MARK.location = drop(HIGH, LOW, ramp(u, .3, .55)); MARK.rotation_euler = (0, .25 * math.sin(math.pi * ramp(u, .3, .5)), 0)
    hit = math.exp(-max(0, u - .52) * 10) * (u > .52)
    return tuple(np.array(lerp((26, -27, 9), (23, -24, 10), u)) + shake(t, .25 * hit)), (1, 0, 4.5), 26
def s14(u, t):   # naik lagi, final 2006 kalah dari Persik
    base(night=1, led=1, league=True, trophies=('t87', 't99'), mk_glow=.5 * math.exp(-((u - .42) / .08) ** 2))
    MARK.location = climb(LOW, HIGH, ramp(u, .15, .42), 6) if u < .42 else HIGH
    if u > .7: MARK.rotation_euler = (0, 0, .12 * math.sin(t * 22) * math.exp(-(u - .7) * 8))
    return orbit((2, 0, 0), 30, 9 + 3 * eio(u), math.radians(205 + 40 * eio(u))), (2, 0, 6), 26
def s15(u, t):   # 2009 turun, 2014 sepak bola gajah → diskualifikasi
    red = u > .62
    base(night=1, led=1 if u < .62 else .45, league=True, trophies=('t87', 't99'), neon=RED_N if u > .15 else BLUE_L, mk_col=RED_N if red else BLUE_L, mk_glow=.8 if red else 0)
    MARK.location = drop(HIGH, LOW, ramp(u, .15, .38)) if u < .62 else drop(LOW, OUTP, ramp(u, .62, .85))
    hit = math.exp(-max(0, u - .82) * 10) * (u > .82) + math.exp(-max(0, u - .36) * 10) * (u > .36) * .6
    return tuple(np.array(lerp((-2, -40, 12), (-9, -42, 10), eio(u))) + shake(t, .22 * hit)), lerp((0, 0, 4), (-7, 0, 3), eio(u)), 24
def s16(u, t):   # 2017: menang 6-4, kembali ke kasta tertinggi
    up = ramp(u, .48, .7); glow = math.exp(-((u - .7) / .1) ** 2)
    base(night=1, led=1, league=True, trophies=('t87', 't99'), mk_glow=glow)
    MARK.location = climb(OUTP, LOW, ramp(u, .02, .22), 3) if u < .48 else climb(LOW, HIGH, up, 7)
    return lerp((-26, -22, 3), (-12, -28, 7), eio(u)), lerp((-8, 0, 4), (5, 0, 8), eio(u)), 24
def s17(u, t):   # 7 musim bertahan, 2025 juru kunci → turun
    base(night=1, led=1 if u < .7 else .5, league=True, trophies=('t87', 't99'), neon=RED_N if u > .7 else BLUE_L)
    MARK.location = drop(HIGH, LOW, ramp(u, .7, .92)) if u > .7 else HIGH
    hit = math.exp(-max(0, u - .9) * 10) * (u > .9)
    return tuple(np.array(orbit((2, 0, 0), 28, 13 - 2 * eio(u), math.radians(-35 - 30 * eio(u)))) + shake(t, .2 * hit)), (2, 0, 5), 26
def s18(u, t):   # Panser Biru & Sneks nggak pernah pergi
    base(night=1, led=1, league=True, crowd=True, trophies=('t87', 't99'))
    MARK.location = LOW
    return lerp((0, -30, 4), (0, -25, 10), eio(u)), lerp((0, 46, 13), (0, 46, 16), u), 18
def s19(u, t):   # CTA: drone mundur di atas kota
    base(night=1, led=1, league=True, crowd=True, trophies=('t87', 't99')); MARK.location = LOW
    k = eio(u); return lerp((40, -62, 30), (165, -215, 135), k), lerp((0, 0, 8), (0, 10, 0), k), 26
STATE = {k: v for k, v in globals().items() if len(k) == 3 and k[0] == 's' and k[1:].isdigit()}

def pins(sid):
    if int(sid[1:]) < 11 or sid == 's19': return {}
    d = {'atas': project(cam, (7, -7.2, 4.2)), 'bawah': project(cam, (-7, -7.2, 1.6)),
         'psis': project(cam, tuple(np.array(MARK.location) + [0, 0, 6.2]))}
    for k, o in TROPHY.items(): d[k] = project(cam, tuple(np.array(o.location) + [0, 0, 4.2]))
    if sid == 's11': d['gawang'] = project(cam, (52.5, 0, 3.4))
    return d

setup_render(RES, 16, 'JPEG')
sc.render.image_settings.quality = 86
cam, cd = camera()
print(f"bangun {time.time() - T0:.1f} dtk", flush=True)
for sh in SHOTS:
    sid = sh['id']; dur = sh['t1'] - sh['t0']; fps = FPS_OF(sid)
    if ONLY and sid not in ONLY: continue
    n = max(2, round(dur * fps)); od = os.path.join(OUT, sid); os.makedirs(od, exist_ok=True)
    P_ = []; ts = time.time()
    for f in range(n):
        u = f / (n - 1); t = f / fps
        loc, tgt, lens = STATE[sid](u, t)
        cam.location = loc; cd.lens = lens; aim(cam, tgt); bpy.context.view_layer.update()
        P_.append(pins(sid))
        if f % FSTEP and f != n - 1: continue
        fp = os.path.join(od, f"f{f:04d}.jpg")
        if os.path.exists(fp) and FSTEP == 1: continue
        sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
    json.dump({'n': n, 'fps': fps, 'pins': P_}, open(os.path.join(od, 'pins.json'), 'w'))
    print(f"{sid} {n} frame {time.time() - ts:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
