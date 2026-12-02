#!/usr/bin/env node
// Cari momen layak klip dari siaran live game yang sudah selesai.
// Gabungan 3 sinyal (pakai yang tersedia):
//   1. Lonjakan chat live  (*.live_chat.json)      : chat per BIN detik dibanding median ±WINDOW detik
//   2. Timestamp komentar  (*.info.json + comments): "5:57:30 ngakak" -> penonton menunjuk momen
//   3. Heatmap YouTube     (info.json .heatmap)    : bagian yang paling sering diputar ulang
// Plus cuplikan transkrip (*.json3) di sekitar tiap momen supaya bisa dinilai tanpa menonton.
//
// Pakai:  node cari-momen.mjs <folder-source> [--top 8] [--sebelum 20] [--sesudah 10]
//           [--jarak 90] [--bin 10] [--window 300] [--min-chat 8] [--out momen.json]
// Tanpa dependensi, cukup Node 18+.

import { readdirSync, readFileSync, writeFileSync, createReadStream } from 'node:fs';
import { join, resolve } from 'node:path';
import readline from 'node:readline';

const VAL = new Set(['--top', '--sebelum', '--sesudah', '--jarak', '--bin', '--window', '--min-chat', '--out']);
const args = process.argv.slice(2);
const opt = {}; let dir;
for (let i = 0; i < args.length; i++) {
  if (VAL.has(args[i])) opt[args[i].slice(2)] = args[++i];
  else if (!args[i].startsWith('--')) dir = args[i];
}
if (!dir) { console.error('Pakai: node cari-momen.mjs <folder-source> [--top 8] [--sebelum 20] [--sesudah 10] [--jarak 90]'); process.exit(1); }
const TOP = +(opt.top ?? 8), SEB = +(opt.sebelum ?? 20), SES = +(opt.sesudah ?? 10), JARAK = +(opt.jarak ?? 90);
const BIN = +(opt.bin ?? 10), WIN = +(opt.window ?? 300), MINC = +(opt['min-chat'] ?? 8);
const OUT = resolve(opt.out ?? 'momen.json');

const hms = s => { s = Math.max(0, Math.round(s)); return `${Math.floor(s / 3600)}:${String(Math.floor(s % 3600 / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`; };
const kode = s => hms(s).replace(/:/g, '');               // 0:29:25 -> 02925 (nama potongan sumber)
const median = a => { if (!a.length) return 0; const b = [...a].sort((x, y) => x - y); const m = b.length >> 1; return b.length % 2 ? b[m] : (b[m - 1] + b[m]) / 2; };

const files = readdirSync(dir).map(f => join(dir, f));
const chatFile = files.find(f => f.endsWith('.live_chat.json'));
const infoFiles = files.filter(f => /(^|\/)([^/]*\.)?info\.json$/.test(f));
const subsFile = files.find(f => f.endsWith('.json3'));

// ---------- metadata ----------
let duration = 0, url = '', title = '', heatmap = [], comments = [];
for (const f of infoFiles) {
  const d = JSON.parse(readFileSync(f, 'utf8'));
  duration ||= d.duration || 0; url ||= d.webpage_url || ''; title ||= d.title || '';
  if (Array.isArray(d.heatmap) && d.heatmap.length) heatmap = d.heatmap;
  if (Array.isArray(d.comments) && d.comments.length > comments.length) comments = d.comments;
}

// ---------- 1. chat ----------
const msgs = [];
if (chatFile) {
  const rl = readline.createInterface({ input: createReadStream(chatFile), crlfDelay: Infinity });
  for await (const line of rl) {
    if (!line.trim()) continue;
    let o; try { o = JSON.parse(line); } catch { continue; }
    const ra = o.replayChatItemAction; if (!ra) continue;
    const t = +ra.videoOffsetTimeMsec / 1000; if (!(t >= 0)) continue;
    for (const a of ra.actions || []) {
      const it = a.addChatItemAction?.item; if (!it) continue;
      const r = it.liveChatTextMessageRenderer || it.liveChatPaidMessageRenderer; if (!r) continue;
      msgs.push([t, (r.message?.runs || []).map(x => x.text ?? x.emoji?.shortcuts?.[0] ?? '').join('')]);
    }
  }
  duration ||= msgs.length ? msgs[msgs.length - 1][0] : 0;
}

