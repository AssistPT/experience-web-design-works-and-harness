import * as THREE from 'three';
import { createCanvasEngine } from '../core/canvas-engine.js';
import { createTelemetryHUD } from '../core/telemetry.js';
import { createLookdevPanel } from '../core/lookdev-panel.js';

const stage = document.getElementById('stage');
const engine = createCanvasEngine({ container: stage, clearColor: 0x060709 });
const { renderer } = engine;
const hud = createTelemetryHUD({ candidateId: 'c2', renderer, engine, theme: 'dark' });

const LAWS = [
  {
    id: 'obsidian',
    label: '01 Obsidian Fluid',
    title: 'Obsidian Fluid',
    desc: 'High-inertia volcanic glass that stores cursor strokes as lingering specular trenches.',
    baseColor: '#0c1017',
    accentA: '#38bdf8',
    accentB: '#7c3aed',
    decay: 0.985,
    displacement: 0.85,
    iridescence: 1.0,
    viscosity: 0.45
  },
  {
    id: 'mercury',
    label: '02 Iridescent Mercury',
    title: 'Iridescent Mercury',
    desc: 'Low-friction liquid metal reflecting chromatic interference ripples across every ridge.',
    baseColor: '#14171c',
    accentA: '#a5f3fc',
    accentB: '#f472b6',
    decay: 0.972,
    displacement: 1.15,
    iridescence: 1.65,
    viscosity: 0.25
  },
  {
    id: 'thermal',
    label: '03 Thermal Ceramic',
    title: 'Thermal Ceramic',
    desc: 'Matte mineral plate that heats up under interaction, radiating slow-cooling amber trails.',
    baseColor: '#17110e',
    accentA: '#ff6b35',
    accentB: '#ffd166',
    decay: 0.992,
    displacement: 0.55,
    iridescence: 0.45,
    viscosity: 0.65
  },
  {
    id: 'sand',
    label: '04 Acoustic Sand',
    title: 'Acoustic Sand',
    desc: 'High-frequency standing waves carve fine mineral contours that settle back into silence.',
    baseColor: '#151411',
    accentA: '#d6c7a1',
    accentB: '#52b788',
    decay: 0.962,
    displacement: 0.95,
    iridescence: 0.3,
    viscosity: 0.82
  }
];

const params = {
  decay: LAWS[0].decay,
  brushRadius: 0.065,
  displacement: LAWS[0].displacement,
  iridescence: LAWS[0].iridescence,
  viscosity: LAWS[0].viscosity
};
const defaults = { ...params };

// Ping-Pong FBO setup (safe fallback to UnsignedByteType for universal WebGL2 compatibility)
const FBO_SIZE = 256;
const rtOptions = {
  minFilter: THREE.LinearFilter,
  magFilter: THREE.LinearFilter,
  format: THREE.RGBAFormat,
  type: THREE.UnsignedByteType,
  depthBuffer: false,
  stencilBuffer: false
};
let rtA = new THREE.WebGLRenderTarget(FBO_SIZE, FBO_SIZE, rtOptions);
let rtB = new THREE.WebGLRenderTarget(FBO_SIZE, FBO_SIZE, rtOptions);

const simScene = new THREE.Scene();
const simCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

