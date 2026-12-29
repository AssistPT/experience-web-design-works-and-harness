import * as THREE from 'three';
import { PROJECTS } from '../core/portfolio-data.js';
import { createCanvasEngine } from '../core/canvas-engine.js';
import { createTelemetryHUD } from '../core/telemetry.js';
import { createLookdevPanel } from '../core/lookdev-panel.js';

const stage = document.getElementById('stage');
const engine = createCanvasEngine({ container: stage, clearColor: 0xf4f1ea });
const { renderer } = engine;
const hud = createTelemetryHUD({ candidateId: 'c1', renderer, engine, theme: 'light' });

const params = {
  lensRadius: 0.28,
  refraction: 0.18,
  gravityStrength: 3.4,
  bendAmount: 0.16
};
const defaults = { ...params };

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, engine.getSize().aspect, 0.1, 100);
camera.position.set(0, 0, 8.2);

function makeBeautyTexture(project) {
  const c = document.createElement('canvas');
  c.width = 768;
  c.height = 960;
  const ctx = c.getContext('2d');

  ctx.fillStyle = project.palette.bg;
  ctx.fillRect(0, 0, c.width, c.height);

  // Subtle architectural grid
  ctx.strokeStyle = 'rgba(255,255,255,0.06)';
  ctx.lineWidth = 1;
  for (let x = 0; x <= c.width; x += 64) {
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, c.height); ctx.stroke();
  }
  for (let y = 0; y <= c.height; y += 64) {
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(c.width, y); ctx.stroke();
  }

  // Generative geometric emblem
  const cx = c.width * 0.5;
  const cy = c.height * 0.44;
  ctx.save();
  ctx.translate(cx, cy);
  for (let i = 0; i < 6; i++) {
    ctx.rotate(project.seed * 0.42 + i * 0.18);
    ctx.strokeStyle = i === 0 ? project.palette.accent : 'rgba(255,255,255,0.22)';
    ctx.lineWidth = i === 0 ? 4 : 2;
    const r = 110 + i * 24;
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * (1.25 + (i % 3) * 0.25));
    ctx.stroke();
  }
  const grad = ctx.createRadialGradient(-28, -28, 10, 0, 0, 128);
  grad.addColorStop(0, project.palette.accent);
  grad.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = grad;
  ctx.beginPath();
  ctx.arc(0, 0, 128, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // Editorial typography
  ctx.fillStyle = project.palette.accent;
  ctx.font = '600 26px ui-monospace, monospace';
  ctx.fillText(`${project.index} / ${project.category.toUpperCase()}`, 48, 72);

  ctx.fillStyle = project.palette.fg;
  ctx.font = '400 72px Georgia, serif';
  ctx.fillText(project.title, 48, c.height - 150);

  ctx.fillStyle = 'rgba(255,255,255,0.68)';
  ctx.font = '400 24px ui-monospace, monospace';
  ctx.fillText(`${project.year} · ${project.metrics}`, 48, c.height - 92);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}

