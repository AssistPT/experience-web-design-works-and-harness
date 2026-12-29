import * as THREE from 'three';
import { PROJECTS } from '../core/portfolio-data.js';
import { createCanvasEngine } from '../core/canvas-engine.js';
import { createTelemetryHUD } from '../core/telemetry.js';
import { createLookdevPanel } from '../core/lookdev-panel.js';

const stage = document.getElementById('stage');
const engine = createCanvasEngine({ container: stage, clearColor: 0xf6f3ec });
const { renderer } = engine;
const hud = createTelemetryHUD({ candidateId: 'c5', renderer, engine, theme: 'light' });

const params = {
  hatchDensity: 56.0,
  outlineWidth: 0.34,
  paperGrain: 0.04,
  colorFloodSpeed: 3.2
};
const defaults = { ...params };

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, engine.getSize().aspect, 0.1, 100);

const nprVert = /* glsl */ `
  varying vec3 vNormalW;
  varying vec3 vPosW;
  varying vec3 vViewDir;
  void main() {
    vec4 wp = modelMatrix * vec4(position, 1.0);
    vPosW = wp.xyz;
    vNormalW = normalize(mat3(modelMatrix) * normal);
    vec4 mvPos = viewMatrix * wp;
    vViewDir = normalize(-mvPos.xyz);
    gl_Position = projectionMatrix * mvPos;
  }
`;

const nprFrag = /* glsl */ `
  uniform vec3 uColor;
  uniform vec3 uPaper;
  uniform vec3 uInk;
  uniform vec3 uLightDir;
  uniform vec3 uRevealOrigin;
  uniform float uRevealRadius;
  uniform float uHatchDensity;
  uniform float uOutlineWidth;
  uniform float uPaperGrain;
  varying vec3 vNormalW;
  varying vec3 vPosW;
  varying vec3 vViewDir;

  float hash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
  }

  void main() {
    vec3 N = normalize(vNormalW);
    vec3 L = normalize(uLightDir);
    vec3 V = normalize(vViewDir);
    float ndl = dot(N, L) * 0.5 + 0.5;

    // Cross-hatching lines in screen space
    vec2 sc = gl_FragCoord.xy / max(uHatchDensity * 0.14, 1.0);
    float h1 = abs(sin((sc.x + sc.y) * 1.6));
    float h2 = abs(sin((sc.x - sc.y) * 1.6));
    float dots = length(fract(sc * 0.85) - 0.5);

    float shade = 1.0;
    if (ndl < 0.72) shade = min(shade, smoothstep(0.18, 0.28, h1));
    if (ndl < 0.48) shade = min(shade, smoothstep(0.20, 0.30, h2));
    if (ndl < 0.28) shade = min(shade, smoothstep(0.22, 0.36, dots));

    // View-dependent ink outline
    float fresnel = 1.0 - max(dot(N, V), 0.0);
    float outline = smoothstep(1.0 - uOutlineWidth, 1.0 - uOutlineWidth + 0.08, fresnel);

    vec3 inkCol = mix(uInk, uPaper, shade);
    inkCol = mix(inkCol, uInk, outline);

    // Organic noise-edged color flood wave from raycast origin
    float n = hash(floor(vPosW.xz * 6.0)) * 0.25 + sin(vPosW.x * 5.0 + vPosW.y * 5.0) * 0.12;
    float d = length(vPosW - uRevealOrigin) + n;
    float flood = smoothstep(uRevealRadius, uRevealRadius - 0.45, d);

    vec3 painted = mix(uColor * (0.45 + 0.65 * ndl), uInk, outline * 0.72);
    vec3 col = mix(inkCol, painted, flood);

    // Subtle paper grain
    col += (hash(gl_FragCoord.xy) - 0.5) * uPaperGrain;
    gl_FragColor = vec4(col, 1.0);
  }
`;

const paper = new THREE.Color('#f6f3ec');
const ink = new THREE.Color('#141418');
const lightDir = new THREE.Vector3(0.65, 0.9, 0.55);

// Drafted plinth floor
const plinthGeo = new THREE.CylinderGeometry(5.6, 5.8, 0.25, 48);
const plinthMat = new THREE.MeshBasicMaterial({ color: '#ede8dc' });
const plinth = new THREE.Mesh(plinthGeo, plinthMat);
plinth.position.y = -0.13;
scene.add(plinth);
const grid = new THREE.GridHelper(10, 20, '#b5a895', '#d5ccc0');
grid.position.y = 0.01;
scene.add(grid);

function makeStationGeo(i) {
  switch (i % 6) {
    case 0: return new THREE.BoxGeometry(1.1, 2.0, 1.1);
    case 1: return new THREE.IcosahedronGeometry(0.92, 0);
    case 2: return new THREE.TorusGeometry(0.75, 0.26, 14, 32);
    case 3: return new THREE.OctahedronGeometry(0.95, 0);
    case 4: return new THREE.ConeGeometry(0.82, 2.0, 6);
    default: return new THREE.CylinderGeometry(0.55, 0.75, 1.9, 8);
  }
}