const simMat = new THREE.ShaderMaterial({
  uniforms: {
    tPrev: { value: null },
    uPointer: { value: new THREE.Vector2(0.5, 0.5) },
    uPrevPointer: { value: new THREE.Vector2(0.5, 0.5) },
    uBrush: { value: params.brushRadius },
    uDecay: { value: params.decay },
    uDiffusion: { value: params.viscosity },
    uStrength: { value: 0.0 },
    uTime: { value: 0.0 }
  },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = vec4(position.xy, 0.0, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    uniform sampler2D tPrev;
    uniform vec2 uPointer;
    uniform vec2 uPrevPointer;
    uniform float uBrush;
    uniform float uDecay;
    uniform float uDiffusion;
    uniform float uStrength;
    uniform float uTime;
    varying vec2 vUv;

    void main() {
      float texel = 1.0 / 256.0;
      float c = texture2D(tPrev, vUv).r;
      float n = texture2D(tPrev, vUv + vec2(0.0, texel)).r;
      float s = texture2D(tPrev, vUv - vec2(0.0, texel)).r;
      float e = texture2D(tPrev, vUv + vec2(texel, 0.0)).r;
      float w = texture2D(tPrev, vUv - vec2(texel, 0.0)).r;

      float avg = (n + s + e + w) * 0.25;
      float h = mix(c, avg, 0.22 * uDiffusion) * uDecay;

      // Capsule stroke from previous pointer to current pointer
      vec2 pa = vUv - uPrevPointer;
      vec2 ba = uPointer - uPrevPointer;
      float t = clamp(dot(pa, ba) / max(dot(ba, ba), 0.00001), 0.0, 1.0);
      float d = length(pa - ba * t);
      float stamp = smoothstep(uBrush, uBrush * 0.12, d) * uStrength;

      // Subtle living pulse so the sculpture is visually rich on first load
      vec2 autoP = vec2(0.5 + cos(uTime * 0.55) * 0.22, 0.5 + sin(uTime * 0.8) * 0.18);
      float autoStamp = smoothstep(0.055, 0.0, length(vUv - autoP)) * 0.045;

      h = clamp(h + stamp + autoStamp, 0.0, 1.0);
      gl_FragColor = vec4(h, avg, abs(e - w) * 4.0, 1.0);
    }
  `
});
simScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), simMat));

// Main Scene
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, engine.getSize().aspect, 0.1, 100);
camera.position.set(0, 2.7, 5.2);
camera.lookAt(0, 0, 0);

const heroGeo = new THREE.PlaneGeometry(7.2, 5.2, 140, 140);
heroGeo.rotateX(-Math.PI * 0.48);

const heroMat = new THREE.ShaderMaterial({
  uniforms: {
    tMemory: { value: rtA.texture },
    uTime: { value: 0 },
    uDisp: { value: params.displacement },
    uIrid: { value: params.iridescence },
    uBase: { value: new THREE.Color(LAWS[0].baseColor) },
    uAccentA: { value: new THREE.Color(LAWS[0].accentA) },
    uAccentB: { value: new THREE.Color(LAWS[0].accentB) }
  },
  vertexShader: /* glsl */ `
    uniform sampler2D tMemory;
    uniform float uTime;
    uniform float uDisp;
    varying vec2 vUv;
    varying float vH;
    varying vec3 vNormalW;
    varying vec3 vViewDir;

    void main() {
      vUv = uv;
      float texel = 1.0 / 256.0;
      float h = texture2D(tMemory, uv).r;
      float hX = texture2D(tMemory, uv + vec2(texel, 0.0)).r - texture2D(tMemory, uv - vec2(texel, 0.0)).r;
      float hZ = texture2D(tMemory, uv + vec2(0.0, texel)).r - texture2D(tMemory, uv - vec2(0.0, texel)).r;

      float wave = sin(position.x * 1.4 + uTime * 0.7) * cos(position.z * 1.6 - uTime * 0.5) * 0.08;
      vec3 pos = position;
      pos.y += h * uDisp + wave;

      vec3 n = normalize(vec3(-hX * uDisp * 18.0, 1.0, -hZ * uDisp * 18.0));
      vNormalW = normalize(normalMatrix * n);
      vec4 mvPos = modelViewMatrix * vec4(pos, 1.0);
      vViewDir = normalize(-mvPos.xyz);
      vH = h;
      gl_Position = projectionMatrix * mvPos;
    }
  `,
  fragmentShader: /* glsl */ `
    uniform vec3 uBase;
    uniform vec3 uAccentA;
    uniform vec3 uAccentB;
    uniform float uIrid;
    varying vec2 vUv;
    varying float vH;
    varying vec3 vNormalW;
    varying vec3 vViewDir;

    void main() {
      vec3 N = normalize(vNormalW);
      vec3 V = normalize(vViewDir);
      vec3 L = normalize(vec3(0.55, 0.85, 0.65));
      vec3 H = normalize(L + V);

      float ndl = max(dot(N, L), 0.0);
      float spec = pow(max(dot(N, H), 0.0), 48.0);
      float fresnel = pow(1.0 - max(dot(N, V), 0.0), 3.0);

      vec3 irid = mix(uAccentA, uAccentB, clamp(fresnel * 1.2 + vH * 0.9, 0.0, 1.0));
      vec3 col = uBase + irid * (vH * 0.85 + fresnel * 0.55 * uIrid);
      col += ndl * vec3(0.08, 0.10, 0.14);
      col += spec * mix(vec3(1.0), irid, 0.5) * 0.95;

      // Subtle vignette fade at edges
      float edge = smoothstep(0.0, 0.12, vUv.x) * smoothstep(1.0, 0.88, vUv.x) *
                   smoothstep(0.0, 0.12, vUv.y) * smoothstep(1.0, 0.88, vUv.y);
      col *= mix(0.25, 1.0, edge);

      gl_FragColor = vec4(col, 1.0);
    }
  `
});

const heroMesh = new THREE.Mesh(heroGeo, heroMat);
scene.add(heroMesh);

// Pointer raycast onto hero plane
const raycaster = new THREE.Raycaster();
const pointerNdc = new THREE.Vector2(0, 0);
const pointerUv = new THREE.Vector2(0.5, 0.5);
const prevPointerUv = new THREE.Vector2(0.5, 0.5);
let pointerActive = 0;

window.addEventListener('pointermove', (e) => {
  pointerNdc.x = (e.clientX / window.innerWidth) * 2 - 1;
  pointerNdc.y = -(e.clientY / window.innerHeight) * 2 + 1;
  raycaster.setFromCamera(pointerNdc, camera);
  const hits = raycaster.intersectObject(heroMesh);
  if (hits.length > 0 && hits[0].uv) {
    pointerUv.copy(hits[0].uv);
    pointerActive = 0.32;
  }
});

// Material law switcher
const lawsEl = document.getElementById('c2-laws');
const titleEl = document.getElementById('c2-title');
const descEl = document.getElementById('c2-desc');

function applyLaw(law) {
  titleEl.textContent = law.title;
  descEl.textContent = law.desc;
  params.decay = law.decay;
  params.displacement = law.displacement;
  params.iridescence = law.iridescence;
  params.viscosity = law.viscosity;
  heroMat.uniforms.uBase.value.set(law.baseColor);
  heroMat.uniforms.uAccentA.value.set(law.accentA);
  heroMat.uniforms.uAccentB.value.set(law.accentB);
  lawsEl.querySelectorAll('.c2-law').forEach((btn) => {
    btn.classList.toggle('is-active', btn.dataset.id === law.id);
  });
}

for (const law of LAWS) {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'c2-law';
  btn.dataset.id = law.id;
  btn.textContent = law.label;
  btn.addEventListener('click', () => applyLaw(law));
  lawsEl.appendChild(btn);
}
applyLaw(LAWS[0]);

createLookdevPanel({
  title: 'C2 Tactile Memory',
  params,
  theme: 'dark',
  bindings: [
    { key: 'decay', min: 0.92, max: 0.998, step: 0.002, label: 'Memory Decay' },
    { key: 'brushRadius', min: 0.02, max: 0.14, step: 0.005, label: 'Brush Size' },
    { key: 'displacement', min: 0.1, max: 1.8, step: 0.05, label: 'Displacement' },
    { key: 'iridescence', min: 0, max: 2.2, step: 0.05, label: 'Iridescence' },
    { key: 'viscosity', min: 0.05, max: 1.0, step: 0.05, label: 'Viscosity' }
  ],
  onReset: () => Object.assign(params, defaults)
});

engine.onResize(({ aspect }) => {
  camera.aspect = aspect;
  camera.updateProjectionMatrix();
});

engine.startLoop(({ elapsed }) => {
  // Ping-pong simulation step
  simMat.uniforms.tPrev.value = rtA.texture;
  simMat.uniforms.uPointer.value.copy(pointerUv);
  simMat.uniforms.uPrevPointer.value.copy(prevPointerUv);
  simMat.uniforms.uBrush.value = params.brushRadius;
  simMat.uniforms.uDecay.value = params.decay;
  simMat.uniforms.uDiffusion.value = params.viscosity;
  simMat.uniforms.uStrength.value = pointerActive;
  simMat.uniforms.uTime.value = elapsed;

  renderer.setRenderTarget(rtB);
  renderer.render(simScene, simCam);
  renderer.setRenderTarget(null);

  const tmp = rtA;
  rtA = rtB;
  rtB = tmp;
  prevPointerUv.copy(pointerUv);
  pointerActive *= 0.85;

  heroMat.uniforms.tMemory.value = rtA.texture;
  heroMat.uniforms.uTime.value = elapsed;
  heroMat.uniforms.uDisp.value = params.displacement;
  heroMat.uniforms.uIrid.value = params.iridescence;

  camera.position.x = Math.sin(elapsed * 0.18) * (engine.isReducedMotion() ? 0 : 0.45);
  camera.lookAt(0, 0, 0);

  renderer.render(scene, camera);
  hud.sample();
});
