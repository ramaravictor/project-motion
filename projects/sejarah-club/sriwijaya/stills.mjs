// Potret akhir scene (t1 - 0.5) dengan menunggu Promise seekTo (frame Blender tergambar).
//   node projects/sejarah-club/sriwijaya/stills.mjs <out-dir> [s02,s03,..] [--guides]
import puppeteer from 'puppeteer-core';
import { pathToFileURL } from 'node:url';
import { join, dirname } from 'node:path';
import { mkdirSync } from 'node:fs';
const HERE = dirname(new URL(import.meta.url).pathname);
const out = process.argv[2] || '/tmp/sfc-stills';
const want = process.argv[3] && !process.argv[3].startsWith('--') ? new Set(process.argv[3].split(',')) : null;
const guides = process.argv.includes('--guides');
mkdirSync(out, { recursive: true });
const br = await puppeteer.launch({ executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: 'new', args: ['--allow-file-access-from-files'] });
const page = await br.newPage();
await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('console:', m.text()); });
await page.goto(pathToFileURL(join(HERE, 'index.html')).href + '?render=1', { waitUntil: 'networkidle0' });
await page.waitForFunction(() => window.OPENER && window.OPENER.ready, { timeout: 60000 });
if (guides) await page.evaluate(() => document.getElementById('stage').classList.add('show-guides'));
const SC = await page.evaluate(() => window.OPENER.SCENES.map(s => [s.id, s.t0, s.t1]));
for (const [id, t0, t1] of SC) {
  if (want && !want.has(id)) continue;
  await page.evaluate(t => window.seekTo(t), t1 - 0.5);
  await page.screenshot({ path: join(out, id + '.png') });
  console.log(id, (t1 - 0.5).toFixed(2));
}
await br.close();
