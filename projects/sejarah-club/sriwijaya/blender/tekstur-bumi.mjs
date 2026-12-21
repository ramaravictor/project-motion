// Gambar tekstur bumi equirectangular dari land-global.json (Natural Earth) lewat canvas Chrome.
//   node tekstur-bumi.mjs <land-global.json> <out.png> [lebar=8192]
import puppeteer from 'puppeteer-core';
import { readFileSync, writeFileSync } from 'node:fs';

const [inp, out, W = '8192'] = process.argv.slice(2);
const rings = readFileSync(inp, 'utf8');
const b = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new' });
try {
  const p = await b.newPage();
  const b64 = await p.evaluate((rs, w) => {
    const R = JSON.parse(rs), h = w / 2, c = document.createElement('canvas'); c.width = w; c.height = h;
    const x = c.getContext('2d'), X = lon => (lon + 180) / 360 * w, Y = lat => (90 - lat) / 180 * h;
    const sea = x.createLinearGradient(0, 0, 0, h);
    sea.addColorStop(0, '#0b1d30'); sea.addColorStop(.35, '#0f2c4a'); sea.addColorStop(.5, '#113457'); sea.addColorStop(.65, '#0f2c4a'); sea.addColorStop(1, '#0b1d30');
    x.fillStyle = sea; x.fillRect(0, 0, w, h);
    const land = new Path2D();
    for (const r of R) { land.moveTo(X(r[0][0]), Y(r[0][1])); for (const q of r) land.lineTo(X(q[0]), Y(q[1])); land.closePath(); }
    x.lineJoin = 'round';
    x.strokeStyle = 'rgba(70,150,175,.28)'; x.lineWidth = w / 520; x.stroke(land);   // laut dangkal
    x.strokeStyle = 'rgba(90,170,190,.35)'; x.lineWidth = w / 1400; x.stroke(land);
    x.save(); x.clip(land);
    const g = x.createLinearGradient(0, 0, 0, h);
    [[0, '#e9edf0'], [.13, '#c9cfc9'], [.2, '#6f7d56'], [.3, '#7d7a4e'], [.38, '#a58f5c'], [.44, '#4f6d36'], [.5, '#3f6630'], [.56, '#4a6c34'], [.63, '#9c8a58'], [.72, '#5f7444'], [.85, '#c9cfc9'], [1, '#eef1f3']]
      .forEach(([k, col]) => g.addColorStop(k, col));
    x.fillStyle = g; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 2400; i++) {                                               // variasi warna deterministik
      const s = Math.sin(i * 12.9898) * 43758.5453, u = s - Math.floor(s), t = Math.sin(i * 78.233) * 12345.678, v = t - Math.floor(t);
      x.fillStyle = `rgba(${u > .5 ? '40,60,25' : '150,130,85'},.10)`; x.beginPath(); x.arc(u * w, v * h, w / 300 * (.4 + u), 0, 7); x.fill();
    }
    x.restore();
    x.strokeStyle = 'rgba(225,215,180,.45)'; x.lineWidth = w / 4000; x.stroke(land);   // garis pantai
    return c.toDataURL('image/png').split(',')[1];
  }, rings, +W);
  writeFileSync(out, Buffer.from(b64, 'base64'));
  console.log('ok', out);
} finally { await b.close(); }