function makeBlueprintTexture(project) {
  const c = document.createElement('canvas');
  c.width = 768;
  c.height = 960;
  const ctx = c.getContext('2d');

  ctx.fillStyle = '#0d2236';
  ctx.fillRect(0, 0, c.width, c.height);

  ctx.strokeStyle = 'rgba(130, 210, 255, 0.22)';
  ctx.lineWidth = 1;
  for (let x = 0; x <= c.width; x += 48) {
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, c.height); ctx.stroke();
  }
  for (let y = 0; y <= c.height; y += 48) {
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(c.width, y); ctx.stroke();
  }

  ctx.strokeStyle = '#6bd6ff';
  ctx.lineWidth = 2;
  ctx.strokeRect(36, 36, c.width - 72, c.height - 72);
  ctx.beginPath();
  ctx.arc(c.width / 2, c.height * 0.44, 150, 0, Math.PI * 2);
  ctx.moveTo(c.width / 2 - 200, c.height * 0.44);
  ctx.lineTo(c.width / 2 + 200, c.height * 0.44);
  ctx.moveTo(c.width / 2, c.height * 0.44 - 200);
  ctx.lineTo(c.width / 2, c.height * 0.44 + 200);
  ctx.stroke();

  ctx.fillStyle = '#8fe4ff';
  ctx.font = '600 24px ui-monospace, monospace';
  ctx.fillText(`BLUEPRINT // ${project.id.toUpperCase()}`, 56, 86);
  ctx.fillText(`ROLE: ${project.role}`, 56, 132);
  ctx.fillText(`RENDER: ${project.metrics}`, 56, c.height - 190);

  ctx.fillStyle = '#e7f8ff';
  ctx.font = '400 22px ui-monospace, monospace';
  const words = project.architecture.split(' ');
  let line = '';
  let y = c.height - 140;
  for (const w of words) {
    const test = line + w + ' ';
    if (test.length > 42) {
      ctx.fillText(line, 56, y);
      line = w + ' ';
      y += 30;
    } else {
      line = test;
    }
  }
  ctx.fillText(line, 56, y);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const plateVert = /* glsl */ `
  uniform vec2 uVelocity;
  uniform float uBend;
  uniform float uHover;
  varying vec2 vUv;
  void main() {
    vUv = uv;
    vec3 pos = position;
    float curve = sin(uv.x * 3.14159265) * sin(uv.y * 3.14159265);
    pos.z -= (uVelocity.x * (uv.x - 0.5) + uVelocity.y * (uv.y - 0.5)) * uBend * 2.2;
    pos.z += curve * uHover * 0.14;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
  }
`;

const plateFrag = /* glsl */ `
  uniform sampler2D tBeauty;
  uniform sampler2D tBlueprint;
  uniform vec2 uLensUv;
  uniform float uLensRadius;
  uniform float uRefraction;
  uniform float uHover;
  uniform float uDim;
  varying vec2 vUv;

  void main() {
    vec2 aspectUv = vec2((vUv.x - uLensUv.x) * 0.8, vUv.y - uLensUv.y);
    float dist = length(aspectUv);
    float mask = smoothstep(uLensRadius, uLensRadius * 0.82, dist) * uHover;

    vec2 dir = dist > 0.0001 ? normalize(aspectUv) : vec2(0.0);
    vec2 refracted = vUv - dir * (1.0 - smoothstep(0.0, uLensRadius, dist)) * uRefraction * uHover * 0.35;

    vec3 beauty = vec3(
      texture2D(tBeauty, refracted + dir * 0.004 * mask).r,
      texture2D(tBeauty, refracted).g,
      texture2D(tBeauty, refracted - dir * 0.004 * mask).b
    );
    vec3 bp = texture2D(tBlueprint, vUv).rgb;

    float ring = smoothstep(0.014, 0.0, abs(dist - uLensRadius * 0.92)) * uHover;
    vec3 col = mix(beauty, bp, mask);
    col += vec3(0.45, 0.84, 1.0) * ring * 0.85;

    // Subtle paper dim for non-matching gravity items
    col = mix(col, vec3(0.92, 0.90, 0.86), uDim * 0.62);

    gl_FragColor = vec4(col, 1.0);
  }
`;

const plateGeo = new THREE.PlaneGeometry(2.2, 2.75, 24, 24);
const plates = [];
const basePositions = [
  [-2.7, 1.45],
  [0.0, 1.55],
  [2.7, 1.35],
  [-2.6, -1.5],
  [0.1, -1.45],
  [2.8, -1.5]
];

PROJECTS.forEach((project, idx) => {
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      tBeauty: { value: makeBeautyTexture(project) },
      tBlueprint: { value: makeBlueprintTexture(project) },
      uLensUv: { value: new THREE.Vector2(0.5, 0.5) },
      uLensRadius: { value: params.lensRadius },
      uRefraction: { value: params.refraction },
      uVelocity: { value: new THREE.Vector2() },
      uBend: { value: params.bendAmount },
      uHover: { value: 0 },
      uDim: { value: 0 }
    },
    vertexShader: plateVert,
    fragmentShader: plateFrag
  });
  const mesh = new THREE.Mesh(plateGeo, mat);
  const [bx, by] = basePositions[idx];
  mesh.position.set(bx, by, 0);
  mesh.userData = { project, idx };
  scene.add(mesh);

  plates.push({
    project,
    mesh,
    mat,
    base: new THREE.Vector3(bx, by, 0),
    pos: new THREE.Vector3(bx, by, 0),
    vel: new THREE.Vector3(),
    target: new THREE.Vector3(bx, by, 0),
    hover: 0,
    dim: 0
  });
});

