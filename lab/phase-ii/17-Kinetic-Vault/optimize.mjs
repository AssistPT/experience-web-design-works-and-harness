import fs from 'node:fs';import path from 'node:path';
const dir='preview/public/assets',report=[];
for(const name of fs.readdirSync(dir).filter(x=>x.startsWith('bread-')&&x.endsWith('.glb'))){
 const file=path.join(dir,name),b=fs.readFileSync(file),jlen=b.readUInt32LE(12),g=JSON.parse(b.subarray(20,20+jlen).toString()),bin=b.subarray(28+jlen);
 const skip=new Set((g.images||[]).map(x=>x.bufferView).filter(x=>x!==undefined));
 if(!skip.size){report.push({file:name,bytes:b.length,alreadyStripped:true});continue}
 // All original geometric accessors remain; image buffers alone removed.
 const views=[],chunks=[],map=new Map();let off=0;
 for(let i=0;i<g.bufferViews.length;i++){if(skip.has(i))continue;const v=g.bufferViews[i],data=bin.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength);map.set(i,views.length);views.push({...v,byteOffset:off});chunks.push(data);off+=data.length;const pad=(4-off%4)%4;if(pad){chunks.push(Buffer.alloc(pad));off+=pad}}
 for(const a of g.accessors){if(a.bufferView!==undefined){if(!map.has(a.bufferView))throw Error('geometry image overlap');a.bufferView=map.get(a.bufferView)}if(a.sparse)throw Error('sparse not handled')}
 g.bufferViews=views;g.buffers=[{byteLength:off}];
 for(const m of g.materials||[]){const crumb=/crumb/i.test(m.name||'');m.pbrMetallicRoughness={baseColorFactor:crumb?[.54,.35,.16,1]:[.62,.35,.12,1],metallicFactor:0,roughnessFactor:.72};delete m.normalTexture;delete m.occlusionTexture;delete m.emissiveTexture;delete m.extensions}
 delete g.images;delete g.textures;delete g.samplers;delete g.extensionsUsed;delete g.extensionsRequired;
 let j=Buffer.from(JSON.stringify(g));j=Buffer.concat([j,Buffer.alloc((4-j.length%4)%4,32)]);const data=Buffer.concat(chunks);const h=Buffer.alloc(28);h.writeUInt32LE(0x46546c67,0);h.writeUInt32LE(2,4);h.writeUInt32LE(28+j.length+data.length,8);h.writeUInt32LE(j.length,12);h.writeUInt32LE(0x4e4f534a,16);const bh=Buffer.alloc(8);bh.writeUInt32LE(data.length);bh.writeUInt32LE(0x004e4942,4);const result=Buffer.concat([h.subarray(0,20),j,bh,data]);fs.writeFileSync(file,result);report.push({file:name,before:b.length,after:result.length})
}
fs.writeFileSync('preview-optimization.json',JSON.stringify(report,null,2));console.log(report)
