#!/usr/bin/env node
// Sintesis SFX kartun + musik latar (deterministik, tanpa file luar) → projects/_shared/sfx/*.wav
// Pakai: node projects/_shared/scripts/synth-sfx.mjs
import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SR = 44100;
const OUT = join(dirname(fileURLToPath(import.meta.url)), '..', 'sfx');
mkdirSync(OUT, { recursive: true });

let seed = 12345;
const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296 * 2 - 1; };

function wav(name, buf, peak = 0.9) {
  let m = 0; for (const v of buf) m = Math.max(m, Math.abs(v));
  const k = m ? peak / m : 1, n = buf.length, b = Buffer.alloc(44 + n * 2);
  b.write('RIFF', 0); b.writeUInt32LE(36 + n * 2, 4); b.write('WAVE', 8); b.write('fmt ', 12);
  b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(SR, 24);
  b.writeUInt32LE(SR * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(n * 2, 40);
  for (let i = 0; i < n; i++) b.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(buf[i] * k * 32767))), 44 + i * 2);
  writeFileSync(join(OUT, name), b); console.log('  ' + name);
}
function gen(dur, fn) { const n = Math.round(dur * SR), o = new Float32Array(n), st = {}; for (let i = 0; i < n; i++) o[i] = fn(i / SR, st); return o; }
const osc = (st, key, f) => { st[key] = (st[key] || 0) + 2 * Math.PI * f / SR; return Math.sin(st[key]); };
const atk = (t, a = 0.004) => Math.min(1, t / a);

console.log('SFX kartun:');
// boing: nada bergoyang yang meluruh
wav('sfx_boing.wav', gen(0.7, (t, s) => osc(s, 'a', 250 + 150 * Math.sin(2 * Math.PI * 9 * t) * Math.exp(-4 * t) + 140 * t) * Math.exp(-4.5 * t) * atk(t)));
// splat: noise basah + dentum rendah
wav('sfx_splat.wav', gen(0.5, (t, s) => { const lp = s.lp || 0, c = Math.max(0.05, 0.4 - 0.7 * t); s.lp = lp + (rnd() - lp) * c;
  return s.lp * Math.exp(-8 * t) * 1.6 + osc(s, 'b', 95 - 60 * t) * Math.exp(-13 * t) * 0.8; }));
// duk: benda berat jatuh
wav('sfx_duk.wav', gen(0.45, (t, s) => osc(s, 'a', 125 * Math.exp(-5 * t) + 42) * Math.exp(-8 * t) * atk(t, .002) + rnd() * Math.exp(-90 * t) * 0.35));
// bonk: kayu/kelapa kena kepala
wav('sfx_bonk.wav', gen(0.32, (t, s) => (osc(s, 'a', 720) + 0.6 * osc(s, 'b', 1085) + 0.3 * osc(s, 'c', 1630)) * Math.exp(-20 * t) * atk(t, .001)));
// whee: siulan naik (lempar/terbang)
wav('sfx_whee.wav', gen(0.55, (t, s) => osc(s, 'a', 380 + 5000 * t * t) * Math.sin(Math.PI * t / 0.55)));
// fall: siulan turun (jatuh)
wav('sfx_fall.wav', gen(0.8, (t, s) => osc(s, 'a', 1500 - 1150 * t / 0.8) * Math.sin(Math.PI * t / 0.8) * (1 + 0.25 * Math.sin(2 * Math.PI * 7 * t))));
// crack: retak
wav('sfx_crack.wav', gen(0.4, (t, s) => { const v = rnd(), hp = v - (s.p || 0); s.p = v;
  return hp * (Math.exp(-35 * t) + (t > 0.09 ? 0.8 * Math.exp(-35 * (t - 0.09)) : 0) + (t > 0.17 ? 0.6 * Math.exp(-30 * (t - 0.17)) : 0)); }));
// twinkle: arpeggio lonceng (ide/menang)
wav('sfx_twinkle.wav', gen(1.2, t => { let v = 0; [1047, 1319, 1568, 2093].forEach((f, i) => { const u = t - i * 0.1;
  if (u > 0) v += Math.sin(2 * Math.PI * f * u) * Math.exp(-5 * u) + 0.3 * Math.sin(2 * Math.PI * f * 2.01 * u) * Math.exp(-9 * u); }); return v; }));
