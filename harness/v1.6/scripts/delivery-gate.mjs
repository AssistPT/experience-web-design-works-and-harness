import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const [mode='progress',file='delivery.json']=process.argv.slice(2);
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const root=path.dirname(path.resolve(file)),issues=[];
const fail=s=>issues.push(s);
const filled=v=>typeof v==='string'&&v.trim().length>0;
let d;
try{d=JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,''))}catch(e){fail('delivery: '+e.message)}
const hashes={};
function artifact(a,role){
 if(!a||!filled(a.path)||!filled(a.sha256)||!/^[a-f0-9]{64}$/i.test(a.sha256)){fail(role+': path and SHA256 required');return}
 try{const p=fs.realpathSync(path.resolve(root,a.path));if(!p.startsWith(fs.realpathSync(root)+path.sep)||!fs.statSync(p).isFile())throw Error('invalid path');
 const b=fs.readFileSync(p),h=sha(b);if(h!==a.sha256.toLowerCase())throw Error('hash mismatch');hashes[role]=h;
 if(['previous','current','reference'].includes(role)){if(!b.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10]))||b.toString('ascii',12,16)!=='IHDR')throw Error('PNG required');if(b.readUInt32BE(16)<640||b.readUInt32BE(20)<360)throw Error('image too small');if(role==='current'&&mode==='release'&&(b.readUInt32BE(16)<1920||b.readUInt32BE(20)<1080))throw Error('native 1080p minimum');}
 }catch(e){fail(role+': '+e.message)}
}
if(!['progress','release'].includes(mode))fail('invalid mode');
let improvements=0,regressions=0;
if(d){
 for(const k of ['candidate','revision','scope','changes','referenceStatus','comparisonMethod','artisticReview','limitations','nextObjective'])if(!filled(d[k]))fail('missing '+k);
 if(!['work-in-progress','rejected','approved'].includes(d.status))fail('invalid status');
 for(const k of ['previous','current','comparison','metrics','sourceManifest'])artifact(d.evidence?.[k],k);
 if(hashes.previous&&hashes.previous===hashes.current)fail('identical previous/current evidence');
 if(d.evidence?.reference)artifact(d.evidence.reference,'reference');
 const master=d.editableMaster;
 if(!master||!filled(master.location)||!Number.isSafeInteger(master.bytes)||master.bytes<=0||!/^[a-f0-9]{64}$/i.test(master.sha256||'')||!filled(master.availability))fail('editable master location, bytes, sha256 and availability required');
 if(!Array.isArray(d.measurements)||!d.measurements.length)fail('measurements required');
 else for(const m of d.measurements){
 if(!filled(m.name)||!filled(m.unit)||!filled(m.method)||!Number.isFinite(m.before)||!Number.isFinite(m.after)||!Number.isFinite(m.tolerance)||m.tolerance<0||!['lower','higher'].includes(m.direction)){fail('invalid measurement');continue}
 const delta=(m.after-m.before)*(m.direction==='lower'?-1:1);
 if(delta>m.tolerance)improvements++;
 if(delta< -m.tolerance){regressions++;if(!filled(m.tradeoff))fail('unexplained regression: '+m.name)}
 }
 if(d.status==='approved'&&mode!=='release')fail('approval requires release gate');
 if(mode==='release'){
 if(d.status!=='approved')fail('release not approved');
 if(!hashes.reference)fail('locked approved reference missing');
 if(regressions)fail('unresolved numeric regressions');
 if(!improvements)fail('no measurable improvement');
 if(!d.userApproval||!filled(d.userApproval.message)||!filled(d.userApproval.date)||d.userApproval.revision!==d.revision||d.userApproval.currentSha256!==hashes.current||d.userApproval.referenceSha256!==hashes.reference)fail('explicit approval of exact current/reference evidence required');
 }
}
console.log(JSON.stringify({mode,structuralPass:issues.length===0,status:d?.status,improvements,regressions,issues,limitations:'Checks files, hashes, dimensions and declared metrics. Does not authenticate approval, verify local-only master bytes, or measure artistic equivalence.'},null,2));
if(issues.length)process.exitCode=1;
