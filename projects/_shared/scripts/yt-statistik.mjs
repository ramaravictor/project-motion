#!/usr/bin/env node
// Tarik statistik semua video di tab Shorts YouTube Studio (hanya baca).
// Pakai: node projects/_shared/scripts/yt-statistik.mjs [out.json]
import puppeteer from 'puppeteer-core';
import { writeFileSync } from 'node:fs';
const out = process.argv[2] || '/tmp/yt-statistik.json';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const CH = 'UCj_TPq2_A3dzXlIZVkSt8KA';
const b = await puppeteer.connect({ browserURL: process.env.YT_BROWSER_URL || 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 90000 });
try {
  const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com')) || (await b.pages())[0];
  const all = new Map();
  for (const tab of ['short', 'upload']) {
    await p.goto(`https://studio.youtube.com/channel/${CH}/videos/${tab}`, { waitUntil: 'networkidle2', timeout: 60000 });
    await sleep(4000);
    // naikkan jumlah baris per halaman bila ada pilihan
    for (let page = 0; page < 10; page++) {
      for (let i = 0; i < 8; i++) { await p.evaluate(() => { const s = document.querySelector('ytcp-video-section-content, #video-list, body'); (document.scrollingElement || s).scrollBy(0, 4000); document.querySelectorAll('*').forEach(e => { if (e.scrollHeight > e.clientHeight + 200 && getComputedStyle(e).overflowY.match(/auto|scroll/)) e.scrollTop = e.scrollHeight; }); }); await sleep(700); }
      const rows = await p.evaluate(tab => [...document.querySelectorAll('ytcp-video-row')].map(r => {
        const a = r.querySelector('a[href*="/video/"]');
        const id = a ? (a.href.match(/\/video\/([^/]+)/) || [])[1] : null;
        const cell = sel => (r.querySelector(sel)?.innerText || '').replace(/\s+/g, ' ').trim();
        return { id, tab,
          judul: cell('#video-title'),
          visibilitas: cell('.tablecell-visibility'),
          tanggal: cell('.tablecell-date'),
          views: cell('.tablecell-views'),
          komentar: cell('.tablecell-comments'),
          like: cell('.tablecell-likes'),
          mentah: r.innerText.replace(/\s+/g, ' ').slice(0, 260) };
      }), tab);
      rows.forEach(r => r.id && !all.has(r.id) && all.set(r.id, r));
      const next = await p.$('#navigate-after:not([disabled])');
      if (!next) break;
      const dis = await next.evaluate(e => e.getAttribute('aria-disabled') === 'true' || e.hasAttribute('disabled'));
      if (dis) break;
      await next.click(); await sleep(3500);
    }
    console.log(`tab ${tab}: total ${all.size} video sejauh ini`);
  }
  writeFileSync(out, JSON.stringify([...all.values()], null, 1));
  console.log('tersimpan:', out);
} finally {
  b.disconnect();
}