const stations = [];
PROJECTS.forEach((project, i) => {
  const angle = (i / PROJECTS.length) * Math.PI * 2;
  const r = 3.1;
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      uColor: { value: new THREE.Color(project.palette.accent) },
      uPaper: { value: paper },
      uInk: { value: ink },
      uLightDir: { value: lightDir },
      uRevealOrigin: { value: new THREE.Vector3(Math.cos(angle) * r, 1.0, Math.sin(angle) * r) },
      uRevealRadius: { value: 0.0 },
      uHatchDensity: { value: params.hatchDensity },
      uOutlineWidth: { value: params.outlineWidth },
      uPaperGrain: { value: params.paperGrain }
    },
    vertexShader: nprVert,
    fragmentShader: nprFrag
  });
  const mesh = new THREE.Mesh(makeStationGeo(i), mat);
  mesh.position.set(Math.cos(angle) * r, 1.05, Math.sin(angle) * r);
  mesh.userData = { idx: i, project };
  scene.add(mesh);
  stations.push({ mesh, mat, project, radius: 0, active: false });
});

// Orbit & interaction
let orbitAngle = 0.55;
let targetOrbit = 0.55;
let dragging = false;
let lastX = 0;
const raycaster = new THREE.Raycaster();
const pointerNdc = new THREE.Vector2(99, 99);
let hoveredIdx = -1;
let lockedIdx = -1;

const metaEl = document.getElementById('c5-meta');
const titleEl = document.getElementById('c5-c-title');
const summaryEl = document.getElementById('c5-c-summary');

function showProject(p) {
  metaEl.textContent = `${p.index} · ${p.category.toUpperCase()} · ${p.year}`;
  titleEl.textContent = p.title;
  summaryEl.textContent = p.summary;
}

stage.addEventListener('pointerdown', (e) => {
  dragging = true;
  lastX = e.clientX;
});
window.addEventListener('pointermove', (e) => {
  pointerNdc.x = (e.clientX / window.innerWidth) * 2 - 1;
  pointerNdc.y = -(e.clientY / window.innerHeight) * 2 + 1;
  if (dragging) {
    targetOrbit -= (e.clientX - lastX) * 0.008;
    lastX = e.clientX;
  }
});
window.addEventListener('pointerup', () => {
  if (dragging && hoveredIdx >= 0) {
    lockedIdx = lockedIdx === hoveredIdx ? -1 : hoveredIdx;
    showProject(stations[hoveredIdx].project);
  }
  dragging = false;
});

createLookdevPanel({
  title: 'C5 Live Ink NPR',
  params,
  theme: 'light',
  bindings: [
    { key: 'hatchDensity', min: 20, max: 110, step: 2, label: 'Hatch Density' },
    { key: 'outlineWidth', min: 0.12, max: 0.6, step: 0.02, label: 'Ink Outline' },
    { key: 'paperGrain', min: 0, max: 0.12, step: 0.005, label: 'Paper Grain' },
    { key: 'colorFloodSpeed', min: 0.8, max: 8, step: 0.2, label: 'Flood Speed' }
  ],
  onReset: () => Object.assign(params, defaults)
});

engine.onResize(({ aspect }) => {
  camera.aspect = aspect;
  camera.updateProjectionMatrix();
});

engine.startLoop(({ dt, elapsed }) => {
  if (!dragging && lockedIdx < 0 && !engine.isReducedMotion()) {
    targetOrbit += dt * 0.08;
  }
  orbitAngle = THREE.MathUtils.lerp(orbitAngle, targetOrbit, 1 - Math.exp(-dt * 5));
  camera.position.set(Math.cos(orbitAngle) * 8.4, 4.4, Math.sin(orbitAngle) * 8.4);
  camera.lookAt(0, 0.8, 0);

  raycaster.setFromCamera(pointerNdc, camera);
  const hits = raycaster.intersectObjects(stations.map((s) => s.mesh), false);
  if (hits.length > 0) {
    hoveredIdx = hits[0].object.userData.idx;
    stations[hoveredIdx].mat.uniforms.uRevealOrigin.value.copy(hits[0].point);
    showProject(stations[hoveredIdx].project);
    stage.style.cursor = 'pointer';
  } else {
    hoveredIdx = -1;
    stage.style.cursor = dragging ? 'grabbing' : 'grab';
  }

  stations.forEach((s, i) => {
    const isLit = i === hoveredIdx || i === lockedIdx;
    const goal = isLit ? 3.2 : 0.0;
    s.radius = THREE.MathUtils.lerp(s.radius, goal, 1 - Math.exp(-dt * params.colorFloodSpeed));
    s.mat.uniforms.uRevealRadius.value = s.radius;
    s.mat.uniforms.uHatchDensity.value = params.hatchDensity;
    s.mat.uniforms.uOutlineWidth.value = params.outlineWidth;
    s.mat.uniforms.uPaperGrain.value = params.paperGrain;
    s.mesh.rotation.y = elapsed * (engine.isReducedMotion() ? 0.04 : 0.22) + i;
  });

  renderer.render(scene, camera);
  hud.sample();
});
