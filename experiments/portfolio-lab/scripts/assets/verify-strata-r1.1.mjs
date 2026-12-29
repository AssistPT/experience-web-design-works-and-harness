import { existsSync, mkdirSync, writeFileSync, readFileSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { createHash } from 'node:crypto';
import { createServer } from 'vite';
import { chromium } from 'playwright-core';

const labRoot = resolve(import.meta.dirname, '../..');
const candRoot = resolve(labRoot, 'refinement/strata');
const dccDir = resolve(candRoot, 'dcc/umbral-veta-r1.1');
const rendersDir = resolve(dccDir, 'renders');
mkdirSync(rendersDir, { recursive: true });

const sha = (p) => createHash('sha256').update(readFileSync(p)).digest('hex');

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
  server: { host: '127.0.0.1', port: 4196, strictPort: true },
  logLevel: 'error'
});
await server.listen();

const browser = await chromium.launch({
  executablePath,
  headless: true,
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
});

const errors = [];
const checkpointsD = [0.0, 0.25, 0.4, 0.5, 0.6, 0.75, 1.0];
const checkpointsM = [0.0, 0.5, 1.0];
const fwdD = [], revD = [], fwdM = [], revM = [];

function attachListeners(page, label) {
  page.on('pageerror', (e) => errors.push(`[${label}] pageerror: ${e.message}`));
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`[${label}] console.error: ${m.text()}`);
  });
  page.on('response', (res) => {
    if (res.status() >= 400) errors.push(`[${label}] HTTP ${res.status()} ${res.url()}`);
  });
}

try {
  // Desktop 1920x1080 HUD-less parity + reversible check + video recording
  const ctxD = await browser.newContext({
    viewport: { width: 1920, height: 1080 },
    recordVideo: { dir: rendersDir, size: { width: 960, height: 540 } }
  });
  const pageD = await ctxD.newPage();
  attachListeners(pageD, 'desktop');

  const base = 'http://127.0.0.1:4196/refinement/strata/bench/parity-bench-r1.1.html';
  await pageD.goto(`${base}?profile=desktop&hud=0`, { waitUntil: 'domcontentloaded' });
  await pageD.waitForFunction(() => window.__BENCH__ && window.__BENCH__.isReady(), { timeout: 25000 });
  await pageD.waitForTimeout(250);

  for (const p of checkpointsD) {
    await pageD.evaluate((v) => window.__BENCH__.setProgress(v), p);
    await pageD.waitForTimeout(160);
    fwdD.push(await pageD.evaluate(() => window.__BENCH__.getStats()));
    const tag = String(Math.round(p * 100)).padStart(3, '0');
    await pageD.screenshot({ path: resolve(rendersDir, `web-p${tag}.png`) });
  }
  // Interrupt & reverse sequence
  for (const p of [0.65, 0.2, 1.0, ...[...checkpointsD].reverse()]) {
    await pageD.evaluate((v) => window.__BENCH__.setProgress(v), p);
    await pageD.waitForTimeout(100);
    const st = await pageD.evaluate(() => window.__BENCH__.getStats());
    if (checkpointsD.includes(p)) revD.push(st);
  }

  // A/B Shadows
  await pageD.screenshot({ path: resolve(rendersDir, 'web-ab-shadows-on.png'), timeout: 60000 });
  await pageD.goto(`${base}?profile=desktop&hud=0&shadows=0`, { waitUntil: 'domcontentloaded' });
  await pageD.waitForFunction(() => window.__BENCH__ && window.__BENCH__.isReady(), { timeout: 30000 });
  await pageD.screenshot({ path: resolve(rendersDir, 'web-ab-shadows-off.png'), timeout: 60000 });

  // A/B Lightmap
  await pageD.goto(`${base}?profile=desktop&hud=0&lightmap=0`, { waitUntil: 'domcontentloaded' });
  await pageD.waitForFunction(() => window.__BENCH__ && window.__BENCH__.isReady(), { timeout: 30000 });
  await pageD.screenshot({ path: resolve(rendersDir, 'web-ab-lightmap-off.png'), timeout: 60000 });

  await ctxD.close();

  // Mobile 720x1280 HUD-less parity
  const ctxM = await browser.newContext({ viewport: { width: 720, height: 1280 } });
  const pageM = await ctxM.newPage();
  attachListeners(pageM, 'mobile');
  await pageM.goto(`${base}?profile=mobile&hud=0`, { waitUntil: 'domcontentloaded' });
  await pageM.waitForFunction(() => window.__BENCH__ && window.__BENCH__.isReady(), { timeout: 25000 });

  for (const p of checkpointsM) {
    await pageM.evaluate((v) => window.__BENCH__.setProgress(v), p);
    await pageM.waitForTimeout(150);
    fwdM.push(await pageM.evaluate(() => window.__BENCH__.getStats()));
    const tag = p === 0 ? 'umbral' : p === 1 ? 'veta' : 'mid';
    await pageM.screenshot({ path: resolve(rendersDir, `web-${tag}-mobile.png`) });
  }
  for (const p of [...checkpointsM].reverse()) {
    await pageM.evaluate((v) => window.__BENCH__.setProgress(v), p);
    await pageM.waitForTimeout(100);
    revM.push(await pageM.evaluate(() => window.__BENCH__.getStats()));
  }
  await ctxM.close();
} finally {
  await browser.close();
  await server.close();
}

