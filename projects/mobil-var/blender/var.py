# Dunia "VAR Mobile": stadion malam (stadion.py) + parkiran timur + truk VAR Mobile (cutaway) + interior VOR/server
# + 13 titik kamera stadion + monitor OFR + wasit low-poly + ruang VAR permanen generik. Lalu render daftar kamera studi.
#   Blender -b --factory-startup --python var.py -- <out> <RES%> [kamera,..|''] [malam|siang]
import bpy, os, sys, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'stadion.py')).read().split('# ---------- daftar sudut kamera')[0]
exec(compile(_src, 'stadion.py', 'exec'))
from bpy_extras.object_utils import world_to_camera_view

def mat(name, col, rough=.5, metal=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m
MCAT = mat_attr("Cat", rough=.3, vary=.04, nscale=4, spec=.5, coat=.3)
MTXT, MKARET, MBOLA = mat("Tulisan", (.03, .035, .05), .4), mat("Karet", (.02, .02, .02), .8), mat("Bola", (.9, .9, .9), .4)

tk, tkn, tke, ppl, env, eme, eu = Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh()
X1, Y1 = np.array([[1., 0, 0]]), np.array([[0, 1., 0]])
def ab(m, x0, x1, y0, y1, z0, z1, col):                       # kotak sejajar sumbu dunia
    m.boxes(np.array([[(x0 + x1) / 2, (y0 + y1) / 2, min(z0, z1)]]), X1, Y1, abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), col)
def bar(m, p, q, th, col): m.bars(np.array([p], float), np.array([q], float), th, col)

# ---------- truk: l sepanjang truk (+l = kabin, utara), w melintang (+w = sisi dekat kamera, timur) ----------
TX, TY = 124.0, -12.0
def tp(l, w, z): return (TX + w, TY + l, z)
def tb(m, l0, l1, w0, w1, z0, z1, col): ab(m, TX + w0, TX + w1, TY + l0, TY + l1, z0, z1, col)
WP, DK, GLASS, GREY = (.86, .87, .88), (.05, .055, .065), (.03, .05, .08), (.35, .36, .38)
Z0, ZT, L0, L1, HW, WT = .95, 3.55, -3.7, 1.9, 1.15, .05
tb(tk, -3.6, 3.2, -.45, .45, .55, .8, DK)                       # sasis
tb(tk, L0, L1, -HW, HW, Z0 - .1, Z0, GREY)                       # lantai boks
tb(tk, L0, L1, -HW, HW, ZT, ZT + .05, WP)                        # atap
tb(tk, L0, L1, -HW, -HW + WT, Z0, ZT, WP)                        # dinding jauh
tb(tk, L0, L0 + WT, -HW, HW, Z0, ZT, WP); tb(tk, L1 - WT, L1, -HW, HW, Z0, ZT, WP)
DL0, DL1, DZ = .55, 1.35, 3.0                                     # pintu samping
for a, b_ in ((L0, DL0), (DL1, L1)): tb(tkn, a, b_, HW - WT, HW, Z0, ZT, WP)
tb(tkn, DL0, DL1, HW - WT, HW, DZ, ZT, WP)
tb(tkn, -3.6, -2.65, HW, HW + .02, 1.5, 3.1, (.2, .21, .23))      # kisi ventilasi ruang server
for k in range(13): tb(tkn, -3.55, -2.7, HW, HW + .05, 1.55 + k * .12, 1.6 + k * .12, (.6, .61, .63))
# kabin
tb(tk, 1.95, 3.7, -1.0, 1.0, .8, 2.4, WP); tb(tk, 2.0, 2.9, -.95, .95, 2.4, 2.75, WP)
tb(tk, 3.7, 3.74, -.92, .92, 1.55, 2.3, GLASS); tb(tk, 3.7, 3.76, -.7, .7, .9, 1.4, DK); tb(tk, 3.6, 3.85, -1.0, 1.0, .55, .8, (.2, .2, .22))
for s in (1, -1):
    tb(tk, 2.6, 3.5, s * 1.0 - (0 if s > 0 else .02), s * 1.0 + (.02 if s > 0 else 0), 1.6, 2.3, GLASS)
    tb(tke, 3.74, 3.77, s * .65, s * .9, 1.0, 1.15, (3, 3, 2.6))
