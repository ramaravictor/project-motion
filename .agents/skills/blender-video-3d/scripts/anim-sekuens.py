# CONTOH dari projects/tribun-koreo/blender/anim.py; butuh tribun.py di folder yang sama (ikut disalin di sini).
# Render satu langkah sebagai animasi suporter (kamera terkunci), frame JPG.
#   Blender -b --factory-startup --python anim.py -- <STAGE> <N> <DT> <folder-out> [RES] [frame,frame,...]
#   contoh: ... -- 5 81 0.0667 assets/anim5      (15 fps; index.html memetakan frame ke waktu scene)
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
STAGE, N, DT, DIR = int(argv[0]), int(argv[1]), float(argv[2]), argv[3]
RES = int(argv[4]) if len(argv) > 4 else 100
ONLY = {int(x) for x in argv[5].split(",")} if len(argv) > 5 else None
OUT = None
os.makedirs(DIR, exist_ok=True)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tribun.py")).read())
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
for k in range(N):
    if ONLY is not None and k not in ONLY: continue
    animate(k * DT)
    r.filepath = os.path.join(DIR, f"{k:03d}.jpg")
    bpy.ops.render.render(write_still=True)
    print(f"anim{STAGE} {k + 1}/{N}", flush=True)
