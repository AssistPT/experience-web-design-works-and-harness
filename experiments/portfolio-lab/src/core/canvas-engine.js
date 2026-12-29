import * as THREE from 'three';

export function createCanvasEngine({
  container,
  antialias = true,
  alpha = false,
  clearColor = 0x0a0a0c,
  toneMapping = THREE.ACESFilmicToneMapping,
  toneMappingExposure = 1.0
}) {
  let renderer = null;
  const resizeListeners = new Set();
  const motionListeners = new Set();
  let rafId = 0;
  let running = false;
  let lastTime = 0;
  let elapsed = 0;

  const mediaQuery = typeof window !== 'undefined' && window.matchMedia
    ? window.matchMedia('(prefers-reduced-motion: reduce)')
    : null;
  let reducedMotion = mediaQuery ? mediaQuery.matches : false;

  try {
    renderer = new THREE.WebGLRenderer({
      antialias,
      alpha,
      powerPreference: 'high-performance'
    });
  } catch (err) {
    const banner = document.createElement('div');
    banner.className = 'webgl-fallback';
    banner.textContent = `WebGL2 context unavailable: ${err?.message || 'unsupported GPU'}`;
    container.appendChild(banner);
    throw err;
  }

  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(window.innerWidth, window.innerHeight, false);
  renderer.setClearColor(clearColor, alpha ? 0 : 1);
  renderer.toneMapping = toneMapping;
  renderer.toneMappingExposure = toneMappingExposure;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  container.appendChild(renderer.domElement);

  const getSize = () => ({
    width: Math.max(1, window.innerWidth),
    height: Math.max(1, window.innerHeight),
    aspect: Math.max(1, window.innerWidth) / Math.max(1, window.innerHeight),
    dpr: renderer.getPixelRatio()
  });

  const handleResize = () => {
    const size = getSize();
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(size.width, size.height, false);
    for (const fn of resizeListeners) fn(size);
  };

  window.addEventListener('resize', handleResize);

  const setReducedMotion = (next) => {
    reducedMotion = Boolean(next);
    document.documentElement.dataset.reducedMotion = reducedMotion ? 'true' : 'false';
    for (const fn of motionListeners) fn(reducedMotion);
  };
  document.documentElement.dataset.reducedMotion = reducedMotion ? 'true' : 'false';

  const onMediaChange = (e) => setReducedMotion(e.matches);
  mediaQuery?.addEventListener?.('change', onMediaChange);

  const startLoop = (callback) => {
    if (running) return;
    running = true;
    lastTime = performance.now();

    const tick = (now) => {
      if (!running) return;
      rafId = requestAnimationFrame(tick);
      if (document.hidden) {
        lastTime = now;
        return;
      }
      const rawDt = (now - lastTime) * 0.001;
      lastTime = now;
      const dt = Math.min(rawDt, 0.05);
      elapsed += reducedMotion ? dt * 0.15 : dt;
      callback({ dt, elapsed, now, reducedMotion });
    };

    rafId = requestAnimationFrame(tick);
  };

  const dispose = () => {
    running = false;
    cancelAnimationFrame(rafId);
    window.removeEventListener('resize', handleResize);
    mediaQuery?.removeEventListener?.('change', onMediaChange);
    resizeListeners.clear();
    motionListeners.clear();
    renderer.dispose();
    renderer.domElement.remove();
  };

  return {
    renderer,
    getSize,
    onResize: (fn) => {
      resizeListeners.add(fn);
      return () => resizeListeners.delete(fn);
    },
    onMotionChange: (fn) => {
      motionListeners.add(fn);
      return () => motionListeners.delete(fn);
    },
    isReducedMotion: () => reducedMotion,
    setReducedMotion,
    startLoop,
    dispose
  };
}
