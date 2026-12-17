// Tanam jumlah frame (NF) dan label 3D (PINS) dari seq/<id>/pins.json ke index.html.
//   node projects/sejarah-club/psis/build-pins.mjs
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
const dir = new URL('.', import.meta.url).pathname;
const shots = JSON.parse(readFileSync(dir + 'shots.json', 'utf8'));
const PINS = {}, NF = {};
for (const s of shots) {
  const p = `${dir}seq/${s.id}/pins.json`; if (!existsSync(p)) continue;
  const j = JSON.parse(readFileSync(p, 'utf8')); NF[s.id] = j.n;
  const keys = [...new Set(j.pins.flatMap(o => Object.keys(o)))];
  if (keys.length) { PINS[s.id] = {}; for (const k of keys) PINS[s.id][k] = j.pins.map(o => o[k]); }
}
let h = readFileSync(dir + 'index.html', 'utf8');
h = h.replace(/\/\*NF\*\/[\s\S]*?\/\*NF\*\//, () => '/*NF*/' + JSON.stringify(NF) + '/*NF*/')
     .replace(/\/\*PINS\*\/[\s\S]*?\/\*PINS\*\//, () => '/*PINS*/' + JSON.stringify(PINS) + '/*PINS*/');
writeFileSync(dir + 'index.html', h);
console.log('NF', JSON.stringify(NF), '· PINS', Object.keys(PINS).join(','));