// Category filter buttons (Semantic Gravity)
const categories = ['All', ...new Set(PROJECTS.map((p) => p.category))];
let activeCategory = 'All';
const filtersEl = document.getElementById('c1-filters');

const applyGravityTargets = () => {
  const matching = plates.filter((p) => activeCategory === 'All' || p.project.category === activeCategory);
  plates.forEach((p, i) => {
    if (activeCategory === 'All') {
      p.target.copy(p.base);
      p.isDim = false;
    } else if (p.project.category === activeCategory) {
      const mIdx = matching.indexOf(p);
      const spread = (mIdx - (matching.length - 1) * 0.5) * 2.9;
      p.target.set(spread, 0, 0.85);
      p.isDim = false;
    } else {
      const angle = (i / plates.length) * Math.PI * 2 + 0.4;
      p.target.set(Math.cos(angle) * 5.1, Math.sin(angle) * 3.1, -1.8);
      p.isDim = true;
    }
  });
};

for (const cat of categories) {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = `c1-filter${cat === 'All' ? ' is-active' : ''}`;
  btn.textContent = cat;
  btn.addEventListener('click', () => {
    activeCategory = cat;
    filtersEl.querySelectorAll('.c1-filter').forEach((b) => b.classList.toggle('is-active', b === btn));
    applyGravityTargets();
  });
  filtersEl.appendChild(btn);
}

// Panning & Raycasting
const pan = { x: 0, y: 0, tx: 0, ty: 0, vx: 0, vy: 0 };
let dragging = false;
let dragStart = { x: 0, y: 0, px: 0, py: 0, moved: false };
const pointerNdc = new THREE.Vector2(99, 99);
const raycaster = new THREE.Raycaster();
let hoveredPlate = null;
let selectedPlate = null;

const drawer = document.getElementById('c1-drawer');
const closeBtn = document.getElementById('c1-close');

function openDrawer(plate) {
  selectedPlate = plate;
  const p = plate.project;
  document.getElementById('c1-meta').textContent = `${p.index} · ${p.category.toUpperCase()} · ${p.year}`;
  document.getElementById('c1-d-title').textContent = p.title;
  document.getElementById('c1-d-summary').textContent = p.summary;
  document.getElementById('c1-d-arch').textContent = p.architecture;
  document.getElementById('c1-d-tags').innerHTML = p.tags.map((t) => `<span>${t}</span>`).join('');
  drawer.hidden = false;
}

function closeDrawer() {
  selectedPlate = null;
  drawer.hidden = true;
}

closeBtn.addEventListener('click', closeDrawer);
window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeDrawer();
});

const onPointerDown = (e) => {
  dragging = true;
  dragStart = { x: e.clientX, y: e.clientY, px: pan.tx, py: pan.ty, moved: false };
};
const onPointerMove = (e) => {
  pointerNdc.x = (e.clientX / window.innerWidth) * 2 - 1;
  pointerNdc.y = -(e.clientY / window.innerHeight) * 2 + 1;
  if (dragging && !selectedPlate) {
    const dx = e.clientX - dragStart.x;
    const dy = e.clientY - dragStart.y;
    if (Math.hypot(dx, dy) > 5) dragStart.moved = true;
    pan.tx = THREE.MathUtils.clamp(dragStart.px - dx * 0.0085, -3.5, 3.5);
    pan.ty = THREE.MathUtils.clamp(dragStart.py + dy * 0.0085, -2.6, 2.6);
  }
};
const onPointerUp = () => {
  if (dragging && !dragStart.moved && hoveredPlate) {
    openDrawer(hoveredPlate);
  }
  dragging = false;
};
const onWheel = (e) => {
  if (selectedPlate) return;
  pan.tx = THREE.MathUtils.clamp(pan.tx + e.deltaX * 0.003, -3.5, 3.5);
  pan.ty = THREE.MathUtils.clamp(pan.ty - e.deltaY * 0.003, -2.6, 2.6);
};

