#!/usr/bin/env node
// Daftar judul + status video teratas di tab Shorts dan Video YouTube Studio.
// Pakai: node projects/_shared/scripts/yt-daftar.mjs
import puppeteer from 'puppeteer-core';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const CH = 'UCj_TPq2_A3dzXlIZVkSt8KA';
const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 90000 });
try {
  const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com')) || (await b.pages())[0];
  for (const tab of ['short', 'upload']) {
    await p.goto(`https://studio.youtube.com/channel/${CH}/videos/${tab}`, { waitUntil: 'networkidle2', timeout: 60000 });
    await sleep(4000);
    const rows = await p.evaluate(() => [...document.querySelectorAll('ytcp-video-row')].slice(0, 8)
      .map(r => r.innerText.replace(/\s+/g, ' ').slice(0, 160)));
    console.log(`=== tab ${tab} (${rows.length} baris)`);
    rows.forEach(r => console.log('-', r));
  }
} finally {
  b.disconnect();
}