const chat = [];
let counts = [];
if (msgs.length) {
  const n = Math.ceil(duration / BIN) + 1; counts = new Array(n).fill(0);
  const texts = Array.from({ length: n }, () => []);
  for (const [t, x] of msgs) { const i = Math.floor(t / BIN); if (i < n) { counts[i]++; texts[i].push(x); } }
  const W = Math.round(WIN / BIN);
  const scored = counts.map((c, i) => {
    const ring = [];
    for (let j = Math.max(0, i - W); j <= Math.min(n - 1, i + W); j++) if (Math.abs(j - i) > 1) ring.push(counts[j]);
    const base = median(ring);
    return { i, c, base, ratio: c / Math.max(base, 2) };
  }).filter(s => s.c >= MINC).sort((a, b) => b.ratio - a.ratio);
  for (const s of scored) {
    const t = s.i * BIN;
    if (chat.some(p => Math.abs(p.t - t) < JARAK)) continue;
    // kata paling sering di bin itu (wkwkwk, GG, anjir...) sebagai petunjuk jenis momen
    const freq = {};
    for (const x of texts[s.i]) for (let w of x.toLowerCase().split(/[^\p{L}\p{N}:_]+/u)) {
      w = w.replace(/(.)\1{2,}/g, '$1$1'); if (w.length < 2) continue; freq[w] = (freq[w] || 0) + 1;
    }
    const top = Object.entries(freq).sort((a, b) => b[1] - a[1]);
    const kata = top.slice(0, 4).map(([w, k]) => `${w}×${k}`);
    // fokus tinggi = chat kompak satu kata (vote warna, "exit", "gg"): sering bukan momen lucu
    const fokus = top.length ? +(top[0][1] / s.c).toFixed(2) : 0;
    chat.push({ t, chat: s.c, biasa: s.base, ratio: +s.ratio.toFixed(1), kata, fokus });
    if (chat.length >= TOP * 3) break;
  }
}

