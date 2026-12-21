# Tampilan realistis Madura United: menimpa dunia prosedural dengan aset asli.
#   Peta: citra satelit NASA (domain publik) relief + lampu kota malam (assets/nasa/).
#   Stadion: tekstur, HDRI, dan model Poly Haven (CC0, assets/polyhaven/).
# Di-exec dari anim.py setelah dunia & props dibuat. Engine: env MADURA_ENGINE (CYCLES|EEVEE), sampel MADURA_SPP.
import glob
from mathutils import Vector
A = os.path.join(HERE, '..', 'assets'); PH = os.path.join(A, 'polyhaven'); NASA = os.path.join(A, 'nasa')
rr = np.random.RandomState(7)

def img(p, color=True):
    im = bpy.data.images.load(os.path.abspath(p), check_existing=True)
    if not color: im.colorspace_settings.name = 'Non-Color'
    return im
def texset(name):
    d = os.path.join(PH, 'tex', name)
    f = lambda m: next(iter(glob.glob(os.path.join(d, f'{name}_{m}.*'))), None)
    return f('Diffuse'), f('Rough')
def fresh(m):
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], out.inputs['Surface'])
    return nt, nt.nodes, nt.links, b

def retex(mname, tex, scale=.5, k=.8, gain=2.0, use_attr=True, bump=.3, rough=None, base_mul=1.0):
    """warna lama (atribut 'c') dikali detail tekstur asli; proyeksi BOX tanpa UV."""
    m = bpy.data.materials.get(mname)
    if not m: print('lewati', mname); return
    nt, N, L, b = fresh(m)
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    dif, rgh = texset(tex)
    def T(p, color):
        t = N.new('ShaderNodeTexImage'); t.image = img(p, color); t.projection = 'BOX'; t.projection_blend = .25
        L.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    td = T(dif, True)
    if use_attr:
        s1 = N.new('ShaderNodeVectorMath'); s1.operation = 'SCALE'; s1.inputs['Scale'].default_value = k * gain
        L.new(td.outputs['Color'], s1.inputs[0])
        a1 = N.new('ShaderNodeVectorMath'); a1.operation = 'ADD'; a1.inputs[1].default_value = (1 - k,) * 3
        L.new(s1.outputs[0], a1.inputs[0])
        at = N.new('ShaderNodeAttribute'); at.attribute_name = 'c'
        mu = N.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'
        L.new(at.outputs['Color'], mu.inputs[0]); L.new(a1.outputs[0], mu.inputs[1]); col = mu.outputs[0]
    else:
        mu = N.new('ShaderNodeVectorMath'); mu.operation = 'SCALE'; mu.inputs['Scale'].default_value = base_mul
        L.new(td.outputs['Color'], mu.inputs[0]); col = mu.outputs[0]
    L.new(col, b.inputs['Base Color'])
    if rgh and rough is None: L.new(T(rgh, False).outputs['Color'], b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = .7 if rough is None else rough
    if bump:
        bw = N.new('ShaderNodeRGBToBW'); L.new(td.outputs['Color'], bw.inputs[0])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02
        L.new(bw.outputs[0], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def hdri(name, strength, rot=0.0):
    w = sc.world; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    for l in list(bg.inputs['Color'].links): nt.links.remove(l)
    et = nt.nodes.new('ShaderNodeTexEnvironment'); et.image = img(os.path.join(PH, 'hdri', f'{name}_2k.hdr'))
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, rot)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], et.inputs['Vector'])
    nt.links.new(et.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength

def cam_bg(col):
    """kamera melihat warna polos, cahaya tetap dari HDRI (latar peta tidak menampilkan pohon/rumah)."""
    w = sc.world; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
    lp = nt.nodes.new('ShaderNodeLightPath'); b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs['Color'].default_value = (*col, 1)
    mx = nt.nodes.new('ShaderNodeMixShader'); mxm = nt.nodes.new('ShaderNodeMath'); mxm.operation = 'MAXIMUM'
    nt.links.new(lp.outputs['Is Camera Ray'], mxm.inputs[0]); nt.links.new(lp.outputs['Is Glossy Ray'], mxm.inputs[1]); nt.links.new(mxm.outputs[0], mx.inputs['Fac'])   # pantulan laut juga gelap
    nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
def load_gltf(name, height):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(PH, 'model', name, f'{name}.gltf'))
    new = [o for o in bpy.data.objects if o not in before]
    col = bpy.data.collections.new('C_' + name)
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    bpy.context.view_layer.update()
    zs = [(o.matrix_world @ Vector(v)).z for o in new if o.type == 'MESH' for v in o.bound_box]
    h = max(zs) - min(zs); return col, height / h, min(zs)
