import fs from 'node:fs';let s=fs.readFileSync('site/materia-engine.js','utf8');s="import {makeGallery} from './gallery.js';\nimport {boot} from './journey.js';\n"+s;
function rep(a,b){if(!s.includes(a))throw Error('missing '+a.slice(0,100));s=s.replace(a,b)}
rep("let progress=0,playing=false,dir=1,last=0;","const gallery=await makeGallery(scene,'materia');gallery.root.visible=false;\nlet progress=0,playing=false,dir=1,last=0;");
rep("const w=Math.min(640,Math.max(1,c.clientWidth)),h=Math.round(w*9/16);","const w=Math.min(960,Math.max(1,c.clientWidth)),h=Math.round(w*c.clientHeight/Math.max(1,c.clientWidth));");
rep("camera.aspect=w/h;camera.updateProjectionMatrix();","camera.aspect=w/h;camera.fov=THREE.MathUtils.radToDeg(2*Math.atan(Math.tan(THREE.MathUtils.degToRad(camera.fov/2))*Math.max(1,(16/9)/camera.aspect)));camera.updateProjectionMatrix();");
let a=s.indexOf("document.querySelector('#seek').value=progress;"),b=s.indexOf('function hash()',a);if(a<0||b<0)throw Error('status');s=s.slice(0,a)+"}\n"+s.slice(b);
a=s.indexOf("document.querySelector('#play').onclick");if(a<0)throw Error('old controls');s=s.slice(0,a)+String.raw`
const poses=[
 {t:.45,p:[4.8,2.1,6.5],q:[4,1.1,-.65]},
 {t:.51,p:[7.3,1.8,5.8],q:[8.8,1.0,-1.7]},
 {t:.58,p:[10,1.6,5.3],q:[10,1.1,-1.7]},
 {t:.67,p:[14.5,1.6,5.4],q:[14.5,1.1,-1.7]},
 {t:.76,p:[19,1.9,5.8],q:[19,1.8,-1.7]},
 {t:.9,p:[23.5,1.6,5.8],q:[23.5,1.1,-1.7]},
 {t:1,p:[26,2,7.8],q:[23.8,1.2,-1.7]}
];
function setJourney(t){
 if(t<=.45){gallery.root.visible=false;set(t/.45);return;}
 gallery.root.visible=true;
 // Set all original animated channels at their endpoint, then continue the same
 // camera through a real gallery in the same world. No scene crossfade.
 if(progress!==1)set(1);
 let i=0;while(i<poses.length-2&&t>poses[i+1].t)i++;const a=poses[i],b=poses[i+1],q=THREE.MathUtils.smoothstep(t,a.t,b.t);
 camera.position.fromArray(a.p).lerp(new THREE.Vector3(...b.p),q);camera.up.set(0,1,0);camera.lookAt(new THREE.Vector3(...a.q).lerp(new THREE.Vector3(...b.q),q));
 const w=Math.min(960,Math.max(1,c.clientWidth)),h=Math.round(w*c.clientHeight/Math.max(1,c.clientWidth));if(c.width!==w||c.height!==h)r.setSize(w,h,false);camera.aspect=w/h;camera.fov=THREE.MathUtils.radToDeg(2*Math.atan(Math.tan(THREE.MathUtils.degToRad(27/2))*Math.max(1,(16/9)/camera.aspect)));camera.updateProjectionMatrix();r.render(scene,camera);state.drawCalls=r.info.render.calls;state.triangles=r.info.render.triangles;
}
await boot('materia',{set:setJourney,state:()=>({fxProgress:progress,panels:state.morph,drawCalls:state.drawCalls,triangles:state.triangles,camera:camera.position.toArray(),gallery:gallery.root.visible})});
`;
fs.writeFileSync('site/materia.js',s);
