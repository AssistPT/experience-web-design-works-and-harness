import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
// v1.6 pre-DCC gate. Structural validation only; human approval is not inferred.
const [stage='review',dir='.']=process.argv.slice(2);
const root=fs.realpathSync(dir), pre=path.join(root,'preproduction');
const issues=[], evidence={};
const fail=m=>issues.push(m), hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const filled=x=>typeof x==='string'&&x.trim().length>0;
function safeRead(f){
 if(!filled(f)||path.isAbsolute(f))throw Error('relative path required');
 const resolved=fs.realpathSync(path.resolve(root,f));
 if(!resolved.startsWith(root+path.sep)||!fs.statSync(resolved).isFile())throw Error('outside root/not file');
 return fs.readFileSync(resolved);
}
function json(f){const b=safeRead(f);evidence[f]=hash(b);return JSON.parse(b);}
function png(f){const b=safeRead(f);if(b.length<1000||!b.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10]))||b.toString('ascii',12,16)!=='IHDR')throw Error('PNG evidence required');const w=b.readUInt32BE(16),h=b.readUInt32BE(20);if(w<640||h<360)throw Error('PNG under 640x360');evidence[f]=hash(b);return {w,h};}
let brief;
try{brief=json('preproduction/aesthetic-brief.json')}catch(e){fail('brief: '+e.message)}
if(!['review','authorize'].includes(stage))fail('unknown stage');
if(brief){
 for(const key of ['candidate','revision','premise','brandTruth','palette','lighting','typography','cameraMotion','spatialSignature','assetStrategy','antiReferences','commercialFlow','limitations'])if(!filled(brief[key]))fail('missing '+key);
 if(!Array.isArray(brief.references)||brief.references.length<2||brief.references.some(r=>!filled(r.url)||!filled(r.transfer)||!filled(r.reject)))fail('at least two reference transfer cards');
 const scenes=Array.isArray(brief.scenes)?brief.scenes:[];
 for(const phase of ['opening','middle','closing']){
  const matches=scenes.filter(s=>s.phase===phase);if(matches.length!==1){fail('one scene required: '+phase);continue;}
  const s=matches[0];for(const k of ['composition','assetList','transition','evidenceKind'])if(!filled(s[k]))fail(phase+' missing '+k);
  if(!['generated-concept','drawn-concept','dcc-render'].includes(s.evidenceKind))fail(phase+' evidence kind invalid');
  try{png(s.file)}catch(e){fail(phase+': '+e.message)}
 }
 if(scenes.length!==3||new Set(scenes.map(s=>evidence[s.file]).filter(Boolean)).size!==3)fail('three distinct scene images required');
 if(!Array.isArray(brief.applicationEntries)||!brief.applicationEntries.length)fail('declare future application entries');
 else for(const f of brief.applicationEntries){if(!filled(f)||path.isAbsolute(f)||!path.resolve(root,f).startsWith(root+path.sep))fail('unsafe application entry');else if(fs.existsSync(path.resolve(root,f)))fail('application already exists: '+f);}
}
const receiptPath='preproduction/aesthetic-receipt.json';let receiptHash=null;
if(!issues.length&&stage==='review'){
 const f=path.join(root,receiptPath);try{fs.writeFileSync(f,JSON.stringify({candidate:brief.candidate,revision:brief.revision,evidence,createdAt:new Date().toISOString(),decision:'pending',quality:'not machine assessed'},null,2),{flag:'wx'});receiptHash=hash(fs.readFileSync(f));}catch(e){fail('receipt already exists or cannot be written; create new revision: '+e.message)}
}
if(!issues.length&&stage==='authorize'){
 try{const b=safeRead(receiptPath),r=JSON.parse(b);receiptHash=hash(b);if(r.candidate!==brief.candidate||r.revision!==brief.revision||JSON.stringify(r.evidence)!==JSON.stringify(evidence))fail('review evidence changed');const a=JSON.parse(safeRead('preproduction/aesthetic-approval.json'));if(a.receiptHash!==receiptHash||a.candidate!==brief.candidate||a.revision!==brief.revision||a.decision!=='approved'||!filled(a.actualUserMessage)||!filled(a.date))fail('explicit user approval of this revision required');}catch(e){fail('receipt or approval missing: '+e.message)}
}
console.log(JSON.stringify({stage,structuralPass:issues.length===0,issues,receiptHash,artisticQuality:'human review only',approvalAuthenticity:'requires human verification'},null,2));if(issues.length)process.exitCode=1;
