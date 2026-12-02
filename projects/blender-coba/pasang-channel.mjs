#!/usr/bin/env node
// Pasang lapisan channel (channel.js: header + Rama voxel + lip-sync) ke index.html bab 1–6.
// Pakai (dari root repo): node projects/blender-coba/pasang-channel.mjs   (aman dijalankan ulang: blok lama diganti)
// Setelah itu: node projects/_shared/scripts/envelope.mjs projects/blender-coba/stadion-babN  (isi AUDIO_ENV)
import { readFileSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const B = dirname(fileURLToPath(import.meta.url));
// [t0 detik dalam bab, posisi, ukuran px, pose] — Rama menoleh ke tengah layar
const RAMA = {
  1: { enter: true, headerIntro: true, rama: [[0, 'kanan', 380, 'present'], [5.4, 'kiri', 380, 'point'], [7.8, 'kiri', 380, 'shocked'], [11.2, 'kanan', 380, 'point'], [16.4, 'kanan', 380, 'thumbs']] },
  2: { rama: [[0, 'kanan', 380, 'present'], [2.2, 'kiri', 380, 'shocked'], [7.5, 'kanan', 380, 'point'], [12.4, 'kanan', 380, 'thumbs']] },
  3: { rama: [[0, 'kanan', 380, 'present'], [3.2, 'kanan', 380, 'shocked'], [5.1, 'kiri', 380, 'point'], [7.1, 'kiri', 380, 'thumbs'], [8.3, 'kanan', 380, 'shocked'], [12.5, 'kanan', 380, 'present']] },
  4: { rama: [[0, 'kanan', 380, 'point'], [2.4, 'kiri', 380, 'present'], [8.3, 'kanan', 380, 'point'], [11.6, 'kanan', 380, 'shocked'], [13.6, 'kanan', 380, 'present']] },
  5: { rama: [[0, 'kanan', 380, 'present'], [3.6, 'kiri', 380, 'point'], [9.2, 'kanan', 380, 'point'], [13.2, 'kanan', 380, 'thumbs']] },
  6: { rama: [[0, 'kanan', 380, 'point'], [6.7, 'kiri', 380, 'point'], [10.6, 'kanan', 380, 'present'], [15.3, 'tengah', 480, 'thumbs']] },
};
const START = '<!-- CHANNEL:START -->', END = '<!-- CHANNEL:END -->';
for (const [n, cfg] of Object.entries(RAMA)) {
  const f = join(B, `stadion-bab${n}`, 'index.html');
  let h = readFileSync(f, 'utf8');
  const old = h.match(/\/\*ENV\*\/([\s\S]*?)\/\*ENV\*\//);
  const env = old ? old[1] : '[]';
  h = h.replace(new RegExp(`${START}[\\s\\S]*?${END}\\n?`), '');
  const block = `${START}
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="../../_shared/rama/voxel/rama-voxel.js"></script>
<script>window.CHANNEL = ${JSON.stringify(cfg)};
window.AUDIO_ENV = /*ENV*/${env}/*ENV*/;</script>
<script src="../channel.js"></script>
${END}
`;
  const i = h.lastIndexOf('</body>');
  if (i < 0) throw new Error(`bab ${n}: </body> tidak ada`);
  h = h.slice(0, i) + block + h.slice(i);
  writeFileSync(f, h);
  console.log(`bab ${n}: channel dipasang (${cfg.rama.length} posisi Rama)`);
}