tb(tke, L0 - .02, L0, -1.0, -.8, 1.0, 1.2, (3, .2, .1)); tb(tke, L0 - .02, L0, .8, 1.0, 1.0, 1.2, (3, .2, .1))
tb(tk, -3.4, -2.0, -.9, .9, .35, .85, (.18, .19, .2))             # kompartemen generator
for k in range(4): tb(tk, -3.3, -2.1, .9, .93, .42 + k * .11, .47 + k * .11, (.45, .46, .48))
for l in (-3.3, -2.3, .4): tb(tk, l, l + .8, -.6, .6, ZT + .05, ZT + .45, (.8, .8, .82))   # unit luar AC
bar(tk, tp(-.6, .5, ZT), tp(-.6, .5, ZT + 1.3), .05, GREY); tb(tk, -.75, -.45, .35, .65, ZT + 1.3, ZT + 1.36, GREY)  # antena
for l in (-3.4, 1.6):
    for s in (1, -1): bar(tk, tp(l, s * 1.0, .6), tp(l, s * 1.15, 0), .08, (.7, .55, .1))      # kaki stabilisator
for l in (DL0 + .06, DL1 - .06): bar(tk, tp(l, HW + .05, Z0 - .05), tp(l, HW + .8, 0), .05, (.7, .72, .75))  # tangga
for f in (.25, .5, .75):
    p = lambda l: tp(l, HW + .05 + .75 * f, (Z0 - .05) * (1 - f))
    bar(tk, p(DL0 + .06), p(DL1 - .06), .05, (.7, .72, .75))
# interior: sekat, lantai, panel gelap
tb(tk, -.95, -.9, -HW, HW - .9, Z0, ZT, (.75, .76, .78)); tb(tk, -.95, -.9, HW - .9, HW, 2.9, ZT, (.75, .76, .78))
tb(tk, L0 + WT, L1 - WT, -HW + WT, HW - WT, Z0, Z0 + .01, (.08, .085, .09))
tb(tk, -.9, 1.85, -HW + WT, -HW + WT + .02, Z0, ZT, (.1, .11, .13))
tb(tk, -.85, 1.83, -1.1, -.45, Z0 + .72, Z0 + .76, (.14, .15, .17)); tb(tk, -.85, 1.83, -1.1, -.95, Z0, Z0 + .72, (.1, .1, .12))
def scr(i): v = hsh(i); return (.15 + .1 * v, .55 + .25 * v, .25 + .5 * (1 - v))
def pscr(put, u0, u1, z0, z1, i):   # isi layar: lapangan bergaris + garis/kotak/offside + titik pemain
    n, du, du_ = 5, (u1 - u0) / 5, u1 - u0; th = du_ * .014; W = (2.2, 2.2, 2.1); h = float(hsh(i * 31 + 5))
    for k in range(n): put(u0 + k * du, u0 + (k + 1) * du, z0, z1, 0, (.1, .62, .16) if k % 2 else (.07, .48, .12))
    um = u0 + du_ * (.3 + .4 * h)
    if i % 3 == 0: put(um - th, um + th, z0, z1, 1, W)
    elif i % 3 == 1:
        ua, ub, zt = u0 + du_ * .2, u1 - du_ * .2, z0 + (z1 - z0) * .55
        put(ua, ub, zt - th, zt + th, 1, W); put(ua - th, ua + th, z0, zt, 1, W); put(ub - th, ub + th, z0, zt, 1, W)
    else: put(um - th, um + th, z0, z1, 1, (3, .3, .2))
    for j in range(4):
        us, zz = u0 + du_ * (.15 + .7 * float(hsh(i * 13 + j))), z0 + (z1 - z0) * (.2 + .6 * float(hsh(i * 7 + j + 50))); r_ = du_ * .025
        put(us - r_, us + r_, zz - r_, zz + r_, 1, (2.6, 2.2, .3) if j % 2 else (.4, .6, 3))