def inst(col, s, z0, loc, rot):
    e = bpy.data.objects.new('I_' + col.name, None); e.instance_type = 'COLLECTION'; e.instance_collection = col
    e.location = (loc[0], loc[1], loc[2] - z0 * s); e.scale = (s,) * 3; e.rotation_euler = (0, 0, rot)
    sc.collection.objects.link(e); return e

for o in bpy.data.objects:
    if o.name.startswith('Kabut'): o.hide_render = True   # volume lambat di Cycles; atmosfer dari HDRI

if WORLD == 'peta':
    for o in bpy.data.objects:
        if o.name.startswith(('PT_Jawa', 'PT_Madura', 'PT_Pantai', 'PT_Gunung', 'PT_Stadion', 'PT_LampuKota')): o.hide_render = True
    # bumi asli: relief NASA + lampu kota malam VIIRS, kotak lon 105.5–114.5 / lat -9 – -5.5
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, -10, LAND_Z + .01))
    G = bpy.context.active_object; G.name = 'PT_Satelit'; G.scale = (180, 70, 1)
    m = bpy.data.materials.new('PT_SatelitM'); m.use_nodes = True; nt, N, L, b = fresh(m)
    uv = N.new('ShaderNodeTexCoord')
    tr = N.new('ShaderNodeTexImage'); tr.image = img(os.path.join(NASA, 'relief.jpg')); tr.interpolation = 'Cubic'
    tm = N.new('ShaderNodeTexImage'); tm.image = img(os.path.join(NASA, 'malam.jpg')); tm.interpolation = 'Cubic'
    for t in (tr, tm): L.new(uv.outputs['UV'], t.inputs['Vector'])
    sp = N.new('ShaderNodeSeparateColor'); L.new(tr.outputs['Color'], sp.inputs[0])
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; L.new(sp.outputs[2], sub.inputs[0]); L.new(sp.outputs[0], sub.inputs[1])
    def mrange(src, a, b_, c, d):
        r_ = N.new('ShaderNodeMapRange'); r_.clamp = True
        for k_, v_ in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b_, c, d)): r_.inputs[k_].default_value = v_
        L.new(src, r_.inputs['Value']); return r_.outputs['Result']
    sea = mrange(sub.outputs[0], .03, .14, 0, 1)                 # 1 = laut
    dim = mrange(sea, 0, 1, .85, .12)                            # daratan diterangi bulan, laut gelap
    sc_ = N.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'
    L.new(tr.outputs['Color'], sc_.inputs[0]); L.new(dim, sc_.inputs['Scale']); L.new(sc_.outputs[0], b.inputs['Base Color'])
    L.new(mrange(sea, 0, 1, .9, .16), b.inputs['Roughness'])     # laut memantulkan cahaya bulan
    bwm = N.new('ShaderNodeRGBToBW'); L.new(tm.outputs['Color'], bwm.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); E = ramp.color_ramp.elements
    E[0].position, E[0].color = .30, (0, 0, 0, 1); E[1].position, E[1].color = 1.0, (1, .72, .42, 1)
    e2 = E.new(.45); e2.color = (*lin('#FF9A3C'), 1)
    L.new(bwm.outputs[0], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 0.7
    bwr = N.new('ShaderNodeRGBToBW'); L.new(tr.outputs['Color'], bwr.inputs[0])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .45; bp.inputs['Distance'].default_value = .4
    L.new(bwr.outputs[0], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    G.data.materials.append(m)
    lm = bpy.data.materials.get('PT_Laut')
    if lm:
        nt2, N2, L2, b2 = fresh(lm); b2.inputs['Base Color'].default_value = (.003, .007, .014, 1); b2.inputs['Roughness'].default_value = .42
    try: b2.inputs['Specular IOR Level'].default_value = .15           # laut tidak memantulkan pita terang di horizon
    except Exception: pass
    SEA.hide_render = True                                        # laut asli sudah ada di citra NASA; bidang laut lama memantulkan pita terang
    try: FILL.visible_glossy = False                              # garis cahaya vertikal di langit s04/s05 = pantulan lampu isi
    except Exception: pass
    try: bpy.context.scene.world.visible_glossy = False           # ... dan pantulan HDRI di laut mengilap
    except Exception:
        try: bpy.context.scene.world.cycles_visibility.glossy = False
        except Exception: pass
    hdri('satara_night', .35); cam_bg(lin('#05080F'))
    set_emit(BR_MAT, (1, .85, .6), 1.2)
    set_emit(ROUTE_M, lin('#FF5A1F'), 3.0)
    FILL.data.energy = 6e4; MOON.data.energy = 2.2
    for k in KOTA_L: KOTA_L[k].data.energy = 0
    def kota(k, f): pass                                          # cahaya kota sekarang dari citra malam asli
    def props(sid):                                               # props prosedural Jakarta tidak dipakai lagi
        OBJ['kota_jkt'].hide_render = True; OBJ['piala'].hide_render = True; BEAM.hide_render = True
        TR_L.data.energy = 0; BEAM_L.data.energy = 0
else:
    retex('SM_RumputM', 'leafy_grass', scale=.5, k=.85, gain=2.2, bump=.25)
    retex('SM_Aspal', 'asphalt_02', scale=.25, k=.9, gain=2.4, bump=.3)
    retex('SM_Beton', 'concrete_floor_worn_001', scale=.3, k=.6, gain=2.0, bump=.35)
    retex('SM_Tartan', 'asphalt_02', scale=.9, k=.25, gain=2.0, bump=.2, rough=.85)
    retex('SM_Seng', 'rusty_metal_02', scale=.25, k=.35, bump=.2)
    retex('SM_BajaM', 'rusty_metal_02', scale=.4, k=.3, bump=.15)
    retex('SM_Kayu', 'plywood', scale=.6, k=.7, bump=.2)
    retex('SM_Sawah', 'aerial_grass_rock', scale=.03, use_attr=False, base_mul=.3, bump=.4)
    for i in (0, 1): retex(f'SM_Kulit{i}', 'farm_soil', scale=1.5, k=.25, gain=2.0, bump=.25, rough=.6)
    for o in SAPI + [L_ for legs in LEGS for L_ in legs] + [KALELES]:
        md = o.modifiers.new('halus', 'SUBSURF'); md.levels = md.render_levels = 2
    hdri('moonless_golf', .3)
    for o in SAPI + [L_ for legs in LEGS for L_ in legs] + [KALELES]: o.hide_render = True
    def sapi_lari(x, t, show=True): pass   # sapi 3D disembunyikan; karapan diwakili foto asli
    _lights0 = lights
    def lights(f): _lights0(f * .7)        # lapangan tidak terlalu putih di Cycles (s13)
    # pepohonan tropis + lampu jalan di luar stadion
    T1 = load_gltf('island_tree_01', 13.0); T2 = load_gltf('island_tree_02', 11.0)
    for i in range(46):
        a = i / 46 * 2 * math.pi + rr.uniform(-.05, .05); r = rr.uniform(102, 150)
        x, y = math.cos(a) * r, math.sin(a) * r
        if x < -88 and abs(y) < 50: continue                      # jangan tutupi fasad barat
        col, s, z0 = T1 if i % 2 else T2
        inst(col, s * rr.uniform(.8, 1.2), z0, (x, y, -.15), rr.uniform(0, 6.3))
    LP = load_gltf('street_lamp_01', 9.0)
    for i in range(18):
        a = i / 18 * 2 * math.pi; x, y = math.cos(a) * 96, math.sin(a) * 76
        inst(LP[0], LP[1], LP[2], (x, y, -.1), a + math.pi)
        lamp('POINT', f'SM_LampuJalan{i}', (x * .985, y * .985, 8.6), None, 400, (1, .78, .5), size=.4, shadow=False)

ENGINE = os.environ.get('MADURA_ENGINE', 'CYCLES')
if ENGINE == 'CYCLES':
    r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
        for d in pr.devices: d.use = True
        cy.device = 'GPU'
    except Exception as e: print('gpu:', e)
    cy.samples = int(os.environ.get('MADURA_SPP', '48')); cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03
    cy.use_denoising = True; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 2
    cy.caustics_reflective = cy.caustics_refractive = False
    try: cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
print('real.py: engine', ENGINE, flush=True)
