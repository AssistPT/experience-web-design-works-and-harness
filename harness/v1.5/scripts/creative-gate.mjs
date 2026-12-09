import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';
const stage=process.argv[2]||'concept',root=path.resolve(process.argv[3]||'.'),issues=[],evidence={};let review;
const read=f=>JSON.parse(fs.readFileSync(path.join(root,f),'utf8')),hash=f=>crypto.createHash('sha256').update(fs.readFileSync(path.join(root,f))).digest('hex');
const filled=v=>typeof v==='string'&&v.trim().length>0;
const file=(f,visual=false)=>{if(!filled(f)||path.isAbsolute(f)||!path.resolve(root,f).startsWith(root+path.sep)){issues.push('unsafe/missing evidence path');return;}try{const p=path.join(root,f),s=fs.statSync(p);if(!s.isFile()||!s.size)throw Error();if(visual){const b=fs.readFileSync(p);const png=b.length>1000&&b.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10])),jpg=b.length>1000&&b[0]===255&&b[1]===216,webp=b.length>1000&&b.toString('ascii',0,4)==='RIFF'&&b.toString('ascii',8,12)==='WEBP';if(!png&&!jpg&&!webp)throw Error()}evidence[f]=hash(f)}catch{issues.push('missing/invalid evidence '+f)}};
try{review=read('preproduction/creative-review.json');file('preproduction/creative-review.json')}catch{issues.push('missing creative-review.json')}
if(review){
if(!['immersive-3d','non-3d'].includes(review.medium))issues.push('explicit medium required: immersive-3d or non-3d');
if(review.medium==='immersive-3d'){
 const lab=review.assetLab||{};
 for(const k of ['editableSource','provenance','review','optimizedAsset'])file(lab[k]);
 if(!/\.(blend|hip|hiplc|c4d|ma|mb)$/i.test(lab.editableSource||''))issues.push('editable DCC source required');
 if(!/\.(glb|gltf)$/i.test(lab.optimizedAsset||''))issues.push('optimized 3D asset required');
 for(const k of ['beauty','clay','macro','wireframe','webParity'])file(lab[k],true);
 const timeline=lab.timeline||[];
 for(const p of [0,.25,.5,.75,1]){const a=timeline.filter(x=>x.progress===p);if(a.length!==1)issues.push('exact timeline frame required '+p);else file(a[0].file,true)}
 if(new Set(timeline.map(x=>evidence[x.file])).size<5)issues.push('distinct fixed-progress frames required');
 if(![lab.sourceType,lab.materialReview,lab.geometryReview,lab.motionReview,lab.parityReview,lab.limitations].every(filled))issues.push('asset review and limitations required');
}

if(!filled(review.brief)||!filled(review.baseline)||!review.applicationEntries?.length)issues.push('brief, baseline and application entries required');
for(const f of review.applicationEntries||[]){if(!filled(f)||path.isAbsolute(f)||!path.resolve(root,f).startsWith(root+path.sep)||!(/\.(html|js|jsx|ts|tsx|vue|svelte|astro)$/.test(f)))issues.push('invalid application entry')}
const refs=review.references||[];if(refs.length<2)issues.push('at least two deep references');if(new Set(refs.map(r=>r.id)).size!==refs.length)issues.push('duplicate reference ids');let visualRefs=0;
for(const r of refs){if(![r.id,r.url,r.date,r.observation,r.authorClaim,r.inference,r.composition,r.motion,r.material,r.interaction,r.transfer,r.acceptance,r.reject].every(filled))issues.push('incomplete transfer card '+r.id);if(r.access==='visual'){if(!filled(r.viewport)||!filled(r.action)||!Array.isArray(r.frames)||r.frames.length<3||new Set(r.frames).size<3)issues.push('reference needs actual sequence '+r.id);else{visualRefs++;r.frames.forEach(f=>file(f,true));if(new Set(r.frames.map(f=>evidence[f])).size<3)issues.push('duplicate reference frames '+r.id)}}else if(r.access==='text-only'){if(!filled(r.blocker))issues.push('text-only access must disclose blocker '+r.id)}else issues.push('reference access unspecified '+r.id)}
if(visualRefs<2)issues.push('visual calibration incomplete: need two actual visual sequences');
const dirs=review.directions||[];if(dirs.length<2||new Set(dirs.map(d=>d.id)).size!==dirs.length||!dirs.some(d=>d.id===review.selected))issues.push('two distinct full directions and selection required');
for(const d of dirs){if(![d.id,d.concept,d.grid,d.typography,d.paletteLight,d.assetStrategy,d.motionArc,d.commercialFlow].every(filled))issues.push('incomplete direction '+d.id);const frames=d.frames||[];for(const phase of ['opening','middle','closing'])if(!frames.some(f=>f.phase===phase))issues.push('missing '+phase+' in '+d.id);frames.forEach(f=>file(f.file,true));if(new Set(frames.map(f=>evidence[f.file])).size<3)issues.push('duplicate styleframes '+d.id)}
if(!filled(review.selectionReason)||!filled(review.rejectedReason))issues.push('selection/rejection reasons required');
const c=review.calibration||{};if(![c.referenceId,c.description,c.actualAssets,c.critique,c.reverseObservation,c.mobileObservation,c.correction].every(filled)||!refs.some(r=>r.id===c.referenceId))issues.push('calibration incomplete');for(const phase of ['start','mid','end','return','mobile']){if(!c.frames?.[phase])issues.push('missing calibration '+phase);else file(c.frames[phase],true)}if(new Set(['start','mid','end'].map(k=>evidence[c.frames?.[k]])).size<3)issues.push('calibration states identical');
if(!review.tasks?.length||!review.budgets||!Number.isFinite(review.budgets.initialTransferKB)||review.budgets.initialTransferKB<=0)issues.push('tasks and pre-set budgets required');
}
let receiptHash=null;const receiptPath='preproduction/creative-receipt.json';
if(!['concept','authorize','verify'].includes(stage))issues.push('unknown stage');
if(stage==='concept'&&review?.applicationEntries?.some(f=>fs.existsSync(path.join(root,f))))issues.push('full application already exists; no retroactive concept receipt');
if(stage!=='concept'&&!issues.length){try{const old=read(receiptPath);if(JSON.stringify(old.evidence)!==JSON.stringify(evidence)||old.selected!==review.selected)issues.push('concept evidence changed');receiptHash=hash(receiptPath);const a=read('preproduction/direction-approval.json');if(a.receiptHash!==receiptHash||a.selected!==review.selected||!['approved','delegated'].includes(a.decision)||!filled(a.actualUserMessage)||!filled(a.date))issues.push('actual explicit direction approval/delegation required');}catch{issues.push('missing receipt or approval record')}}
if(!issues.length&&stage==='concept'){if(fs.existsSync(path.join(root,receiptPath)))issues.push('receipt already exists; use a new concept revision rather than overwrite');else fs.writeFileSync(path.join(root,receiptPath),JSON.stringify({selected:review.selected,evidence,date:new Date().toISOString(),artisticApproval:'pending'},null,2))}
console.log(JSON.stringify({stage,structuralPass:!issues.length,issues,artisticQuality:'not machine-assessed',receiptHash},null,2));if(issues.length)process.exitCode=1;
