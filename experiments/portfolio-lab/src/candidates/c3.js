import * as THREE from 'three';
import { PROJECTS } from '../core/portfolio-data.js';
import { createCanvasEngine } from '../core/canvas-engine.js';
import { createTelemetryHUD } from '../core/telemetry.js';
import { createLookdevPanel } from '../core/lookdev-panel.js';
import { createProceduralAudio } from './c3-audio.js';

const stage = document.getElementById('stage');
const engine = createCanvasEngine({ container: stage, clearColor: 0x0a0a0c });
const { renderer } = engine;
const hud = createTelemetryHUD({ candidateId: 'c3', renderer, engine, theme: 'dark' });
const audio = createProceduralAudio();

const params = {
  mode: 'curtain',
  lensRadius: 0.22,
  spinSpeed: 0.55,
  seamWidth: 0.004
};
const defaults = { ...params };

const size = engine.getSize();
const makeRT = () => new THREE.WebGLRenderTarget(
  Math.max(1, Math.floor(size.width * size.dpr)),
  Math.max(1, Math.floor(size.height * size.dpr)),
  { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, format: THREE.RGBAFormat }
);
let rtBeauty = makeRT();
let rtXray = makeRT();

const camera = new THREE.PerspectiveCamera(42, size.aspect, 0.1, 100);
camera.position.set(0, 0.4, 5.4);

const sceneBeauty = new THREE.Scene();
sceneBeauty.background = new THREE.Color('#141418');
const keyLight = new THREE.DirectionalLight('#ffffff', 2.8);
keyLight.position.set(4, 5, 5);
sceneBeauty.add(keyLight);
const rimLight = new THREE.DirectionalLight('#ff5b36', 2.2);
rimLight.position.set(-4, -2, -3);
sceneBeauty.add(rimLight);
sceneBeauty.add(new THREE.AmbientLight('#8da2c0', 0.45));

const sceneXray = new THREE.Scene();
sceneXray.background = new THREE.Color('#06090f');
const grid = new THREE.GridHelper(12, 24, '#ff3b1f', '#1e2c42');
grid.position.y = -1.75;
sceneXray.add(grid);

const beautyGroup = new THREE.Group();
const xrayGroup = new THREE.Group();
sceneBeauty.add(beautyGroup);
sceneXray.add(xrayGroup);

function buildGeometry(index) {
  switch (index % 6) {
    case 0: return new THREE.TorusKnotGeometry(1.05, 0.32, 128, 20);
    case 1: return new THREE.IcosahedronGeometry(1.35, 1);
    case 2: return new THREE.TorusGeometry(1.15, 0.36, 28, 64);
    case 3: return new THREE.OctahedronGeometry(1.4, 1);
    case 4: return new THREE.DodecahedronGeometry(1.35, 0);
    default: return new THREE.ConeGeometry(1.25, 2.3, 6);
  }
}

let currentMeshB = null;
let currentMeshX = null;
let currentPts = null;
let currentBox = null;

function setProject(idx) {
  const p = PROJECTS[idx];
  if (currentMeshB) {
    beautyGroup.remove(currentMeshB);
    currentMeshB.geometry.dispose();
    currentMeshB.material.dispose();
  }
  if (currentMeshX) {
    xrayGroup.remove(currentMeshX);
    currentMeshX.geometry.dispose();
    currentMeshX.material.dispose();
  }
  if (currentPts) {
    xrayGroup.remove(currentPts);
    currentPts.geometry.dispose();
    currentPts.material.dispose();
  }
  if (currentBox) xrayGroup.remove(currentBox);

  const geo = buildGeometry(idx);
  const matB = new THREE.MeshStandardMaterial({
    color: p.palette.accent,
    metalness: 0.65,
    roughness: 0.22
  });
  currentMeshB = new THREE.Mesh(geo, matB);
  beautyGroup.add(currentMeshB);

  const matX = new THREE.MeshBasicMaterial({
    color: '#6bd6ff',
    wireframe: true,
    transparent: true,
    opacity: 0.75
  });
  currentMeshX = new THREE.Mesh(geo, matX);
  xrayGroup.add(currentMeshX);

  const matP = new THREE.PointsMaterial({ color: '#ff3b1f', size: 0.045 });
  currentPts = new THREE.Points(geo, matP);
  xrayGroup.add(currentPts);

  geo.computeBoundingBox();
  currentBox = new THREE.Box3Helper(geo.boundingBox, '#ff3b1f');
  xrayGroup.add(currentBox);

  document.getElementById('c3-title').textContent = p.title;
  document.getElementById('c3-role').textContent = p.role;
  document.getElementById('c3-metrics').textContent = p.metrics;
  document.getElementById('c3-arch').textContent = p.architecture;

  projectsEl.querySelectorAll('.c3-proj-btn').forEach((btn, i) => {
    btn.classList.toggle('is-active', i === idx);
  });
  audio.click(420 + idx * 75);
}

