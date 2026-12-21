#!/usr/bin/env node
// SFX sintetis Ep 2 (deterministik, tanpa file luar) → projects/_shared/sfx/
// Pakai: node projects/hak-siar/ep-2/sfx-ep2.mjs
// Hanya menulis 5 file baru; SFX lama di _shared/sfx tidak disentuh.
import { writeFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SR = 44100;
const OUT = join(dirname(fileURLToPath(import.meta.url)), '..', '..', '_shared', 'sfx');
let seed = 20261211;
const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296 * 2 - 1; };

function wav(name, buf, peak = 0.9) {
  let m = 0; for (const v of buf) m = Math.max(m, Math.abs(v));
  const k = m ? peak / m : 1, n = buf.length, b = Buffer.alloc(44 + n * 2);
  b.write('RIFF', 0); b.writeUInt32LE(36 + n * 2, 4); b.write('WAVE', 8); b.write('fmt ', 12);
  b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(SR, 24);
  b.writeUInt32LE(SR * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(n * 2, 40);
  for (let i = 0; i < n; i++) b.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(buf[i] * k * 32767))), 44 + i * 2);
  writeFileSync(join(OUT, name), b); console.log((existsSync(join(OUT, name)) ? '  ' : '? ') + name);
}
function gen(dur, fn) { const n = Math.round(dur * SR), o = new Float32Array(n), st = {}; for (let i = 0; i < n; i++) o[i] = fn(i / SR, st); return o; }
const osc = (st, key, f) => { st[key] = (st[key] || 0) + 2 * Math.PI * f / SR; return Math.sin(st[key]); };
const atk = (t, a = 0.004) => Math.min(1, t / a);
// filter low-pass satu kutub
const lp = (st, key, x, a) => (st[key] = (st[key] || 0) + a * (x - (st[key] || 0)));

// kasir: "ka-" klik logam + "-ching" lonceng dua nada
wav('sfx_cash.wav', gen(1.1, (t, s) => {
  const klik = t < 0.03 ? rnd() * Math.exp(-t * 160) : 0;
  const tc = t - 0.09;
  const bell = tc > 0 ? (osc(s, 'a', 2093) * 0.6 + osc(s, 'b', 3136) * 0.45 + osc(s, 'c', 4186) * 0.2) * Math.exp(-tc * 4.2) * atk(tc, 0.002) : 0;
  const rattle = tc > 0 && tc < 0.12 ? rnd() * 0.25 * Math.exp(-tc * 30) : 0;
  return klik * 0.8 + bell + rattle;
}));

// record scratch: noise pita sempit yang nadanya naik-turun cepat
wav('sfx_scratch.wav', gen(0.55, (t, s) => {
  const f = 900 + 1400 * Math.sin(2 * Math.PI * (t < 0.25 ? 3.5 : 6) * t);
  const tone = osc(s, 'a', Math.max(120, f)) * 0.5;
  const n = lp(s, 'n', rnd(), 0.35) * 1.2;
  return (tone * Math.abs(n) * 2 + n * 0.4) * Math.exp(-t * 2.5) * atk(t, 0.01);
}));

// power-up: arpeggio naik + kilau
wav('sfx_powerup.wav', gen(0.9, (t, s) => {
  const notes = [523, 659, 784, 1047, 1319];
  const i = Math.min(notes.length - 1, Math.floor(t / 0.09)), tn = t - i * 0.09;
  const v = (osc(s, 'a', notes[i]) + 0.3 * osc(s, 'b', notes[i] * 2)) * Math.exp(-tn * 6) * atk(tn, 0.003);
  const glit = t > 0.35 ? osc(s, 'c', 2637 + 300 * Math.sin(t * 60)) * 0.18 * Math.exp(-(t - 0.35) * 5) : 0;
  return v + glit;
}));

// error buzz: dua dengung square rendah
wav('sfx_buzz.wav', gen(0.75, (t, s) => {
  const on = (t < 0.28) || (t > 0.36 && t < 0.68);
  if (!on) return 0;
  const sq = Math.sign(osc(s, 'a', 147)) * 0.6 + Math.sign(osc(s, 'b', 151)) * 0.4;
  return lp(s, 'f', sq, 0.25) * (t < 0.28 ? 1 : 0.9);
}), 0.7);

// sorak penonton: noise bergemuruh + banyak "suara" acak, naik lalu turun
const VOX = Array.from({ length: 40 }, () => ({ f: 220 + 260 * (rnd() * 0.5 + 0.5), r: 3 + 4 * (rnd() * 0.5 + 0.5), p: rnd() * 6 }));
wav('sfx_crowd.wav', gen(3.2, (t, s) => {
  const env = Math.min(1, t / 0.5) * Math.min(1, (3.2 - t) / 1.4);
  const roar = lp(s, 'r', rnd(), 0.08) * 2.2 + lp(s, 'r2', rnd(), 0.3) * 0.5;
  let v = 0;
  for (let k = 0; k < VOX.length; k++) { const q = VOX[k]; v += Math.sin(2 * Math.PI * q.f * t * (1 + 0.05 * Math.sin(q.r * t + q.p))) * (0.5 + 0.5 * Math.sin(q.r * t + q.p)); }
  return (roar + v * 0.012) * env;
}), 0.75);
