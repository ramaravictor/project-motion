#!/usr/bin/env node
// Baca data channel dari YouTube Studio (hanya membaca), simpan ke /tmp/yt-analisa/, lalu tutup Chrome profil upload.
//   YT_BROWSER_URL='http://[::1]:9222' node projects/_shared/scripts/yt-analisa.mjs [--keep]
import puppeteer from 'puppeteer-core';
import { mkdirSync, writeFileSync } from 'node:fs';
const CH = 'UCj_TPq2_A3dzXlIZVkSt8KA', OUT = '/tmp/yt-analisa';
const keep = process.argv.includes('--keep');
const sleep = ms => new Promise(r => setTimeout(r, ms));
mkdirSync(OUT, { recursive: true });
const b = await puppeteer.connect({ browserURL: process.env.YT_BROWSER_URL || 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 90000 });
try {
  const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com')) || (await b.pages())[0];
  if (/accounts\.google\.com/.test(p.url())) { console.log('BELUM LOGIN'); process.exit(0); }
  // 1. daftar Shorts (semua halaman)
  await p.goto(`https://studio.youtube.com/channel/${CH}/videos/short`, { waitUntil: 'networkidle2', timeout: 60000 });
  await sleep(4000);
  const rows = [];
  for (let pg = 0; pg < 10; pg++) {
    const r = await p.evaluate(() => [...document.querySelectorAll('ytcp-video-row')].map(row => {
      const t = s => (row.querySelector(s)?.innerText || '').replace(/\s+/g, ' ').trim();
      return { judul: t('#video-title'), durasi: t('.thumbnail-duration, #overlay-time-status-renderer, ytcp-video-thumbnail-with-info .label'),
        vis: t('.tablecell-visibility'), tanggal: t('.tablecell-date'), views: t('.tablecell-views'), komentar: t('.tablecell-comments'),
        suka: t('.tablecell-likes'), semua: row.innerText.replace(/\s+/g, ' ').trim().slice(0, 400) };
    }));
    rows.push(...r);
    const next = await p.$('#navigate-after:not([disabled])');
    if (!next) break;
    await next.click(); await sleep(3500);
  }
  writeFileSync(`${OUT}/shorts.json`, JSON.stringify(rows, null, 1));
  console.log('shorts:', rows.length);
  // 2. Insight: ringkasan, konten, penonton (28 hari)
  for (const tab of ['tab-overview', 'tab-content', 'tab-reach_viewers', 'tab-build_audience']) {
    await p.goto(`https://studio.youtube.com/channel/${CH}/analytics/${tab}/period-default`, { waitUntil: 'networkidle2', timeout: 60000 });
    await sleep(6000);
    const txt = await p.evaluate(() => document.querySelector('#main, ytcp-app, body').innerText);
    writeFileSync(`${OUT}/${tab}.txt`, txt);
    await p.screenshot({ path: `${OUT}/${tab}.png` });
    console.log(tab, txt.length, 'karakter');
  }
} finally {
  if (!keep) { await b.close(); console.log('Chrome profil upload ditutup'); } else b.disconnect();
}
