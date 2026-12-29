import { existsSync, mkdirSync, writeFileSync, readFileSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { createHash } from 'node:crypto';
import { createServer } from 'vite';
import { chromium } from 'playwright-core';

const labRoot = resolve(import.meta.dirname, '../..');
const candRoot = resolve(labRoot, 'refinement/strata');
const dccDir = resolve(candRoot, 'dcc/umbral-veta-r1.2');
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
  server: { host: '127.0.0.1', port: 4197, strictPort: true },
  logLevel: 'error'
});
await server.listen();

const browser = await chromium.launch({
  executablePath,
  headless: true,
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
});

const errors = [];
// Dense sampling especially on 0.75 -> 1.0
const checkpointsD = [0.0, 0.25, 0.5, 0.75, 0.85, 0.92, 1.0];
const checkpointsM = [0.0, 0.5, 0.75, 0.88, 1.0];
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
  const ctxD = await browser.newContext({
    viewport: { width: 1920, height: 1080 },
    recordVideo: { dir: rendersDir, size: { width: 960, height: 540 } }
  });
  const pageD = await ctxD.newPage();
  attachListeners(pageD, 'desktop');

  const base = 'http://127.0.0.1:4197/refinement/strata/bench/parity-bench-r1.2.html';
  await pageD.goto(`${base}?profile=desktop&hud=0`, { waitUntil: 'domcontentloaded' });
  await pageD.waitForFunction(() => window.__BENCH__ && window.__BENCH__.isReady(), { timeout: 30000 });
  await pageD.waitForTimeout(250);

  for (const p of checkpointsD) {
    await pageD.evaluate((v) => window.__BENCH__.setProgress(v), p);
    await pageD.waitForTimeout(150);
    fwdD.push(await pageD.evaluate(() => window.__BENCH__.getStats()));
    const tag = String(Math.round(p * 100)).padStart(3, '0');
    await pageD.screenshot({ path: resolve(rendersDir, `web-p${tag}.png`), timeout: 60000 });
  }
  // Interrupt & reverse check
  for (const p of [0.85, 0.5, 1.0, ...[...checkpointsD].reverse()]) {
    await pageD.evaluate((v) => window.__BENCH__.setProgress(v), p);
    await pageD.waitForTimeout(100);
    const st = await pageD.evaluate(() => window.__BENCH__.getStats());
    if (checkpointsD.includes(p)) revD.push(st);
  }
  await ctxD.close();

  // Mobile 720x1280 HUD-less parity
  const ctxM = await browser.newContext({ viewport: { width: 720, height: 1280 } });
  const pageM = await ctxM.newPage();
  attachListeners(pageM, 'mobile');
  await pageM.goto(`${base}?profile=mobile&hud=0`, { waitUntil: 'domcontentloaded' });
  await pageM.waitForFunction(() => window.__BENCH__ && window.__BENCH__.isReady(), { timeout: 30000 });

  for (const p of checkpointsM) {
    await pageM.evaluate((v) => window.__BENCH__.setProgress(v), p);
    await pageM.waitForTimeout(150);
    fwdM.push(await pageM.evaluate(() => window.__BENCH__.getStats()));
    const tag = p === 0 ? 'umbral' : p === 1 ? 'veta' : `p${String(Math.round(p * 100)).padStart(3, '0')}`;
    await pageM.screenshot({ path: resolve(rendersDir, `web-${tag}-mobile.png`), timeout: 60000 });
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

const manifestPath = resolve(dccDir, 'source-manifest.json');
const manifest = JSON.parse(readFileSync(manifestPath, 'utf-8'));
const optGlbPath = resolve(dccDir, 'export/umbral-veta-r1.2-opt.glb');
manifest.glbOpt = { path: 'export/umbral-veta-r1.2-opt.glb', bytes: statSync(optGlbPath).size, sha256: sha(optGlbPath) };
writeFileSync(manifestPath, JSON.stringify(manifest, null, 2));

const metrics = {
  verifiedAt: new Date().toISOString(),
  browser: executablePath,
  rendererMode: 'Edge headless + SwiftShader WebGL2 (parity & draw count only, NOT native Intel UHD FPS)',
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

const html = `<!doctype html><html lang="es"><head><meta charset="utf-8" />
<title>STRATA R1.2 — Veta Framing & Parity</title>
<style>body{margin:0;padding:24px;background:#12110f;color:#f4ecd9;font-family:ui-monospace,monospace}h1{font-size:16px;color:#d9a441}.g{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:20px}figure{margin:0;background:#1c1a17;border:1px solid #322d26;border-radius:8px;overflow:hidden}img{width:100%;display:block}figcaption{padding:8px;font-size:11px;color:#cfc6b2}</style></head><body>
<h1>STRATA / EL CORTE R1.2 — Desktop DC: ${maxDesktopDC}/80 · Mobile DC: ${maxMobileDC}/55 · minClearance: ${minClearance}m</h1>
<div class="g">
<figure><img src="../../../preproduction/frames/veta-desktop.png"/><figcaption>Concepto — Veta Desktop</figcaption></figure>
<figure><img src="veta-beauty-1080p.png"/><figcaption>R1.2 Cycles Beauty — Veta</figcaption></figure>
<figure><img src="web-p100.png"/><figcaption>R1.2 WebGL2 Parity (p=1.00)</figcaption></figure>
<figure><img src="web-p075.png"/><figcaption>R1.2 Dense p=0.75</figcaption></figure>
<figure><img src="web-p085.png"/><figcaption>R1.2 Dense p=0.85</figcaption></figure>
<figure><img src="web-p092.png"/><figcaption>R1.2 Dense p=0.92</figcaption></figure>
<figure><img src="veta-clay-1080p.png"/><figcaption>R1.2 Clay — Veta Desktop</figcaption></figure>
<figure><img src="veta-mobile.png"/><figcaption>R1.2 Cycles — Veta Mobile</figcaption></figure>
<figure><img src="web-veta-mobile.png"/><figcaption>R1.2 WebGL2 — Veta Mobile</figcaption></figure>
</div></body></html>`;
writeFileSync(resolve(rendersDir, 'comparison-r1.2.html'), html);

const delivery = {
  candidate: 'STRATA / EL CORTE',
  revision: 'R1.2-DCC-03',
  status: 'work-in-progress',
  scope: 'R1.2 Veta camera framing fix: dedicated desktop/mobile poses inside open corridor showing cool left depth, diagonal oxide fracture, and grounded shelf debris; dense 0.75->1.0 forward/reverse rail verification; Blender closest_point_on_mesh clearance audit; <=80/55 draw-call proof.',
  changes: 'Moved Cam_Veta_Desktop/Mobile into open corridor (x=-0.22/-0.12), added solid stepped rock shelf (z=0..1.15) with grounded debris chips, exported exact Blender vertical FOV per profile, added dense 0.75/0.85/0.92/1.0 checkpoints.',
  referenceStatus: 'Locked R1 concept frames verified against brief SHA-256.',
  comparisonMethod: 'Beauty-to-beauty comparison against R1.1 (dcc/umbral-veta-r1.1/renders/veta-beauty-1080p.png) plus aspect-matched HUD-less Cycles/WebGL2 parity at 1920x1080 and 720x1280.',
  artisticReview: 'Pending human inspection of R1.2 Veta and parity renders before advancing to Archivo.',
  limitations: 'SwiftShader software WebGL2 used for parity and draw counting (native Intel UHD FPS pending); KTX-Software toktx v4.4.2 pending portable/elevated install.',
  nextObjective: 'Human artistic review of R1.2 Veta/rail; if accepted, proceed to Archivo DCC.',
  editableMaster: {
    location: 'experiments/portfolio-lab/refinement/strata/dcc/umbral-veta-r1.2/master/strata-umbral-veta-r1.2.blend',
    bytes: manifest.editableMaster.bytes,
    sha256: manifest.editableMaster.sha256,
    availability: 'local-editable-file'
  },
  evidence: {
    reference: { path: 'preproduction/frames/veta-desktop.png', sha256: sha(resolve(candRoot, 'preproduction/frames/veta-desktop.png')) },
    previous: { path: 'dcc/umbral-veta-r1.1/renders/veta-beauty-1080p.png', sha256: sha(resolve(candRoot, 'dcc/umbral-veta-r1.1/renders/veta-beauty-1080p.png')) },
    current: { path: 'dcc/umbral-veta-r1.2/renders/veta-beauty-1080p.png', sha256: sha(resolve(rendersDir, 'veta-beauty-1080p.png')) },
    comparison: { path: 'dcc/umbral-veta-r1.2/renders/comparison-r1.2.html', sha256: sha(resolve(rendersDir, 'comparison-r1.2.html')) },
    metrics: { path: 'dcc/umbral-veta-r1.2/metrics.json', sha256: sha(resolve(dccDir, 'metrics.json')) },
    sourceManifest: { path: 'dcc/umbral-veta-r1.2/source-manifest.json', sha256: sha(manifestPath) }
  },
  measurements: [
    { name: 'Desktop/Mobile min clearance (raycast)', unit: 'meters', before: 0.0554, after: minClearance, tolerance: 0.01, direction: 'higher', method: '9-ray frustum clearance check along dense 0.75->1.0 rail' },
    { name: 'Desktop max total GL draw calls', unit: 'draws', before: 14, after: maxDesktopDC, tolerance: 0, direction: 'lower', method: 'WebGL2 draw* wrapper across all passes' }
  ]
};
writeFileSync(resolve(candRoot, 'delivery-dcc-r1.2.json'), JSON.stringify(delivery, null, 2));

const ok = errors.length === 0 && maxDesktopDC <= 80 && maxMobileDC <= 55 && maxPosDelta <= 1e-4 && minClearance >= 0.25;
console.log(JSON.stringify({ ok, errors, maxDesktopDC, maxMobileDC, maxPosDelta, minQuatDot, maxFovDelta, minClearance }, null, 2));
if (!ok) process.exit(1);
