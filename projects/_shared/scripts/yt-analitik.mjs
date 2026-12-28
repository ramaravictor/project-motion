#!/usr/bin/env node
// Tarik metrik utama (sejak dipublikasikan) tiap Short publik dari halaman Analytics YouTube Studio. Hanya baca.
// Pakai: node projects/_shared/scripts/yt-analitik.mjs [in.json dari yt-statistik.mjs] [out.json]
import puppeteer from 'puppeteer-core';
import { readFileSync, writeFileSync } from 'node:fs';
const [inp = '/tmp/yt-statistik.json', out = '/tmp/yt-analitik.json'] = process.argv.slice(2);
const vids = JSON.parse(readFileSync(inp, 'utf-8')).filter(v => v.tab === 'short' && /Publik/.test(v.visibilitas));
const sleep = ms => new Promise(r => setTimeout(r, ms));
const num = s => s == null ? null : parseFloat(s.replace(/\./g, '').replace(',', '.')) * (/rb/.test(s) ? 1000 : 1);
const b = await puppeteer.connect({ browserURL: process.env.YT_BROWSER_URL || 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 90000 });
const res = [];
try {
  const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com')) || (await b.pages())[0];
  for (const v of vids) {
    let t = '';
    for (let tryN = 0; tryN < 2 && !/Tetap menonton/.test(t); tryN++) {
      await p.goto(`https://studio.youtube.com/video/${v.id}/analytics/tab-overview/period-lifetime`, { waitUntil: 'networkidle2', timeout: 60000 });
      await sleep(5000 + tryN * 4000);
      t = await p.evaluate(() => document.body.innerText);
    }
    const m = re => (t.match(re) || [])[1] ?? null;
    const r = {
      id: v.id, judul: v.judul, tanggal: v.tanggal.replace(/ Dipublikasikan/, ''),
      durasi: m(/Konten channel\n+(\d+\.\d\d)\n/),
      views: num(m(/Penayangan\n+([\d.,]+(?: rb)?)\n/)),
      jamTonton: num(m(/Waktu tonton \(jam\)\n+([\d.,]+(?: rb)?)\n/)),
      subs: m(/Subscriber\n+([+−-]?[\d.,]+)\n/),
      tetap: num(m(/([\d,]+)%\nTetap menonton/)),
      suka: num(m(/Suka\n+Sejak dipublikasikan\n+([\d.,]+(?: rb)?)\n/)),
      baru: num(m(/Penonton baru\n+([\d,]+)%/)),
      komentar: v.komentar,
    };
    if (r.durasi) { const [mm, ss] = r.durasi.split('.').map(Number); r.detik = mm * 60 + ss; }
    if (r.views && r.jamTonton != null) r.avgDetik = +(r.jamTonton * 3600 / r.views).toFixed(1);
    if (r.avgDetik && r.detik) r.avgPersen = Math.round(r.avgDetik / r.detik * 100);
    res.push(r);
    console.log([r.id, r.judul.slice(0, 45), r.durasi, 'V', r.views, 'tetap', r.tetap, 'avg', r.avgDetik, r.avgPersen + '%', 'suka', r.suka, 'subs', r.subs].join(' | '));
  }
} finally {
  writeFileSync(out, JSON.stringify(res, null, 1)); console.log('tersimpan:', out);
  b.disconnect();
}
