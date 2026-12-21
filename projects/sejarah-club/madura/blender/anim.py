# Shot per scene Madura United (opsi B "Peta perantauan"). Tiap shot = fungsi state(u) dengan u 0..1 sepanjang scene.
#   Blender -b --factory-startup --python anim.py -- <out_seq> <RES%> <peta|stadion> [ids] [frames|still]
#   frames: jumlah frame per shot dari shots.json (Tahap 3); still: satu frame di U_STILL (Tahap 2).
# Hasil: <out>/<id>/fNNNN.jpg + <out>/<id>/pins.json (label 3D yang diproyeksikan ke layar 1080x1920).
import bpy, sys, os, math, json, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index("--") + 1:]
OUT, RES, WORLD = argv[0], int(argv[1]), argv[2]
ONLY = set(argv[3].split(",")) if len(argv) > 3 and argv[3] not in ('', 'all') else None
MODE = argv[4] if len(argv) > 4 else 'still'
exec(open(os.path.join(HERE, 'kit.py')).read()); clear()
if WORLD == 'peta': PETA_LIB = True; exec(open(os.path.join(HERE, 'peta.py')).read())
else: STD_LIB = True; exec(open(os.path.join(HERE, 'stadion.py')).read())
setup_render(RES, 24, 'JPEG'); cam, cd = camera()
SH = json.load(open(os.path.join(HERE, '..', 'shots.json'))) if os.path.exists(os.path.join(HERE, '..', 'shots.json')) else {}

def thin_haze(k):
    o = HAZE if hasattr(HAZE, 'data') else None
    for m in (o.data.materials if o else []):
        for n in m.node_tree.nodes:
            if 'Density' in n.inputs: n.inputs['Density'].default_value *= k
def cup(m, base, h, col):
    """piala sederhana: alas, batang, mangkuk, dua telinga."""
    x, y, z = base
    m.box((x, y, z + h * .05), (h * .34, h * .34, h * .1), col)
    m.bars([[x, y, z + h * .1]], [[x, y, z + h * .38]], h * .06, col)
    for k_ in range(5):
        w = h * (.18 + k_ * .07); m.box((x, y, z + h * (.42 + k_ * .1)), (w, w, h * .11), col)
    for s in (-1, 1): m.bars([[x + s * h * .26, y, z + h * .82]], [[x + s * h * .42, y, z + h * .58]], h * .045, col)
rng = np.random.RandomState(19)  # benih tetap: deterministik

