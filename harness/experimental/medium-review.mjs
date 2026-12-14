// Experimental non-production evidence verifier. No aesthetic or release authorization.
import fs from 'node:fs';import path from 'node:path';import {createHash} from 'node:crypto';import {pathToFileURL} from 'node:url';
const sha=b=>createHash('sha256').update(b).digest('hex');
export function verify(root,receipt){
 const errors=[],fail=m=>errors.push(m),seen=new Set(),byPath=new Map(),rr=fs.realpathSync(root);
 if(receipt.schema!==1||receipt.status!=='research'||receipt.artApproval!==false||receipt.releaseAuthorized!==false)fail('Research only: approval and release cannot be granted here');
 if(!receipt.hypothesis||!receipt.medium||!receipt.baselineCommit||!receipt.limitations?.length)fail('Missing hypothesis, medium, baseline or limitations');
 if(!Array.isArray(receipt.files)||!receipt.files.length)fail('Missing evidence inventory');
 for(const f of receipt.files||[]){try{
   if(typeof f.path!=='string'||path.isAbsolute(f.path)||f.path.split(/[\\/]/).includes('..')||seen.has(f.path))throw Error('unsafe or duplicate path');
   seen.add(f.path);const p=fs.realpathSync(path.resolve(rr,f.path));if(!p.startsWith(rr+path.sep))throw Error('outside experiment');const b=fs.readFileSync(p);if(b.length!==f.bytes||sha(b)!==f.sha256)throw Error('hash or size mismatch');if(!f.provenance)throw Error('missing provenance');byPath.set(f.path,f);
 }catch(e){fail(f.path+': '+e.message)}}
 const requireFile=p=>{if(!byPath.has(p))fail('Unverified evidence '+p)};
 const chapters=receipt.chapters||[];if(chapters.length<3||new Set(chapters.map(x=>x.id)).size!==chapters.length)fail('Need >=3 distinct chapters');
 const hashes=new Set();for(const c of chapters){if(!c.purpose||!c.action||!c.fallback||!c.layers?.length)fail('Missing scene semantics '+c.id);for(const p of c.layers||[])requireFile(p);requireFile(c.start);requireFile(c.intermediate);const a=byPath.get(c.start)?.sha256,b=byPath.get(c.intermediate)?.sha256;if(!a||!b||a===b)fail('No differentiated state evidence '+c.id);if(a&&hashes.has(a))fail('Repeated chapter start '+c.id);if(a)hashes.add(a)}
 requireFile(receipt.qa);requireFile(receipt.comparison);if(!receipt.userAction?.description||!receipt.userAction?.evidence)fail('Missing user action');else requireFile(receipt.userAction.evidence);
 if(!receipt.referenceTransfers?.every(x=>x.source&&x.observation&&x.transfer&&x.limit)||!receipt.referenceTransfers?.length)fail('Missing reference transfers');
 try{const c=JSON.parse(fs.readFileSync(path.resolve(rr,receipt.comparison),'utf8'));if(c.results?.length<2||c.results.some(x=>x.runs?.length<3||x.runs.some(r=>r.errors?.length||r.final!==3||!Number.isFinite(r.p95Ms)||!Number.isFinite(r.decodedResourceBytes))))fail('Comparison incomplete or errors');if(!c.keyboardResize?.state||c.keyboardResize.state.share!==100)fail('Interaction/resize evidence missing')}catch(e){fail('Comparison unreadable: '+e.message)}
 try{const q=JSON.parse(fs.readFileSync(path.resolve(rr,receipt.qa),'utf8'));if(q.results?.length<3||q.results.some(x=>x.errors?.length||x.idleDraws!==0||!x.reduced||x.layout?.horizontalOverflow)||q.fallback?.sections<3)fail('Browser QA incomplete')}catch(e){fail('QA unreadable: '+e.message)}
 return {pass:errors.length===0,errors,verifiedFiles:byPath.size,scope:'structural research evidence only; never artistic approval'};
}
if(process.argv[1]&&import.meta.url===pathToFileURL(path.resolve(process.argv[1])).href){const file=path.resolve(process.argv[2]||'medium-receipt.json'),root=path.dirname(file),r=JSON.parse(fs.readFileSync(file,'utf8'));const v=verify(root,r);console.log(JSON.stringify(v,null,2));if(process.argv.includes('--self-test')&&v.pass){const badHash=structuredClone(r);badHash.files[0].sha256='0'.repeat(64);const dup=structuredClone(r);dup.chapters[1].start=dup.chapters[0].start;const missing=structuredClone(r);missing.files=missing.files.filter(f=>f.path!==missing.qa);const promote=structuredClone(r);promote.artApproval=true;const traversal=structuredClone(r);traversal.files.push({path:'../outside',bytes:0,sha256:'',provenance:'test'});const tests=[badHash,dup,missing,promote,traversal].map(x=>!verify(root,x).pass);console.log(JSON.stringify({adversarialRejected:tests.filter(Boolean).length,total:tests.length}));if(tests.some(x=>!x))process.exitCode=1}if(!v.pass)process.exitCode=1}
