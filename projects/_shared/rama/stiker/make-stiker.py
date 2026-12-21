# Stiker Rama dari gambar Google Flow berlatar hijau di stiker/new/ -> stiker/rama-<pose>.png
# Pakai: ~/lipsync/.venv/bin/python projects/_shared/rama/stiker/make-stiker.py
# Latar dibuang dengan flood dari tepi (warna mirip pojok gambar), supaya jersey hijau tidak ikut terhapus.
import os, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, 'new')
POSE = {
  'arms-crossed': '3D_character_portrait_in_jersey_a2108d5f.jpg',
  'present':      '3D_character_portrait_rendering_53cb1cb8.jpg',
  'facepalm':     '3D_character_wearing_jersey_7a48e487.jpg',
  'angry':        'Character_render_with_angry_expr…_4a7e8851.jpg',
  'heart':        'Character_render_with_jersey_and…_8c035635.jpg',
  'sad':          'Create_3D_character_portrait_09c6b5bc.jpg',
  'thumbs':       'Create_3D_character_render_c580c79e.jpg',
  'point-down':   'Creating_3D_character_from_images_1926dd2f.jpg',
  'wave':         'Creating_3D_character_from_images_2e279af5.jpg',
  'shrug':        'Creating_3D_character_from_images_3cf3ba32.jpg',
  'think':        'Creating_3D_character_from_images_598051ac.jpg',
  'phone':        'Creating_3D_character_from_images_96d046cb.jpg',
  'shocked':      'Creating_3D_character_portrait_08a5953b.jpg',
  'present-2':    'Creating_3D_character_render_20c17dd3.jpg',
  'shh':          'Creating_3D_character_render_c0b545e3.jpg',
  'cheer':        'Generating_3D_character_from_images_66b2ea41.jpg',
  'point':        'Generating_3D_character_render_ec0cb9d2.jpg',
}
STROKE, PAD, TH = 14, 36, 62
for pose, f in POSE.items():
    im = cv2.imread(os.path.join(SRC, f)); h, w = im.shape[:2]
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    bg = np.median(np.concatenate([lab[:12, :].reshape(-1, 3), lab[:, :12].reshape(-1, 3), lab[:, -12:].reshape(-1, 3)]), 0)
    near = (np.linalg.norm(lab - bg, axis=2) < TH).astype(np.uint8)
    n, cc = cv2.connectedComponents(near)
    edge = set(np.unique(np.concatenate([cc[0], cc[-1], cc[:, 0], cc[:, -1]]))) - {0}
    bgm = np.isin(cc, list(edge)) & (near > 0)
    a = (~bgm).astype(np.float32)
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    a = cv2.GaussianBlur(a, (3, 3), 0)
    # buang tumpahan hijau di tepi
    b, g, r = [im[:, :, k].astype(np.float32) for k in range(3)]
    edgez = (a < .99) | (cv2.dilate((a < .5).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0)
    g2 = np.where(edgez, np.minimum(g, np.maximum(r, b)), g)
    rgb = np.dstack([b, g2, r])
    ys, xs = np.where(a > .5); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    rgb, a = rgb[y0:y1 + 1, x0:x1 + 1], a[y0:y1 + 1, x0:x1 + 1]
    rgb = cv2.copyMakeBorder(rgb, PAD, 0, PAD, PAD, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    a = cv2.copyMakeBorder(a, PAD, 0, PAD, PAD, cv2.BORDER_CONSTANT, value=0)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (STROKE * 2 + 1, STROKE * 2 + 1))
    out_a = cv2.GaussianBlur(cv2.dilate((a > .5).astype(np.float32), k), (5, 5), 0)
    comp = rgb * a[..., None] + 255 * (1 - a[..., None])
    o = np.dstack([comp, np.clip(np.maximum(out_a, a), 0, 1) * 255]).astype(np.uint8)
    cv2.imwrite(os.path.join(HERE, f'rama-{pose}.png'), o)
    print(f'{pose:13s} {o.shape[1]}x{o.shape[0]}  subjek {a.mean()*100:.0f}%')
