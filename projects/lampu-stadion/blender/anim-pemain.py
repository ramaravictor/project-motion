# Sekuens animasi pemain + suporter (loop 6 detik, deterministik) di atas maguwoharjo.py.
#   Blender -b --factory-startup --python anim-pemain.py -- <outdir> <RES%> <kamera> <siang|malam> [frames=72] [fps=12]
# Diadaptasi dari barito/blender/anim-pemain.py: bola dioper A → B → C → A, penerima menjemput, lawan & wasit
# mengikuti bola, kiper bergeser. Suporter: fans(t) di builder (ultras selatan lompat 2 Hz serempak).
# Semua posisi fungsi murni dari t dan periodik P, jadi sekuens bisa diulang mulus di halaman.
import bpy, sys, os, math, time, numpy as np
argv = sys.argv[sys.argv.index("--") + 1:]
OUTD, RESP, CAMN, MODEN = argv[0], argv[1], argv[2], argv[3]
NF = int(argv[4]) if len(argv) > 4 else 72
FPSA = int(argv[5]) if len(argv) > 5 else 12
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], "--", "/tmp/maguwoharjo-anim", RESP, CAMN, MODEN]
G = {"__name__": "__main__", "NO_PEOPLE": True, "NO_RENDER": True, "NO_FANS": True}
exec(open(os.path.join(HERE, "maguwoharjo.py")).read(), G)
P = 6.0
SQUAD, person, Mesh, hsh, MK, GKA, GKH, REF, AWAY, fans = (G[k] for k in ("SQUAD", "person", "Mesh", "hsh", "MK", "GKA", "GKH", "REF", "AWAY", "fans"))
BALL0 = np.array([23.0, 6.6])

def track(keys, t):
    t = t % P
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6); u = u * u * (3 - 2 * u)
            return np.array(p0) + (np.array(p1) - np.array(p0)) * u
    return np.array(keys[-1][1], float)
BK = [(0, (22, 6)), (1.0, (25, 5)), (2.4, (28, -8)), (3.4, (26, -4)), (4.8, (12, 3)), (5.2, (13, 4)), (6.0, (22, 6))]
OWN = {8: [(0, (21.4, 6.1)), (1.0, (24.4, 5.2)), (2.4, (26, 8)), (4.8, (20, 9)), (6.0, (21.4, 6.1))],
       9: [(0, (30, -12)), (2.4, (28.4, -8.6)), (3.4, (26.4, -4.6)), (4.8, (28, -2)), (6.0, (30, -12))],
       6: [(0, (10, 2)), (3.4, (10, 2)), (4.8, (11.4, 2.8)), (5.2, (12.4, 3.8)), (6.0, (10, 2))]}
LOFT = [(1.0, 2.4), (3.4, 4.8)]
def ball(t):
    p = track(BK, t); z = .11; tt = t % P
    for a, b in LOFT:
        if a < tt < b: z += .9 * math.sin(math.pi * (tt - a) / (b - a))
    return p, z
def pos(k, t):
    x, y, kit, run = SQUAD[k]; b = ball(t)[0]; base = np.array([x, y], float)
    w = 2 * math.pi / P; ph = hsh(k * 5.7) * 6.28
    if k in OWN: return track(OWN[k], t)
    if kit is GKA: return np.array([51.0, np.clip(b[1] * .18, -3, 3)])
    if kit is GKH: return base + [math.sin(w * t + ph) * .4, 0]
    drift = np.array([math.sin(w * t + ph) * 1.6, math.cos(2 * w * t + ph) * 1.0])
    pull = .5 if kit is REF else (.35 if kit is AWAY else .12)
    return base + drift + pull * (b - BALL0)

def replace(name, m):
    o = bpy.data.objects.get(name)
    if o: me = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me)
    m.obj(name, MK)

def frame(t):
    m = Mesh(); bp, bz = ball(t)
    for k, (x, y, kit, run0) in enumerate(SQUAD):
        p0, p1 = pos(k, t - .05), pos(k, t + .05); v = (p1 - p0) / .1; sp = float(np.linalg.norm(v)); p = pos(k, t)
        d = bp - p
        yaw = math.atan2(v[1], v[0]) if sp > .8 else math.atan2(d[1], d[0])
        if kit is GKA and sp < .8: yaw = math.pi
        run = float(np.clip(sp / 6.5, .12, 1.0))
        ph = 2 * math.pi * 9 * t / P + hsh(k * 3.3) * 6.28
        person(m, (p[0], p[1]), yaw, ph, kit, run)
    replace("Pemain", m)
    f = Mesh(); fans(f, t); replace("Suporter", f)
    G["ball"].location = (bp[0], bp[1], bz)

sc = G["sc"]; cam = G["cam"]; cd = G["cd"]
name, loc, tgt, lens = next(c for c in G["CAMS"] if c[0] == CAMN or c[0][:2] == CAMN)
cam.location = loc; cd.lens = lens * G.get('LENS_K', 1.0)
if tgt is None: cam.rotation_euler = (0, 0, math.pi / 2)
else: G["aim"](cam, tgt)
try: sc.eevee.taa_render_samples = 24
except Exception as e: print("taa", e)
r = sc.render; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 82
os.makedirs(OUTD, exist_ok=True)
T0 = time.time()
for f in range(NF):
    frame(f / FPSA)
    r.filepath = os.path.join(OUTD, f"{f:03d}.jpg"); bpy.ops.render.render(write_still=True)
    if f % 12 == 0: print(f"{name}-{MODEN} frame {f}/{NF} {time.time() - T0:.0f} dtk", flush=True)
print(f"selesai {name}-{MODEN} {NF} frame {time.time() - T0:.0f} dtk", flush=True)
