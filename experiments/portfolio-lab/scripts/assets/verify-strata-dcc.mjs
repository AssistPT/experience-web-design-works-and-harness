import { existsSync, mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { createHash } from 'node:crypto';
import { createServer } from 'vite';
import { chromium } from 'playwright-core';

const labRoot = resolve(import.meta.dirname, '../..');
const dccDir = resolve(labRoot, 'refinement/strata/dcc/umbral-veta-r1');
const rendersDir = resolve(dccDir, 'renders');
mkdirSync(rendersDir, { recursive: true });

function sha256(filePath) {
  return createHash('sha256').update(readFileSync(filePath)).digest('hex');
}

function findBrowser() {
  const candidates = [
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe'
  ];
  return candidates.find((p) => existsSync(p)) || null;
}

const executablePath = findBrowser();
if (!executablePath) throw new Error('No local Chrome/Edge binary found.');

const server = await createServer({
  root: labRoot,
  server: { host: '127.0.0.1', port: 4195, strictPort: true },
  logLevel: 'error'
});
await server.listen();

const browser = await chromium.launch({
  executablePath,
  headless: true,
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
});

const errors = [];
const checkpoints = [0.0, 0.25, 0.5, 0.75, 1.0];
const forwardStats = [];
const reverseStats = [];

try {
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`console.error: ${m.text()}`);
  });

  await page.goto('http://127.0.0.1:4195/refinement/strata/bench/parity-bench.html', { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => window.__BENCH__ && window.__BENCH__.isReady(), { timeout: 20000 });
  await page.waitForTimeout(300);

  for (const p of checkpoints) {
    await page.evaluate((val) => window.__BENCH__.setProgress(val), p);
    await page.waitForTimeout(180);
    const st = await page.evaluate(() => window.__BENCH__.getStats());
    forwardStats.push(st);
    const tag = String(Math.round(p * 100)).padStart(3, '0');
    await page.screenshot({ path: resolve(rendersDir, `web-p${tag}.png`) });
  }

  for (const p of [...checkpoints].reverse()) {
    await page.evaluate((val) => window.__BENCH__.setProgress(val), p);
    await page.waitForTimeout(120);
    const st = await page.evaluate(() => window.__BENCH__.getStats());
    reverseStats.push(st);
  }
  await ctx.close();

  // Mobile parity captures
  const ctxM = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const pageM = await ctxM.newPage();
  await pageM.goto('http://127.0.0.1:4195/refinement/strata/bench/parity-bench.html', { waitUntil: 'domcontentloaded' });
  await pageM.waitForFunction(() => window.__BENCH__ && window.__BENCH__.isReady(), { timeout: 20000 });
  await pageM.evaluate(() => window.__BENCH__.setProgress(0));
  await pageM.waitForTimeout(180);
  await pageM.screenshot({ path: resolve(rendersDir, 'web-umbral-mobile.png') });
  await pageM.evaluate(() => window.__BENCH__.setProgress(1));
  await pageM.waitForTimeout(180);
  await pageM.screenshot({ path: resolve(rendersDir, 'web-veta-mobile.png') });
  await ctxM.close();
} finally {
  await browser.close();
  await server.close();
}

// Compute max forward/reverse camera delta
let maxPoseDelta = 0;
for (const fwd of forwardStats) {
  const rev = reverseStats.find((r) => Math.abs(r.p - fwd.p) < 1e-4);
  if (rev) {
    for (let i = 0; i < 3; i++) {
      maxPoseDelta = Math.max(maxPoseDelta, Math.abs(fwd.cameraPos[i] - rev.cameraPos[i]));
    }
  }
}

const rawGlbPath = resolve(dccDir, 'export/umbral-veta-raw.glb');
const optGlbPath = resolve(dccDir, 'export/umbral-veta-opt.glb');
const rawBytes = readFileSync(rawGlbPath).length;
const optBytes = readFileSync(optGlbPath).length;

const metrics = {
  verifiedAt: new Date().toISOString(),
  browser: executablePath,
  rendererMode: 'Edge headless + SwiftShader WebGL2 (software parity only, NOT Intel UHD FPS)',
  errors,
  glbRawBytes: rawBytes,
  glbOptBytes: optBytes,
  glbReductionPct: Number((((rawBytes - optBytes) / rawBytes) * 100).toFixed(2)),
  forwardStats,
  reverseStats,
  maxForwardReversePoseDelta: Number(maxPoseDelta.toFixed(6))
};

writeFileSync(resolve(dccDir, 'metrics.json'), JSON.stringify(metrics, null, 2), 'utf-8');

// Side-by-side HTML comparison sheet
const comparisonHtml = `<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8" />
<title>STRATA R1 — Comparativa Umbral → Veta (DCC-FIRST)</title>
<style>
  body { margin: 0; padding: 24px; background: #12110f; color: #f4ecd9; font-family: ui-monospace, monospace; }
  h1 { font-size: 18px; margin: 0 0 18px; color: #d9a441; }
  .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 24px; }
  figure { margin: 0; background: #1c1a17; border: 1px solid #322d26; border-radius: 8px; overflow: hidden; }
  img { width: 100%; display: block; }
  figcaption { padding: 8px 10px; font-size: 11px; color: #cfc6b2; }
</style>
</head>
<body>
  <h1>STRATA / EL CORTE R1 — Umbral & Veta (Concepto vs Blender Cycles vs WebGL2 Parity)</h1>
  <div class="grid">
    <figure><img src="../../../preproduction/frames/umbral-desktop.png" /><figcaption>Concepto Aprobado — Umbral</figcaption></figure>
    <figure><img src="umbral-beauty-1080p.png" /><figcaption>Blender 4.5.13 Cycles Beauty (1080p)</figcaption></figure>
    <figure><img src="web-p000.png" /><figcaption>Browser WebGL2 Parity (p=0.00)</figcaption></figure>
    <figure><img src="umbral-clay-1080p.png" /><figcaption>Blender Clay (1080p)</figcaption></figure>
    <figure><img src="umbral-wire-1080p.png" /><figcaption>Blender Wireframe (1080p)</figcaption></figure>
    <figure><img src="web-p050.png" /><figcaption>Browser Canto Occlusion (p=0.50)</figcaption></figure>
    <figure><img src="../../../preproduction/frames/veta-desktop.png" /><figcaption>Concepto Aprobado — Veta</figcaption></figure>
    <figure><img src="veta-beauty-1080p.png" /><figcaption>Blender 4.5.13 Cycles Beauty — Veta</figcaption></figure>
    <figure><img src="web-p100.png" /><figcaption>Browser WebGL2 Parity (p=1.00)</figcaption></figure>
  </div>
</body>
</html>`;
writeFileSync(resolve(rendersDir, 'comparison-r1.html'), comparisonHtml, 'utf-8');

console.log(JSON.stringify({ ok: errors.length === 0, errors, maxPoseDelta, rawBytes, optBytes }, null, 2));
if (errors.length > 0) process.exit(1);
