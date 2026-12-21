# Stadion Madura (prosedural, malam) untuk babak Madura United (s09-s14).
# Ilustrasi bergaya Gelora Madura Ratu Pamelingan: lapangan + lintasan, tribun utama beratap di barat,
# tribun terbuka di tiga sisi lain, 4 menara lampu, papan skor 3D di utara. Ditambah dua sapi karapan low-poly
# yang berlari di lintasan (julukan Sapeh Kerrab). Bukan replika arsitektur yang presisi.
# Sumbu: lapangan memanjang di X, pusat (0,0,0).
#   Mandiri : Blender -b --factory-startup --python stadion.py -- <out> [RES%] [kamera,..]
#   Pustaka : set STD_LIB = True lalu exec(...) setelah kit.py + clear()
import bpy, sys, os, math, time, numpy as np
STANDALONE = 'STD_LIB' not in globals()
if STANDALONE:
    HERE = os.path.dirname(os.path.abspath(__file__))
    exec(open(os.path.join(HERE, 'kit.py')).read())
    T0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = argv[0] if argv else "/tmp/stadion"
    RES = int(argv[1]) if len(argv) > 1 else 40
    ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
    os.makedirs(OUT, exist_ok=True)
    clear()

RED, GOLD, WHITE = np.array(lin('#C21E1E')), np.array(lin('#E3B23C')), np.array((.85, .85, .87))
ground, grass, lines_, track, stand, seats, roof, steel, crowd, board = [Mesh() for _ in range(10)]

# ---------- tanah, rumput belang, garis ----------
ground.box((0, 0, -1), (900, 900, .92), (.05, .05, .055))
track.box((0, 0, -.12), (128, 86, .08), lin('#8E3A2C'))
grass.box((0, 0, -.1), (112, 72, .06), lin('#2E5A2A'))
for q in range(16):
    x0 = -56 + q * 7
    grass.quads([[[x0, -36, -.035], [x0 + 7, -36, -.035], [x0 + 7, 36, -.035], [x0, 36, -.035]]], lin('#3A6E31') if q % 2 else lin('#2B5426'))
def ln(p, q, th=.12): lines_.bars([[p[0], p[1], -.03]], [[q[0], q[1], -.03]], th, (.9, .9, .9))
for a, b in [((-52.5, -34), (52.5, -34)), ((52.5, -34), (52.5, 34)), ((52.5, 34), (-52.5, 34)), ((-52.5, 34), (-52.5, -34)), ((0, -34), (0, 34))]: ln(a, b)
for sx in (-1, 1):
    for a, b in [((52.5, -20.16), (36, -20.16)), ((36, -20.16), (36, 20.16)), ((36, 20.16), (52.5, 20.16))]: ln((a[0] * sx, a[1]), (b[0] * sx, b[1]))
    for y in (-3.66, 3.66): steel.bars([[52.5 * sx, y, 0]], [[52.5 * sx, y, 2.44]], .12, (1, 1, 1))
    steel.bars([[52.5 * sx, -3.66, 2.44]], [[52.5 * sx, 3.66, 2.44]], .12, (1, 1, 1))
ang = np.linspace(0, 2 * math.pi, 49)
for k in range(48): ln((9.15 * math.cos(ang[k]), 9.15 * math.sin(ang[k])), (9.15 * math.cos(ang[k + 1]), 9.15 * math.sin(ang[k + 1])), .1)
for k in range(7): ln((-64, -43 + k * 1.2 + .6), (64, -43 + k * 1.2 + .6), .06)   # lajur lintasan (sisi selatan)

