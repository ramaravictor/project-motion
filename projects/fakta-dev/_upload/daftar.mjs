import puppeteer from 'puppeteer-core';
const b = await puppeteer.connect({
  browserURL: 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 60000,
  targetFilter: t => t.type() === 'page' && t.url().includes('studio.youtube.com'),
});
try {
  const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com'));
  const rows = await p.evaluate(() => [...document.querySelectorAll('ytcp-video-row')].slice(0, 8)
    .map(r => r.innerText.replace(/\s+/g, ' ').trim().slice(0, 160)));
  console.log(JSON.stringify(rows, null, 1));
  await p.screenshot({ path: 'projects/fakta-dev/_upload/daftar.png' });
} finally { b.disconnect(); }
