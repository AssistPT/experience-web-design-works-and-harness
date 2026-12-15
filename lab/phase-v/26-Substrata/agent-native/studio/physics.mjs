import R from './deps/node_modules/@dimforge/rapier3d-compat/rapier.mjs';
import fs from 'node:fs';import {createHash} from 'node:crypto';import {fileURLToPath} from 'node:url';
await R.init();
export function simulate(){const world=new R.World({x:0,y:-5.5,z:0});world.timestep=1/480;world.numSolverIterations=12;
 const floor=world.createRigidBody(R.RigidBodyDesc.fixed().setTranslation(0,-.11,0));world.createCollider(R.ColliderDesc.cuboid(5,.1,5).setRestitution(.48),floor);
 const list=[];for(let i=0;i<18;i++){const a=i*Math.PI*2/18,rad=1.4+(i%3)*.26;const b=world.createRigidBody(R.RigidBodyDesc.dynamic().setCcdEnabled(true).setTranslation(Math.cos(a)*rad,1.1+(i%5)*.58,Math.sin(a)*rad).setLinvel(-Math.sin(a)*.65,.15,Math.cos(a)*.65));world.createCollider(R.ColliderDesc.ball(.105).setRestitution(.52).setFriction(.45),b);list.push(b)}
 const samples=[];let minY=Infinity;for(let f=0;f<=120;f++){if(f)for(let i=0;i<16;i++)world.step();const row=list.map(b=>{const p=b.translation();minY=Math.min(minY,p.y);return [p.x,p.y,p.z].map(x=>+x.toFixed(6))});samples.push(row)}
 const result={schema:1,engine:'Rapier 0.19.3',hz:480,fps:30,seconds:4,bodies:list.length,samples,minY};world.free();if(minY<.07||!samples.flat(2).every(Number.isFinite))throw Error('physics invalid minY='+minY+' finite='+samples.flat(2).every(Number.isFinite));return result}
if(process.argv[1]===fileURLToPath(import.meta.url)){const a=simulate(),b=simulate(),str=JSON.stringify(a);if(str!==JSON.stringify(b))throw Error('non deterministic');fs.writeFileSync(process.argv[2],str+'\n',{flag:'wx'});console.log(JSON.stringify({bodies:a.bodies,frames:a.samples.length,minY:a.minY,sha256:createHash('sha256').update(str).digest('hex'),repeat:true}))}