# ---------- tribun (sesuai foto Gelora Madura Ratu Pamelingan) ----------
# barat = tribun utama beratap: kursi ungu, blok putih VIP di tengah, rangka atap baja merah, tiang merah.
# utara/selatan/timur = tribun terbuka beton, kursi merah & putih per blok.
PURPLE, CREAM, ORANGE, YELLOW, GREEN_G = np.array(lin('#4A2668')), np.array(lin('#E8E0CC')), np.array(lin('#E0601F')), np.array(lin('#FFD21F')), np.array(lin('#1E6B38'))
SIDES = [  # (pusat tepi depan, arah ke belakang, arah sepanjang, panjang, baris)
    ((0, -46, 0), (0, -1, 0), (1, 0, 0), 120, 20),   # selatan, terbuka
    ((0, 46, 0), (0, 1, 0), (1, 0, 0), 120, 20),     # utara, terbuka
    ((-66, 0, 0), (-1, 0, 0), (0, 1, 0), 80, 26),    # barat, tribun utama beratap
    ((66, 0, 0), (1, 0, 0), (0, 1, 0), 80, 18),      # timur, terbuka
]
ROW_D, ROW_H = .85, .48
CROWD_ROWS = []
for si, (c0, nb, tg, L, rows) in enumerate(SIDES):
    c0, nb, tg = np.array(c0, float), np.array(nb, float), np.array(tg, float)
    stand.boxes([c0 - [0, 0, .1]], [tg], [nb], L, .4, 1.2, WHITE)                      # dinding pembatas putih
    steel.bars([c0 - tg * L / 2 + [0, 0, 1.6]], [c0 + tg * L / 2 + [0, 0, 1.6]], .06, (.75, .76, .8))   # pagar besi abu
    for r in range(rows):
        base = c0 + nb * (1 + r * ROW_D) + [0, 0, 1.0 + r * ROW_H]
        stand.boxes([base + nb * ROW_D / 2 - [0, 0, ROW_H]], [tg], [nb], L, ROW_D, ROW_H, (.62, .62, .63) if r % 2 else (.55, .55, .56))
        xs = np.arange(-L / 2 + .4, L / 2 - .4, .55); k = len(xs)
        C = base[None] + tg[None] * xs[:, None] + nb * .3
        if si == 2:
            col = np.where((np.abs(xs) < 9)[:, None], CREAM, PURPLE)
            keep = ((np.arange(k) % 26) > 1) & ~((np.abs(xs) < 3.5) & (r < 6))   # lorong tengah di bawah
        else:
            col = np.where(((((xs + L / 2) // 12) % 2) == 0)[:, None], RED, WHITE)
            keep = (np.arange(k) % 22) > 1
        col = col * (.88 + .22 * hsh(np.arange(k) + r * 97 + si * 13))[:, None]
        seats.boxes(C[keep], tg, -nb, .44, .4, .36, col[keep]); seats.boxes(C[keep] + nb * .18, tg, -nb, .44, .06, .7, col[keep] * .8)
        CROWD_ROWS.append((C[keep] + nb * .05, tg, nb, r, si))
    top = c0 + nb * (1 + rows * ROW_D) + [0, 0, 1.0 + rows * ROW_H]
    if si != 2:
        stand.boxes([top - [0, 0, top[2] + .1]], [tg], [nb], L + 2, .6, top[2] + 1.6, (.72, .72, .7))   # dinding belakang terbuka
        continue
    # --- tribun utama barat ---
    stand.boxes([top - [0, 0, top[2] + .1]], [tg], [nb], L + 2, .8, top[2] + 6.5, CREAM)                # dinding belakang krem
    for s in np.arange(-L / 2 + 1, L / 2 - 1, 1.6):                                                    # frieze motif gelap
        stand.boxes([top + tg * s + [0, 0, 3.6] - nb * .45], [tg], [nb], 1.1, .1, 1.8, lin('#4A1612'))
        stand.boxes([top + tg * (s + .55) + [0, 0, 4.3] - nb * .46], [tg], [nb], .25, .1, .4, CREAM)
    # lorong + kanopi merah
    tn = c0 + nb * 1.2
    stand.boxes([tn], [tg], [nb], 7.4, 4.5, 3.2, CREAM); stand.boxes([tn + nb * .2], [tg], [nb], 5, 4.8, 2.6, GREEN_G)
    roof.boxes([tn - nb * .6 + [0, 0, 3.2]], [tg], [nb], 8.2, 2.2, .35, RED)
    # atap + rangka baja merah + tiang merah
    RZ = top[2] + 9.0; front = c0 + nb * 3.0 + [0, 0, RZ]; back = top + [0, 0, 7.0]
    roof.quads([[back - tg * L / 2, back + tg * L / 2, front + tg * L / 2, front - tg * L / 2]], (.2, .2, .22))
    roof.boxes([front - [0, 0, .7]], [tg], [nb], L, .5, .7, RED)                                       # lis depan merah
    for s in np.linspace(-L / 2, L / 2, 11):
        mid = c0 + nb * (1 + rows * ROW_D * .55) + tg * s
        steel.bars([mid + [0, 0, 1.0 + rows * ROW_H * .55]], [mid + [0, 0, RZ - 1.4]], .55, RED)          # tiang silinder merah
        steel.bars([back + tg * s], [front + tg * s], .35, RED)                                       # gelagar atas
        steel.bars([back + tg * s - [0, 0, 2.2]], [front + tg * s - [0, 0, 1.4]], .25, RED)            # gelagar bawah
        for q in np.linspace(0, 1, 7)[:-1]:                                                           # diagonal rangka
            p0 = back + (front - back) * q + tg * s; p1 = back + (front - back) * (q + 1 / 6) + tg * s
            steel.bars([p0], [p1 - [0, 0, 1.4 + .8 * (1 - q)]], .16, RED)
    for j in range(5):                                                                                   # rangka melintang
        q = j / 4; p = back + (front - back) * q - [0, 0, 1.2]
        steel.bars([p - tg * L / 2], [p + tg * L / 2], .22, RED)
    ROOF_LED = [(front + tg * s + nb * .5 - [0, 0, 1.0]) for s in np.linspace(-L / 2 + 4, L / 2 - 4, 8)]
    # --- fasad luar (foto Commons 2022: oranye, sayap bertingkat, panel ukir, portal merah-kuning) ---
    fx = top + nb * .5; z0 = -top[2]; FH = top[2] + 8
    stand.boxes([fx + nb * .4 + [0, 0, z0]], [tg], [nb], L + 6, .8, FH, ORANGE)
    for d in (-1, 1):                                                                     # sayap ujung bertingkat
        for k_, (w_, h_) in enumerate(((10, FH + 4), (7, FH + 6), (4, FH + 7.5))):
            stand.boxes([fx + tg * d * (L / 2 + 1 - w_ / 2) + nb * (1.0 + k_ * .4) + [0, 0, z0]], [tg], [nb], w_, .8, h_,
                        lin('#C24A1C') if k_ % 2 else lin('#7A2518'))
        for z in np.arange(2, FH + 4, 1.4):
            stand.boxes([fx + tg * d * (L / 2 - 4) + nb * 1.45 + [0, 0, z0 + z]], [tg], [nb], 10, .1, .12, lin('#5A1A10'))
    for s_ in np.linspace(-L / 2 + 12, L / 2 - 12, 10):                                  # panel ukir emas-coklat
        if abs(s_) < 11: continue
        stand.boxes([fx + tg * s_ + nb * .85 + [0, 0, z0 + FH - 7]], [tg], [nb], 5, .2, 5, lin('#9A6A2A'))
        for q in range(4):
            stand.boxes([fx + tg * (s_ - 1.8 + q * 1.2) + nb * .97 + [0, 0, z0 + FH - 6.4]], [tg], [nb], .5, .1, 3.8, lin('#5E3A14'))
    for z in (5, 9):                                                                      # jendela louver gelap
        for d in (-1, 1): stand.boxes([fx + tg * d * 22 + nb * .85 + [0, 0, z0 + z]], [tg], [nb], 22, .3, 1.0, (.05, .04, .04))
    for s_ in np.linspace(-L / 2 + 12, L / 2 - 12, 8):                                   # gerbang hijau chevron
        if abs(s_) < 11: continue
        stand.boxes([fx + tg * s_ + nb * 1.0 + [0, 0, z0]], [tg], [nb], 4, .2, 3.2, GREEN_G)
        for zz in (.4, 1.5):
            for d in (-1, 1): stand.bars([fx + tg * (s_ + d * 1.6) + nb * 1.12 + [0, 0, z0 + zz]], [fx + tg * s_ + nb * 1.12 + [0, 0, z0 + zz + 1.2]], .16, WHITE)
    roof.boxes([fx + nb * 1.5 + [0, 0, z0 + FH]], [tg], [nb], L + 6, 3.0, .5, lin('#3A1E12'))   # atap overhang + braket
    for s_ in np.linspace(-L / 2, L / 2, 21):
        steel.bars([fx + tg * s_ + nb * .9 + [0, 0, z0 + FH - 2]], [fx + tg * s_ + nb * 2.9 + [0, 0, z0 + FH]], .15, lin('#3A1E12'))
    pc = fx + nb * 3.0 + [0, 0, z0]; PH = 13                                              # portal tengah
    for d in (-1, 1):
        stand.bars([pc + tg * d * 8.5], [pc + tg * d * 10 + [0, 0, PH]], 1.8, RED)
        stand.bars([pc + tg * d * 7.5 + nb * .95], [pc + tg * d * 9.0 + nb * .95 + [0, 0, PH]], .5, YELLOW)
        stand.boxes([pc + tg * d * 8.5], [tg], [nb], 2.6, 2.6, 1.0, (.8, .78, .7))
    stand.boxes([pc + [0, 0, PH]], [tg], [nb], 22, 2.4, 3.6, lin('#C8341A'))
    stand.boxes([pc + nb * 1.21 + [0, 0, PH]], [tg], [nb], 22, .05, .25, YELLOW); stand.boxes([pc + nb * 1.21 + [0, 0, PH + 3.4]], [tg], [nb], 22, .05, .25, YELLOW)
    stand.boxes([pc + [0, 0, PH - 7.5]], [tg], [nb], 16, .3, 7.0, lin('#B01818'))         # billboard
    stand.boxes([pc], [tg], [nb], 14, .3, 3.5, GREEN_G)
    FAC = dict(fx=fx, nb=nb, tg=tg, pc=pc, PH=PH, FH=FH, z0=z0)

# ---------- menara lampu rangka (4 sudut) + lampu atap tribun utama ----------
FLOOD_M = mat_emit("SM_Lampu", (1, .97, .9), 0.0)
fl = Mesh(); FLOODS = []
for sx in (-1, 1):
    for sy in (-1, 1):
        b0 = np.array([80 * sx, 60 * sy, 0]); H = 45
        for cx, cy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            steel.bars([b0 + [cx * 1.4, cy * 1.4, 0]], [b0 + [cx * .5, cy * .5, H]], .22, (.6, .6, .64))
        for z in np.arange(0, H, 3.0):
            w0, w1 = 1.4 - .9 * z / H, 1.4 - .9 * (z + 3) / H
            for (ax, ay), (bx, by) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
                steel.bars([b0 + [ax * w0, ay * w0, z]], [b0 + [bx * w1, by * w1, z + 3]], .1, (.6, .6, .64))
        tg_ = np.array([-sy, sx, 0.]) / math.sqrt(2); nn = np.array([sx, sy, 0.]) / math.sqrt(2)
        hc = b0 + [0, 0, H]
        stand.boxes([hc - [0, 0, .3] + nn * .4], [tg_], [nn], 10.5, .7, 6.6, (.12, .12, .14))
        for i_ in range(6):
            for j_ in range(4):
                fl.boxes([hc - nn * .05 + tg_ * (-4.4 + i_ * 1.76) + [0, 0, .4 + j_ * 1.5]], [tg_], [nn], 1.4, .25, 1.1, (1, 1, 1))
        for j in range(3):
            FLOODS.append(lamp('SPOT', f"SM_Spot{sx}{sy}{j}", tuple(hc + [-sx * 1.5, -sy * 1.5, 3 - j]), (sx * 10 - j * 8 * sx, sy * 6, 0),
                               2.6e5, (1, .96, .9), size=1.5, spot=(math.radians(62), .5), shadow=j == 0))
for p in ROOF_LED:
    fl.box(p, (.6, 3.0, .8), (1, 1, 1))
    FLOODS.append(lamp('SPOT', f"SM_SpotAtap{len(FLOODS)}", tuple(p), (0, p[1] * .5, 0), 4e4, (1, .96, .9), size=1.0, spot=(math.radians(55), .6), shadow=False))
fl.obj("SM_LampuMenara", FLOOD_M)

# ---------- papan skor 3D (utara, di atas tribun) + layar ----------
SB_C = np.array([0, 66, 16])
board.box(SB_C - [0, 0, 16], (2, 2, 16), (.3, .3, .33)); board.box(SB_C - [12, 0, 16], (1.5, 1.5, 16), (.3, .3, .33))
board.box(SB_C + [6, 0, 0], (32, 2.2, 13), (.05, .05, .06))
board.box(SB_C + [6, -1.15, 12.6], (32.6, .4, .8), RED)
SCREEN_M = mat_emit("SM_Layar", (.02, .03, .05), 1.0)
scr = Mesh(); sx0, sz0 = SB_C[0] + 6, SB_C[2] + 1
scr.quads([[[sx0 - 15, SB_C[1] - 1.12, sz0], [sx0 + 15, SB_C[1] - 1.12, sz0], [sx0 + 15, SB_C[1] - 1.12, sz0 + 11], [sx0 - 15, SB_C[1] - 1.12, sz0 + 11]]], (1, 1, 1))
SCREEN = scr.obj("SM_LayarSkor", SCREEN_M)
SCREEN_CENTER = (float(sx0), float(SB_C[1] - 1.2), float(sz0 + 5.5))

# ---------- penonton (tersembunyi, dipakai s13) ----------
pal = np.array([RED, lin('#8E1414'), WHITE, GOLD, (.03, .03, .04)])
for C, tg, nb, r, si in CROWD_ROWS:
    k = len(C); h = hsh(np.arange(k) * 1.7 + r * 551 + si * 77); keep = h > .12; C2 = C[keep]; kk = len(C2)
    col = pal[(hsh(np.arange(kk) * 3.1 + r + si) * 5).astype(int) % 5]
    crowd.boxes(C2, tg, nb, .44, .3, 1.0 + .15 * h[keep], col); crowd.boxes(C2 + [0, 0, 1.08], tg, nb, .22, .22, .24, (.45, .32, .22))

# ---------- sapi karapan (low-poly, dua ekor + kaleles/kereta + joki) ----------
def sapi(name, col):
    m = Mesh()
    m.box((0, 0, 1.0), (2.4, 1.0, 1.0), col)                    # badan
    m.box((1.25, 0, 1.5), (.7, .7, .55), col * .9)                # punuk/leher
    m.box((1.75, 0, 1.25), (.7, .55, .6), col * .85)              # kepala
    for sy in (-1, 1): m.bars([[1.9, .2 * sy, 1.8]], [[2.05, .55 * sy, 2.25]], .12, (.9, .88, .8))   # tanduk
    m.box((2.15, 0, 1.25), (.25, .45, .3), (.15, .1, .08))        # moncong
    m.box((1.55, 0, 2.15), (.5, .9, .12), RED)                    # hiasan kepala merah
    m.box((-1.3, 0, 1.6), (.12, .12, .6), col * .7)               # ekor
    return m
LEGS = []
SAPI = []
for i, col in enumerate([np.array(lin('#6B3A22')), np.array(lin('#8A5230'))]):
    m = sapi(f"SM_Sapi{i}", col); o = m.obj(f"SM_Sapi{i}", mat_attr(f"SM_Kulit{i}", rough=.7, vary=.25, nscale=4))
    legs = []
    for lx in (.85, -.85):
        for ly in (-.3, .3):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(lx, ly, .5)); L_ = bpy.context.active_object
            L_.scale = (.22, .22, 1.0); L_.data.materials.append(o.data.materials[0]); L_.parent = o; legs.append(L_)
            L_.name = f"SM_Kaki{i}{len(legs)}"
            me = L_.data
            for v in me.vertices: v.co.z += .5   # pivot di pinggul
            L_.location.z = 0.0 + .0
    o.location = (0, -42 + i * 1.3, 0); SAPI.append(o); LEGS.append(legs)
kr = Mesh()
kr.bars([[-1.2, -42, .5]], [[-4.5, -41.35, .5]], .2, (.55, .4, .25))   # kaleles sederhana
kr.box((-4.6, -41.35, .3), (1.4, 1.6, .2), (.5, .36, .22))
kr.box((-4.6, -41.35, .5), (.4, .4, 1.1), RED); kr.box((-4.6, -41.35, 1.6), (.3, .3, .3), (.45, .32, .22))
KALELES = kr.obj("SM_Kaleles", mat_attr("SM_Kayu", rough=.8, vary=.2, nscale=3))
def sapi_lari(x, t, show=True):
    """letakkan dua sapi + kaleles di x pada lintasan selatan, kaki diayun dari waktu t (deterministik)."""
    for i, o in enumerate(SAPI):
        o.location = (x, -42 + i * 1.3, .05 + abs(math.sin(t * 9 + i)) * .12); o.hide_render = not show
        for j, L_ in enumerate(LEGS[i]): L_.rotation_euler = (0, math.sin(t * 18 + j * math.pi + i) * .55, 0); L_.hide_render = not show
    KALELES.location = (x, 0, .05); KALELES.hide_render = not show

OBJ = {}
OBJ['tanah'] = ground.obj("SM_Tanah", mat_attr("SM_Aspal", rough=.85, vary=.3, nscale=.08, spec=.3))
OBJ['lintasan'] = track.obj("SM_Lintasan", mat_attr("SM_Tartan", rough=.9, vary=.25, bump=.3, nscale=2.0, spec=.25))
OBJ['rumput'] = grass.obj("SM_Rumput", mat_attr("SM_RumputM", rough=.92, vary=.25, bump=.35, nscale=1.6, spec=.2))
OBJ['garis'] = lines_.obj("SM_Garis", mat_attr("SM_Kapur", rough=.8))
OBJ['tribun'] = stand.obj("SM_Tribun", mat_attr("SM_Beton", rough=.88, vary=.3, bump=.25, nscale=.9, spec=.3))
OBJ['kursi'] = seats.obj("SM_Kursi", mat_attr("SM_Plastik", rough=.36, vary=.08, nscale=3, spec=.55, coat=.15))
OBJ['atap'] = roof.obj("SM_Atap", mat_attr("SM_Seng", rough=.45, metal=.5, vary=.1, nscale=.5))
OBJ['baja'] = steel.obj("SM_Baja", mat_attr("SM_BajaM", rough=.35, metal=.7, vary=.06, nscale=2))
OBJ['papan'] = board.obj("SM_PapanSkor", mat_attr("SM_PapanM", rough=.5, metal=.3))
OBJ['penonton'] = crowd.obj("SM_Penonton", mat_attr("SM_Baju", rough=.8, vary=.15, nscale=4, spec=.3))
OBJ['penonton'].hide_render = True
_R = (math.pi / 2, 0, -math.pi / 2); _f = FAC; _nb, _tg = _f['nb'], _f['tg']
_M_W = mat_solid("SM_HurufPutih", (.92, .92, .92), rough=.4); _M_R = mat_solid("SM_HurufMerah", lin('#C8231A'), rough=.4)
_M_Y = mat_solid("SM_HurufKuning", lin('#FFD21F'), rough=.4)
_top = _f['fx'] + _nb * 1.6 + [0, 0, _f['z0'] + _f['FH'] + 2.2]
text3d("SM_HurufMadura", "MADURA", 3.4, .4, _M_R, tuple(_top + _tg * 9.5), rot=_R)
text3d("SM_HurufUnited", "UNITED FC", 3.4, .4, _M_W, tuple(_top - _tg * 8.5), rot=_R)
_pc = _f['pc'] + _nb * 1.3
text3d("SM_HurufStadion", "STADION", .9, .15, _M_Y, tuple(_pc + [0, 0, _f['PH'] + 2.7]), rot=_R)
text3d("SM_HurufGelora", "GELORA MADURA RATU PAMELINGAN", 1.15, .15, _M_Y, tuple(_pc + [0, 0, _f['PH'] + 1.1]), rot=_R)
text3d("SM_HurufBillboard", "MADURA UNITED", 1.7, .1, _M_W, tuple(_f['pc'] + _nb * .25 + [0, 0, _f['PH'] - 4.2]), rot=_R)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=2.3, depth=.3, location=tuple(_f['fx'] + _nb * 1.0 + [0, 0, _f['z0'] + _f['FH'] - 2.6]),
                                    rotation=(0, math.pi / 2, 0))
CREST = bpy.context.active_object; CREST.name = "SM_Lencana"; CREST.data.materials.append(_M_R)

def sky(top, hor, strength=1.0):
    w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    g = next((n for n in nt.nodes if n.type == "VALTORGB"), None)
    if g is None:
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); g = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], g.inputs["Fac"]); nt.links.new(g.outputs["Color"], bg.inputs["Color"])
        g.color_ramp.elements[0].position = .49; g.color_ramp.elements[1].position = .9
        g.color_ramp.elements.new(.6); g.color_ramp.interpolation = 'EASE'
    E = g.color_ramp.elements; mid = tuple(h * .55 + t * .45 for h, t in zip(hor, top))
    E[0].color = (*hor, 1); E[1].color = (*mid, 1); E[2].color = (*top, 1); bg.inputs["Strength"].default_value = strength