SKIN, SH, PANTS = (.62, .42, .3), (.05, .05, .06), (.12, .14, .2)
def person_seated(l):
    tb(ppl, l - .2, l + .2, -.32, -.08, Z0 + .5, Z0 + 1.08, SH)
    tb(ppl, l - .1, l + .1, -.32, -.1, Z0 + 1.12, Z0 + 1.36, SKIN); tb(ppl, l - .105, l + .105, -.25, -.08, Z0 + 1.3, Z0 + 1.4, (.04, .03, .03))
    bar(ppl, tp(l - .12, -.21, Z0 + 1.38), tp(l + .12, -.21, Z0 + 1.38), .03, (.02, .02, .02))
    for s in (-1, 1):
        bar(ppl, tp(l + s * .11, -.3, Z0 + .55), tp(l + s * .11, -.62, Z0 + .55), .13, PANTS)
        bar(ppl, tp(l + s * .11, -.62, Z0 + .55), tp(l + s * .11, -.64, Z0 + .05), .11, PANTS)
        bar(ppl, tp(l + s * .22, -.22, Z0 + 1.0), tp(l + s * .16, -.62, Z0 + .8), .08, SH)
SEATS = [(-.3, 'VAR'), (.5, 'AVAR'), (1.3, 'RO')]
for i, (l, _) in enumerate(SEATS):
    tb(tk, l - .3, l + .3, -1.0, -.96, Z0 + .8, Z0 + 1.15, DK)
    pscr(lambda u0, u1, z0, z1, k, col: tb(tke, u0, u1, -.96 + .003 * k, -.955 + .003 * k, z0, z1, col), l - .28, l + .28, Z0 + .82, Z0 + 1.13, i)
    tb(tk, l - .36, l + .36, -1.1, -1.06, Z0 + 1.35, Z0 + 1.8, DK)
    pscr(lambda u0, u1, z0, z1, k, col: tb(tke, u0, u1, -1.06 + .003 * k, -1.055 + .003 * k, z0, z1, col), l - .34, l + .34, Z0 + 1.37, Z0 + 1.78, i + 7)
    tb(tk, l - .2, l + .2, -.75, -.6, Z0 + .76, Z0 + .78, (.2, .2, .22))
    tb(ppl, l - .24, l + .24, -.42, .02, Z0 + .42, Z0 + .5, (.12, .12, .14)); tb(ppl, l - .24, l + .24, 0, .06, Z0 + .5, Z0 + 1.05, (.12, .12, .14))
    bar(ppl, tp(l, -.2, Z0 + .05), tp(l, -.2, Z0 + .42), .06, (.3, .3, .32))
    person_seated(l)
tb(tk, -.04, .12, -.66, -.5, Z0 + .76, Z0 + .775, DK)             # alas tombol push-to-talk (kursi VAR)
bar(ppl, tp(-.12, -.32, Z0 + 1.0), tp(0, -.5, Z0 + .9), .08, SH)   # lengan VAR ke tombol
tb(ppl, -.02, .08, -.54, -.46, Z0 + .86, Z0 + .91, SKIN)
bar(ppl, tp(.04, -.52, Z0 + .89), tp(.04, -.58, Z0 + .815), .025, SKIN)   # telunjuk menekan
tb(tke, -.8, 1.8, -.15, .15, ZT - .03, ZT, (1.2, 1.25, 1.4))       # lampu plafon VOR
tb(tk, .95, 1.75, -1.1, -.86, Z0 + 2.0, Z0 + 2.32, (.9, .9, .92)); tb(tk, 1.0, 1.7, -.86, -.85, Z0 + 2.02, Z0 + 2.06, DK)   # AC 1 (ruang kerja)
# ruang server: rak + LED, UPS, 2 AC
for i, l in enumerate((-3.55, -2.9, -2.25)):
    tb(tk, l, l + .6, -1.1, -.3, Z0, Z0 + 2.0, (.06, .065, .07))
    for r_ in range(14):
        for c in range(5):
            h = hsh(i * 97 + r_ * 7 + c); col = (.2, 3, .6) if h < .6 else (3, .3, .2) if h < .75 else (.3, .8, 3)
            tb(tke, l + .08 + c * .1, l + .12 + c * .1, -.3, -.29, Z0 + .2 + r_ * .13, Z0 + .23 + r_ * .13, col)
