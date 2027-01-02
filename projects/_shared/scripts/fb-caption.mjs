// Susun caption-fb.txt dari judul-caption.txt (bagian CAPTION saja).
// - buang #shorts, nomor "Kisah Klub #NN", bagian internal (TAGS, CATATAN FAKTA, KOMENTAR SEMAT)
// - "follow buat" -> "follow ChillDev buat"
// Pakai: node projects/_shared/scripts/fb-caption.mjs <folder-project> [--force]
import fs from 'node:fs';
import path from 'node:path';

const dir = process.argv[2];
const force = process.argv.includes('--force');
const src = path.join(dir, 'judul-caption.txt');
const out = path.join(dir, 'caption-fb.txt');
if (!fs.existsSync(src)) { console.error('TIDAK ADA', src); process.exit(1); }
if (fs.existsSync(out) && !force) { console.log('SUDAH ADA (lewati):', out); process.exit(0); }

const raw = fs.readFileSync(src, 'utf8');
const lines = raw.split('\n');
const start = lines.findIndex(l => l.trim() === 'CAPTION');
if (start < 0) { console.error('bagian CAPTION tidak ada di', src); process.exit(1); }
const STOP = /^(TAGS|CATATAN FAKTA|KOMENTAR SEMAT)\b/;
const body = [];
for (const l of lines.slice(start + 1)) {
  if (STOP.test(l.trim())) break;
  body.push(l);
}

let text = body.join('\n')
  .replace(/^Kisah Klub #\d+\.\s*/gm, '')        // "Kisah Klub #20. Di ..." di awal paragraf
  .replace(/Kisah Klub #\d+\.\s*/g, '')          // di tengah paragraf
  .replace(/Kisah Klub #\d+:/g, 'Kisah Klub:')
  .replace(/[ \t]*#shorts\b/gi, '')
  .replace(/(f|F)ollow buat/g, (_, f) => `${f}ollow ChillDev buat`)
  .replace(/\n{3,}/g, '\n\n')
  .trim() + '\n';

fs.writeFileSync(out, text);
console.log('DITULIS:', out, `(${text.length} karakter)`);
