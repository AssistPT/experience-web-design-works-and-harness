import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { EXRLoader } from 'three/examples/jsm/loaders/EXRLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

const params = new URLSearchParams(window.location.search);
const profile = params.get('profile') === 'mobile' ? 'mobile' : 'desktop';
const showHud = params.get('hud') !== '0';
const useShadows = params.get('shadows') !== '0';
const useLightmap = params.get('lightmap') !== '0';
const usePmrem = params.get('pmrem') !== '0';

const hudEl = document.getElementById('bench-hud');
const slider = document.getElementById('bench-slider');
const labelEl = document.getElementById('bench-label');
const statsEl = document.getElementById('bench-stats');
if (!showHud) hudEl.hidden = true;

const stage = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight, false);
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.0; // Matches Blender AgX exposure 0.0 stops (2^0 = 1.0)
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = useShadows;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
stage.appendChild(renderer.domElement);

// Wrap raw WebGL2 draw calls to count EVERY draw across shadow + main passes
const gl = renderer.getContext();
let totalGlDrawCalls = 0;
for (const fnName of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) {
  const orig = gl[fnName];
  if (typeof orig === 'function') {
    gl[fnName] = function (...args) {
      totalGlDrawCalls += 1;
      return orig.apply(this, args);
    };
  }
}

const scene = new THREE.Scene();
scene.background = new THREE.Color('#0c1012');
scene.fog = new THREE.FogExp2('#151a1d', 0.018);

const camera = new THREE.PerspectiveCamera(35, window.innerWidth / window.innerHeight, 0.05, 150);

// Calibrated 2-tone studio PMREM environment (warm 4300K / cool 7500K)
if (usePmrem) {
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  envScene.background = new THREE.Color('#13191c');
  const warmGeo = new THREE.SphereGeometry(8, 12, 8);
  const warmMat = new THREE.MeshBasicMaterial({ color: '#ffdec0', side: THREE.BackSide });
  const warmMesh = new THREE.Mesh(warmGeo, warmMat);
  warmMesh.position.set(-12, 6, 4);
  envScene.add(warmMesh);
  const envRT = pmrem.fromScene(envScene, 0.04);
  scene.environment = envRT.texture;
  scene.environmentIntensity = 0.55;
  pmrem.dispose();
  warmGeo.dispose();
  warmMat.dispose();
}

// Warm grazing directional key light (~4300K) matching Cycles
const sun = new THREE.DirectionalLight('#ffdec0', 3.6);
sun.position.set(-6.2, 8.8, 1.8);
sun.castShadow = useShadows;
if (useShadows) {
  sun.shadow.mapSize.set(1024, 1024);
  sun.shadow.camera.near = 1.0;
  sun.shadow.camera.far = 36.0;
  sun.shadow.camera.left = -9.0;
  sun.shadow.camera.right = 9.0;
  sun.shadow.camera.top = 9.0;
  sun.shadow.camera.bottom = -9.0;
  // Eliminates plinth striping/shadow acne while preserving contact
  sun.shadow.bias = -0.0005;
  sun.shadow.normalBias = 0.045;
}
scene.add(sun);

const bounce = new THREE.PointLight('#adc9db', 42, 24, 1.5);
bounce.position.set(-0.5, 5.2, -9.5);
scene.add(bounce);

const hemi = new THREE.HemisphereLight('#b9cdd6', '#3a3022', 0.45);
scene.add(hemi);

let posCurve = null;
let targetCurve = null;
let controlPoints = [];
let sceneMeshes = [];
let currentP = 0;
let loaded = false;
const raycaster = new THREE.Raycaster();

function lerpFov(p) {
  if (!controlPoints.length) return 35;
  const n = controlPoints.length - 1;
  const f = p * n;
  const i = Math.min(n - 1, Math.floor(f));
  return THREE.MathUtils.lerp(controlPoints[i].fov, controlPoints[i + 1].fov, f - i);
}

