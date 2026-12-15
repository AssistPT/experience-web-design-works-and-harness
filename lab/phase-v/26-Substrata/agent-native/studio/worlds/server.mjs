import fs from 'node:fs';import path from 'node:path';import http from 'node:http';import {fileURLToPath} from 'node:url';import {DEFAULT,validate} from './contract.mjs';
const here=path.dirname(fileURLToPath(import.meta.url)),studio=path.resolve(here,'..'),port=Number(process.argv[2]??8770),workspace=path.resolve(process.argv[3]??path.join(here,'.local')),state=path.join(workspace,'project.json');
fs.mkdirSync(workspace,{recursive:true});if(!fs.existsSync(state))fs.writeFileSync(state,JSON.stringify({rev:0,project:validate(DEFAULT)},null,2)+'\n',{flag:'wx'});
const assets={'observatory.glb':path.join(studio,'generated/observatory.glb'),'turbine.glb':path.resolve(studio,'../../assets/turbine.glb'),'growth.glb':path.resolve(studio,'../../assets/growth.glb'),'strata.glb':path.resolve(studio,'../../assets/strata.glb'),'studio.hdr':path.join(studio,'generated/studio.hdr')};
const fixed=new Set(['editor.html','editor.mjs','experience.html','experience.mjs','runtime.mjs','contract.mjs','style.css']);
const mime={'.html':'text/html; charset=utf-8','.mjs':'text/javascript','.js':'text/javascript','.css':'text/css','.json':'application/json','.glb':'model/gltf-binary','.hdr':'application/octet-stream'};
function current(){let x=JSON.parse(fs.readFileSync(state,'utf8'));return{rev:x.rev,project:validate(x.project)}}
function json(res,status,x){res.writeHead(status,{'Content-Type':'application/json','Cache-Control':'no-store'});res.end(JSON.stringify(x))}
const server=http.createServer(async(req,res)=>{try{const origin='http://127.0.0.1:'+server.address().port;if(req.headers.host!==origin.slice(7)){json(res,403,{error:'host'});return}const u=new URL(req.url,origin);
 if(u.pathname==='/api/project'){if(req.method==='GET'){json(res,200,current());return}if(req.method!=='POST'||req.headers.origin!==origin||!String(req.headers['content-type']).startsWith('application/json')){json(res,403,{error:'origin/method'});return}
 let body='';for await(const c of req){body+=c;if(body.length>131072){json(res,413,{error:'size'});return}}const x=JSON.parse(body),old=current();if(x.rev!==old.rev){json(res,409,{error:'revision conflict',current:old});return}const v={rev:old.rev+1,project:validate(x.project)},tmp=state+'.'+process.pid+'.tmp';fs.writeFileSync(tmp,JSON.stringify(v,null,2)+'\n',{flag:'wx'});fs.renameSync(tmp,state);json(res,200,v);return}
 if(req.method!=='GET'){json(res,405,{error:'method'});return}let n=decodeURIComponent(u.pathname.slice(1))||'editor.html';if(n==='favicon.ico'){res.writeHead(204);res.end();return}if(n==='project.json'){json(res,200,current().project);return}
 let f;if(fixed.has(n))f=path.join(here,n);else if(n.startsWith('assets/')&&Object.hasOwn(assets,n.slice(7)))f=assets[n.slice(7)];else if(n.startsWith('three/')){let base=path.join(studio,'deps/node_modules/three');f=path.resolve(base,n.slice(6));if(!f.startsWith(base+path.sep)||!fs.realpathSync(f).startsWith(fs.realpathSync(base)+path.sep))throw Error('path escape')}else{json(res,404,{error:'not found'});return}
 if(!fs.statSync(f).isFile())throw Error('not file');res.writeHead(200,{'Content-Type':mime[path.extname(f)]??'application/octet-stream','Cache-Control':'no-store'});fs.createReadStream(f).pipe(res);
 }catch(e){json(res,400,{error:e.message})}});
server.listen(port,'127.0.0.1',()=>console.log('WORLD_URL=http://127.0.0.1:'+server.address().port));

