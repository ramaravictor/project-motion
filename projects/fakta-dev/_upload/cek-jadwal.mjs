import puppeteer from 'puppeteer-core';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 90000 });
try {
  const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com')) || (await b.pages())[0];
  await p.goto('https://studio.youtube.com/channel/UCj_TPq2_A3dzXlIZVkSt8KA/videos/short', { waitUntil: 'networkidle2', timeout: 60000 });
  await sleep(4000);
  const href = await p.evaluate(() => {
    const row = [...document.querySelectorAll('ytcp-video-row')].find(r => r.innerText.includes('Internet kamu ternyata bukan dari satelit'));
    const a = row && row.querySelector('a[href*="/video/"]');
    return a ? a.href.replace(/\/video\/([^/]+).*/, '/video/$1/edit') : null;
  });
  console.log('edit:', href);
  if (href) {
    await p.goto(href, { waitUntil: 'networkidle2', timeout: 60000 });
    await sleep(4000);
    const trig = await p.$('ytcp-video-metadata-visibility');
    const box = trig && await trig.boundingBox();
    if (box) { await p.mouse.click(box.x + box.width / 2, box.y + box.height / 2); await sleep(2500); }
    const info = await p.evaluate(() => {
      const q = s => document.querySelector(s);
      const ins = [...document.querySelectorAll('input')].filter(e => e.getBoundingClientRect().width > 0).map(e => e.value).filter(Boolean);
      return { date: q('#datepicker-trigger') ? q('#datepicker-trigger').innerText.trim() : null, inputs: ins };
    });
    console.log(JSON.stringify(info));
  }
} finally {
  await b.close();
  console.log('Chrome upload ditutup');
}
