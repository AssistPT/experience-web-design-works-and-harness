import { CANDIDATES } from './portfolio-data.js';

export function createTelemetryHUD({ candidateId, renderer, engine, theme = 'dark' }) {
  const hud = document.createElement('nav');
  hud.className = `lab-hud theme-${theme}`;
  hud.setAttribute('aria-label', 'Lab navigation and telemetry');

  const hubLink = document.createElement('a');
  hubLink.href = '../';
  hubLink.textContent = '← Hub';
  hud.appendChild(hubLink);

  const sep1 = document.createElement('span');
  sep1.className = 'lab-hud__sep';
  hud.appendChild(sep1);

  const switcher = document.createElement('div');
  switcher.className = 'lab-hud__switcher';
  for (const c of CANDIDATES) {
    const a = document.createElement('a');
    a.href = `../${c.href.replace('./', '')}`;
    a.textContent = c.code;
    a.title = `${c.name} — ${c.innovation}`;
    if (c.id === candidateId) {
      a.classList.add('is-active');
      a.setAttribute('aria-current', 'page');
    }
    switcher.appendChild(a);
  }
  hud.appendChild(switcher);

  const sep2 = document.createElement('span');
  sep2.className = 'lab-hud__sep';
  hud.appendChild(sep2);

  const motionBtn = document.createElement('button');
  motionBtn.type = 'button';
  motionBtn.className = 'lab-hud__motion';
  const syncMotionLabel = (isReduced) => {
    motionBtn.textContent = `Motion: ${isReduced ? 'Reduced' : 'Full'}`;
    motionBtn.setAttribute('aria-pressed', isReduced ? 'true' : 'false');
  };
  syncMotionLabel(engine.isReducedMotion());
  motionBtn.addEventListener('click', () => {
    engine.setReducedMotion(!engine.isReducedMotion());
  });
  engine.onMotionChange(syncMotionLabel);
  hud.appendChild(motionBtn);

  const metrics = document.createElement('span');
  metrics.className = 'lab-hud__metrics';
  metrics.textContent = '-- FPS · -- DC';
  hud.appendChild(metrics);

  document.body.appendChild(hud);

  let frames = 0;
  let lastSample = performance.now();

  const sample = () => {
    frames += 1;
    const now = performance.now();
    const delta = now - lastSample;
    if (delta >= 320) {
      const fps = Math.round((frames * 1000) / delta);
      const ms = (delta / Math.max(1, frames)).toFixed(1);
      const info = renderer.info.render;
      const tris = info.triangles >= 1000 ? `${(info.triangles / 1000).toFixed(1)}k` : `${info.triangles}`;
      metrics.textContent = `${fps} FPS · ${ms}ms · ${info.calls} DC · ${tris} △`;
      frames = 0;
      lastSample = now;
    }
  };

  return {
    hud,
    sample,
    dispose: () => hud.remove()
  };
}
