import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const c=document.querySelector('canvas'),r=new THREE.WebGLRenderer({canvas:c,antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(1);r.outputColorSpace=THREE.SRGBColorSpace;r.toneMapping=THREE.AgXToneMapping;r.toneMappingExposure=1;
const scene=new THREE.Scene();scene.background=new THREE.Color(0x08090b);const camera=new THREE.PerspectiveCamera(40,16/9,.025,100);
const fetchOk=async x=>{const a=await fetch('./assets/'+x);if(!a.ok)throw Error(x+': '+a.status);return a};
const [motion,p,v]=await Promise.all([fetchOk('motion.json').then(x=>x.json()),fetchOk('positions.f32').then(x=>x.arrayBuffer()),fetchOk('visibility.f32').then(x=>x.arrayBuffer())]);
const P=new Float32Array(p),V=new Float32Array(v),N=motion.points,F=motion.cacheFrames;if(P.length!==N*F*3||V.length!==N*F)throw Error('cache mismatch');
const loader=new GLTFLoader(),g=await loader.loadAsync('./assets/vault.glb');scene.add(g.scene);
async function named(name){const idx=g.parser.json.nodes.findIndex(n=>n.name===name);if(idx<0)throw Error('missing '+name);return g.parser.getDependency('node',idx)}
const panels=await Promise.all(motion.panelNames.map(named)),leaves=await Promise.all(motion.leafNames.map(named));
function morphNodes(o){const a=[];o.traverse(x=>{if(x.morphTargetInfluences?.length)a.push(x)});if(!a.length)throw Error('no morph '+o.name);return a}
const morphs=panels.map(morphNodes);
const staged=[];
g.scene.traverse(o=>{if(!o.isMesh)return;const ms=Array.isArray(o.material)?o.material:[o.material];const replacements=ms.map(m=>{const name=m.name||'';const gold=/bronze|brass|metal/i.test(name),grain=/grain relief/i.test(name);const rgb=gold?[.36,.16,.035]:grain?[.61,.39,.15]:[.033,.040,.051];const q=new THREE.MeshStandardMaterial({color:new THREE.Color(...rgb),metalness:gold?.65:.05,roughness:gold?.37:.73});staged.push({m:q,c:new THREE.Color(...rgb)});return q});o.material=Array.isArray(o.material)?replacements:replacements[0]});
const spinePoints=Array.from({length:65},(_,i)=>{const t=i/64;return new THREE.Vector3(4.02+.10*t+.045*Math.sin(t*Math.PI),-.68+3.13*t,-(.78-.035*Math.sin(t*Math.PI)))});
const spine=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(spinePoints),64,.028,8,false),new THREE.MeshStandardMaterial({color:new THREE.Color(.37,.17,.04),metalness:.65,roughness:.4}));scene.add(spine);
const bread=[];for(const f of motion.breadFrames){const b=await loader.loadAsync('./assets/bread-'+String(f).padStart(3,'0')+'.glb');scene.add(b.scene);b.scene.visible=false;bread.push(b.scene)}
const pos=new Float32Array(N*3),vis=new Float32Array(N),geom=new THREE.BufferGeometry();geom.setAttribute('position',new THREE.BufferAttribute(pos,3).setUsage(THREE.DynamicDrawUsage));geom.setAttribute('alpha',new THREE.BufferAttribute(vis,1).setUsage(THREE.DynamicDrawUsage));
const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{pixel:{value:1}},vertexShader:'attribute float alpha;varying float a;uniform float pixel;void main(){a=alpha;vec4 mv=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*mv;gl_PointSize=clamp(pixel*9./max(.1,-mv.z),1.,4.);}',fragmentShader:'varying float a;void main(){float d=length(gl_PointCoord-.5);if(d>.5||a<.01)discard;gl_FragColor=vec4(1.,.64,.28,a*(1.-smoothstep(.12,.5,d)));}'});
const points=new THREE.Points(geom,m);points.frustumCulled=false;scene.add(points);
scene.add(new THREE.HemisphereLight(0xd7e5ff,0x3b2517,.8));
const key=new THREE.DirectionalLight(0xffd9a4,2.3);key.position.set(1,3,5);scene.add(key);const rim=new THREE.DirectionalLight(0xffb35b,2.4);rim.position.set(3,3,-3);scene.add(rim);const ambient=new THREE.DirectionalLight(0xb2ceff,1.1);ambient.position.set(-4,2,4);scene.add(ambient);
let progress=0,playing=false,dir=1,last=0;const state={ready:true,progress:0,points:N,frame:1,renderCount:0,drawCalls:0,triangles:0};
const lerp=THREE.MathUtils.lerp;
function set(x){progress=Math.max(0,Math.min(1,x));const time=progress*120,i=Math.min(119,Math.floor(time)),a=time-i,aa=motion.frames[i],bb=motion.frames[i+1];camera.position.fromArray(aa.position).lerp(new THREE.Vector3(...bb.position),a);camera.up.fromArray(aa.up).lerp(new THREE.Vector3(...bb.up),a).normalize();camera.lookAt(new THREE.Vector3(...aa.target).lerp(new THREE.Vector3(...bb.target),a));camera.fov=lerp(aa.fov,bb.fov,a);
 const w=Math.min(640,Math.max(1,c.clientWidth)),h=Math.round(w*9/16);if(c.width!==w||c.height!==h)r.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();
 const morph=[];for(let j=0;j<panels.length;j++){const t=lerp(aa.panels[j],bb.panels[j],a);for(const node of morphs[j])node.morphTargetInfluences[0]=t;morph.push(t)}
 for(let j=0;j<leaves.length;j++)leaves[j].scale.setScalar(lerp(aa.leaves[j],bb.leaves[j],a));
 const t=progress*(F-1),k=Math.min(F-2,Math.floor(t)),b=t-k;for(let j=0;j<N;j++){const z=k*N+j;vis[j]=lerp(V[z],V[z+N],b);for(let d=0;d<3;d++)pos[j*3+d]=lerp(P[z*3+d],P[(z+N)*3+d],b)}geom.attributes.position.needsUpdate=true;geom.attributes.alpha.needsUpdate=true;
 const frame=time+1;let n=-1;if(frame<81)for(let j=0;j<motion.breadFrames.length;j++)if(motion.breadFrames[j]<=frame)n=j;bread.forEach((o,j)=>o.visible=j===n);
 const reveal=THREE.MathUtils.smoothstep(progress,.48,.88);for(const z of staged)z.m.color.copy(z.c).multiplyScalar(.015+.985*reveal);spine.scale.set(1,1,1);spine.geometry.setDrawRange(0,Math.floor(reveal*64)*8*6);key.intensity=1.4+1.4*progress;ambient.intensity=.25+1.2*progress;r.render(scene,camera);
 state.renderCount++;Object.assign(state,{progress,frame,morph,leafScales:leaves.map(o=>o.scale.x),breadFrame:n<0?null:motion.breadFrames[n],drawCalls:r.info.render.calls,triangles:r.info.render.triangles});document.querySelector('#seek').value=progress;document.querySelector('#progress').value=Math.round(progress*100)+'%';document.querySelector('#status').textContent=N.toLocaleString()+' partículas · seis mallas deformables · '+state.drawCalls+' draw calls';}
function hash(){let h=2166136261;for(const a of [pos,vis])for(const v of new Uint32Array(a.buffer))h=Math.imul(h^v,16777619);return h>>>0}
function play(d){dir=d;playing=true;last=performance.now();if(d>0&&progress===1)set(0);if(d<0&&progress===0)set(1)}
document.querySelector('#play').onclick=()=>{if(playing)playing=false;else play(1)};document.querySelector('#reverse').onclick=()=>play(-1);document.querySelector('#seek').oninput=e=>{playing=false;set(+e.target.value)};
function tick(t){if(playing){set(progress+dir*Math.max(0,(t-last)/1000)/4);if(progress===0||progress===1)playing=false}last=t;requestAnimationFrame(tick)}requestAnimationFrame(tick);window.lab={state,set:x=>{playing=false;set(x)},hash,play,stop:()=>playing=false};addEventListener('resize',()=>set(progress));set(0);