tb(tk, -1.55, -1.05, -1.1, -.6, Z0, Z0 + 1.1, (.4, .41, .43))
for l in (-3.45, -2.45): tb(tk, l, l + .8, -1.1, -.86, Z0 + 2.12, Z0 + 2.44, (.9, .9, .92)); tb(tk, l + .05, l + .75, -.86, -.85, Z0 + 2.14, Z0 + 2.18, DK)

# ---------- wasit berdiri (low-poly orisinal) ----------
def person(x, y, yaw, pose='down', shirt=(.95, .72, .08)):
    c, s_ = math.cos(yaw), math.sin(yaw)
    P = lambda a, f, z: (x + a * c - f * s_, y + a * s_ + f * c, z)   # a = kanan, f = depan
    feet = {'walk': (.22, -.18)}.get(pose, (0, 0))
    for a, f in ((.1, feet[0]), (-.1, feet[1])):
        bar(ppl, P(a, f, 0), P(a, f * .5, .42), .13, (.03, .03, .03)); bar(ppl, P(a, f * .5, .42), P(a, 0, .78), .13, SKIN)
    bar(ppl, P(0, 0, .68), P(0, 0, .88), .36, (.03, .03, .03)); bar(ppl, P(0, 0, .88), P(0, 0, 1.45), .38, shirt)
    bar(ppl, P(0, 0, 1.45), P(0, 0, 1.52), .1, SKIN); bar(ppl, P(0, 0, 1.52), P(0, 0, 1.78), .22, SKIN)
    bar(ppl, P(0, -.01, 1.72), P(0, -.01, 1.8), .235, (.04, .03, .03)); bar(ppl, P(.12, 0, 1.63), P(.13, 0, 1.66), .045, (.02, .02, .02))
    bar(ppl, P(0, -.09, 1.56), P(0, -.09, 1.76), .2, (.04, .03, .03))                      # rambut belakang
    for a in (-.05, .05):                                                                  # wajah: mata + alis
        bar(ppl, P(a, .1, 1.655), P(a, .125, 1.655), .035, (.02, .02, .02))
        bar(ppl, P(a - .028, .118, 1.70), P(a + .028, .118, 1.70), .018, (.04, .03, .03))
    bar(ppl, P(-.03, .118, 1.585), P(.03, .118, 1.585), .014, (.35, .14, .12))             # mulut
    arms = {'down': [((.32, 0, 1.15), (.3, 0, .92))] * 2,
            'tv': [((.34, .2, 1.22), (.24, .45, 1.66))] * 2,
            'walk': [((.3, .1, 1.15), (.28, .22, .95)), ((.3, -.1, 1.15), (.28, -.2, .95))],
            'point': [((.34, .32, 1.35), (.36, .74, 1.18)), ((.32, 0, 1.15), (.3, 0, .92))]}[pose]
    for sgn, (el, ha) in zip((1, -1), arms):
        sh = P(sgn * .24, 0, 1.4); e = P(sgn * el[0], el[1], el[2]); h = P(sgn * ha[0], ha[1], ha[2])
        bar(ppl, sh, e, .1, shirt); bar(ppl, e, h, .085, SKIN)
person(0, 2.0, math.pi, 'tv')                                       # hook: gestur kotak TV
OX, OY = 3.0, -38.2
person(3.6, -36.9, math.pi, 'walk')                                 # menuju monitor OFR
PX, PY, SPX = 37.6, -3.2, 41.5
person(PX, PY, math.atan2(-(SPX - PX), (0 - PY)), 'point')          # menunjuk titik penalti
bpy.ops.mesh.primitive_uv_sphere_add(radius=.11, location=(SPX, 0, .11)); bpy.context.object.data.materials.append(MBOLA)

