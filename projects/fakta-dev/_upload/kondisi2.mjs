import puppeteer from 'puppeteer-core';
const sleep = ms => new Promise(r => setTimeout(r, ms));
// sambung hanya ke tab Studio (iframe feedback-pa membuat Network.enable timeout)
const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 60000,
  targetFilter: t => t.type() === 'page' && t.url().includes('studio.youtube.com') });
try {
  const p = (await b.pages())[0];
  if (!p) { console.log('tab Studio tidak ketemu'); process.exit(0); }
  await sleep(1500);
  const rows = await p.evaluate(() => [...document.querySelectorAll('ytcp-video-row')].slice(0, 6)
    .map(r => r.innerText.replace(/\s+/g, ' ').trim().slice(0, 140)));
  console.log(JSON.stringify(rows, null, 1));
  await p.screenshot({ path: 'projects/fakta-dev/_upload/konten.png' });
} finally { b.disconnect(); }