function measureMinClearance() {
  if (!sceneMeshes.length) return null;
  let minD = 999;
  const dirs = [
    new THREE.Vector2(0, 0),
    new THREE.Vector2(-0.5, 0),
    new THREE.Vector2(0.5, 0),
    new THREE.Vector2(0, 0.5),
    new THREE.Vector2(0, -0.5)
  ];
  for (const ndc of dirs) {
    raycaster.setFromCamera(ndc, camera);
    const hits = raycaster.intersectObjects(sceneMeshes, false);
    if (hits.length > 0 && hits[0].distance < minD) minD = hits[0].distance;
  }
  return minD < 999 ? Number(minD.toFixed(4)) : null;
}

function applyProgress(p) {
  currentP = THREE.MathUtils.clamp(Number(p) || 0, 0, 1);
  if (slider) slider.value = String(currentP);
  if (!posCurve || !targetCurve) return;

  camera.position.copy(posCurve.getPoint(currentP));
  camera.fov = lerpFov(currentP);
  camera.updateProjectionMatrix();
  camera.lookAt(targetCurve.getPoint(currentP));

  totalGlDrawCalls = 0;
  renderer.render(scene, camera);

  if (showHud) {
    const stageName = currentP < 0.25 ? 'Umbral' : currentP < 0.75 ? 'Canto' : 'Veta';
    labelEl.textContent = `p=${currentP.toFixed(2)} · ${stageName} (${profile})`;
    statsEl.textContent = `${totalGlDrawCalls} total GL DC · ${(renderer.info.render.triangles / 1000).toFixed(1)}k △`;
  }
}

slider?.addEventListener('input', (e) => applyProgress(e.target.value));
window.addEventListener('wheel', (e) => applyProgress(currentP + e.deltaY * 0.0007), { passive: true });
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight, false);
  applyProgress(currentP);
});

async function init() {
  const railRes = await fetch('../dcc/umbral-veta-r1.1/export/camera-rail.json');
  const rail = await railRes.json();
  controlPoints = rail[profile] || rail.desktop;
  posCurve = new THREE.CatmullRomCurve3(controlPoints.map((c) => new THREE.Vector3(...c.pos)), false, 'centripetal');
  targetCurve = new THREE.CatmullRomCurve3(controlPoints.map((c) => new THREE.Vector3(...c.target)), false, 'centripetal');

  let heroLightmap = null;
  if (useLightmap) {
    try {
      const exrLoader = new EXRLoader();
      heroLightmap = await exrLoader.loadAsync('../dcc/umbral-veta-r1.1/maps/hero_lightmap_indirect.exr');
      heroLightmap.flipY = false;
      heroLightmap.channel = 1; // TEXCOORD_1
      heroLightmap.colorSpace = THREE.LinearSRGBColorSpace;
    } catch (e) {
      console.warn('Lightmap EXR load failed:', e?.message);
    }
  }

  const loader = new GLTFLoader();
  loader.setMeshoptDecoder(MeshoptDecoder);
  const gltf = await loader.loadAsync('../dcc/umbral-veta-r1.1/export/umbral-veta-r1.1-opt.glb');
  gltf.scene.traverse((obj) => {
    if (obj.isMesh) {
      obj.castShadow = useShadows;
      obj.receiveShadow = useShadows;
      sceneMeshes.push(obj);
      if (heroLightmap && obj.name.includes('Hero_Limestone_Veta') && obj.geometry.attributes.uv1) {
        obj.material.lightMap = heroLightmap;
        obj.material.lightMapIntensity = 0.85;
        obj.material.needsUpdate = true;
      }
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
    profile,
    p: currentP,
    cameraPos: camera.position.toArray().map((n) => Number(n.toFixed(5))),
    cameraQuat: camera.quaternion.toArray().map((n) => Number(n.toFixed(6))),
    fov: Number(camera.fov.toFixed(3)),
    totalGlDrawCalls,
    triangles: renderer.info.render.triangles,
    meshCount: sceneMeshes.length,
    minClearanceMeters: measureMinClearance()
  })
};

init().catch((err) => {
  if (statsEl) statsEl.textContent = `ERR: ${err.message}`;
  console.error(err);
});
