// Tanam posisi label 3D (seq/<shot>/pins.json dari blender/anim.py) ke index.html di antara penanda /*PINS*/.
//   node projects/sejarah-club/kediri/build-pins.mjs
import fs from 'node:fs';
const dir = new URL('.', import.meta.url).pathname;
const html = dir + 'index.html'; let h = fs.readFileSync(html, 'utf8');
const want = [...h.matchAll(/^\s{4}(s\d\d): \{ (?:lantai|t20|kediri)/gm)].map(m => m[1]);
const out = {};
for (const sid of want) {
  const p = `${dir}seq/${sid}/pins.json`; if (!fs.existsSync(p)) { console.warn('belum ada', p); continue; }
  const j = JSON.parse(fs.readFileSync(p, 'utf8')), keys = Object.keys(j.pins[0] || {});
  out[sid] = Object.fromEntries(keys.map(k => [k, j.pins.map(f => f[k])]));
}
h = h.replace(/\/\*PINS\*\/[\s\S]*?\/\*PINS\*\//, '/*PINS*/' + JSON.stringify(out) + '/*PINS*/');
fs.writeFileSync(html, h); console.log('pins:', Object.keys(out).join(', '));
