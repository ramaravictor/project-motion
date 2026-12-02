#!/usr/bin/env node
// Overlay teks hook (PNG transparan 1080x1920) untuk 3 detik pertama tiap Short, dari hooks.txt.
// Pakai (dari folder project): node scripts/hook-overlays.mjs
import puppeteer from 'puppeteer-core';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const lines = readFileSync('hooks.txt', 'utf8').split('\n').map(l => l.trim()).filter(l => l && !l.startsWith('#'));
const tag = (lines.find(l => l.startsWith('tag|')) || 'tag|').slice(4);
const HOOKS = lines.filter(l => !l.startsWith('tag|')).map(l => l.split('|')).map(([name, , , text]) => [name, text]);

const page = text => `<!doctype html><html lang="id"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=JetBrains+Mono:wght@800&display=swap" rel="stylesheet">
<style>*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;background:transparent;overflow:hidden}
.wrap{position:absolute;left:80px;width:870px;top:600px;display:flex;flex-direction:column;align-items:center;gap:18px}
.tag{font:800 30px 'JetBrains Mono';color:#141619;background:#FFD23F;padding:8px 18px;border-radius:10px;letter-spacing:.04em}
.h{font:400 92px/1.04 Anton,sans-serif;color:#fff;text-align:center;text-transform:uppercase;
  background:rgba(14,14,16,.88);padding:22px 30px;border-radius:24px;box-shadow:0 18px 40px rgba(0,0,0,.5)}
.h b{font-weight:400;color:#FFD23F}
</style></head><body><div class="wrap">${tag ? `<div class="tag">${tag}</div>` : ''}<div class="h">${text}</div></div></body></html>`;

mkdirSync('work/hook', { recursive: true });
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: 'new',
});
try {
  const p = await browser.newPage();
  await p.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  for (const [id, text] of HOOKS) {
    const f = resolve(`work/hook/${id}.html`);
    writeFileSync(f, page(text));
    await p.goto(pathToFileURL(f).href, { waitUntil: 'load', timeout: 90000 });
    await p.evaluate(async () => {
      await document.fonts.ready;
      const h = document.querySelector('.h'); let s = 92;
      while (h.scrollWidth > 870 && s > 50) { s -= 2; h.style.fontSize = s + 'px'; }
    });
    await p.screenshot({ path: resolve(`work/hook/${id}.png`), omitBackground: true, clip: { x: 0, y: 0, width: 1080, height: 1920 } });
  }
  console.log('Hook overlay: ' + HOOKS.length);
} finally { await browser.close(); }
