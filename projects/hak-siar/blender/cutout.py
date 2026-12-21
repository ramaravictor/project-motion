# potong latar polos foto jersey -> PNG transparan (flood-fill dari tepi + komponen terbesar)
import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
img = cv2.imread(src); h, w = img.shape[:2]
lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
# warna latar = median piksel tepi
edge = np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])
bg = np.median(edge, axis=0)
d = np.linalg.norm(lab - bg, axis=2)
fg = (d > 9).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
n, cc, st, _ = cv2.connectedComponentsWithStats(fg, 8)
k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
m = (cc == k).astype(np.uint8)
# isi lubang di dalam jersey (logo putih dsb.)
inv = 1 - m; ff = inv.copy(); mask = np.zeros((h + 2, w + 2), np.uint8)
cv2.floodFill(ff, mask, (0, 0), 0)
m = np.clip(m + ff, 0, 1)
m = cv2.erode(m, np.ones((3, 3), np.uint8))
a = cv2.GaussianBlur(m.astype(np.float32) * 255, (5, 5), 0)
x, y, bw, bh = cv2.boundingRect(m)
p = 8; x0, y0 = max(0, x - p), max(0, y - p); x1, y1 = min(w, x + bw + p), min(h, y + bh + p)
rgba = np.dstack([img, a.astype(np.uint8)])[y0:y1, x0:x1]
cv2.imwrite(out, rgba)
print(out, rgba.shape[1], 'x', rgba.shape[0])
