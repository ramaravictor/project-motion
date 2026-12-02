#!/usr/bin/env node
// Ekspor klip pendek tanpa suara dari HTML ber-window.seekTo → MP4 1080x1920 30fps.
// Dipakai untuk style option ANIMASI di Tahap 1 (bukan render final; render final tetap render.mjs).
//
// Pakai:  node projects/_shared/scripts/clip.mjs <file.html> <out.mp4> [--seconds N]
//   Durasi diambil dari window.OPENER.DURATION bila --seconds tidak diberikan.

import puppeteer from 'puppeteer-core';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdirSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const args = process.argv.slice(2);
const [html, out] = args.filter(a => !a.startsWith('--') && !/^\d+(\.\d+)?$/.test(a));
if (!html || !out) { console.error('Pakai: node clip.mjs <file.html> <out.mp4> [--seconds N]'); process.exit(1); }
const si = args.indexOf('--seconds');
mkdirSync(dirname(resolve(out)), { recursive: true });

const browser = await puppeteer.launch({
  executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: 'new', args: ['--allow-file-access-from-files'],
  handleSIGINT: false, handleSIGTERM: false, handleSIGHUP: false,
});
try {
  const page = await browser.newPage();
  page.on('pageerror', e => console.error('[halaman] ' + e.message));
  await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  await page.goto(pathToFileURL(resolve(html)).href + '?render=1', { waitUntil: 'networkidle0' });
  await page.waitForFunction(() => window.OPENER && window.OPENER.ready, { timeout: 30000 });
  await page.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))); });
  const D = si > -1 ? +args[si + 1] : await page.evaluate(() => window.OPENER.DURATION);
  const total = Math.round(D * 30);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-i', '-',
    '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', resolve(out)], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f < total; f++) {
    await page.evaluate(t => window.seekTo(t), f / 30);
    const buf = await page.screenshot({ type: 'png', clip: { x: 0, y: 0, width: 1080, height: 1920 } });
    if (!ff.stdin.write(buf)) await once(ff.stdin, 'drain');
  }
  ff.stdin.end();
  await once(ff, 'close');
  console.log(`Tersimpan: ${resolve(out)} (${D}s, ${total} frame)`);
} finally {
  await browser.close();
}
