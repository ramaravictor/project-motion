# Baca shapefile Natural Earth (ne_10m_land) tanpa library luar, tulis dua JSON:
#   land-global.json   : semua daratan, disederhanakan (untuk tekstur bola dunia)
#   land-regional.json : Asia Tenggara detail penuh, dipotong ke kotak lon 86..130, lat -14..16 (peta 3D)
#   python3 -I peta-data.py <ne_10m_land.shp> <folder-out>
import struct, json, sys, os

shp, out = sys.argv[1], sys.argv[2]
data = open(shp, 'rb').read()
pos, recs = 100, []
while pos + 8 <= len(data):
    _, ln = struct.unpack('>ii', data[pos:pos + 8]); pos += 8
    c = data[pos:pos + ln * 2]; pos += ln * 2
    if struct.unpack('<i', c[:4])[0] not in (5, 15, 25): continue
    nparts, npts = struct.unpack('<ii', c[36:44])
    parts = struct.unpack('<%di' % nparts, c[44:44 + 4 * nparts]); o = 44 + 4 * nparts
    pts = struct.unpack('<%dd' % (2 * npts), c[o:o + 16 * npts])
    for k in range(nparts):
        a = parts[k]; b = parts[k + 1] if k + 1 < nparts else npts
        recs.append([(pts[2 * i], pts[2 * i + 1]) for i in range(a, b)])

def decimate(r, step):
    keep = [r[0]]
    for p in r[1:]:
        q = keep[-1]
        if abs(p[0] - q[0]) + abs(p[1] - q[1]) >= step: keep.append(p)
    return keep

def bbox(r):
    xs = [p[0] for p in r]; ys = [p[1] for p in r]
    return min(xs), min(ys), max(xs), max(ys)

def clip(ring, x0, y0, x1, y1):
    def cl(pts, inside, inter):
        res = []
        for i in range(len(pts)):
            cur, prev = pts[i], pts[i - 1]
            if inside(cur):
                if not inside(prev): res.append(inter(prev, cur))
                res.append(cur)
            elif inside(prev): res.append(inter(prev, cur))
        return res
    ix = lambda x: (lambda p, q: (x, p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0])))
    iy = lambda y: (lambda p, q: (p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]), y))
    pts = ring
    for inside, inter in ((lambda p: p[0] >= x0, ix(x0)), (lambda p: p[0] <= x1, ix(x1)),
                          (lambda p: p[1] >= y0, iy(y0)), (lambda p: p[1] <= y1, iy(y1))):
        if not pts: break
        pts = cl(pts, inside, inter)
    return pts

R = lambda r: [[round(x, 4), round(y, 4)] for x, y in r]
G, REG, BOX = [], [], (86, -14, 130, 16)
for r in recs:
    x0, y0, x1, y1 = bbox(r)
    if max(x1 - x0, y1 - y0) >= .15:
        g = decimate(r, .05)
        if len(g) >= 4: G.append(R(g))
    if x1 < BOX[0] or x0 > BOX[2] or y1 < BOX[1] or y0 > BOX[3]: continue
    c = clip(r, *BOX)
    if len(c) < 4: continue
    c = decimate(c, .006)
    bx = bbox(c)
    if len(c) >= 4 and max(bx[2] - bx[0], bx[3] - bx[1]) >= .03: REG.append(R(c))

os.makedirs(out, exist_ok=True)
json.dump(G, open(os.path.join(out, 'land-global.json'), 'w'), separators=(',', ':'))
json.dump(REG, open(os.path.join(out, 'land-regional.json'), 'w'), separators=(',', ':'))
print('ring asli', len(recs), '| global', len(G), sum(map(len, G)), 'titik | regional', len(REG), sum(map(len, REG)), 'titik')
