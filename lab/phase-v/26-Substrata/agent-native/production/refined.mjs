import {AFTERLIGHT} from './projects.mjs';import {mat} from './schema.mjs';
export const REFINED=structuredClone(AFTERLIGHT);
const [d,s]=REFINED.worlds;d.background='#473a38';d.fog=.014;d.exposure=1.16;d.lights=[{type:'hemisphere',color:'#f5ccaa',ground:'#2b1c29',intensity:1.3},{type:'directional',color:'#ffd39c',intensity:3.2,position:[-12,8,-10]},{type:'point',color:'#edb771',intensity:105,position:[0,5,-18]}];
d.objects=d.objects.filter(o=>!['dune-fins','monolith-left','monolith-right','path'].includes(o.id));
d.objects.push({id:'weathered-sentinels',kind:'model-instances',asset:'sentinel-lod',p:[0,0,0],r:[0,0,0],s:[1,1,1],instances:Array.from({length:18},(_,i)=>{const side=i%2?1:-1;return {p:[side*(7.7+(i%5)*2.1),1.4+(i%4)*.45,12-i*3.1],r:[.07*Math.sin(i),i*.63,.05*Math.cos(i)],s:[4.2+(i%4)*1.3,4.2+(i%4)*1.3,4.2+(i%4)*1.3]}})});
for(let side of [-1,1])d.objects.push({id:side<0?'guardian-west':'guardian-east',kind:'model',asset:'sentinel',p:[side*5.9,3.6,-22],r:[0,side*.24,side*.06],s:[9,9,9]});
d.objects.push({id:'signal-path',kind:'instances',shape:'box',p:[0,0,0],r:[0,0,0],s:[1,1,1],material:mat('#d79b54',.5,.3,'#e3a353',.7,'signal'),instances:Array.from({length:16},(_,i)=>({p:[Math.sin(i*.55)*.55,.04,13-i*2],r:[0,0,0],s:[.07,.04,.6]}))});
let sun=d.objects.find(o=>o.id==='sun');sun.p=[-10,15,-64];sun.s=[11,11,11];sun.material=mat('#f4c28d',.8,0,'#fca658',1.5);
d.camera=[{t:0,p:[2.8,4.2,23],target:[0,3,-17],fov:47},{t:.4,p:[-2.2,3.5,7],target:[0,4,-21],fov:41},{t:1,p:[6.2,5.5,-7],target:[0,5,-21],fov:44}];
d.effects=[{type:'dust',count:850,seed:55,color:'#e4ae76',p:[0,6,-15],extent:[45,16,65],size:.08,opacity:.35},{type:'haze',count:1,seed:8,color:'#b07846',p:[-8,8,-58],extent:[38,30,1],size:1,opacity:.25}];
s.background='#070e1c';s.fog=.009;s.exposure=.94;s.objects=s.objects.filter(o=>!['antenna'].includes(o.id));s.camera=[{t:0,p:[0,4,20],target:[0,4,-14],fov:46},{t:.5,p:[6.3,5.3,2],target:[0,5,-14],fov:45},{t:1,p:[-5.5,6.5,-2],target:[0,5,-17],fov:42}];s.objects.find(o=>o.id==='rib-vault').instances=Array.from({length:7},(_,i)=>({p:[0,0,4-i*5],r:[0,0,0],s:[19,19,1]}));
for(const o of s.objects.filter(o=>o.id.startsWith('orbit-'))){o.material.emissionPower=.55;o.material.color='#73a9b5';o.pulse=.035}const core=s.objects.find(o=>o.id==='stellar-core');core.material.emissionPower=1.5;core.s=[1.6,1.6,1.6];s.effects=[{type:'stars',count:1150,seed:123,color:'#c3dbeb',p:[0,8,-25],extent:[65,28,80],size:.06,opacity:.78},{type:'haze',count:1,seed:5,color:'#4c83b8',p:[0,5,-17],extent:[13,13,1],size:1,opacity:.27}];

