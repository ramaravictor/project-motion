import puppeteer from 'puppeteer-core';
const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 60000 });
try {
  const pages = await b.pages();
  for (const p of pages) console.log('tab:', p.url().slice(0, 120));
  const p = pages.find(x => x.url().includes('studio.youtube.com'));
  if (p) {
    const info = await p.evaluate(() => ({
      dialog: !!document.querySelector('ytcp-uploads-dialog tp-yt-paper-dialog[opened]') || !!document.querySelector('ytcp-uploads-dialog #dialog:not([hidden])'),
      title: (document.querySelector('ytcp-uploads-dialog #dialog-title') || {}).innerText || null,
      status: (document.querySelector('ytcp-uploads-dialog .progress-label, ytcp-video-upload-progress') || {}).innerText || null,
      date: (document.querySelector('#datepicker-trigger') || {}).innerText || null,
    }));
    console.log(JSON.stringify(info));
    await p.screenshot({ path: 'projects/fakta-dev/_upload/kondisi.png' });
  }
} finally { b.disconnect(); }
