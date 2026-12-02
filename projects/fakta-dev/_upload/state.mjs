import puppeteer from 'puppeteer-core';
const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 60000 });
try {
  for (const p of await b.pages()) {
    if (!p.url().includes('studio.youtube.com')) continue;
    const s = await p.evaluate(() => ({
      url: location.href,
      dialog: !!document.querySelector('ytcp-uploads-dialog tp-yt-paper-dialog[opened]'),
      title: document.querySelector('ytcp-uploads-dialog #dialog-title')?.innerText?.trim() || null,
      status: document.querySelector('ytcp-uploads-dialog .progress-label, ytcp-video-upload-progress')?.innerText?.replace(/\s+/g,' ').trim() || null,
      sched: document.querySelector('#second-container')?.innerText?.replace(/\s+/g,' ').trim().slice(0,160) || null }));
    console.log(JSON.stringify(s, null, 1));
    await p.screenshot({ path: 'projects/fakta-dev/_upload/state.png' });
  }
} finally { b.disconnect(); }