# ---------- monitor OFR (tiang meruncing + sun hood), menghadap lapangan ----------
ab(env, OX - .3, OX + .3, OY - .3, OY + .3, 0, .04, DK)
bar(env, (OX, OY, .04), (OX, OY, .7), .12, DK); bar(env, (OX, OY, .7), (OX, OY, 1.2), .07, DK)
ab(env, OX - .34, OX + .34, OY - .08, OY - .02, 1.18, 1.62, DK); ab(eme, OX - .31, OX + .31, OY - .02, OY - .015, 1.21, 1.59, (.15, .4, 1.4))
ab(env, OX - .37, OX + .37, OY - .08, OY + .24, 1.62, 1.65, DK)
for s in (-1, 1): ab(env, OX + s * .34, OX + s * .37, OY - .08, OY + .24, 1.18, 1.65, DK)
bar(env, (OX, OY, .02), (OX + 1.6, -47.9, .02), .04, DK)

# ---------- 13 titik kamera stadion (11 kamera siaran + 2 kamera mini gawang) ----------
CAMPTS = [(0, -71.7, 17.05), (-12, -71.7, 17.05), (12, -71.7, 17.05), (-36, -71.7, 17.05), (36, -71.7, 17.05), (0, 71.7, 17.05),
          (36, 71.7, 17.05), (-89.7, 0, 17.05), (89.7, 0, 17.05), (-20, -46.8, .0), (20, -46.8, .0), (-53.9, 0, 2.0), (53.9, 0, 2.0)]
for i, (x, y, z) in enumerate(CAMPTS):
    mini = i >= 11; s = .08 if mini else .5
    if not mini:
        ab(env, x - .6, x + .6, y - .5, y + .5, z, z + .1, (.2, .2, .22)); bar(env, (x, y, z + .1), (x, y, z + 1.1), .06, DK)
    ab(env, x - s / 2, x + s / 2, y - s * .3, y + s * .3, z + (0 if mini else 1.1), z + (s * .6 if mini else 1.4), DK)
    ab(eme, x - .03, x + .03, y - .03, y + .03, z + (s * .6 if mini else 1.42), z + (s * .6 + .02 if mini else 1.46), (4, .2, .1))
bar(env, (104.8, -12, .03), (TX - HW, -12, .03), .07, DK)           # kabel sinyal stadion → truk

# ---------- parkiran timur ----------
ab(env, 112, 142, -42, 18, -.08, -.05, (.07, .07, .075))
for y in np.arange(-40, 18, 6.5): ab(env, 132.5, 140, y, y + .12, -.05, -.045, (.8, .8, .78))
for (x, y, w, l, h, col) in ((136, -33, 1.8, 4.4, 1.5, (.3, .05, .05)), (136, 7, 1.8, 4.4, 1.5, (.15, .18, .22)), (116.5, 6, 2.3, 7, 3.2, (.55, .56, .58))):
    ab(env, x - w / 2, x + w / 2, y - l / 2, y + l / 2, .2, h, col)
for i, (x, y) in enumerate(((117, -26), (117, 2), (131, -27), (131, 3))):
    bar(env, (x, y, 0), (x, y, 9), .2, DK); ab(eme, x - .5, x + .5, y - .25, y + .25, 8.85, 9.0, (6, 5.4, 4.2))
    lamp('SPOT', f"Parkir{i}", (x, y, 8.8), (x + (TX - x) * .4, y + (TY - y) * .4, 0), 1.8e4, (1, .9, .75), size=.4, spot=(math.radians(85), .5), shadow=i < 2)
lamp('SPOT', "TrukSorot", tp(.5, 8, 9), tp(-.6, 0, 1.8), 2.5e4, (1, .95, .88), size=.5, spot=(math.radians(45), .4), shadow=True)
lamp('AREA', "TrukIsi", tp(0, 6, 4), tp(0, 0, 2), 2500, (.85, .9, 1), size=5, shadow=False)
lamp('AREA', "VOR", tp(.5, 0, ZT - .06), tp(.5, 0, 0), 55, (.85, .9, 1), size=1.2, shadow=False)
lamp('AREA', "Server", tp(-2.3, -.3, ZT - .06), tp(-2.3, -.3, 0), 35, (.55, .72, 1), size=1.0, shadow=False)

