import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const outDir = path.resolve('experiments/portfolio-lab/refinement/strata/dcc/umbral-veta-r1');
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const b2t = (v) => [Number(v[0].toFixed(5)), Number(v[2].toFixed(5)), Number((-v[1]).toFixed(5))];
const sensorH = 36.0 * (9.0 / 16.0);
const fov = (mm) => Number(((2 * Math.atan(sensorH / (2 * mm)) * 180) / Math.PI).toFixed(3));

const rail = {
  coordinateSystem: 'Three.js Y-up (converted from Blender Z-up via x, z, -y)',
  controlPoints: [
    { p: 0.0, label: 'Umbral', pos: b2t([-0.35, -3.55, 1.68]), target: b2t([0.62, 3.2, 1.62]), lensMm: 35.0, fov: fov(35.0) },
    { p: 0.25, label: 'Approach', pos: b2t([-0.38, -2.15, 1.78]), target: b2t([0.95, 3.25, 1.75]), lensMm: 39.0, fov: fov(39.0) },
    { p: 0.5, label: 'Canto Occlusion', pos: b2t([-0.42, -0.85, 1.92]), target: b2t([1.35, 3.30, 1.88]), lensMm: 45.0, fov: fov(45.0) },
    { p: 0.75, label: 'Veta Reveal', pos: b2t([-0.44, -0.05, 2.02]), target: b2t([1.65, 3.32, 1.95]), lensMm: 50.0, fov: fov(50.0) },
    { p: 1.0, label: 'Veta', pos: b2t([-0.45, 0.55, 2.08]), target: b2t([1.85, 3.35, 1.98]), lensMm: 55.0, fov: fov(55.0) }
  ],
  mobile: {
    umbral: { pos: b2t([-0.15, -3.85, 1.72]), target: b2t([0.72, 3.2, 1.85]), lensMm: 35.0, fov: 54.4 },
    veta: { pos: b2t([-0.35, 0.45, 2.05]), target: b2t([1.72, 3.35, 1.95]), lensMm: 55.0, fov: 36.2 }
  }
};

fs.writeFileSync(path.join(outDir, 'export/camera-rail.json'), JSON.stringify(rail, null, 2));

const blendPath = path.join(outDir, 'master/strata-umbral-veta-r1.blend');
const rawGlb = path.join(outDir, 'export/umbral-veta-raw.glb');
const optGlb = path.join(outDir, 'export/umbral-veta-opt.glb');

const manifest = {
  candidate: 'STRATA / EL CORTE',
  revision: 'R1',
  milestone: 'DCC-FIRST Umbral + reversible transition to Veta',
  blenderVersion: '4.5.13 LTS',
  seed: 20261222,
  colorManagement: { viewTransform: 'AgX', exposure: 1.0 },
  provenance: '100% original procedural DCC geometry and shader graphs authored in strata.py; no external third-party textures or scans.',
  license: 'Proprietary lab prototype / original work',
  editableMaster: { path: 'master/strata-umbral-veta-r1.blend', bytes: fs.statSync(blendPath).size, sha256: sha(blendPath) },
  glbRaw: { path: 'export/umbral-veta-raw.glb', bytes: fs.statSync(rawGlb).size, sha256: sha(rawGlb) },
  glbOpt: { path: 'export/umbral-veta-opt.glb', bytes: fs.statSync(optGlb).size, sha256: sha(optGlb) },
  bakedMaps: {
    baseColor: { path: 'maps/hero_basecolor.png', colorSpace: 'sRGB', sha256: sha(path.join(outDir, 'maps/hero_basecolor.png')) },
    roughness: { path: 'maps/hero_roughness.png', colorSpace: 'Non-Color', sha256: sha(path.join(outDir, 'maps/hero_roughness.png')) },
    normal: { path: 'maps/hero_normal.png', colorSpace: 'Non-Color', sha256: sha(path.join(outDir, 'maps/hero_normal.png')) },
    lightmapExr: { path: 'maps/hero_lightmap_linear.exr', colorSpace: 'Linear Rec.709', sha256: sha(path.join(outDir, 'maps/hero_lightmap_linear.exr')) }
  }
};

fs.writeFileSync(path.join(outDir, 'source-manifest.json'), JSON.stringify(manifest, null, 2));
console.log(JSON.stringify({ ok: true, blendBytes: manifest.editableMaster.bytes, rawBytes: manifest.glbRaw.bytes, optBytes: manifest.glbOpt.bytes }));