// Reversibility & budget checks
let maxPosDelta = 0, minQuatDot = 1, maxFovDelta = 0, minClearance = 999;
let maxDesktopDC = 0, maxMobileDC = 0;

for (const f of fwdD) {
  maxDesktopDC = Math.max(maxDesktopDC, f.totalGlDrawCalls);
  if (f.minClearanceMeters !== null) minClearance = Math.min(minClearance, f.minClearanceMeters);
  const r = [...revD].reverse().find((x) => Math.abs(x.p - f.p) < 1e-4);
  if (r) {
    for (let i = 0; i < 3; i++) maxPosDelta = Math.max(maxPosDelta, Math.abs(f.cameraPos[i] - r.cameraPos[i]));
    const dot = Math.abs(f.cameraQuat.reduce((s, v, i) => s + v * r.cameraQuat[i], 0));
    minQuatDot = Math.min(minQuatDot, dot);
    maxFovDelta = Math.max(maxFovDelta, Math.abs(f.fov - r.fov));
  }
}
for (const f of fwdM) {
  maxMobileDC = Math.max(maxMobileDC, f.totalGlDrawCalls);
  if (f.minClearanceMeters !== null) minClearance = Math.min(minClearance, f.minClearanceMeters);
}

// Update source-manifest.json with opt GLB & relative hashes
const manifestPath = resolve(dccDir, 'source-manifest.json');
const manifest = JSON.parse(readFileSync(manifestPath, 'utf-8'));
const optGlbPath = resolve(dccDir, 'export/umbral-veta-r1.1-opt.glb');
manifest.glbOpt = { path: 'export/umbral-veta-r1.1-opt.glb', bytes: statSync(optGlbPath).size, sha256: sha(optGlbPath) };
writeFileSync(manifestPath, JSON.stringify(manifest, null, 2));

const metrics = {
  verifiedAt: new Date().toISOString(),
  browser: executablePath,
  rendererMode: 'Edge headless + SwiftShader WebGL2 (parity & draw count only, NOT Intel UHD FPS)',
  errors,
  maxDesktopTotalDrawCalls: maxDesktopDC,
  maxMobileTotalDrawCalls: maxMobileDC,
  budgetPass: { desktopDC80: maxDesktopDC <= 80, mobileDC55: maxMobileDC <= 55 },
  maxPosDelta: Number(maxPosDelta.toFixed(6)),
  minQuatDot: Number(minQuatDot.toFixed(6)),
  maxFovDelta: Number(maxFovDelta.toFixed(4)),
  minClearanceMeters: minClearance < 999 ? minClearance : null,
  glbRawBytes: manifest.glbRaw.bytes,
  glbOptBytes: manifest.glbOpt.bytes,
  forwardDesktop: fwdD,
  forwardMobile: fwdM
};
writeFileSync(resolve(dccDir, 'metrics.json'), JSON.stringify(metrics, null, 2));

// Comparison HTML
const html = `<!doctype html><html lang="es"><head><meta charset="utf-8" />
<title>STRATA R1.1 — Comparativa Concepto vs R1 vs R1.1 Cycles vs WebGL2</title>
<style>body{margin:0;padding:24px;background:#12110f;color:#f4ecd9;font-family:ui-monospace,monospace}h1{font-size:16px;color:#d9a441}.g{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:20px}figure{margin:0;background:#1c1a17;border:1px solid #322d26;border-radius:8px;overflow:hidden}img{width:100%;display:block}figcaption{padding:8px;font-size:11px;color:#cfc6b2}</style></head><body>
<h1>STRATA / EL CORTE R1.1 — Desktop DC max: ${maxDesktopDC}/80 · Mobile DC max: ${maxMobileDC}/55</h1>
<div class="g">
<figure><img src="../../../preproduction/frames/umbral-desktop.png"/><figcaption>Concepto — Umbral</figcaption></figure>
<figure><img src="umbral-beauty-1080p.png"/><figcaption>R1.1 Cycles Beauty (1080p)</figcaption></figure>
<figure><img src="web-p000.png"/><figcaption>R1.1 WebGL2 Parity (p=0.00)</figcaption></figure>
<figure><img src="../../../preproduction/frames/veta-desktop.png"/><figcaption>Concepto — Veta</figcaption></figure>
<figure><img src="veta-beauty-1080p.png"/><figcaption>R1.1 Cycles Beauty — Veta</figcaption></figure>
<figure><img src="web-p100.png"/><figcaption>R1.1 WebGL2 Parity (p=1.00)</figcaption></figure>
<figure><img src="web-ab-shadows-on.png"/><figcaption>A/B Shadows ON (bias fix)</figcaption></figure>
<figure><img src="web-ab-shadows-off.png"/><figcaption>A/B Shadows OFF</figcaption></figure>
<figure><img src="web-ab-lightmap-off.png"/><figcaption>A/B Lightmap OFF</figcaption></figure>
</div></body></html>`;
writeFileSync(resolve(rendersDir, 'comparison-r1.1.html'), html);

