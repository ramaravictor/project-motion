// Tanam posisi label 3D (seq/<shot>/pins.json dari blender/persita.py) dan jumlah frame per shot ke index.html.
//   node projects/sejarah-club/persita/build-pins.mjs
import fs from 'node:fs';
const dir = new URL('.', import.meta.url).pathname;
const html = dir + 'index.html'; let h = fs.readFileSync(html, 'utf8');
const block = h.slice(h.indexOf('const PIN_DEF'), h.indexOf('};', h.indexOf('const PIN_DEF')));
const want = [...block.matchAll(/^\s{4}(s\d\d): \{(.*)\},?\s*$/gm)].map(m => [m[1], [...m[2].matchAll(/(\w+): \[/g)].map(k => k[1])]);
const out = {};
for (const [sid, keys] of want) {
  const p = `${dir}seq/${sid}/pins.json`; if (!fs.existsSync(p)) { console.warn('belum ada', p); continue; }
  const j = JSON.parse(fs.readFileSync(p, 'utf8')), have = Object.keys(j.pins[0] || {});
  const used = keys.filter(k => have.includes(k)); if (used.length < keys.length) console.warn(sid, 'tidak ada pin', keys.filter(k => !have.includes(k)));
  out[sid] = Object.fromEntries(used.map(k => [k, j.pins.map(f => f[k])]));
}
h = h.replace(/\/\*PINS\*\/[\s\S]*?\/\*PINS\*\//, '/*PINS*/' + JSON.stringify(out) + '/*PINS*/');
// jumlah frame tiap shot dari folder seq/
const ids = [...h.matchAll(/\{ id: '(s\d\d)', lay:/g)].map(m => m[1]);
const nf = ids.map(id => fs.existsSync(`${dir}seq/${id}`) ? fs.readdirSync(`${dir}seq/${id}`).filter(f => /^f\d{4}\.jpg$/.test(f)).length : 0);
h = h.replace(/\/\*NF\*\/[\s\S]*?\/\*NF\*\//, '/*NF*/' + JSON.stringify(nf) + '/*NF*/');
fs.writeFileSync(html, h);
console.log('pins:', Object.entries(out).map(([s, d]) => s + ':' + Object.keys(d).join('+')).join(', '));
console.log('NF:', ids.map((id, i) => id + '=' + nf[i]).join(' '));
