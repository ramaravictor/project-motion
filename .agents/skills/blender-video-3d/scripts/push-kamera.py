# CONTOH dari projects/tribun-koreo/blender/push.py; butuh tribun.py di folder yang sama (ikut disalin di sini).
# Langkah 7: kamera maju pelan + fokus dipersempit, N frame JPG (dipetakan ke progres scene di index.html).
#   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python push.py -- 96 <folder-out>
import bpy, sys, os, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
N, DIR = int(argv[0]), argv[1]
SEC = float(argv[2]) if len(argv) > 2 else 4.83          # lama langkah 7 yang dipetakan ke N frame (suporter ikut lompat)
os.makedirs(DIR, exist_ok=True)
STAGE, OUT, RES = 7, None, 100
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tribun.py")).read())
A, B = Vector((4.0, -16.0, 2.2)), Vector((2.6, -10.5, 2.6))          # kamera langkah 1-6 -> langkah 7
TA, TB = Vector((-1.0, 7, 5.6)), Vector((-0.8, 7, 6.2))
FOC = Vector((0, 7, 6))
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
for k in range(N):
    u = k / (N - 1); e = u * u * (3 - 2 * u); animate(u * SEC)
    cam.location = A.lerp(B, e); aim(cam, TA.lerp(TB, e))
    cd.dof.focus_distance = (cam.location - FOC).length
    cd.dof.aperture_fstop = 8.0 * (1 - e) + 1.6 * e
    r.filepath = os.path.join(DIR, f"{k:03d}.jpg")
    bpy.ops.render.render(write_still=True)
    print(f"push {k + 1}/{N}", flush=True)