if WORLD == 'peta':
    # token: oranye pekat, lebih kecil (sebelumnya putih karena emisi terlalu kuat)
    set_emit(TOKEN_M, lin('#FF4A0A'), 1.6); next(n for n in TOKEN_M.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*lin('#FF5A1F'), 1); TOKEN.scale = (.6, .6, .6); TOKEN_L.data.energy = 600
    thin_haze(.6)
    JX, JY, _ = P(*KOTA['jakarta'])
    # s02: lampu kota Jakarta (grid jalan + titik rumah)
    cl = Mesh()
    for i in range(260):
        r, a = 2.5 + rng.gamma(2., 2.2), rng.uniform(0, 2 * math.pi)
        cl.box((JX + math.cos(a) * r, JY + math.sin(a) * r * .8, LAND_Z + .06), (.18, .18, .1 + rng.uniform(0, .5)), (1, 1, 1))
    for k in range(6):
        a0 = k * math.pi / 3 + .2
        for q in range(26):
            r = 2.2 + q * .45; cl.box((JX + math.cos(a0 + q * .02) * r, JY + math.sin(a0 + q * .02) * r * .8, LAND_Z + .03), (.12, .12, .05), (1, 1, 1))
    OBJ['kota_jkt'] = cl.obj("PT_KotaJkt", mat_emit("PT_KotaJktM", lin('#FFC27A'), 2.2))
    # s03: tiga piala Galatama di samping stadion Jakarta
    tr = Mesh(); GLD = np.array(lin('#E3B23C'))
    for i, dx in enumerate((-2.6, 0, 2.6)):
        tr.box((JX + dx, JY - 4.2, LAND_Z + .2), (1.0, 1.0, .4), (.35, .22, .1)); cup(tr, (JX + dx, JY - 4.2, LAND_Z + .5), 1.6 + .2 * (i == 1), GLD)
    OBJ['piala'] = tr.obj("PT_Piala", mat_attr("PT_Emas", rough=.25, metal=1.0))
    TR_L = lamp('SPOT', "PT_PialaSorot", (JX, JY - 9, LAND_Z + 7), (JX, JY - 4.2, LAND_Z + .8), 9000, (1, .85, .6), spot=(math.radians(40), .4))
    # s04/s05: sorot panggung dari langit ke stadion Jakarta (bintang datang)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=2.6, radius2=.25, depth=30, location=(JX, JY, LAND_Z + 15))
    BEAM = bpy.context.active_object; BEAM.name = "PT_Sorot"
    bm_ = bpy.data.materials.new("PT_SorotM"); bm_.use_nodes = True; nt = bm_.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*lin('#FFE3B0'), 1); em.inputs['Strength'].default_value = .9
    tp = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = .18
    nt.links.new(tp.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    try: bm_.blend_method = 'BLEND'
    except Exception: pass
    BEAM.data.materials.append(bm_)
    BEAM_L = lamp('SPOT', "PT_SorotLampu", (JX, JY, LAND_Z + 30), (JX, JY, LAND_Z), 4e4, (1, .9, .75), spot=(math.radians(12), .3))
    def props(sid):
        OBJ['kota_jkt'].hide_render = sid not in ('s02', 's03')
        OBJ['piala'].hide_render = sid != 's03'; TR_L.data.energy = 9000 if sid == 's03' else 0
        on = sid in ('s04', 's05'); BEAM.hide_render = not on; BEAM_L.data.energy = 4e4 if on else 0
else:
    thin_haze(.35)
    # tanah luas + lampu kota Pamekasan di luar stadion (s14 tidak melayang di ruang hitam)
    gd = Mesh(); gd.box((0, 0, -1.2), (1600, 1600, 1.0), (.07, .08, .06)); OBJ['dataran'] = gd.obj("SM_Dataran", mat_attr("SM_Sawah", rough=.95, vary=.4, nscale=.02))
    cl = Mesh()
    for i in range(1400):
        r, a = 150 + rng.gamma(2., 90), rng.uniform(0, 2 * math.pi)
        cl.box((math.cos(a) * r, math.sin(a) * r, .3), (.8, .8, .6 + rng.uniform(0, 2)), (1, 1, 1))
    OBJ['lampu_kota'] = cl.obj("SM_LampuKota", mat_emit("SM_LampuKotaM", lin('#FFB46A'), 1.6))
    # kaki sapi: poros di pinggul (z=1), bukan di telapak
    for legs in LEGS:
        for L_ in legs:
            for v in L_.data.vertices: v.co.z -= 1.0
            L_.location.z = 1.0
    # s10: angka di papan skor
    SC_M = mat_emit("SM_LayarHuruf", lin('#FF7A2E'), 6.0)
    TX3 = text3d("SM_Layar3", "#3", 9, .2, SC_M, (SCREEN_CENTER[0], SCREEN_CENTER[1] - 1.5, SCREEN_CENTER[2]))
    TXF = text3d("SM_LayarFinal", "FINAL", 6, .2, SC_M, (SCREEN_CENTER[0], SCREEN_CENTER[1] - 1.5, SCREEN_CENTER[2]))
    def props(sid, u=0):
        TX3.hide_render = not (sid == 's10' and u < .5); TXF.hide_render = not (sid == 's10' and u >= .5)

exec(open(os.path.join(HERE, 'real.py')).read())   # aset asli (NASA + Poly Haven), Cycles

def sm(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def mix(a, b, k): return tuple(float(x + (y - x) * k) for x, y in zip(a, b))
def add(a, b): return tuple(float(x + y) for x, y in zip(a, b))
U_STILL = {}

if WORLD == 'peta':
    YEAR = {'solo': '2000', 'cilegon': '2002', 'purwakarta': '2006', 'bandung': '2008', 'karawang': '2009', 'bandung2': '2012', 'bekasi': '2015', 'pamekasan': '2016'}
    def at(i, f):
        pts = SEG[i]; f = max(0., min(1., f)) * (len(pts) - 1); k = int(min(len(pts) - 2, f)); r = f - k
        p = pts[k] + (pts[k + 1] - pts[k]) * r; return (float(p[0]), float(p[1]), float(p[2] + 1.3))
    def city(k, z=1.0): x, y, _ = P(*KOTA[k]); return (x, y, LAND_Z + z)
    def world_state(done, cur=None, f=0.0, lit=()):
        """done = segmen selesai, cur = segmen berjalan di fraksi f."""
        for i in range(len(ROUTES)): rute(i, 1.0 if i < done else (f if i == cur else 0.0))
        vis = {RUTE[i + 1] for i in range(done)} | {'jakarta'}
        for k in KOTA: kota(k, 1.0 if k in lit else (.35 if k in vis else .6))
    def seg_progress(u, segs):
        n = len(segs); x = u * n; i = min(n - 1, int(x)); return segs[i], x - i
    J = city('jakarta', 0)
    def s01(u, t):
        world_state(9, lit=tuple(KOTA)); token(city('pamekasan', 2.4))
        return mix((-320, -190, 165), (-280, -160, 140), sm(u)), (10, -8, 0), 28
    def s02(u, t):
        world_state(0, lit=('jakarta',)); token(add(J, (0, 0, 2.4)))
        return mix(add(J, (30, -170, 120)), add(J, (10, -70, 48)), sm(u)), J, 35
    def s03(u, t):
        world_state(0, lit=('jakarta',)); token(add(J, (0, 0, 2.4 + .4 * math.sin(t * 3))))
        a = -1.9 + .55 * sm(u); return add(J, (55 * math.cos(a), 55 * math.sin(a), 30)), J, 32
    def s04(u, t):
        world_state(0, lit=('jakarta',)); token(add(J, (0, 0, 2.4)))
        return mix(add(J, (48, -58, 15)), add(J, (38, -50, 13)), sm(u)), add(J, (-6, 4, 0)), 30
    def s05(u, t):
        world_state(0, lit=('jakarta',)); token(add(J, (0, 0, 2.4)))
        return mix(add(J, (-62, -30, 22)), add(J, (-52, -42, 20)), sm(u)), J, 30
    # jadwal token per scene: (segmen, u mulai, u selesai) mengikuti kalimat VO
    PLAN = {'s06': [(0, .55, .63), (1, .63, .71), (2, .71, .79), (3, .79, .87), (4, .87, .95)],
            's07': [(5, .05, .32), (6, .50, .80)], 's08': [(7, .02, .45), (8, .50, .90)]}
    MOVE_OF = {0: 1, 1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 7, 8: 8}
    BASE_LIT = {'s06': 0, 's07': 5, 's08': 7}
    LIT_NOW = [-1]
    def plan_state(sid, u):
        """segmen selesai, segmen aktif + fraksi (dengan perlambatan di tiap kota)."""
        P_ = PLAN[sid]; done, cur, f = P_[0][0], P_[0][0], 0.0
        for seg, a, b in P_:
            if u < a: break
            done = seg; cur, f = seg, sm((u - a) / (b - a))
            if u >= b: done = seg + 1
        return done, cur, f
    def tok_at(sid, u):
        done, cur, f = plan_state(sid, u); return at(cur, f)
    def smooth_tok(sid, u, w=.09, n=9):
        ps = [tok_at(sid, min(1., max(0., u + d))) for d in np.linspace(-w, w, n)]
        return tuple(float(v) for v in np.mean(ps, 0))
    def follow(sid, u, off, lens, lit_k=None):
        done, cur, f = plan_state(sid, u)
        world_state(done, cur, f if cur >= done else 1.0, lit=(RUTE[min(9, cur + 1)],))
        token(at(cur, f)); lit = BASE_LIT[sid]
        for seg, a, b in PLAN[sid]:
            if u >= b and seg in MOVE_OF: lit = MOVE_OF[seg]
        LIT_NOW[0] = lit
        c = smooth_tok(sid, u); return add(c, off), c, lens
    def s06(u, t): return follow('s06', u, (0, -55, 150), 30)
    def s07(u, t): return follow('s07', u, (-18, -48, 30), 38)
    def s08(u, t):
        loc, c, _ = follow('s08', u, (0, -70, 70), 26)
        k = sm((u - .25) / .65)
        c2 = smooth_tok('s08', u, w=.16, n=15)
        return mix(add(c2, (0, -70, 70)), add(c2, (-26, -12, 14)), k), c2, 26 + 4 * k
    SHOTS = {'s01': s01, 's02': s02, 's03': s03, 's04': s04, 's05': s05, 's06': s06, 's07': s07, 's08': s08}
    U_STILL = {'s01': .5, 's02': .8, 's03': .5, 's04': .5, 's05': .5, 's06': .97, 's07': .9, 's08': .62}
    def pins(sid):
        L = []
        if sid in ('s06', 's07', 's08', 's01'):
            for i, k in enumerate(RUTE):
                if i == 0: continue
                key = 'bandung2' if (k == 'bandung' and i == 6) else k
                if key not in YEAR: continue
                L.append(dict(k=key, name=k.capitalize(), year=YEAR[key], xy=project(cam, city(k, 1.6))))
        L.append(dict(k='token', xy=project(cam, TOKEN.location)))
        L.append(dict(k='jakarta', name='Jakarta', year='1986', xy=project(cam, city('jakarta', 1.6))))
        return L
else:
    def base(lv, crowd=False, show_sapi=False, x=0, t=0, scr=((1, .35, .12), 3.0)):
        lights(lv); layar(*scr); OBJ['penonton'].hide_render = not crowd; sapi_lari(x, t, show=show_sapi)
    def s09(u, t):
        x = mix((22,), (-14,), u)[0]; base(1.0, show_sapi=True, x=x, t=t)
        return (x + 3.5, -33.5, 2.2), (x - .5, -41.5, 1.1), 28
    def s10(u, t):
        base(1.0, scr=((.03, .05, .1), 1.0))
        return mix((0, 18, 1.6), (0, 30, 3.0), sm(u)), SCREEN_CENTER, 24
    def s11(u, t):
        base(.25 + .2 * (1 - u))
        return mix((0, -30, 34), (0, -22, 22), sm(u)), (0, 6, 0), 24
    def s12(u, t):
        base(.55); a = math.sin(t * 7) * .15
        return (-30, 4 + a, 4.0), (-82, 0, 14), 20 + 4 * u
    def s13(u, t):
        base(1.0, crowd=True)
        return mix((10, 20, 2.0), (16, 14, 3.0), sm(u)), (-40, 45, 10), 18
    def s14(u, t):
        base(1.0, crowd=True)
        return mix((-110, -125, 70), (-170, -195, 110), sm(u)), (0, 5, 4), 28
    SHOTS = {'s09': s09, 's10': s10, 's11': s11, 's12': s12, 's13': s13, 's14': s14}
    U_STILL = {'s09': .5, 's10': .6, 's11': .5, 's12': .5, 's13': .6, 's14': .5}
    def pins(sid):
        return [dict(k='layar', xy=project(cam, SCREEN_CENTER)), dict(k='sapi', xy=project(cam, SAPI[0].location))]

T0 = time.time()
for sid, fn in SHOTS.items():
    if ONLY and sid not in ONLY: continue
    d = os.path.join(OUT, sid); os.makedirs(d, exist_ok=True)
    if MODE == 'still': frames = [(U_STILL[sid], U_STILL[sid] * 5.0)]
    else:
        info = SH[sid]; n = max(2, int(round(info['dur'] * info['fps'])))
        frames = [(j / (n - 1), info['t0'] + j / info['fps']) for j in range(n)]
    PJ, LT = [], []
    for j, (u, t) in enumerate(frames):
        props(sid) if WORLD == 'peta' else props(sid, u)
        if WORLD == 'peta': LIT_NOW[0] = -1
        loc, tgt, lens = fn(u, t); cam.location, cd.lens = loc, lens; aim(cam, tgt)
        bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(d, f"f{j:04d}.jpg"); bpy.ops.render.render(write_still=True)
        PJ.append(pins(sid)); LT.append(LIT_NOW[0] if WORLD == 'peta' else -1)
    json.dump(dict(n=len(frames), pins=PJ, lit=LT), open(os.path.join(d, 'pins.json'), 'w'))
    print(f"{sid}: {len(frames)} frame {time.time() - T0:.1f} dtk", flush=True)
print("selesai", flush=True)
