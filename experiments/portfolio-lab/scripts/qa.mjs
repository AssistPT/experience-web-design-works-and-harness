import { existsSync, mkdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { spawn } from 'node:child_process';
import { chromium } from 'playwright-core';

const root = resolve(import.meta.dirname, '..');
const shotDir = resolve(root, 'qa-screenshots');
mkdirSync(shotDir, { recursive: true });

const ROUTES = [
  { id: 'hub', path: '/' },
  { id: 'c1', path: '/c1-editorial-gravity/' },
  { id: 'c2', path: '/c2-tactile-memory/' },
  { id: 'c3', path: '/c3-split-reality/' },
  { id: 'c4', path: '/c4-substrata-strata/' },
  { id: 'c5', path: '/c5-live-ink-npr/' }
];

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
if (!executablePath) {
  console.error(JSON.stringify({ ok: false, error: 'No local Chrome or Edge binary found.' }));
  process.exit(1);
}

const server = spawn(process.execPath, [resolve(root, 'node_modules/vite/bin/vite.js'), 'preview', '--host', '127.0.0.1', '--port', '4191', '--strictPort'], {
  cwd: root,
  stdio: ['ignore', 'pipe', 'pipe']
});

await new Promise((res, rej) => {
  const timer = setTimeout(() => rej(new Error('Preview server timeout')), 12000);
  server.stdout.on('data', (chunk) => {
    if (String(chunk).includes('4191')) {
      clearTimeout(timer);
      res();
    }
  });
  server.on('error', rej);
});

const browser = await chromium.launch({
  executablePath,
  headless: true,
  args: [
    '--use-gl=angle',
    '--use-angle=swiftshader',
    '--enable-unsafe-swiftshader',
    '--ignore-gpu-blocklist'
  ]
});

const results = [];
let allOk = true;

try {
  for (const route of ROUTES) {
    const url = `http://127.0.0.1:4191${route.path}`;
    const entry = { id: route.id, url, desktop: {}, mobile: {}, errors: [] };

    // Desktop check
    const ctxD = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const pageD = await ctxD.newPage();
    pageD.on('pageerror', (e) => entry.errors.push(`pageerror: ${e.message}`));
    pageD.on('console', (m) => {
      if (m.type() === 'error') {
        const txt = m.text();
        if (!txt.includes('favicon')) entry.errors.push(`console.error: ${txt}`);
      }
    });

    await pageD.goto(url, { waitUntil: 'domcontentloaded' });
    await pageD.waitForTimeout(900);

    entry.desktop.overflow = await pageD.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    if (route.id !== 'hub') {
      const box = await pageD.evaluate(() => {
        const c = document.querySelector('canvas');
        if (!c) return null;
        const r = c.getBoundingClientRect();
        return { w: r.width, h: r.height };
      });
      entry.desktop.canvas = box;
      if (!box || box.w === 0 || box.h === 0) allOk = false;

      // Test motion toggle button
      await pageD.locator('.lab-hud__motion').click().catch(() => {});
      await pageD.waitForTimeout(150);
    }

    await pageD.screenshot({ path: resolve(shotDir, `${route.id}.png`) });
    await ctxD.close();

    // Mobile check
    const ctxM = await browser.newContext({ viewport: { width: 390, height: 844 } });
    const pageM = await ctxM.newPage();
    await pageM.goto(url, { waitUntil: 'domcontentloaded' });
    await pageM.waitForTimeout(500);
    entry.mobile.overflow = await pageM.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    await ctxM.close();

    if (entry.errors.length > 0 || entry.desktop.overflow || entry.mobile.overflow) allOk = false;
    results.push(entry);
  }
} finally {
  await browser.close();
  server.kill();
}

console.log(JSON.stringify({ ok: allOk, browser: executablePath, results }, null, 2));
process.exit(allOk ? 0 : 1);
