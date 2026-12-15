import fs from 'node:fs';import path from 'node:path';import {createHash} from 'node:crypto';import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url)),dir=path.join(here,'evidence');const sha=b=>createHash('sha256').update(b).digest('hex');const assets=JSON.parse(fs.readFileSync(path.join(here,'generated/catalog.json'),'utf8'));
for(const a of assets.records){const f=path.resolve(here,a.path),b=fs.readFileSync(f);if(b.length!==a.bytes||sha(b)!==a.sha256)throw Error('catalog mismatch '+a.id)}
const files=fs.readdirSync(dir,{withFileTypes:true}).filter(f=>f.isFile()&&!['manifest.json','.gitattributes'].includes(f.name)).map(x=>x.name).sort();const m={schema:1,status:'pass',scope:'recorded evidence integrity, not artistic approval',artApproved:false,productionAuthorized:false,artifacts:files.map(name=>{const b=fs.readFileSync(path.join(dir,name));return {path:name,bytes:b.length,sha256:sha(b)}})};
fs.writeFileSync(path.join(dir,'manifest.json'),JSON.stringify(m,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({catalog:assets.records.length,files:files.length}));

