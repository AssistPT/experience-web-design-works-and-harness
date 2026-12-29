import * as THREE from 'three';
import { createCanvasEngine } from '../core/canvas-engine.js';
import { createTelemetryHUD } from '../core/telemetry.js';
import { createLookdevPanel } from '../core/lookdev-panel.js';

const stage = document.getElementById('stage');
const engine = createCanvasEngine({ container: stage, clearColor: 0x1a1713, toneMappingExposure: 1.05 });
const { renderer } = engine;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const hud = createTelemetryHUD({ candidateId: 'c4', renderer, engine, theme: 'dark' });

const params = {
  sunElevation: 0.9,
  fogDensity: 0.032,
  exposure: 1.05,
  shaftIntensity: 0.55
};
const defaults = { ...params };

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2('#1d1914', params.fogDensity);

const camera = new THREE.PerspectiveCamera(46, engine.getSize().aspect, 0.1, 140);

// Lights
const sun = new THREE.DirectionalLight('#ffe4b8', 3.2);
sun.position.set(10, 18, 10);
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);
sun.shadow.camera.near = 2;
sun.shadow.camera.far = 65;
sun.shadow.camera.left = -16;
sun.shadow.camera.right = 16;
sun.shadow.camera.top = 16;
sun.shadow.camera.bottom = -16;
scene.add(sun);

const hemi = new THREE.HemisphereLight('#d9e4f5', '#2a221b', 0.55);
scene.add(hemi);

const chamberLight = new THREE.PointLight('#6bd6ff', 18, 22, 1.8);
chamberLight.position.set(0, -11, 0);
scene.add(chamberLight);

const coreLight = new THREE.PointLight('#d9a441', 26, 26, 1.6);
coreLight.position.set(0, -34, 0);
scene.add(coreLight);

function makeDiegeticPlaque(title, subtitle, bg, fg, accent) {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 256;
  const ctx = c.getContext('2d');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, c.width, c.height);
  ctx.strokeStyle = accent;
  ctx.lineWidth = 6;
  ctx.strokeRect(12, 12, c.width - 24, c.height - 24);
  ctx.fillStyle = accent;
  ctx.font = '600 22px ui-monospace, monospace';
  ctx.fillText(subtitle, 36, 72);
  ctx.fillStyle = fg;
  ctx.font = '400 54px Georgia, serif';
  ctx.fillText(title, 36, 158);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// STRATA 01: Surface (y = 0) — Warm limestone monolith slabs
const stoneMat = new THREE.MeshStandardMaterial({ color: '#c8bfb0', roughness: 0.88, metalness: 0.04 });
const floor1 = new THREE.Mesh(new THREE.BoxGeometry(22, 1.2, 22), stoneMat);
floor1.position.y = -2.2;
floor1.receiveShadow = true;
scene.add(floor1);

for (let i = 0; i < 6; i++) {
  const slab = new THREE.Mesh(new THREE.BoxGeometry(1.4, 4.8 + (i % 2) * 1.4, 3.6), stoneMat);
  const side = i % 2 === 0 ? -1 : 1;
  slab.position.set(side * (4.2 + Math.floor(i / 2) * 0.4), 0.2, -3.5 + Math.floor(i / 2) * 3.5);
  slab.castShadow = true;
  slab.receiveShadow = true;
  scene.add(slab);
}
const plaque1 = new THREE.Mesh(
  new THREE.PlaneGeometry(4.2, 2.1),
  new THREE.MeshStandardMaterial({ map: makeDiegeticPlaque('SURFACE', 'STRATUM 01 · 00m', '#bfb5a4', '#1d1914', '#9e472a'), roughness: 0.75 })
);
plaque1.position.set(0, 0.8, -3.8);
scene.add(plaque1);

// STRATA 02: Refraction Chamber (y = -11) — Translucent glass prisms
const glassMat = new THREE.MeshPhysicalMaterial({
  color: '#9ee8ff',
  roughness: 0.12,
  metalness: 0.08,
  transmission: 0.65,
  transparent: true,
  opacity: 0.78
});
const prismGroup = new THREE.Group();
prismGroup.position.y = -11;
for (let i = 0; i < 8; i++) {
  const angle = (i / 8) * Math.PI * 2;
  const prism = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 4.2, 6), glassMat);
  prism.position.set(Math.cos(angle) * 4.2, 0, Math.sin(angle) * 4.2);
  prism.rotation.z = (i % 2 === 0 ? 1 : -1) * 0.22;
  prismGroup.add(prism);
}
scene.add(prismGroup);

