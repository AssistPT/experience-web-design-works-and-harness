import { readFile, writeFile, readdir } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { resolve } from 'node:path';

const root = resolve(import.meta.dirname, '../../refinement/strata');
const folder = 'dcc/umbral-veta-r1.5';
const previous = 'dcc/umbral-veta-r1.4';
async function artifact(path) {
  const bytes = await readFile(resolve(root,path));
  return {path, bytes:bytes.length, sha256:createHash('sha256').update(bytes).digest('hex')};
}
const records = [];
for (const group of ['master','maps','export','renders']) {
  for (const name of await readdir(resolve(root,folder,group))) {
    if (/draft|blend1|packed/.test(name)) continue;
    records.push(await artifact(folder+'/'+group+'/'+name));
  }
}
const master = await artifact(folder+'/master/strata-umbral-veta-r1.5.blend');
const metrics = JSON.parse(await readFile(resolve(root,folder,'metrics.json'),'utf8'));
const summary = {
  candidate:'STRATA / EL CORTE',revision:'R1.5',blenderVersion:'4.5.13 LTS',
  provenance:'Procedural quarry in strata-r1.5.py. Camera positions and lenses from R1.4. Reconstructed Umbral mobile baseline rendered from R1.4 master.',
  samples:8, bakeSamples:4, bake:'Static diffuse direct, indirect and color. Display transform AgX baked into maps. WebGL2 unlit with sRGB output.',
  sources:records
};
await writeFile(resolve(root,folder,'source-manifest.json'),JSON.stringify(summary,null,2));
const delivery = {
  candidate:summary.candidate, revision:summary.revision, status:'work-in-progress',
  scope:'Umbral y Veta, Cycles y WebGL2 en dos perfiles.',
  changes:'Nueva geometría, rocas, capa de óxido, iluminación y mapas difusos horneados.',
  referenceStatus:'Dirección R1 aprobada. Revisión R1.5 pendiente.',
  comparisonMethod:'Banco visual con pares de la misma escena y perfil, entre R1.4 y R1.5.',
  artisticReview:'Revisar contacto de esquirlas, irregularidad del borde y luz de la jamba.',
  limitations:'SwiftShader. El banco usa luz fija. Umbral móvil R1.4 se reconstruyó desde el maestro.',
  nextObjective:'Revisión de los dos planos antes de ampliar alcance.',
  editableMaster:{location:resolve(root,master.path),bytes:master.bytes,sha256:master.sha256,availability:'local'},
  evidence:{
    previous:await artifact(previous+'/renders/veta-beauty-1080p.png'),
    current:await artifact(folder+'/renders/veta-beauty-1080p.png'),
    reference:await artifact('preproduction/frames/veta-desktop.png'),
    comparison:await artifact('bench/review.html'),
    metrics:await artifact(folder+'/metrics.json'),
    sourceManifest:await artifact(folder+'/source-manifest.json')
  },
  measurements:[{
    name:'GLB optimizado',unit:'bytes',method:'Longitud del GLB en disco',direction:'lower',
    before:(await artifact(previous+'/export/umbral-veta-r1.4-opt.glb')).bytes,
    after:metrics.bytes,tolerance:0,tradeoff:'Geometría adicional y horneado de las superficies.'
  }]
};
await writeFile(resolve(root,'delivery-dcc-r1.5.json'),JSON.stringify(delivery,null,2));