// ---------- 2. komentar ber-timestamp ----------
const stamps = [];
const re = /(?<![\d:])(\d{1,2}):(\d{2})(?::(\d{2}))?(?![\d:])/g;
// Komentar penanda adegan dewasa/tidak aman: dilewati (kebijakan YouTube, ramah pengiklan, penonton muda).
const NSFW = /goon|nsfw|18\+|\bsex|\bnude|naked|boob|kids? (pls |please )?(don'?t|dont)|youtube sees|most searched|horny|🍆|🍑|💦/i;
let nsfwSkip = 0;
const nsfwT = [];   // timestamp yang ditunjuk komentar NSFW: momen di dekatnya ikut dibuang
for (const c of comments) {
  const ms = [...(c.text || '').matchAll(re)];
  if (!ms.length) continue;
  if (NSFW.test(c.text)) {
    nsfwSkip++;
    for (const m of ms) nsfwT.push(m[3] != null ? +m[1] * 3600 + +m[2] * 60 + +m[3] : +m[1] * 60 + +m[2]);
    continue;
  }
  // komentar daftar timestamp: bobot like dibagi rata, supaya satu orang tidak mendominasi peringkat
  const w = (1 + (c.like_count || 0)) / ms.length;
  for (const m of ms) {
    const s = m[3] != null ? +m[1] * 3600 + +m[2] * 60 + +m[3] : +m[1] * 60 + +m[2];
    if (+m[2] > 59 || (m[3] != null && +m[3] > 59) || (duration && s > duration)) continue;
    stamps.push({ s, w, text: c.text.replace(/\s+/g, ' ').slice(0, 90) });
  }
}
if (nsfwSkip) console.error(`⚠ ${nsfwSkip} komentar ber-timestamp dilewati karena menunjuk konten dewasa/tidak aman.`);
stamps.sort((a, b) => a.s - b.s);
const komen = [];
for (const st of stamps) {
  const last = komen[komen.length - 1];
  if (last && st.s - last.akhir <= 30) { last.akhir = st.s; last.skor += st.w; last.jumlah++; if (st.w > last.top.w) last.top = st; }
  else komen.push({ t: st.s, akhir: st.s, skor: st.w, jumlah: 1, top: st });
}
komen.sort((a, b) => b.skor - a.skor);

// ---------- 3. heatmap ----------
const heat = [];
for (const h of [...heatmap].sort((a, b) => b.value - a.value)) {
  if (h.value < 0.25) break;
  if (heat.some(p => Math.abs(p.t - h.start_time) < JARAK)) continue;
  heat.push({ t: h.start_time, akhir: h.end_time, nilai: +h.value.toFixed(2) });
}

// ---------- gabung ----------
const maxR = Math.max(1, ...chat.map(c => c.ratio)), maxK = Math.max(1, ...komen.map(k => k.skor)), maxH = Math.max(0.01, ...heat.map(h => h.nilai));
const cand = [
  ...chat.map(c => ({ t: c.t, a: c.t - SEB, b: c.t + SES, skor: c.ratio / maxR, chat: c })),
  ...komen.map(k => ({ t: k.t, a: k.t - 20, b: k.akhir + 40, skor: k.skor / maxK, komen: k })),
  ...heat.map(h => ({ t: h.t, a: h.t - 10, b: h.akhir + 10, skor: h.nilai / maxH, heat: h })),
].sort((x, y) => y.skor - x.skor);
const momen = [];
for (const c of cand) {
  const m = momen.find(m => Math.abs(m.t - c.t) < JARAK);
  if (m) {
    m.skor += c.skor; m.a = Math.min(m.a, c.a); m.b = Math.max(m.b, c.b);
    for (const k of ['chat', 'komen', 'heat']) if (c[k] && !m[k]) m[k] = c[k];
  } else momen.push({ ...c });
}
momen.sort((x, y) => y.skor - x.skor);
const NSFW_JARAK = 180;
const aman = momen.filter(m => !nsfwT.some(t => t >= m.a - NSFW_JARAK && t <= m.b + NSFW_JARAK));
if (aman.length < momen.length) console.error(`⚠ ${momen.length - aman.length} momen dibuang karena ≤${NSFW_JARAK} dtk dari timestamp komentar NSFW.`);
momen.length = 0; momen.push(...aman);
// Maks 90 dtk, tapi puncak (+SES) wajib tetap di dalam klip: pangkas dari depan, bukan dari belakang.
const pilih = momen.slice(0, TOP).map(m => {
  let a = Math.max(0, m.a), b = m.b;
  if (b - a > 90) { a = Math.max(a, m.t + SES - 80); b = Math.min(b, a + 90); }
  return { ...m, a, b: Math.min(duration || b, b) };
});

// ---------- transkrip ----------
let subs = [];
if (subsFile) {
  const d = JSON.parse(readFileSync(subsFile, 'utf8'));
  subs = (d.events || []).filter(e => e.segs).map(e => [e.tStartMs / 1000, e.segs.map(s => s.utf8).join('').replace(/\s+/g, ' ').trim()]).filter(e => e[1]);
}
const transkrip = (a, b) => subs.filter(([t]) => t >= a && t <= b).map(e => e[1]).join(' ').slice(0, 260);

// ---------- laporan ----------
console.log(`${title || dir}\nDurasi ${hms(duration)} · sinyal: chat ${msgs.length ? msgs.length.toLocaleString('id-ID') + ' pesan' : '—'} · komentar ber-timestamp ${stamps.length || '—'} · heatmap ${heatmap.length ? 'ada' : '—'} · transkrip ${subs.length ? 'ada' : '—'}\n`);
if (counts.length) {
  const cols = 72, per = Math.ceil(counts.length / cols), bar = '▁▂▃▄▅▆▇█';
  const agg = Array.from({ length: Math.ceil(counts.length / per) }, (_, i) => counts.slice(i * per, (i + 1) * per).reduce((x, y) => x + y, 0));
  const mx = Math.max(...agg);
  console.log('Chat sepanjang siaran:\n' + agg.map(v => bar[Math.min(7, Math.floor(v / mx * 7.99))]).join('') + `\n0:00:00${' '.repeat(cols - 14)}${hms(duration)}\n`);
}
pilih.forEach((m, i) => {
  const sinyal = [
    m.chat && `chat ${m.chat.chat}/${BIN}dtk (${String(m.chat.ratio).replace('.', ',')}× lebih rame; ${m.chat.kata.join(' ')})${m.chat.fokus >= 0.4 ? ' ⚠ chat kompak, cek: vote/perintah?' : ''}`,
    m.komen && `${m.komen.jumlah} komentar menunjuk ("${m.komen.top.text}")`,
    m.heat && `heatmap ${m.heat.nilai}`,
  ].filter(Boolean);
  console.log(`#${i + 1}  ${hms(m.t)}  klip ${hms(m.a)}–${hms(m.b)} (${Math.round(m.b - m.a)} dtk)`);
  for (const s of sinyal) console.log('    · ' + s);
  const tr = transkrip(m.a, m.b); if (tr) console.log('    “' + tr + '”');
});

if (url && pilih.length) {
  console.log('\nUnduh potongan (margin 15 dtk tiap sisi), jalankan dari folder project:');
  for (const m of pilih) {
    const s = Math.max(0, Math.floor(m.a - 15)), e = Math.ceil(m.b + 15);
    console.log(`yt-dlp --download-sections "*${s}-${e}" --force-keyframes-at-cuts -f "bv*[height<=1080]+ba/b" --merge-output-format mp4 -o "source/k${kode(m.a)}.mp4" "${url}"`);
  }
  console.log('\nBaris clips.txt (nama|sumber|mulai|durasi), rapikan setelah ditonton:');
  pilih.forEach((m, i) => { const s = Math.max(0, Math.floor(m.a - 15)); console.log(`${String(i + 1).padStart(2, '0')}-ganti-nama|k${kode(m.a)}|${Math.round(m.a - s)}|${Math.round(m.b - m.a)}`); });
}

writeFileSync(OUT, JSON.stringify({ title, url, duration, opsi: { TOP, SEB, SES, JARAK, BIN, WIN, MINC }, momen: pilih.map(m => ({
  mulai: Math.round(m.a), akhir: Math.round(m.b), puncak: m.t, skor: +m.skor.toFixed(2),
  chat: m.chat || null, komen: m.komen ? { jumlah: m.komen.jumlah, skor: m.komen.skor, contoh: m.komen.top.text } : null,
  heatmap: m.heat?.nilai ?? null, transkrip: transkrip(m.a, m.b),
})) }, null, 2));
console.log(`\nTersimpan: ${OUT}`);
