import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import {spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {performance} from 'node:perf_hooks';

const here=path.dirname(fileURLToPath(import.meta.url)), root=path.resolve(here,'..');
const sha=b=>createHash('sha256').update(b).digest('hex');
const inventory=JSON.parse(fs.readFileSync(path.join(root,'evidence','manifest.json'),'utf8'));
const assets=['strata','strata-lod','growth','growth-lod','turbine'];
const tool={id:'lookdev.review',schema:1,backend:['node','Three.js','Chromium (optional capture)'],inputs:{asset:assets,out:'new directory',lib:'portable lib directory; capture only',browser:'absolute Chromium executable; capture only'},outputs:['original.glb','variant.glb','review.html','manifest.json','preview.png (capture only)'],scope:'material-only study, not world or artistic approval'};
function need(ok,msg){if(!ok)throw Error(msg)}
function glb(b){
 need(b.length>=20&&b.toString('ascii',0,4)==='glTF'&&b.readUInt32LE(4)===2&&b.readUInt32LE(8)===b.length,'invalid GLB header');
 let off=12, chunks=[];
 while(off<b.length){need(off+8<=b.length,'truncated chunk');let n=b.readUInt32LE(off),type=b.readUInt32LE(off+4);need(n%4===0&&off+8+n<=b.length,'invalid chunk length');chunks.push({type,data:b.subarray(off+8,off+8+n)});off+=8+n}
 need(chunks.length===2&&chunks[0].type===0x4e4f534a&&chunks[1].type===0x004e4942,'only self-contained two-chunk GLB supported');
 let j=JSON.parse(chunks[0].data.toString('utf8'));need(j.asset?.version==='2.0'&&j.buffers?.length===1&&!j.buffers[0].uri&&!(j.images??[]).some(i=>i.uri),'external resources unsupported');
 need(j.buffers[0].byteLength<=chunks[1].data.length&&chunks[1].data.length-j.buffers[0].byteLength<=3,'invalid BIN length');
 return {j,bin:chunks[1].data};
}
function encode(j,bin){
 let json=Buffer.from(JSON.stringify(j)),pad=(4-json.length%4)%4;json=Buffer.concat([json,Buffer.alloc(pad,32)]);
 let out=Buffer.alloc(12+8+json.length+8+bin.length);out.write('glTF');out.writeUInt32LE(2,4);out.writeUInt32LE(out.length,8);out.writeUInt32LE(json.length,12);out.writeUInt32LE(0x4e4f534a,16);json.copy(out,20);let o=20+json.length;out.writeUInt32LE(bin.length,o);out.writeUInt32LE(0x004e4942,o+4);bin.copy(out,o+8);return out;
}
function stats(j){return {meshes:j.meshes?.length??0,materials:j.materials?.length??0,primitives:(j.meshes??[]).flatMap(m=>m.primitives).length,accessors:j.accessors?.length??0}}
function source(asset){
 need(assets.includes(asset),'unknown asset');let name='assets/'+asset+'.glb', b=fs.readFileSync(path.join(root,name)), record=inventory.files.find(x=>x.path===name);need(record&&record.bytes===b.length&&record.sha256===sha(b),'source differs from canonical evidence');return b;
}
const preview=fs.readFileSync(path.join(here,'review.html'),'utf8');
function artifact(out,name){const b=fs.readFileSync(path.join(out,name));return {path:name,bytes:b.length,sha256:sha(b)}}
function writeManifest(out,m){fs.writeFileSync(path.join(out,'manifest.json'),JSON.stringify(m,null,2)+'\n',{flag:'wx'})}
function prepare(asset,out){
 const b=source(asset), {j,bin}=glb(b), original=structuredClone(j);need(j.materials?.length>0,'no materials');
 for(const m of j.materials){const p=m.pbrMetallicRoughness??={};need(!p.baseColorTexture&&!p.metallicRoughnessTexture,'textured materials unsupported');p.baseColorFactor=[0.14,0.43,0.48,1];p.metallicFactor=0.65;p.roughnessFactor=0.32;}
 const variant=encode(j,bin), parsed=glb(variant);
 const withoutMaterials=x=>{let y=structuredClone(x);delete y.materials;return JSON.stringify(y)};
 need(withoutMaterials(original)===withoutMaterials(parsed.j)&&sha(bin)===sha(parsed.bin),'geometry invariance failed');
 fs.mkdirSync(out); // exclusive, never overwrite a previous run
 fs.writeFileSync(path.join(out,'original.glb'),b);fs.writeFileSync(path.join(out,'variant.glb'),variant);fs.writeFileSync(path.join(out,'review.html'),preview);
 return {schema:1,recipe:tool.id,asset,sourceSha256:sha(b),geometryBinSha256:sha(bin),geometryUnchanged:true,original:stats(original),variant:stats(parsed.j),artApproved:false,productionAuthorized:false,artifacts:['original.glb','variant.glb','review.html'].map(n=>artifact(out,n))};
}
function safeFile(base,rel){let p=path.resolve(base,rel),b=fs.realpathSync(base);need(p.startsWith(base+path.sep),'invalid path');let real=fs.realpathSync(p);need(real.startsWith(b+path.sep)&&fs.statSync(real).isFile(),'invalid file');return real}
async function capture(out,lib,browser){
 need(path.isAbsolute(browser)&&fs.statSync(browser).isFile(),'browser executable required');lib=fs.realpathSync(lib);
 need(fs.existsSync(path.join(lib,'build','three.module.js'))&&fs.existsSync(path.join(lib,'examples','jsm','loaders','GLTFLoader.js')),'portable Three library missing');
 let proof=null;const server=http.createServer((req,res)=>{try{
 let u=new URL(req.url,'http://localhost');
 if(req.method==='POST'&&u.pathname==='/proof'){let body='';req.on('data',c=>{body+=c;if(body.length>4096)req.destroy()});req.on('end',()=>{try{proof=JSON.parse(body);res.end('ok')}catch{res.writeHead(400);res.end()}});return}
 need(req.method==='GET','method');let name=decodeURIComponent(u.pathname.slice(1));let file;
 if(name.startsWith('lib/'))file=safeFile(lib,name.slice(4));else{need(['review.html','original.glb','variant.glb'].includes(name),'not allowed');file=safeFile(out,name)}
 res.setHeader('Content-Type',name.endsWith('.js')?'text/javascript':name.endsWith('.html')?'text/html; charset=utf-8':'application/octet-stream');fs.createReadStream(file).pipe(res)
 }catch{res.writeHead(404);res.end()}});
 await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(0,'127.0.0.1',resolve)});
 const profile=path.join(out,'.browser-profile'), screenshot=path.join(out,'preview.png');
 try{
 const args=['--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--use-angle=swiftshader','--enable-unsafe-swiftshader','--hide-scrollbars','--window-size=1200,800','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'];
 const child=spawn(browser,args,{shell:false,stdio:['ignore','ignore','pipe'],windowsHide:true});let stderr='',spawnError;child.stderr.on('data',x=>stderr=(stderr+x).slice(-3000));child.on('error',e=>spawnError=e);
 const sleep=ms=>new Promise(r=>setTimeout(r,ms));
 async function wait(fn,label,ms=25000){const until=Date.now()+ms;while(Date.now()<until){if(spawnError)throw spawnError;let x=await fn();if(x)return x;await sleep(100)}throw Error(label+'; '+stderr)}
 let ws;
 try{
 const port=await wait(()=>{try{return Number(fs.readFileSync(path.join(profile,'DevToolsActivePort'),'utf8').split(/\r?\n/)[0])||0}catch{return 0}},'DevTools port unavailable');
 const target=await wait(async()=>{try{return (await (await fetch('http://127.0.0.1:'+port+'/json/list',{signal:AbortSignal.timeout(1000)})).json()).find(t=>t.type==='page')}catch{return null}},'page target unavailable');
 ws=new WebSocket(target.webSocketDebuggerUrl);await new Promise((resolve,reject)=>{let t=setTimeout(()=>reject(Error('DevTools connection timeout')),5000);ws.addEventListener('open',()=>{clearTimeout(t);resolve()},{once:true});ws.addEventListener('error',()=>{clearTimeout(t);reject(Error('DevTools connection failed'))},{once:true})});
 let id=0;const pending=new Map();ws.addEventListener('message',e=>{let m=JSON.parse(e.data);if(pending.has(m.id)){let f=pending.get(m.id);pending.delete(m.id);f(m)}});
 function send(method,params={}){return new Promise((resolve,reject)=>{let n=++id,t=setTimeout(()=>{pending.delete(n);reject(Error(method+' timeout'))},10000);pending.set(n,m=>{clearTimeout(t);m.error?reject(Error(JSON.stringify(m.error))):resolve(m.result)});ws.send(JSON.stringify({id:n,method,params}))})}
 await send('Page.enable');await send('Emulation.setDeviceMetricsOverride',{width:1200,height:800,deviceScaleFactor:1,mobile:false});
 await send('Page.navigate',{url:'http://127.0.0.1:'+server.address().port+'/review.html'});
 await wait(()=>proof,'render proof missing');need(proof?.ok===true&&proof.meshes?.every(x=>x>0)&&proof.calls>0&&proof.triangles>0,'render proof failed '+JSON.stringify(proof));
 const shot=await send('Page.captureScreenshot',{format:'png',fromSurface:true,captureBeyondViewport:false});fs.writeFileSync(screenshot,Buffer.from(shot.data,'base64'));
 try{await send('Browser.close')}catch{}
 }finally{if(ws)ws.close();if(child.exitCode===null)child.kill()}

 let png=fs.readFileSync(screenshot);need(png.length>1000&&png.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10]))&&png.readUInt32BE(16)===1200&&png.readUInt32BE(20)===800,'invalid screenshot');
 return {proof,artifact:artifact(out,'preview.png')};
 }finally{server.closeAllConnections();await new Promise(r=>server.close(r));try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:3,retryDelay:100})}catch{}}
}
function options(args){let o={};while(args.length){let k=args.shift(),v=args.shift();need(['--asset','--out','--lib','--browser'].includes(k)&&v&&!v.startsWith('--')&&!Object.hasOwn(o,k),'invalid option '+k);o[k]=v}return o}
async function main(){
 let [cmd,...args]=process.argv.slice(2);if(cmd==='list'&&!args.length)return {schema:1,tools:[{id:tool.id,description:'Verified material variant and optional native Three.js preview'}]};
 if(cmd==='describe'&&args.join(' ')===tool.id)return tool;
 if(cmd==='inspect'&&args.length===1){let b=source(args[0]),g=glb(b);return {asset:args[0],sha256:sha(b),binSha256:sha(g.bin),...stats(g.j)}}
 need(cmd==='review','commands: list | describe lookdev.review | inspect ASSET | review --asset ASSET --out NEW_DIR [--lib DIR --browser EXE]');
 let o=options(args);need(o['--asset']&&o['--out']&&Boolean(o['--lib'])===Boolean(o['--browser']),'missing or unmatched options');
 let out=path.resolve(o['--out']);need(!out.startsWith(path.join(root,'assets')+path.sep)&&!out.startsWith(path.join(root,'evidence')+path.sep),'protected output path');
 let t=performance.now(),m=prepare(o['--asset'],out);
 try{if(o['--lib']){let result=await capture(out,o['--lib'],o['--browser']);m.preview=result.proof;m.artifacts.push(result.artifact)}else m.preview={status:'not requested'};
 m.status='pass';}catch(e){m.status='failed';m.error=e.message;process.exitCode=1}
 m.elapsedMs=Math.round(performance.now()-t);writeManifest(out,m);return m;
}
try{console.log(JSON.stringify(await main(),null,2))}catch(e){console.error(JSON.stringify({status:'failed',error:e.message}));process.exitCode=1}