stage.addEventListener('pointerdown', onPointerDown);
window.addEventListener('pointermove', onPointerMove);
window.addEventListener('pointerup', onPointerUp);
window.addEventListener('wheel', onWheel, { passive: true });

createLookdevPanel({
  title: 'C1 Gravity & Lens',
  params,
  theme: 'light',
  bindings: [
    { key: 'lensRadius', min: 0.1, max: 0.55, step: 0.01, label: 'Lens Radius' },
    { key: 'refraction', min: 0, max: 0.5, step: 0.01, label: 'Refraction' },
    { key: 'gravityStrength', min: 1, max: 8, step: 0.1, label: 'Gravity' },
    { key: 'bendAmount', min: 0, max: 0.4, step: 0.01, label: 'Velocity Bend' }
  ],
  onReset: () => Object.assign(params, defaults)
});

engine.onResize(({ aspect }) => {
  camera.aspect = aspect;
  camera.updateProjectionMatrix();
});

engine.startLoop(({ dt }) => {
  const prevX = pan.x;
  const prevY = pan.y;
  const camTargetX = selectedPlate ? selectedPlate.pos.x + 1.0 : pan.tx;
  const camTargetY = selectedPlate ? selectedPlate.pos.y : pan.ty;
  const camTargetZ = selectedPlate ? 5.2 + selectedPlate.pos.z : 8.2;

  pan.x = THREE.MathUtils.lerp(pan.x, camTargetX, 1 - Math.exp(-dt * 6));
  pan.y = THREE.MathUtils.lerp(pan.y, camTargetY, 1 - Math.exp(-dt * 6));
  camera.position.x = pan.x;
  camera.position.y = pan.y;
  camera.position.z = THREE.MathUtils.lerp(camera.position.z, camTargetZ, 1 - Math.exp(-dt * 5));
  camera.lookAt(pan.x * 0.92, pan.y * 0.92, 0);

  pan.vx = THREE.MathUtils.clamp((pan.x - prevX) / Math.max(dt, 0.001), -4, 4);
  pan.vy = THREE.MathUtils.clamp((pan.y - prevY) / Math.max(dt, 0.001), -4, 4);

  raycaster.setFromCamera(pointerNdc, camera);
  const hits = raycaster.intersectObjects(plates.map((p) => p.mesh), false);
  hoveredPlate = hits.length > 0 ? plates[hits[0].object.userData.idx] : null;
  stage.style.cursor = hoveredPlate ? 'pointer' : dragging ? 'grabbing' : 'grab';

  const stiffness = params.gravityStrength * 2.2;
  for (const p of plates) {
    // Spring physics for semantic gravity
    const fx = (p.target.x - p.pos.x) * stiffness;
    const fy = (p.target.y - p.pos.y) * stiffness;
    const fz = (p.target.z - p.pos.z) * stiffness;
    p.vel.x = (p.vel.x + fx * dt) * Math.exp(-dt * 4.5);
    p.vel.y = (p.vel.y + fy * dt) * Math.exp(-dt * 4.5);
    p.vel.z = (p.vel.z + fz * dt) * Math.exp(-dt * 4.5);
    p.pos.addScaledVector(p.vel, dt);
    p.mesh.position.copy(p.pos);

    const isHov = p === hoveredPlate;
    p.hover = THREE.MathUtils.lerp(p.hover, isHov ? 1 : 0, 1 - Math.exp(-dt * 10));
    p.dim = THREE.MathUtils.lerp(p.dim, p.isDim ? 1 : 0, 1 - Math.exp(-dt * 6));

    p.mat.uniforms.uHover.value = p.hover;
    p.mat.uniforms.uDim.value = p.dim;
    p.mat.uniforms.uLensRadius.value = params.lensRadius;
    p.mat.uniforms.uRefraction.value = params.refraction;
    p.mat.uniforms.uBend.value = engine.isReducedMotion() ? 0 : params.bendAmount;
    p.mat.uniforms.uVelocity.value.set(pan.vx * 0.2, pan.vy * 0.2);

    if (isHov && hits[0]?.uv) {
      p.mat.uniforms.uLensUv.value.lerp(hits[0].uv, 0.35);
    }
  }

  renderer.render(scene, camera);
  hud.sample();
});
