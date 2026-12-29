import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

const stage = document.getElementById('stage');
const slider = document.getElementById('bench-slider');
const labelEl = document.getElementById('bench-label');
const statsEl = document.getElementById('bench-stats');

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight, false);
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
stage.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color('#0c1012');
scene.fog = new THREE.FogExp2('#151a1d', 0.022);

const camera = new THREE.PerspectiveCamera(35, window.innerWidth / window.innerHeight, 0.05, 150);

// Warm grazing key light (~4300K) + cool courtyard bounce (~7500K)
const sun = new THREE.DirectionalLight('#ffdec0', 3.4);
sun.position.set(-6.0, 9.0, 2.5);
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 40;
sun.shadow.camera.left = -10;
sun.shadow.camera.right = 10;
sun.shadow.camera.top = 10;
sun.shadow.camera.bottom = -10;
scene.add(sun);

const bounce = new THREE.PointLight('#adc9db', 38, 22, 1.5);
bounce.position.set(0.2, 5.2, -9.2);
scene.add(bounce);

const hemi = new THREE.HemisphereLight('#b9cdd6', '#3a3022', 0.65);
scene.add(hemi);

let posCurve = null;
let targetCurve = null;
let controlPoints = [];
let currentP = 0;
let loaded = false;

function lerpFov(p) {
  if (!controlPoints.length) return 35;
  const n = controlPoints.length - 1;
  const f = p * n;
  const i = Math.min(n - 1, Math.floor(f));
  const t = f - i;
  return THREE.MathUtils.lerp(controlPoints[i].fov, controlPoints[i + 1].fov, t);
}

function applyProgress(p) {
  currentP = THREE.MathUtils.clamp(Number(p) || 0, 0, 1);
  slider.value = String(currentP);
  if (!posCurve || !targetCurve) return;
  const pos = posCurve.getPoint(currentP);
  const tgt = targetCurve.getPoint(currentP);
  camera.position.copy(pos);
  camera.fov = lerpFov(currentP);
  camera.updateProjectionMatrix();
  camera.lookAt(tgt);
  renderer.render(scene, camera);

  const info = renderer.info.render;
  const stageName = currentP < 0.25 ? 'Umbral' : currentP < 0.75 ? 'Transition' : 'Veta';
  labelEl.textContent = `p=${currentP.toFixed(2)} · ${stageName}`;
  statsEl.textContent = `${info.calls} DC · ${(info.triangles / 1000).toFixed(1)}k △`;
}

slider.addEventListener('input', (e) => applyProgress(e.target.value));
window.addEventListener('wheel', (e) => applyProgress(currentP + e.deltaY * 0.0007), { passive: true });
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight, false);
  applyProgress(currentP);
});

async function init() {
  const railRes = await fetch('../dcc/umbral-veta-r1/export/camera-rail.json');
  const rail = await railRes.json();
  controlPoints = rail.controlPoints;
  posCurve = new THREE.CatmullRomCurve3(controlPoints.map((c) => new THREE.Vector3(...c.pos)), false, 'centripetal');
  targetCurve = new THREE.CatmullRomCurve3(controlPoints.map((c) => new THREE.Vector3(...c.target)), false, 'centripetal');

  const loader = new GLTFLoader();
  loader.setMeshoptDecoder(MeshoptDecoder);
  const gltf = await loader.loadAsync('../dcc/umbral-veta-r1/export/umbral-veta-opt.glb');
  gltf.scene.traverse((obj) => {
    if (obj.isMesh) {
      obj.castShadow = true;
      obj.receiveShadow = true;
    }
  });
  scene.add(gltf.scene);
  loaded = true;
  applyProgress(0);
}

window.__BENCH__ = {
  isReady: () => loaded,
  setProgress: (p) => applyProgress(p),
  getStats: () => ({
    p: currentP,
    cameraPos: camera.position.toArray().map((n) => Number(n.toFixed(5))),
    fov: Number(camera.fov.toFixed(3)),
    calls: renderer.info.render.calls,
    triangles: renderer.info.render.triangles
  })
};

init().catch((err) => {
  statsEl.textContent = `ERR: ${err.message}`;
  console.error(err);
});
