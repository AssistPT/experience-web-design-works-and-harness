import fs from 'node:fs';import path from 'node:path';import {rng,need,json,sha} from './common.mjs';
export const SPEC={seed:62219,particles:256,frames:36,fps:12,hz:120,seconds:3,restitution:.52,drag:.26,gravity:3.8,floor:.12,sphere:{x:0,y:.8,z:0,r:1.3}};
export function bounce(v,n,e){const d=v[0]*n[0]+v[1]*n[1]+v[2]*n[2];return d<0?v.map((x,i)=>x-(1+e)*d*n[i]):v}
export function simulate(spec=SPEC){
 const {particles,frames,fps,hz,gravity,drag,restitution,floor,sphere,seed}=spec;need(Number.isInteger(hz/fps)&&particles>0&&frames>0&&restitution>=0&&restitution<=1,'invalid simulation');const rnd=rng(seed),p=[],v=[],events=[],out=Buffer.alloc(particles*frames*12);let maxPenetration=0,contacts=0,framesWithContact=0,step=0;
 for(let i=0;i<particles;i++){const a=rnd()*Math.PI*2,r=1.6+rnd()*2.6;p.push([Math.cos(a)*r,.4+rnd()*3.5,Math.sin(a)*r]);v.push([-Math.sin(a)*(.8+rnd()*1.3),-.5+rnd()*1.3,Math.cos(a)*(.8+rnd()*1.3)])}
 for(let f=0;f<frames;f++){let energy=0,count=0;
 for(let sub=0;sub<hz/fps;sub++,step++){let dt=1/hz;for(let i=0;i<particles;i++){let q=p[i],w=v[i],r=Math.hypot(q[0],q[2])+1e-6;w[0]+=(-.65*q[0]/r-.85*q[2]/r-drag*w[0])*dt;w[1]+=(-gravity+.32*Math.sin(step*dt*5+r)-drag*w[1])*dt;w[2]+=(-.65*q[2]/r+.85*q[0]/r-drag*w[2])*dt;for(let k=0;k<3;k++)q[k]+=w[k]*dt;
 if(q[1]<floor){energy+=Math.max(0,-w[1]);count++;contacts++;q[1]=floor;v[i]=w=bounce(w,[0,1,0],restitution);w[0]*=.92;w[2]*=.92}
 const d=[q[0]-sphere.x,q[1]-sphere.y,q[2]-sphere.z],len=Math.hypot(...d);if(len<sphere.r&&len>1e-8){const n=d.map(x=>x/len);const dot=w.reduce((s,x,k)=>s+x*n[k],0);energy+=Math.max(0,-dot);count++;contacts++;for(let k=0;k<3;k++)q[k]=[sphere.x,sphere.y,sphere.z][k]+n[k]*sphere.r;v[i]=w=bounce(w,n,restitution)}
 if(q[1]<floor){q[1]=floor;v[i][1]=Math.abs(v[i][1])*restitution}
 const pen=Math.max(0,sphere.r-Math.hypot(q[0]-sphere.x,q[1]-sphere.y,q[2]-sphere.z),floor-q[1]);maxPenetration=Math.max(maxPenetration,pen);need(q.every(Number.isFinite)&&w.every(Number.isFinite),'nonfinite simulation')
 }}
 if(count)framesWithContact++;events.push({frame:f,time:f/fps,contacts:count,energy:+energy.toFixed(5)});for(let i=0;i<particles;i++)for(let k=0;k<3;k++)out.writeFloatLE(p[i][k],((f*particles+i)*3+k)*4);
 }
 need(contacts>0&&maxPenetration<.08,'collision constraints failed '+maxPenetration);return {out,meta:{...spec,steps:step,contacts,framesWithContact,maxPenetration,events,sha256:sha(out),coordinateSystem:'Y up / local scene units',layout:'little-endian float32 [frame,particle,xyz]'}}
}
export function simulationStage(out){const a=simulate(),b=simulate();need(a.out.equals(b.out),'simulation non-deterministic');fs.writeFileSync(path.join(out,'particles.bin'),a.out);json(path.join(out,'particles.json'),a.meta);return a.meta}
export function synth(meta,sampleRate=48000){
 const n=Math.round(meta.seconds*sampleRate),wav=Buffer.alloc(44+n*4);wav.write('RIFF',0);wav.writeUInt32LE(wav.length-8,4);wav.write('WAVEfmt ',8);wav.writeUInt32LE(16,16);wav.writeUInt16LE(1,20);wav.writeUInt16LE(2,22);wav.writeUInt32LE(sampleRate,24);wav.writeUInt32LE(sampleRate*4,28);wav.writeUInt16LE(4,32);wav.writeUInt16LE(16,34);wav.write('data',36);wav.writeUInt32LE(n*4,40);
 let peak=0,sum=0;const rnd=rng(427);for(let i=0;i<n;i++){let t=i/sampleRate,fade=Math.min(1,t/.18,(meta.seconds-t)/.24),pulse=0;for(const e of meta.events){let age=t-e.time;if(age>=0&&age<.18)pulse+=Math.min(.14,e.energy*.003)*Math.exp(-age*30)*Math.sin(2*Math.PI*(310+180*age)*age)}let base=.13*Math.sin(2*Math.PI*48*t)+.055*Math.sin(2*Math.PI*(96*t+2*t*t))+.037*Math.sin(2*Math.PI*144*t+.6*Math.sin(2*Math.PI*1.1*t))+pulse+(rnd()-.5)*.023;for(let c=0;c<2;c++){const s=fade*(base+.025*Math.sin(2*Math.PI*(191+c*4)*t));need(Math.abs(s)<1,'audio clipped');peak=Math.max(peak,Math.abs(s));sum+=s*s;wav.writeInt16LE(Math.round(s*32767),44+i*4+c*2)}}
 return {wav,stats:{sampleRate,channels:2,samples:n,duration:n/sampleRate,peak,rms:Math.sqrt(sum/(2*n)),synchronizedEvents:meta.events.filter(x=>x.contacts>0).length}}
}