const plaque2 = new THREE.Mesh(
  new THREE.PlaneGeometry(4.2, 2.1),
  new THREE.MeshStandardMaterial({ map: makeDiegeticPlaque('REFRACTION', 'STRATUM 02 · 11m', '#0d1b26', '#eaf7ff', '#6bd6ff'), roughness: 0.35 })
);
plaque2.position.set(0, -10.8, -4.4);
scene.add(plaque2);

// STRATA 03: Deep Forge (y = -22) — Brutalist columns & volumetric shafts
const darkMat = new THREE.MeshStandardMaterial({ color: '#1b1a1e', roughness: 0.62, metalness: 0.45 });
for (let i = 0; i < 8; i++) {
  const angle = (i / 8) * Math.PI * 2 + 0.3;
  const col = new THREE.Mesh(new THREE.BoxGeometry(1.1, 9.5, 1.1), darkMat);
  col.position.set(Math.cos(angle) * 5.2, -22, Math.sin(angle) * 5.2);
  scene.add(col);
}
const shaftMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  side: THREE.DoubleSide,
  uniforms: { uIntensity: { value: params.shaftIntensity } },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    uniform float uIntensity;
    varying vec2 vUv;
    void main() {
      float alpha = smoothstep(0.0, 0.3, vUv.y) * smoothstep(1.0, 0.15, vUv.y);
      alpha *= smoothstep(0.0, 0.5, vUv.x) * smoothstep(1.0, 0.5, vUv.x);
      gl_FragColor = vec4(1.0, 0.72, 0.38, alpha * uIntensity * 0.28);
    }
  `
});
for (let i = 0; i < 3; i++) {
  const shaft = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 12), shaftMat);
  shaft.position.set(-2.2 + i * 2.2, -22, -2.5);
  shaft.rotation.z = -0.25 + i * 0.12;
  scene.add(shaft);
}

const plaque3 = new THREE.Mesh(
  new THREE.PlaneGeometry(4.2, 2.1),
  new THREE.MeshStandardMaterial({ map: makeDiegeticPlaque('DEEP FORGE', 'STRATUM 03 · 22m', '#171310', '#f7ede0', '#ff8a3d'), roughness: 0.5 })
);
plaque3.position.set(0, -21.8, -4.6);
scene.add(plaque3);

// STRATA 04: Core Archive (y = -34) — Radial amphitheater + floating monoliths
const ringGeo = new THREE.TorusGeometry(6.2, 0.22, 12, 64);
ringGeo.rotateX(Math.PI / 2);
const ring = new THREE.Mesh(ringGeo, new THREE.MeshStandardMaterial({ color: '#d9a441', metalness: 0.8, roughness: 0.25 }));
ring.position.y = -35.8;
scene.add(ring);

const coreMonoliths = [];
for (let i = 0; i < 6; i++) {
  const a = (i / 6) * Math.PI * 2;
  const m = new THREE.Mesh(
    new THREE.BoxGeometry(0.95, 2.4, 0.3),
    new THREE.MeshStandardMaterial({ color: '#2b2620', metalness: 0.55, roughness: 0.35 })
  );
  m.position.set(Math.cos(a) * 4.4, -33.6, Math.sin(a) * 4.4);
  m.lookAt(0, -33.6, 0);
  scene.add(m);
  coreMonoliths.push(m);
}
const plaque4 = new THREE.Mesh(
  new THREE.PlaneGeometry(4.2, 2.1),
  new THREE.MeshStandardMaterial({ map: makeDiegeticPlaque('CORE ARCHIVE', 'STRATUM 04 · 34m', '#1c1811', '#f9f1df', '#d9a441'), roughness: 0.45 })
);
plaque4.position.set(0, -33.4, -0.5);
scene.add(plaque4);

// Spline camera path
const camPath = new THREE.CatmullRomCurve3([
  new THREE.Vector3(0, 1.4, 8.2),
  new THREE.Vector3(2.4, -5.2, 6.4),
  new THREE.Vector3(-1.8, -11.0, 6.8),
  new THREE.Vector3(2.0, -17.0, 6.2),
  new THREE.Vector3(0, -22.2, 7.2),
  new THREE.Vector3(-2.2, -28.5, 6.8),
  new THREE.Vector3(0, -33.2, 7.6)
]);

const STRATA = [
  { label: '01 Surface', p: 0.0, bg: '#2c2720' },
  { label: '02 Refraction', p: 0.33, bg: '#0c1824' },
  { label: '03 Deep Forge', p: 0.67, bg: '#16110e' },
  { label: '04 Core Archive', p: 1.0, bg: '#18140d' }
];

let targetProgress = 0;
let progress = 0;

const chaptersEl = document.getElementById('c4-chapters');
const stratumEl = document.getElementById('c4-stratum');
const depthEl = document.getElementById('c4-depth');

STRATA.forEach((s, i) => {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = `c4-chap${i === 0 ? ' is-active' : ''}`;
  btn.textContent = s.label;
  btn.addEventListener('click', () => {
    targetProgress = s.p;
  });
  chaptersEl.appendChild(btn);
});

window.addEventListener('wheel', (e) => {
  targetProgress = THREE.MathUtils.clamp(targetProgress + e.deltaY * 0.00055, 0, 1);
}, { passive: true });

createLookdevPanel({
  title: 'C4 SUBSTRATA',
  params,
  theme: 'dark',
  bindings: [
    { key: 'sunElevation', min: 0.2, max: 1.4, step: 0.05, label: 'Sun Elevation' },
    { key: 'fogDensity', min: 0.005, max: 0.07, step: 0.002, label: 'Fog Density' },
    { key: 'exposure', min: 0.6, max: 1.6, step: 0.05, label: 'Exposure' },
    { key: 'shaftIntensity', min: 0, max: 1.2, step: 0.05, label: 'Light Shafts' }
  ],
  onReset: () => Object.assign(params, defaults)
});

engine.onResize(({ aspect }) => {
  camera.aspect = aspect;
  camera.updateProjectionMatrix();
});

const tmpPos = new THREE.Vector3();
const tmpColor = new THREE.Color();

engine.startLoop(({ dt, elapsed }) => {
  progress = THREE.MathUtils.lerp(progress, targetProgress, 1 - Math.exp(-dt * 5.5));
  camPath.getPointAt(progress, tmpPos);
  camera.position.copy(tmpPos);
  camera.lookAt(0, tmpPos.y - 0.6, -2.2);

  // Scroll-driven sun rotation
  const sunAngle = params.sunElevation * 0.9 + progress * 2.1;
  sun.position.set(Math.cos(sunAngle) * 14, Math.sin(sunAngle) * 18 + 6, 8);
  renderer.toneMappingExposure = params.exposure;
  scene.fog.density = params.fogDensity;
  shaftMat.uniforms.uIntensity.value = params.shaftIntensity;

  // Background tint blend across strata
  const seg = progress * (STRATA.length - 1);
  const idx = Math.min(STRATA.length - 2, Math.floor(seg));
  const localT = seg - idx;
  tmpColor.set(STRATA[idx].bg).lerp(new THREE.Color(STRATA[idx + 1].bg), localT);
  scene.background = tmpColor;
  scene.fog.color.copy(tmpColor);

  const activeIdx = Math.round(progress * (STRATA.length - 1));
  stratumEl.textContent = STRATA[activeIdx].label;
  depthEl.textContent = `DEPTH ${(progress * 34).toFixed(1)}m · SUN ${Math.round((sunAngle * 180) / Math.PI)}°`;
  chaptersEl.querySelectorAll('.c4-chap').forEach((b, i) => b.classList.toggle('is-active', i === activeIdx));

  prismGroup.rotation.y += dt * (engine.isReducedMotion() ? 0.03 : 0.16);
  coreMonoliths.forEach((m, i) => {
    m.position.y = -33.6 + Math.sin(elapsed * 0.8 + i) * (engine.isReducedMotion() ? 0 : 0.25);
  });

  renderer.render(scene, camera);
  hud.sample();
});
