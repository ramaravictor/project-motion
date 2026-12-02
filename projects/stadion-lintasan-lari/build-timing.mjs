#!/usr/bin/env node
// VO per paragraf (vo/babN.wav) -> vo.mp3 (jeda 0,6 dtk) + timing.json/.js (awal scene, titik potong kamera, waktu kata Whisper).
// Pakai (dari root repo): node projects/stadion-lintasan-lari/build-timing.mjs
import { spawnSync } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { homedir } from 'node:os';

const P = dirname(fileURLToPath(import.meta.url));
const GAP = 0.6, TAIL = 0.9, N = 6;
const run = (cmd, args) => { const r = spawnSync(cmd, args, { encoding: 'utf8', maxBuffer: 1 << 28 }); if (r.status !== 0) throw new Error(cmd + ': ' + r.stderr); return r.stdout; };
const dur = f => +run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).trim();
const files = Array.from({ length: N }, (_, k) => join(P, 'vo', `bab${k + 1}.wav`));
const D = files.map(dur);
const T0 = []; let t = 0;
D.forEach(d => { T0.push(+t.toFixed(3)); t += d + GAP; });
const TOTAL = +(t - GAP + TAIL).toFixed(2);

const a = ['-y', '-v', 'error', '-nostdin']; files.forEach(f => a.push('-i', f));
const filt = files.map((_, k) => `[${k}:a]aresample=44100,adelay=${Math.round(T0[k] * 1000)}:all=1[a${k}]`).join(';') + ';' +
  files.map((_, k) => `[a${k}]`).join('') + `amix=inputs=${N}:normalize=0:duration=longest,apad=whole_dur=${TOTAL},atrim=0:${TOTAL}[o]`;
run('ffmpeg', [...a, '-filter_complex', filt, '-map', '[o]', '-ac', '1', '-ar', '44100', '-b:a', '192k', join(P, 'vo.mp3')]);

const MODEL = join(homedir(), 'whisper-models', 'ggml-large-v3-turbo-q5_0.bin');
mkdirSync('/tmp/sll16', { recursive: true });
const words = [];
files.forEach((f, k) => {
  const w16 = `/tmp/sll16/bab${k + 1}.wav`;
  run('ffmpeg', ['-y', '-v', 'error', '-nostdin', '-i', f, '-ar', '16000', '-ac', '1', w16]);
  const out = run('whisper-cli', ['-m', MODEL, '-l', 'id', '-ml', '1', '-sow', '-f', w16]);
  for (const line of out.split('\n')) {
    const m = line.match(/^\[(\d+):(\d+):([\d.]+) --> [^\]]+\]\s*(.*)$/);
    if (!m || !m[4].trim()) continue;
    words.push({ s: k, t: +(T0[k] + (+m[1]) * 3600 + (+m[2]) * 60 + (+m[3])).toFixed(2), w: m[4].trim() });
  }
});
const find = (s, pre, fb) => { const w = words.find(x => x.s === s && x.w.toLowerCase().replace(/[^a-z0-9.]/g, '').startsWith(pre)); return w ? w.t : fb; };
const CUTS = {
  s3b: +(find(2, 'contohnya', T0[2] + 9) - 0.15).toFixed(2),   // kalimat GBK -> sudut lebar memutar
  s5b: +(find(4, 'rancangan', T0[4] + 6) - 0.15).toFixed(2),   // "rancangan awal" -> tampak atas
};
const data = { FPS: 30, T0, D, TOTAL, CUTS, words };
writeFileSync(join(P, 'timing.json'), JSON.stringify(data));
writeFileSync(join(P, 'timing.js'), 'window.TIMING = ' + JSON.stringify(data) + ';\n');
console.log(`vo.mp3 ${TOTAL}s · T0 ${T0.join(', ')} · CUTS ${JSON.stringify(CUTS)} · ${words.length} kata`);
