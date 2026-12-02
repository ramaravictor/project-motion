# Dijalankan oleh Blender latar belakang:
#   blender -b stadion-bab1-v2.blend -P export_render.py
# 1) ekspor posisi layar (px, 1080x1920) tiap objek ANK_* per frame -> anchors.json + anchors.js
# 2) render animasi PNG RGBA transparan -> frames/f_####.png
import bpy, json, os
from bpy_extras.object_utils import world_to_camera_view

sc = bpy.data.scenes["Stadion Bab 1"]
if bpy.context.window:
    bpy.context.window.scene = sc
W, H = sc.render.resolution_x, sc.render.resolution_y
anks = sorted([o for o in sc.objects if o.name.startswith("ANK_")], key=lambda o: o.name)
data = {"fps": sc.render.fps, "w": W, "h": H, "frames": sc.frame_end, "anchors": {o.name[4:]: [] for o in anks}}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    cam = sc.camera  # ikut marker kamera (iso / samping)
    for o in anks:
        v = world_to_camera_view(sc, cam, o.matrix_world.translation)
        inside = v.z > 0 and -0.2 < v.x < 1.2 and -0.2 < v.y < 1.2
        data["anchors"][o.name[4:]].append([round(v.x * W, 1), round((1 - v.y) * H, 1), 1 if inside else 0])
here = os.path.dirname(bpy.data.filepath)
with open(os.path.join(here, "anchors.json"), "w") as fh:
    json.dump(data, fh, separators=(",", ":"))
with open(os.path.join(here, "anchors.js"), "w") as fh:
    fh.write("window.ANCHORS = " + json.dumps(data, separators=(",", ":")) + ";\n")
print("ANCHORS_OK", len(anks), "jangkar x", sc.frame_end, "frame")

sc.render.filepath = "//frames/f_####"
sc.render.film_transparent = True
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
bpy.ops.render.render(animation=True, scene=sc.name)
print("RENDER_OK")
