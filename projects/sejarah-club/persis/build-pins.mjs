// Tanam posisi label 3D (seq/<shot>/pins.json dari blender/persis.py) ke index.html di antara penanda /*PINS*/.
//   node projects/sejarah-club/persis/build-pins.mjs
import fs from 'node:fs';
const dir = new URL('.', import.meta.url).pathname;
const html = dir + 'index.html'; let h = fs.readFileSync(html, 'utf8');
const block = h.slice(h.indexOf('const PIN_DEF'), h.indexOf('};', h.indexOf('const PIN_DEF')));
const want = [...block.matchAll(/^\s{4}(s\d\d): \{ (\w+):/gm)].map(m => [m[1], m[2]]);
const out = {};
for (const [sid] of want) {
  const p = `${dir}seq/${sid}/pins.json`; if (!fs.existsSync(p)) { console.warn('belum ada', p); continue; }
  const j = JSON.parse(fs.readFileSync(p, 'utf8')), keys = Object.keys(j.pins[0] || {});
  const used = want.filter(w => w[0] === sid).map(w => w[1]).filter(k => keys.includes(k));
  out[sid] = Object.fromEntries(used.map(k => [k, j.pins.map(f => f[k])]));
}
h = h.replace(/\/\*PINS\*\/[\s\S]*?\/\*PINS\*\//, '/*PINS*/' + JSON.stringify(out) + '/*PINS*/');
fs.writeFileSync(html, h); console.log('pins:', Object.entries(out).map(([s, d]) => s + ':' + Object.keys(d).join('+')).join(', '));