sky(lin('#04060C'), lin('#2A1A22'), 1.0)
MOON = lamp('SUN', "SM_Bulan", (0, 0, 200), None, .15, (.6, .66, 1)); MOON.rotation_euler = (math.radians(60), 0, math.radians(-140))
FILL = lamp('AREA', "SM_Isi", (0, 0, 120), (0, 0, 0), 1.2e4, (.75, .78, 1), size=220, shadow=False)
HAZE = haze(.0004, (1, .92, .85), size=(400, 300, 70), loc=(0, 0, 35))

FACADE_L = []
for yy in (-30, 0, 30):
    FACADE_L.append(lamp('AREA', f"SM_Fasad{yy}", (-125, yy, 3), (-95, yy, 12), 3.5e4, (1, .85, .7), size=14, shadow=False))
def lights(f):
    for L_ in FLOODS: L_.data.energy = 2.6e5 * f
    set_emit(FLOOD_M, (1, .97, .9), 30 * f)
def layar(col, strength): set_emit(SCREEN_M, col, strength)

CAMS = [  # (nama, lokasi, target, lensa)
    ("d01-drone",       (-150, -170, 95), (0, 5, 4), 28),
    ("d02-lintasan",    (6, -44.5, 1.1), (-10, -41.5, 1.3), 22),
    ("d03-papan-dongak",(0, 20, 1.6), SCREEN_CENTER, 24),
    ("d04-tengah-gelap",(0, -30, 30), (0, 6, 0), 24),
    ("d05-tribun",      (10, 20, 2.0), (-40, 45, 10), 18),
    ("d06-tribun-utama",(-30, 4, 4.0), (-82, 0, 14), 20),
    ("d07-fasad",       (-150, 30, 6), (-95, 0, 10), 26),
    ("d08-fasad-depan", (-150, 0, 7), (-92, 0, 12), 30),
]

if STANDALONE:
    setup_render(RES, 32, 'JPEG')
    cam, cd = camera(); lights(1.0); layar((1, .35, .12), 3.0)
    print(f"bangun {time.time() - T0:.1f} dtk", flush=True)
    for name, loc, tgt, lens in CAMS:
        if ONLY and name not in ONLY and name[:3] not in ONLY: continue
        t = time.time(); cam.location, cd.lens = loc, lens; aim(cam, tgt)
        sapi_lari(-6 if name.startswith('d02') else 20, 1.3, show=name.startswith(('d02', 'd01')))
        OBJ['penonton'].hide_render = not name.startswith('d05')
        lights(.25 if name.startswith('d04') else 1.0)
        sc.render.filepath = os.path.join(OUT, f"{name}.jpg"); bpy.ops.render.render(write_still=True)
        print(f"{name} {time.time() - t:.1f} dtk", flush=True)
    print(f"total {time.time() - T0:.1f} dtk")