// Delivery manifest comparing R1 -> R1.1 (beauty vs beauty!)
const delivery = {
  candidate: 'STRATA / EL CORTE',
  revision: 'R1.1-DCC-02',
  status: 'work-in-progress',
  scope: 'R1.1 correction: recomposed Umbral (single opening, no center column) and Veta (pulled back with cool left depth, oxide fracture, ledge debris), merged meshes for <=80/55 total GL draw calls, 1K PBR + indirect-only EXR lightmap on TEXCOORD_1, tangents exported, desktop/mobile rail verified.',
  changes: 'Removed splitting jamb column, merged 30 floor slabs into 2 and 18 debris chips into 1, enabled smooth shading + OIDN denoising, set AgX exposure=0.0 stops, exported tangents, wired EXR lightmap to TEXCOORD_1 + PMREM studio env in parity-bench-r1.1.js, added real WebGL2 draw call counter across all passes.',
  referenceStatus: 'Locked R1 concept frames verified against brief SHA-256.',
  comparisonMethod: 'Beauty-to-beauty comparison against R1-DCC-01 (dcc/umbral-veta-r1/renders/umbral-beauty-1080p.png) plus aspect-matched HUD-less Cycles/WebGL2 parity at 1920x1080 and 720x1280.',
  artisticReview: 'Pending human inspection of R1.1 renders before advancing to Archivo.',
  limitations: 'SwiftShader software WebGL2 used for parity/draw counting (not Intel UHD real FPS); KTX-Software toktx v4.4.2 remains pending portable/elevated install (PNG + Meshopt used).',
  nextObjective: 'Human artistic review of R1.1 Umbral/Veta/rail; if accepted, proceed to Archivo DCC.',
  editableMaster: {
    location: 'experiments/portfolio-lab/refinement/strata/dcc/umbral-veta-r1.1/master/strata-umbral-veta-r1.1.blend',
    bytes: manifest.editableMaster.bytes,
    sha256: manifest.editableMaster.sha256,
    availability: 'local-editable-file'
  },
  evidence: {
    reference: { path: 'preproduction/frames/umbral-desktop.png', sha256: sha(resolve(candRoot, 'preproduction/frames/umbral-desktop.png')) },
    previous: { path: 'dcc/umbral-veta-r1/renders/umbral-beauty-1080p.png', sha256: sha(resolve(candRoot, 'dcc/umbral-veta-r1/renders/umbral-beauty-1080p.png')) },
    current: { path: 'dcc/umbral-veta-r1.1/renders/umbral-beauty-1080p.png', sha256: sha(resolve(rendersDir, 'umbral-beauty-1080p.png')) },
    comparison: { path: 'dcc/umbral-veta-r1.1/renders/comparison-r1.1.html', sha256: sha(resolve(rendersDir, 'comparison-r1.1.html')) },
    metrics: { path: 'dcc/umbral-veta-r1.1/metrics.json', sha256: sha(resolve(dccDir, 'metrics.json')) },
    sourceManifest: { path: 'dcc/umbral-veta-r1.1/source-manifest.json', sha256: sha(manifestPath) }
  },
  measurements: [
    { name: 'Desktop max total GL draw calls (all passes)', unit: 'draws', before: 99, after: maxDesktopDC, tolerance: 0, direction: 'lower', method: 'WebGL2 draw* wrapper across shadow + main passes' },
    { name: 'Mobile max total GL draw calls (all passes)', unit: 'draws', before: 87, after: maxMobileDC, tolerance: 0, direction: 'lower', method: 'WebGL2 draw* wrapper across shadow + main passes' }
  ]
};
writeFileSync(resolve(candRoot, 'delivery-dcc-r1.1.json'), JSON.stringify(delivery, null, 2));

const ok = errors.length === 0 && maxDesktopDC <= 80 && maxMobileDC <= 55 && maxPosDelta <= 1e-4;
console.log(JSON.stringify({ ok, errors, maxDesktopDC, maxMobileDC, maxPosDelta, minQuatDot, maxFovDelta, minClearance }, null, 2));
if (!ok) process.exit(1);