# ---------- ruang VAR permanen generik (di bawah tanah, tertutup) ----------
EZ = -60.0
ab(eu, -5.2, 5.2, -4.2, 4.2, EZ - .2, EZ, (.07, .06, .06)); ab(eu, -5.2, 5.2, -4.2, 4.2, EZ + 3.4, EZ + 3.6, (.1, .1, .11))
ab(eu, -5.2, 5.2, 4.0, 4.2, EZ, EZ + 3.4, (.16, .11, .07)); ab(eu, -5.2, 5.2, -4.2, -4.0, EZ, EZ + 3.4, (.12, .1, .09))
ab(eu, -5.2, -5.0, -4.2, 4.2, EZ, EZ + 3.4, (.12, .1, .09)); ab(eu, 5.0, 5.2, -4.2, 4.2, EZ, EZ + 3.4, (.12, .1, .09))
for i in range(4):
    for j in range(2):
        x = -2.55 + i * 1.7; z = EZ + 1.15 + j * 1.0
        ab(eu, x - .82, x + .82, 3.92, 4.0, z, z + .94, DK)
        pscr(lambda u0, u1, z0, z1, k, col: ab(eme, u0, u1, 3.91 - .003 * k, 3.92 - .003 * k, z0, z1, col), x - .78, x + .78, z + .04, z + .9, i * 3 + j)
for y in (1.2, -1.0):
    ab(eu, -3.6, 3.6, y - .4, y + .4, EZ + .72, EZ + .76, (.22, .16, .1)); ab(eu, -3.6, 3.6, y + .3, y + .4, EZ, EZ + .72, (.1, .08, .07))
    for k in range(6):
        x = -3.0 + k * 1.2
        ab(eu, x - .3, x + .3, y + .26, y + .3, EZ + .8, EZ + 1.16, DK)
        pscr(lambda u0, u1, z0, z1, q, col, y=y: ab(eme, u0, u1, y + .25 - .003 * q, y + .26 - .003 * q, z0, z1, col), x - .28, x + .28, EZ + .82, EZ + 1.14, k + int(y * 10))
        ab(eu, x - .24, x + .24, y - .85, y - .45, EZ + .42, EZ + .5, (.08, .08, .09)); ab(eu, x - .24, x + .24, y - .9, y - .85, EZ + .5, EZ + 1.05, (.08, .08, .09))
ab(eme, -5.0, 5.0, 3.95, 4.0, EZ + 3.0, EZ + 3.04, (3, 2.1, .7)); ab(eme, -5.0, -4.95, -4.0, 4.0, EZ + 3.0, EZ + 3.04, (3, 2.1, .7))
lamp('AREA', "Eropa", (0, 0, EZ + 3.3), (0, 0, EZ), 900, (1, .9, .8), size=6, shadow=False)

tk.obj("Truk", MCAT); TN = tkn.obj("TrukDindingDekat", MCAT); tke.obj("TrukLampu", ME); ppl.obj("Orang", MS)
env.obj("Peralatan", MA); eme.obj("Layar", ME); eu.obj("RuangEropa", MCAT)
for l, w in ((2.9, 0), (-1.7, 0)):
    for s in (1, -1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.42, depth=.3 if l > 0 else .5, location=tp(l, s * (.85 if l > 0 else .8), .42), rotation=(0, math.pi / 2, 0))
        bpy.context.object.data.materials.append(MKARET)
def txt(body, size, l, z):
    cu = bpy.data.curves.new(body, 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.extrude = .004; cu.materials.append(MTXT)
    o = bpy.data.objects.new(body, cu); sc.collection.objects.link(o); o.location = tp(l, HW + .012, z); o.rotation_euler = (math.pi / 2, 0, math.pi / 2); return o
MPTT = mat("TombolPTT", (.8, .05, .03), .3); _b = next(n for n in MPTT.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
_b.inputs["Emission Color"].default_value = (1, .08, .04, 1); _b.inputs["Emission Strength"].default_value = 5.0
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.052, depth=.012, location=tp(.04, -.58, Z0 + .781)); bpy.context.object.data.materials.append(MKARET)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.04, depth=.025, location=tp(.04, -.58, Z0 + .795)); bpy.context.object.data.materials.append(MPTT)
NEAR = [TN, txt("VAR MOBILE", .5, -1.05, 2.3), txt("PT. LIGA INDONESIA BARU", .17, -1.05, 2.02)]
print(f"bangun var {time.time() - T0:.1f} dtk", flush=True)