// squeak: cicit kecil (kaget)
wav('sfx_squeak.wav', gen(0.25, (t, s) => osc(s, 'a', 1700 + 600 * Math.sin(2 * Math.PI * 14 * t)) * Math.sin(Math.PI * t / 0.25)));
// wobble: getar/goyang
wav('sfx_wobble.wav', gen(0.6, (t, s) => osc(s, 'a', 75 + 20 * Math.sin(2 * Math.PI * 5 * t)) * (0.5 + 0.5 * Math.sin(2 * Math.PI * 16 * t)) * Math.sin(Math.PI * t / 0.6)));
// blub: gelembung kecil
wav('sfx_blub.wav', gen(0.2, (t, s) => osc(s, 'a', 380 + 2400 * t) * Math.exp(-16 * t) * atk(t)));
// slip: gesekan licin
wav('sfx_slip.wav', gen(0.5, (t, s) => { const lp = s.lp || 0; s.lp = lp + (rnd() - lp) * 0.12;
  return (s.lp * 2 + 0.5 * osc(s, 'a', 600 + 900 * t)) * Math.sin(Math.PI * t / 0.5); }));
// tap: langkah kecil
wav('sfx_tap.wav', gen(0.12, (t, s) => osc(s, 'a', 300 - 900 * t) * Math.exp(-40 * t) * atk(t, .001)));

// ---------- musik latar ----------
const mf = m => 440 * Math.pow(2, (m - 69) / 12);
function bgm(name, { root, bpm, dur = 60, bells = false, swing = 0 }) {
  const n = Math.round(dur * SR), o = new Float32Array(n);
  const add = (t0, f, len, amp, decay, harm = [1, 0.4, 0.15]) => {
    const i0 = Math.round(t0 * SR), i1 = Math.min(n, i0 + Math.round(len * SR));
    for (let i = i0; i < i1; i++) { const u = (i - i0) / SR; let v = 0;
      harm.forEach((h, k) => { v += h * Math.sin(2 * Math.PI * f * (k + 1) * u); });
      o[i] += v * amp * Math.exp(-decay * u) * Math.min(1, u / 0.006); } };
  const prog = [[0, [0, 4, 7]], [9, [0, 3, 7]], [5, [0, 4, 7]], [7, [0, 4, 7]]];
  const pat = [0, 2, 1, 2, 3, 2, 1, 0, 2, 3, 4, 3, 2, 1, 2, 0];
  const mel = [1, 0, 1, 1, 0, 1, 1, 0];
  const e = 60 / bpm / 2, steps = Math.floor(dur / e);
  for (let k = 0; k < steps; k++) {
    const t = k * e + (k % 2 ? swing * e : 0), bar = Math.floor(k / 8), [deg, q] = prog[bar % 4], st = k % 8;
    const tones = [...q.map(x => x + deg), ...q.map(x => x + deg + 12)];
    if (st === 0 || st === 4) add(t, mf(root - 24 + deg), e * 3, 0.32, 5, [1, 0.25]);          // bass
    if (st === 0) tones.slice(0, 3).forEach(x => add(t, mf(root + x), e * 7, 0.07, 1.6, [1, 0.2])); // pad
    if (mel[st] && !(bar % 8 === 7 && st > 3)) add(t, mf(root + 12 + tones[pat[k % 16] % tones.length] - 12 * (pat[k % 16] > 4)), e * 2, 0.16, 7); // pluck
    if (st === 0 || st === 4) { const i0 = Math.round(t * SR); for (let i = 0; i < 0.18 * SR && i0 + i < n; i++) { const u = i / SR; o[i0 + i] += Math.sin(2 * Math.PI * (90 * Math.exp(-18 * u) + 45) * u) * 0.28 * Math.exp(-14 * u); } }
    if (k % 2) { const i0 = Math.round(t * SR); for (let i = 0; i < 0.05 * SR && i0 + i < n; i++) { const v = rnd(); o[i0 + i] += v * 0.035 * Math.exp(-70 * i / SR); } }
    if (bells && st === 0 && bar % 2 === 0) [0, 2, 4].forEach((j, i) => add(t + i * e, mf(root + 24 + tones[j]), 1.2, 0.06, 3.5, [1, 0, 0.3]));
  }
  for (let i = 0; i < n; i++) { const t = i / SR; o[i] *= Math.min(1, t / 0.3) * Math.min(1, (dur - t) / 2); }
  wav(name, o, 0.85);
}
console.log('Musik latar:');
bgm('bgm_kelapa.wav', { root: 60, bpm: 116, swing: 0.18 });
bgm('bgm_gelembung.wav', { root: 65, bpm: 98, bells: true });
bgm('bgm_lumpur.wav', { root: 55, bpm: 128, swing: 0.12 });
