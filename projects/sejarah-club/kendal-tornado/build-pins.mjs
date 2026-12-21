// Tanam data ke index.html: SHOTS + BND (timing.json), waktu kata (wt.json), jumlah frame per shot (seq/),
// dan posisi label 3D per frame (seq/<shot>/pins.json dari blender/kendal.py).
//   node projects/sejarah-club/kendal-tornado/build-pins.mjs
import fs from 'node:fs';
const dir = new URL('.', import.meta.url).pathname;
const html = dir + 'index.html'; let h = fs.readFileSync(html, 'utf8');
const T = JSON.parse(fs.readFileSync(dir + 'timing.json', 'utf8'));
const W = JSON.parse(fs.readFileSync(dir + 'wt.json', 'utf8'));
const put = (tag, v) => {
  const re = new RegExp(`/\\*${tag}\\*/[\\s\\S]*?/\\*${tag}\\*/`);
  if (!re.test(h)) throw new Error('marker tidak ada: ' + tag);
  h = h.replace(re, () => `/*${tag}*/${JSON.stringify(v)}/*${tag}*/`);
};
// label pin yang diminta (dibaca dari PIN_DEF sebelum data diganti)
const block = h.slice(h.indexOf('const PIN_DEF'), h.indexOf('};', h.indexOf('const PIN_DEF')));
const want = [...block.matchAll(/^\s{4}([pq]\d\d[ab]?): \{(.*)\},?\s*$/gm)].map(m => [m[1], [...m[2].matchAll(/(\w+): \[/g)].map(k => k[1])]);
const pins = {};
for (const [sid, keys] of want) {
  const p = `${dir}seq/${sid}/pins.json`; if (!fs.existsSync(p)) { console.warn('belum ada', p); continue; }
  const j = JSON.parse(fs.readFileSync(p, 'utf8')), have = Object.keys(j.pins[0] || {});
  const used = keys.filter(k => have.includes(k)); if (used.length < keys.length) console.warn(sid, 'tidak ada pin', keys.filter(k => !have.includes(k)));
  pins[sid] = Object.fromEntries(used.map(k => [k, j.pins.map(f => f[k])]));
}
const ids = T.SHOTS.map(s => s[0]);
const nf = ids.map(id => fs.existsSync(`${dir}seq/${id}`) ? fs.readdirSync(`${dir}seq/${id}`).filter(f => /^f\d{4}\.jpg$/.test(f)).length : 0);
put('SHOTS', T.SHOTS); put('BND', T.BND); put('WT', W.map(p => p.st.map(x => +(+x).toFixed(3))));
put('NF', nf); put('PINS', pins);
fs.writeFileSync(html, h);
console.log('shots:', ids.length, '· paragraf:', W.length, '· durasi', T.SHOTS.at(-1)[2], 's');
console.log('pins:', Object.entries(pins).map(([s, d]) => s + ':' + Object.keys(d).join('+')).join(', '));
console.log('NF:', ids.map((id, i) => id + '=' + nf[i]).join(' '));
