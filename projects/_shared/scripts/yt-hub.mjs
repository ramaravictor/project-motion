#!/usr/bin/env node
// Baca halaman hub Analytics YouTube Studio (Penonton + Riset), simpan teks + screenshot. Hanya membaca.
//   node projects/_shared/scripts/yt-hub.mjs [out-dir]   (default /tmp/yt-hub)
//   node projects/_shared/scripts/yt-hub.mjs [out-dir] --riset "topik 1" "topik 2"   (cari topik di tab Riset)
// Chrome profil ~/.chrome-yt-upload harus sudah terbuka di port 9222. Skrip ini hanya disconnect, tidak menutup Chrome.
import puppeteer from 'puppeteer-core';
import { mkdirSync, writeFileSync } from 'node:fs';
const CH = 'UCj_TPq2_A3dzXlIZVkSt8KA';
const args = process.argv.slice(2);
const ri = args.indexOf('--riset');
const TOPIK = ri >= 0 ? args.slice(ri + 1) : [];
const OUT = (ri === 0 ? null : args[0]) || '/tmp/yt-hub';
const HUBS = TOPIK.length ? [] : ['hub_audience', 'hub_research'];
const sleep = ms => new Promise(r => setTimeout(r, ms));
mkdirSync(OUT, { recursive: true });
const b = await puppeteer.connect({ browserURL: process.env.YT_BROWSER_URL || 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 90000 });
try {
  const pages = await b.pages();
  const p = pages.find(x => x.url().includes('studio.youtube.com')) || pages[0];
  await p.setViewport({ width: 1440, height: 2400 });
  for (const hub of HUBS) {
    await p.goto(`https://studio.youtube.com/channel/${CH}/analytics/${hub}`, { waitUntil: 'networkidle2', timeout: 60000 });
    if (/accounts\.google\.com/.test(p.url())) { console.log('BELUM LOGIN'); break; }
    await sleep(7000);
    // gulir supaya kartu yang dimuat malas ikut tampil
    for (let i = 0; i < 6; i++) {
      await p.evaluate(() => document.querySelectorAll('*').forEach(e => {
        if (e.scrollHeight > e.clientHeight + 200 && /auto|scroll/.test(getComputedStyle(e).overflowY)) e.scrollTop += 1500;
      }));
      await sleep(1200);
    }
    const txt = await p.evaluate(() => (document.querySelector('#main, ytcp-app') || document.body).innerText);
    writeFileSync(`${OUT}/${hub}.txt`, txt);
    await p.screenshot({ path: `${OUT}/${hub}.png`, fullPage: true });
    console.log(hub, p.url(), txt.length, 'karakter');
  }
  for (const [i, topik] of TOPIK.entries()) {
    await p.goto(`https://studio.youtube.com/channel/${CH}/analytics/hub_research`, { waitUntil: 'networkidle2', timeout: 60000 });
    await sleep(5000);
    // cari input yang terlihat (termasuk di dalam shadow DOM), fokuskan, lalu ketik lewat keyboard
    const found = await p.evaluate(() => {
      const walk = (root, acc) => { root.querySelectorAll('*').forEach(e => { if (e.tagName === 'INPUT') acc.push(e); if (e.shadowRoot) walk(e.shadowRoot, acc); }); return acc; };
      const vis = walk(document, []).filter(e => { const r = e.getBoundingClientRect(); return r.width > 80 && r.height > 10 && !e.disabled; });
      const el = vis.find(e => /telusuri|topik|search/i.test((e.placeholder || '') + (e.getAttribute('aria-label') || ''))) || vis[0];
      if (!el) return false;
      el.focus(); el.value = ''; return true;
    });
    if (!found) { console.log('kolom cari tidak ditemukan'); break; }
    await p.keyboard.type(topik, { delay: 40 });
    await p.keyboard.press('Enter');
    await sleep(9000);
    const txt = await p.evaluate(() => (document.querySelector('#main, ytcp-app') || document.body).innerText);
    const slug = `riset-${i + 1}`;
    writeFileSync(`${OUT}/${slug}.txt`, `TOPIK: ${topik}\n\n${txt}`);
    await p.screenshot({ path: `${OUT}/${slug}.png`, fullPage: true });
    console.log(slug, topik, txt.length, 'karakter');
  }
} finally {
  b.disconnect();
}