// Composite pass
const compScene = new THREE.Scene();
const compCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const compMat = new THREE.ShaderMaterial({
  uniforms: {
    tBeauty: { value: rtBeauty.texture },
    tXray: { value: rtXray.texture },
    uPointer: { value: new THREE.Vector2(0.5, 0.5) },
    uAspect: { value: size.aspect },
    uMode: { value: 0 }, // 0 = curtain, 1 = lens
    uRadius: { value: params.lensRadius },
    uSeam: { value: params.seamWidth }
  },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = vec4(position.xy, 0.0, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    uniform sampler2D tBeauty;
    uniform sampler2D tXray;
    uniform vec2 uPointer;
    uniform float uAspect;
    uniform float uMode;
    uniform float uRadius;
    uniform float uSeam;
    varying vec2 vUv;

    void main() {
      vec3 beauty = texture2D(tBeauty, vUv).rgb;
      vec3 xray = texture2D(tXray, vUv).rgb;

      float mask = 0.0;
      float seam = 0.0;
      if (uMode < 0.5) {
        mask = step(uPointer.x, vUv.x);
        seam = smoothstep(uSeam, 0.0, abs(vUv.x - uPointer.x));
      } else {
        vec2 d = vec2((vUv.x - uPointer.x) * uAspect, vUv.y - uPointer.y);
        float dist = length(d);
        mask = smoothstep(uRadius, uRadius - 0.01, dist);
        seam = smoothstep(uSeam * 1.6, 0.0, abs(dist - uRadius));
      }

      vec3 col = mix(beauty, xray, mask);
      col = mix(col, vec3(1.0, 0.23, 0.12), seam);
      gl_FragColor = vec4(col, 1.0);
    }
  `
});
compScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), compMat));

// UI wiring
const projectsEl = document.getElementById('c3-projects');
PROJECTS.forEach((p, idx) => {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'c3-proj-btn';
  btn.textContent = p.index;
  btn.title = p.title;
  btn.addEventListener('click', () => setProject(idx));
  projectsEl.appendChild(btn);
});
setProject(0);

const modeBtn = document.getElementById('c3-mode');
modeBtn.addEventListener('click', () => {
  params.mode = params.mode === 'curtain' ? 'lens' : 'curtain';
  modeBtn.textContent = `Mode: ${params.mode === 'curtain' ? 'Curtain' : 'Lens'}`;
  audio.click(620);
});

const audioBtn = document.getElementById('c3-audio');
audioBtn.addEventListener('click', async () => {
  const on = await audio.setEnabled(!audio.isEnabled());
  audioBtn.textContent = `AUDIO: ${on ? 'ON' : 'OFF'}`;
  audioBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
});

const pointerTarget = new THREE.Vector2(0.5, 0.5);
const pointerCur = new THREE.Vector2(0.5, 0.5);
let scrollVel = 0;

window.addEventListener('pointermove', (e) => {
  pointerTarget.x = e.clientX / window.innerWidth;
  pointerTarget.y = 1 - e.clientY / window.innerHeight;
});
window.addEventListener('wheel', (e) => {
  scrollVel = Math.min(Math.abs(e.deltaY) * 0.01, 2.5);
  pointerTarget.x = THREE.MathUtils.clamp(pointerTarget.x + e.deltaY * 0.0008, 0.08, 0.92);
}, { passive: true });

createLookdevPanel({
  title: 'C3 Split-Reality',
  params,
  theme: 'dark',
  bindings: [
    { key: 'mode', options: { Curtain: 'curtain', Lens: 'lens' }, label: 'Portal Mode' },
    { key: 'lensRadius', min: 0.1, max: 0.45, step: 0.01, label: 'Lens Radius' },
    { key: 'spinSpeed', min: 0, max: 1.8, step: 0.05, label: 'Spin Speed' },
    { key: 'seamWidth', min: 0.001, max: 0.015, step: 0.001, label: 'Seam Width' }
  ],
  onReset: () => Object.assign(params, defaults)
});

engine.onResize((s) => {
  camera.aspect = s.aspect;
  camera.updateProjectionMatrix();
  compMat.uniforms.uAspect.value = s.aspect;
  const w = Math.max(1, Math.floor(s.width * s.dpr));
  const h = Math.max(1, Math.floor(s.height * s.dpr));
  rtBeauty.setSize(w, h);
  rtXray.setSize(w, h);
});

engine.startLoop(({ dt, elapsed }) => {
  pointerCur.lerp(pointerTarget, 1 - Math.exp(-dt * 12));
  const speed = params.spinSpeed * (engine.isReducedMotion() ? 0.15 : 1) + scrollVel * 0.35;
  scrollVel *= Math.exp(-dt * 4);

  beautyGroup.rotation.y += dt * speed;
  beautyGroup.rotation.x = Math.sin(elapsed * 0.35) * 0.28;
  xrayGroup.rotation.copy(beautyGroup.rotation);

  audio.modulate(scrollVel, pointerCur.x);

  renderer.setRenderTarget(rtBeauty);
  renderer.render(sceneBeauty, camera);
  renderer.setRenderTarget(rtXray);
  renderer.render(sceneXray, camera);
  renderer.setRenderTarget(null);

  compMat.uniforms.uPointer.value.copy(pointerCur);
  compMat.uniforms.uMode.value = params.mode === 'curtain' ? 0 : 1;
  compMat.uniforms.uRadius.value = params.lensRadius;
  compMat.uniforms.uSeam.value = params.seamWidth;
  renderer.render(compScene, compCam);
  hud.sample();
});
