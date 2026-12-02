#!/usr/bin/env node
// Sinkronkan caption per kata ke VO OmniVoice (waktu kata dari Whisper) + buat vo.mp3 per bab.
// Pakai (dari root repo): node projects/blender-coba/sinkron-vo.mjs
//   - tiap bab: VO digeser OFF detik (supaya pas dengan visual Blender), dipadatkan ke durasi bab
//   - caption('capN', f0, f1) diganti captionsAt([...waktu kata Whisper...])
//   - judul digeser ke kata yang diucapkan (daftar `rep`)
import { readFileSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const B = dirname(fileURLToPath(import.meta.url));
const CH = {
  1: { off: 0, dur: 18, last: 16.5, caps: [
    ['cap1', [0.21, 0.28, 0.49, 0.91]], ['cap2', [3.71, 3.92, 4.28]],
    ['cap3', [5.65, 5.86, 6.23, 6.63, 7.33]], ['cap4', [7.80, 8.23, 9.13, 9.47]],
    ['cap5', [11.48, 11.63, 12.31, 12.62, 13.16]], ['cap6', [13.85, 14.54, 14.97, 15.22]]],
    rep: [['F(478)', '16.55'], ['F(530)', '17.8']] },
  2: { off: 0.5, dur: 17, last: 16.8, caps: [
    ['cap1', [0.20, 0.38, 0.84]], ['cap2', [1.77, 2.38, 2.86]],
    ['cap3', [4.07, 4.40, 4.53, 4.85, 5.73, 5.75]], ['cap4', [7.16, 8.01, 8.18, 8.73]],
    ['cap5', [9.68, 9.71, 10.27, 10.39]], ['cap7', [12.13, 13.28, 13.33, 13.65]]],
    rep: [['<span>nonton</span>', '<span>nontonnya</span>'], ['F(398)', '12.1'], ['F(432)', '13.4']] },
  3: { off: 1.5, dur: 16, last: 12.5, caps: [
    ['cap1', [0.09, 0.54, 0.99]], ['cap2', [1.86, 2.08, 2.44]],
    ['cap3', [3.70, 4.00, 4.26, 4.39, 4.64]], ['cap4', [5.66, 5.78]],
    ['cap5', [6.90, 7.70, 8.23]], ['cap6', [9.04, 9.37, 9.43, 10.05]]],
    rep: [['F(416)', '12.6'], ['F(424)', '12.9']] },
  4: { off: 0.8, dur: 15, last: 12.7, caps: [
    ['cap1', [0.14, 0.37, 0.66]], ['cap2', [1.66, 2.22, 2.71, 2.99]], ['cap3', [3.75, 3.90, 4.07]],
    ['cap4', [7.00, 7.02, 7.14]], ['cap5', [7.68, 8.14, 8.60, 9.00]],
    ['cap6', [9.92, 10.16]], ['cap7', [10.89]]],
    rep: [] },
  5: { off: 1.0, dur: 18, last: 15.0, caps: [
    ['cap1', [0.16, 0.50, 0.74, 1.11, 1.36]], ['cap2', [2.68, 2.87, 3.23, 3.41]],
    ['cap3', [3.96, 4.34, 4.96]], ['cap4', [6.01, 6.46, 6.99, 7.01]],
    ['cap5', [8.20, 8.23, 8.97, 9.30]], ['cap6', [10.10, 10.48]], ['cap7', [12.22, 12.73]]],
    rep: [['<span>kayak</span><span>roda</span>', '<span>bayangin</span><span>roda</span>']] },
  6: { off: 1.5, dur: 20, last: 15.1, caps: [
    ['cap1', [0.14, 0.82, 1.35, 1.80]], ['cap2', [2.76, 3.28, 3.94, 4.29]],
    ['cap3', [5.20, 5.56, 5.81, 6.14, 6.54, 6.79, 6.93]], ['cap4', [7.70, 8.21, 8.70]],
    ['cap5', [9.12, 9.35]], ['cap6', [10.10, 10.95, 11.33]], ['cap7', [12.10, 12.42, 13.07]]],
    rep: [["pop('#title', 420, 466)", "pop('#title', 361, 406)"], ["pop('#end', 546, 598)", "pop('#end', 457, 598)"],
          ['{ t: F(420)', '{ t: F(361)'], ['{ t: F(546)', '{ t: F(457)']] },
};

const FN = (c) => `
  // caption per kata, sinkron ke VO (waktu kata dari Whisper, digeser VO_OFF detik)
  const VO_OFF = ${c.off};
  function captionsAt(list, lastEnd) {
    list.forEach(([id, times], j) => {
      const spans = [...document.querySelectorAll('#' + id + ' span')];
      const ts = times.map(t => t + VO_OFF);
      const next = j + 1 < list.length ? list[j + 1][1][0] + VO_OFF - 0.1 : lastEnd;
      const end = Math.max(next, ts[ts.length - 1] + 0.4);
      spans.forEach((s, k) => {
        tl.set(s, { visibility: 'visible' }, ts[k]);
        tl.set(s, { visibility: 'hidden' }, Math.max(ts[k] + 0.2, end - (spans.length - 1 - k) * 2 / FPS));
      });
    });
  }
  captionsAt(${JSON.stringify(c.caps)}, ${c.last});
`;

for (const [n, c] of Object.entries(CH)) {
  const f = join(B, `stadion-bab${n}`, 'index.html');
  let h = readFileSync(f, 'utf8');
  if (h.includes('captionsAt(')) { console.log(`bab ${n}: sudah disinkron, dilewati`); continue; }
  for (const [o, r] of c.rep) {
    const cnt = h.split(o).length - 1;
    if (!cnt) throw new Error(`bab ${n}: teks tidak ditemukan: ${o}`);
    h = h.split(o).join(r);
    console.log(`bab ${n}: ${o} -> ${r} (${cnt}x)`);
  }
  for (const [id, times] of c.caps) {
    const m = h.match(new RegExp(`<div class="cap" id="${id}">(.*?)</div>`));
    const words = m ? (m[1].match(/<span/g) || []).length : 0;
    if (words !== times.length) throw new Error(`bab ${n} ${id}: ${words} kata vs ${times.length} waktu`);
  }
  const calls = h.match(/^\s*caption\('cap\d+',[^)]*\);[ \t]*\n/gm) || [];
  h = h.replace(/^\s*caption\('cap\d+',[^)]*\);[ \t]*\n/gm, '');
  const anchor = "const tl = gsap.timeline({ paused: true });";
  if (!h.includes(anchor)) throw new Error(`bab ${n}: timeline tidak ditemukan`);
  h = h.replace(anchor, anchor + FN(c));
  writeFileSync(f, h);

  // vo.mp3: geser OFF, padatkan ke durasi bab (44.1 kHz mono 192k)
  const out = join(B, `stadion-bab${n}`, 'vo.mp3');
  const r = spawnSync('ffmpeg', ['-y', '-v', 'error', '-nostdin', '-i', join(B, 'vo', `bab${n}.wav`),
    '-af', `adelay=${Math.round(c.off * 1000)}:all=1,apad=whole_dur=${c.dur}`, '-t', String(c.dur),
    '-ar', '44100', '-ac', '1', '-b:a', '192k', out], { encoding: 'utf8' });
  if (r.status !== 0) throw new Error(r.stderr);
  const d = spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out], { encoding: 'utf8' }).stdout.trim();
  console.log(`bab ${n}: ${calls.length} caption diganti, vo.mp3 ${d} s (geser ${c.off} s)`);
}