# ---------- kamera studi ----------
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_end = 3000; cd.clip_start = .05
CAMS = [  # (nama, lokasi, target, lensa, cutaway, pin)
    ("c01-wasit-tv", (0, -1.5, 1.55), (0, 2.0, 1.5), 40, False, {"kepala": (0, 2.0, 1.66), "hL": (.24, 1.55, 1.66), "hR": (-.24, 1.55, 1.66), "eL": (.34, 1.8, 1.22), "eR": (-.34, 1.8, 1.22)}),
    ("c02-pull-atap", (152, -14, 14), (120, -12, 3), 24, False, {"truk": tp(0, 0, 2)}),
    ("c03-truk-profil", (136.5, -11.6, 1.9), (TX, -11.6, 2.0), 24, False, {"truk": tp(-1, HW, 2.3)}),
    ("c04-truk-xray", (132, -12.2, 2.3), (123.5, -12.2, 2.1), 20, True, {"VAR": tp(-.3, -.2, 2.2), "AVAR": tp(.5, -.2, 2.2), "RO": tp(1.3, -.2, 2.2), "server": tp(-2.6, -.7, 2.5), "generator": tp(-2.7, .9, .6)}),
    ("c04b-truk-tutup", (132, -12.2, 2.3), (123.5, -12.2, 2.1), 20, False, {}),
    ("c05-vor-konsol", tp(-.75, .95, Z0 + 1.55), tp(1.8, -1.0, Z0 + 1.0), 16, False, {"VAR": tp(-.3, -.2, Z0 + 1.25), "AVAR": tp(.5, -.2, Z0 + 1.25), "RO": tp(1.3, -.2, Z0 + 1.25)}),
    ("c06-ots-ro", tp(1.55, .45, Z0 + 1.45), tp(1.2, -1.08, Z0 + 1.3), 26, False, {"layar": tp(1.3, -1.06, Z0 + 1.57)}),
    ("c07-server-xray", (130.5, -14.3, 2.4), (123.5, -14.3, 2.1), 24, True, {"ac": tp(-2.4, -1.0, Z0 + 2.3), "rak": tp(-2.6, -.3, Z0 + 1.2)}),
    ("c08-top-down", (10, -6, 255), None, 26, False, {"truk": tp(0, 0, 3), **{f"k{i + 1}": p for i, p in enumerate(CAMPTS)}}),
    ("c09-ofr", (8.2, -34.3, 1.6), (OX, OY + .1, 1.35), 26, False, {"ofr": (OX, OY, 1.4)}),
    ("c10-ptt", tp(.22, -.3, Z0 + 1.15), tp(.03, -.56, Z0 + .8), 32, False, {"ptt": tp(.04, -.58, Z0 + .8)}),
    ("c11-penalti", (31, -10.5, 1.2), (40, -1, 1.1), 24, False, {"titik": (SPX, 0, .1)}),
    ("c12-drone-akhir", (155, -35, 26), (115, -10, 3), 28, False, {"truk": tp(0, 0, 2)}),
    ("c13-ruang-eropa", (-4.6, -3.7, EZ + 1.9), (2.5, 3.8, EZ + 1.3), 16, False, {}),
]
for name, loc, tgt, lens, cut, pins in CAMS:
    if ONLY and name not in ONLY and name[:3] not in ONLY: continue
    t = time.time(); cam.location = loc; cd.lens = lens
    if tgt is None: cam.rotation_euler = (0, 0, math.pi / 2)
    else: aim(cam, tgt)
    for o in NEAR: o.hide_render = cut
    bpy.context.view_layer.update()
    for k, p in pins.items():
        v = world_to_camera_view(sc, cam, Vector(p)); print(f"PROJ {name} {k} [{v.x * 1080:.0f}, {(1 - v.y) * 1920:.0f}]")
    r.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)
    print(f"{name} {time.time() - t:.1f} dtk", flush=True)
print(f"total {time.time() - T0:.1f} dtk")
