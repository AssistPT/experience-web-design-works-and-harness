import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const root = path.resolve('experiments/portfolio-lab/refinement/strata');
const sha = (rel) => crypto.createHash('sha256').update(fs.readFileSync(path.join(root, rel))).digest('hex');
const size = (rel) => fs.statSync(path.join(root, rel)).size;

const delivery = {
  candidate: 'STRATA / EL CORTE',
  revision: 'R1-DCC-01',
  status: 'work-in-progress',
  scope: 'DCC-FIRST first deliverable: Umbral in Blender 4.5.13 LTS + reversible transition proof to Veta, editable .blend, beauty/clay/wire/macro/mobile renders, raw vs Meshopt GLB export, and isolated WebGL2 browser parity bench.',
  changes: 'Installed portable Blender 4.5.13 LTS and @gltf-transform/cli@4.2.1; authored reproducible strata.py + build-strata.ps1 pipeline; rendered Cycles CPU beauty/clay/wire/macro/mobile suite; baked hero PBR maps + linear EXR lightmap proof; exported umbral-veta-raw.glb (1.40 MB) -> umbral-veta-opt.glb (1.03 MB Meshopt); verified reversible Catmull-Rom rail in browser parity bench (p=0..1..0, maxPoseDelta=0).',
  referenceStatus: 'Locked R1 concept frames verified against brief SHA-256 hashes.',
  comparisonMethod: 'Side-by-side HTML comparison (comparison-r1.html): Approved Concept vs Blender 4.5.13 Cycles Beauty (1080p) vs Edge headless SwiftShader WebGL2 parity bench at matching camera poses.',
  artisticReview: 'First structural DCC pass confirms continuous spatial layout, floor light shaft, cool recessed courtyard, and reversible camera rail (maxPoseDelta=0). However, artistic quality is NOT approved yet: flat-shaded polygon facets are visible on the hero limestone canto, Cycles CPU renders show grain at 16 samples without denoiser, and Veta/Macro cameras are framed too close to the rock face (missing left-side cool quarry depth).',
  limitations: 'Browser parity used Edge headless + SwiftShader software WebGL2 (not Intel UHD real FPS); KTX-Software toktx v4.4.2 is pending portable/elevated install (Meshopt + PNG used for this proof); 1 console 404 (/favicon.ico) on the diagnostic bench; no application index.html/src/main.js created yet.',
  nextObjective: 'R1.1 DCC refinement: enable smooth shading + baked normal detail + subdivision polish on Hero_Limestone_Veta, pull Veta/Macro cameras back to restore left-side cool quarry depth matching veta-desktop.png, raise Cycles samples/denoise, then proceed to Archivo DCC and creative-gate.',
  editableMaster: {
    location: 'experiments/portfolio-lab/refinement/strata/dcc/umbral-veta-r1/master/strata-umbral-veta-r1.blend',
    bytes: size('dcc/umbral-veta-r1/master/strata-umbral-veta-r1.blend'),
    sha256: sha('dcc/umbral-veta-r1/master/strata-umbral-veta-r1.blend'),
    availability: 'local-editable-file'
  },
  evidence: {
    reference: { path: 'preproduction/frames/umbral-desktop.png', sha256: sha('preproduction/frames/umbral-desktop.png') },
    previous: { path: 'dcc/umbral-veta-r1/renders/umbral-clay-1080p.png', sha256: sha('dcc/umbral-veta-r1/renders/umbral-clay-1080p.png') },
    current: { path: 'dcc/umbral-veta-r1/renders/umbral-beauty-1080p.png', sha256: sha('dcc/umbral-veta-r1/renders/umbral-beauty-1080p.png') },
    comparison: { path: 'dcc/umbral-veta-r1/renders/comparison-r1.html', sha256: sha('dcc/umbral-veta-r1/renders/comparison-r1.html') },
    metrics: { path: 'dcc/umbral-veta-r1/metrics.json', sha256: sha('dcc/umbral-veta-r1/metrics.json') },
    sourceManifest: { path: 'dcc/umbral-veta-r1/source-manifest.json', sha256: sha('dcc/umbral-veta-r1/source-manifest.json') }
  },
  measurements: [
    {
      name: 'GLB payload size (raw vs Meshopt)',
      unit: 'bytes',
      before: 1398088,
      after: 1029840,
      tolerance: 1024,
      direction: 'lower',
      method: 'gltf-transform meshopt --level medium on umbral-veta-raw.glb'
    },
    {
      name: 'Forward/reverse camera pose delta',
      unit: 'meters',
      before: 0.001,
      after: 0,
      tolerance: 0.0001,
      direction: 'lower',
      method: 'Playwright Edge headless parity bench p=0,0.25,0.5,0.75,1.0 forward vs reverse'
    }
  ]
};

fs.writeFileSync(path.join(root, 'delivery-dcc-r1.json'), JSON.stringify(delivery, null, 2));
console.log('Wrote delivery-dcc-r1.json');
