import {mat} from './schema.mjs';
const base=(id,kind,p,s,more={})=>({id,kind,p,r:[0,0,0],s,...more}),prim=(id,shape,p,s,material,more={})=>base(id,'primitive',p,s,{shape,material,...more}),model=(id,asset,p,s,more={})=>base(id,'model',p,s,{asset,...more});
const sand=mat('#a87947',.92,.08,'#000000',0,'strata'),dark=mat('#30282d',.64,.45),gold=mat('#b18042',.38,.78),emit=mat('#ecc48a',.4,.3,'#f59c42',2.2,'signal');
const arch=mat('#373d41',.8,.25,'#000000',0,'strata'),blue=mat('#669da8',.38,.65,'#77c9e5',.35),star=mat('#d4e6e2',.25,.1,'#b7f2ec',2.5,'signal');
const cam=(p,target,t,fov=42)=>({t,p,target,fov});
function scatter(n,fn){return Array.from({length:n},(_,i)=>fn(i))}
export const AFTERLIGHT={schema:2,title:'AFTERLIGHT / The lost star — production study',start:'dunes',worlds:[
{id:'dunes',title:'I. The field of silence',copy:'Follow the scar in the desert. The instrument is waiting for a signal.',background:'#73533b',fog:.021,exposure:1.15,camera:[cam([1,4,21],[0,2,-13],0,47),cam([-.8,3.4,7],[0,4,-18],.4,43),cam([5,6,-3],[0,5,-21],1,42)],lights:[{type:'hemisphere',color:'#ffdbac',ground:'#44303b',intensity:1.4},{type:'directional',color:'#ffcb88',intensity:3,position:[-15,12,-8]},{type:'point',color:'#fdb75c',intensity:75,position:[0,5,-20]}],objects:[
base('dune-field','terrain',[0,-1,-18],[100,1,100],{material:sand,terrain:{segments:88,height:2.1,seed:12}}),
prim('sun','sphere',[0,16,-57],[8,8,8],mat('#ffe0a1',.8,0,'#ffae60',2.8)),
base('dune-fins','instances',[0,0,0],[1,1,1],{shape:'box',material:dark,instances:scatter(28,i=>({p:[(i%2?1:-1)*(8+(i%5)*2),.7,-i*1.7+10],r:[.1,i*.3,.1],s:[1.7,2.5+(i%4)*1.7,1.3]}))}),
prim('monolith-left','box',[-5.4,4,-21],[2.3,9,3],dark,{r:[0,-.16,-.08]}),prim('monolith-right','box',[5.4,4,-21],[2.3,9,3],dark,{r:[0,.16,.08]}),
prim('portal','ring',[0,5,-21],[9,9,9],gold),prim('portal-light','ring',[0,5,-20.8],[7.7,7.7,7.7],emit,{pulse:.22}),model('instrument','turbine',[0,5,-20],[5.9,5.9,5.9],{r:[Math.PI/2,0,0],spin:.18,pulse:.18}),
base('path','instances',[0,0,0],[1,1,1],{shape:'box',material:emit,instances:scatter(22,i=>({p:[Math.sin(i*.45)*.5,.17,14-i*1.4],r:[0,0,0],s:[.08,.045,.72]}))})
],effects:[{type:'dust',count:1100,seed:55,color:'#f6c58f',p:[0,5,-15],extent:[45,13,65],size:.11,opacity:.42}],links:[{label:'Align the lens',to:'sky',requires:'signal'}]},
{id:'sky',title:'II. A constellation restored',copy:'The recovered signal gives the sky a new geometry. Return whenever you wish.',background:'#050d20',fog:.005,exposure:1.05,camera:[cam([0,4,19],[0,4,-9],0,48),cam([9,6,9],[0,4,-14],.5,42),cam([-7,7,6],[0,5,-17],1,43)],lights:[{type:'hemisphere',color:'#95b8e6',ground:'#152030',intensity:1.3},{type:'directional',color:'#bbebf5',intensity:2,position:[-7,8,12]},{type:'point',color:'#58cef1',intensity:120,position:[0,7,-11]}],objects:[
base('rib-vault','instances',[0,0,-12],[1,1,1],{shape:'arch',material:arch,instances:scatter(9,i=>({p:[0,0,9-i*4],r:[0,0,0],s:[15,15,1]}))}),
prim('dark-floor','box',[0,-.22,-10],[19,.35,56],mat('#18242d',.32,.75)),
prim('stellar-core','sphere',[0,5,-14],[2.5,2.5,2.5],star,{pulse:.35}),
...scatter(7,i=>prim('orbit-'+i,'ring',[0,5,-14],[4.5+i*1.55,4.5+i*1.55,4.5+i*1.55],i%2?blue:star,{r:[.3+i*.31,i*.65,.2+i*.11],spin:.05+i*.015,pulse:.08})),
model('antenna','observatory',[0,2.5,-13],[4.5,4.5,4.5],{clip:'Signal rigAction'}),
base('nodes','instances',[0,0,0],[1,1,1],{shape:'sphere',material:star,instances:scatter(24,i=>({p:[Math.cos(i*2.399)* (4+i%5),2.5+(i%7)*.7,-14+Math.sin(i*2.399)*(4+i%5)],r:[0,0,0],s:[.12,.12,.12]}))})
],effects:[{type:'stars',count:1500,seed:123,color:'#b9ddec',p:[0,8,-25],extent:[65,28,80],size:.08,opacity:.8}],links:[{label:'Return to the dunes',to:'dunes',requires:'any'}]}
]};
export const EXTERNAL={schema:2,title:'External asset interoperability fixture',start:'forest',worlds:[{id:'forest',title:'A visitor in the archive',copy:'External animation and texture preservation fixture, not a flagship concept.',background:'#234038',fog:.018,exposure:1.1,camera:[cam([5,2.8,8],[0,1,0],0,40),cam([-4,2.6,7],[0,1,0],1,40)],lights:[{type:'hemisphere',color:'#f6e7cb',ground:'#30474c',intensity:2},{type:'directional',color:'#fff2c9',intensity:3,position:[-4,6,4]}],objects:[model('visitor','fox',[-1.8,.9,0],[3,3,3],{clip:'Walk'}),model('lamp','lantern',[1.5,1.6,0],[3.3,3.3,3.3]),prim('ground','box',[0,-.2,0],[18,.4,18],mat('#394f42',.9))],effects:[],links:[]}]};

