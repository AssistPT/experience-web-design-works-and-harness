import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const c=document.querySelector('canvas'),r=new THREE.WebGLRenderer({canvas:c,antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(1);r.outputColorSpace=THREE.SRGBColorSpace;r.toneMapping=THREE.AgXToneMapping;r.toneMappingExposure=1;
const scene=new THREE.Scene();scene.background=new THREE.Color(0x08090b);const camera=new THREE.PerspectiveCamera(40,16/9,.025,100);
const fetchOk=async x=>{const a=await fetch('./assets/'+x);if(!a.ok)throw Error(x+': '+a.status);return a};
const [motion,p,v]=await Promise.all([fetchOk('motion.json').then(x=>x.json()),fetchOk('positions.f32').then(x=>x.arrayBuffer()),fetchOk('visibility.f32').then(x=>x.arrayBuffer())]);
const cues=await fetchOk('lighting.json').then(x=>x.json()),style=new Float32Array(await fetchOk('particle-style.f32').then(x=>x.arrayBuffer()));
const P=new Float32Array(p),V=new Float32Array(v),N=motion.points,F=motion.cacheFrames;if(P.length!==N*F*3||V.length!==N*F)throw Error('cache mismatch');
const loader=new GLTFLoader(),g=await loader.loadAsync('./assets/vault.glb');scene.add(g.scene);
async function named(name){const idx=g.parser.json.nodes.findIndex(n=>n.name===name);if(idx<0)throw Error('missing '+name);return g.parser.getDependency('node',idx)}
const panels=await Promise.all(motion.panelNames.map(named)),leaves=await Promise.all(motion.leafNames.map(named));
function morphNodes(o){const a=[];o.traverse(x=>{if(x.morphTargetInfluences?.length)a.push(x)});if(!a.length)throw Error('no morph '+o.name);return a}
const morphs=panels.map(morphNodes);
const staged=[];
const texloader=new THREE.TextureLoader();
const [albedo,normal]=await Promise.all(['bread-color.jpg','bread-normal.jpg'].map(x=>texloader.loadAsync('./assets/'+x)));
albedo.colorSpace=THREE.SRGBColorSpace;for(const t of [albedo,normal]){t.flipY=false;t.anisotropy=Math.min(4,r.capabilities.getMaxAnisotropy());t.needsUpdate=true;}
function detail(mat,amount,scale){
 mat.onBeforeCompile=shader=>{
 shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vGrain;').replace('#include <begin_vertex>','#include <begin_vertex>\nvGrain=position;');
 shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vGrain;\nfloat grain(vec3 p){return fract(sin(dot(floor(p),vec3(12.9898,78.233,37.719)))*43758.5453); }').replace('#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb*=1.0+'+amount.toFixed(3)+'*(grain(vGrain*'+scale.toFixed(2)+')-.5);');
 };mat.customProgramCacheKey=()=>amount+'-'+scale;return mat;
}
g.scene.traverse(o=>{if(!o.isMesh)return;const ms=Array.isArray(o.material)?o.material:[o.material];const replacements=ms.map(m=>{const name=m.name||'';const gold=/bronze|brass|metal/i.test(name),grain=/grain relief/i.test(name);const rgb=gold?[.36,.16,.035]:grain?[.61,.39,.15]:[.033,.040,.051];const q=new THREE.MeshStandardMaterial({color:new THREE.Color(...rgb),metalness:gold?.65:.05,roughness:gold?.37:.73});detail(q,gold?.12:.21, gold?52:68);staged.push({m:q,c:new THREE.Color(...rgb)});return q});o.material=Array.isArray(o.material)?replacements:replacements[0]});
const spinePoints=Array.from({length:65},(_,i)=>{const t=i/64;return new THREE.Vector3(4.02+.10*t+.045*Math.sin(t*Math.PI),-.68+3.13*t,-(.78-.035*Math.sin(t*Math.PI)))});
const spine=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(spinePoints),64,.028,8,false),new THREE.MeshStandardMaterial({color:new THREE.Color(.37,.17,.04),metalness:.65,roughness:.4}));scene.add(spine);
const bread=[];for(const f of motion.breadFrames){const b=await loader.loadAsync('./assets/bread-'+String(f).padStart(3,'0')+'.glb');scene.add(b.scene);b.scene.visible=false;b.scene.traverse(o=>{if(!o.isMesh)return;const ms=Array.isArray(o.material)?o.material:[o.material];const mm=ms.map(m=>/crumb/i.test(m.name)?detail(new THREE.MeshStandardMaterial({color:new THREE.Color(.49,.32,.15),roughness:.88}),.42,84):new THREE.MeshStandardMaterial({map:albedo,normalMap:normal,normalScale:new THREE.Vector2(.65,.65),roughness:.62,metalness:0}));o.material=Array.isArray(o.material)?mm:mm[0]});bread.push(b.scene)}
const pos=new Float32Array(N*3),vis=new Float32Array(N),geom=new THREE.BufferGeometry();geom.setAttribute('position',new THREE.BufferAttribute(pos,3).setUsage(THREE.DynamicDrawUsage));geom.setAttribute('alpha',new THREE.BufferAttribute(vis,1).setUsage(THREE.DynamicDrawUsage));
const radii=new Float32Array(N),layers=new Float32Array(N);for(let j=0;j<N;j++){radii[j]=style[j*2];layers[j]=style[j*2+1]}geom.setAttribute('radius',new THREE.BufferAttribute(radii,1));geom.setAttribute('kind',new THREE.BufferAttribute(layers,1));
const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{pixel:{value:360}},vertexShader:'attribute float alpha;attribute float radius;attribute float kind;varying float a;varying float k;uniform float pixel;void main(){a=alpha;k=kind;vec4 mv=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*mv;float sz=radius*pixel*projectionMatrix[1][1]/max(.1,-mv.z);gl_PointSize=clamp(sz*(kind==0.?1.4:2.2),.75,10.);}',fragmentShader:'varying float a;varying float k;void main(){float d=length(gl_PointCoord-.5);if(d>.5||a<.01)discard;float edge=1.-smoothstep(.24,.5,d);vec3 col=mix(vec3(.72,.54,.32),vec3(.85,.62,.32),step(.5,k));gl_FragColor=vec4(col*(1.-.4*d),a*edge*(k<.5?.58:.96));}'});
const points=new THREE.Points(geom,m);points.frustumCulled=false;scene.add(points);
const count=500,dp=new Float32Array(count*3),da=new Float32Array(count),dg=new THREE.BufferGeometry();
dg.setAttribute('position',new THREE.BufferAttribute(dp,3).setUsage(THREE.DynamicDrawUsage));dg.setAttribute('alpha',new THREE.BufferAttribute(da,1).setUsage(THREE.DynamicDrawUsage));
const dm=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{pixel:{value:360}},vertexShader:'attribute float alpha;varying float a;uniform float pixel;void main(){a=alpha;vec4 mv=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*mv;gl_PointSize=clamp(.15*pixel*projectionMatrix[1][1]/max(.1,-mv.z),3.,40.);}',fragmentShader:'varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;if(d>1.||a<.01)discard;gl_FragColor=vec4(.62,.45,.25,a*.055*exp(-d*d*4.)*(1.-d));}'});
const haze=new THREE.Points(dg,dm);haze.frustumCulled=false;haze.renderOrder=1;points.renderOrder=2;scene.add(haze);
scene.add(new THREE.HemisphereLight(0xd7e5ff,0x3b2517,.36));
const lamps=cues.lights.map(q=>{const l=new THREE.SpotLight(new THREE.Color(...q.color),0,35,.8,.75,1.6);scene.add(l,l.target);return l});
let progress=0,playing=false,dir=1,last=0;const state={ready:true,progress:0,points:N,frame:1,renderCount:0,drawCalls:0,triangles:0};
const lerp=THREE.MathUtils.lerp;
function set(x){progress=Math.max(0,Math.min(1,x));const time=progress*120,i=Math.min(119,Math.floor(time)),a=time-i,aa=motion.frames[i],bb=motion.frames[i+1];camera.position.fromArray(aa.position).lerp(new THREE.Vector3(...bb.position),a);camera.up.fromArray(aa.up).lerp(new THREE.Vector3(...bb.up),a).normalize();camera.lookAt(new THREE.Vector3(...aa.target).lerp(new THREE.Vector3(...bb.target),a));camera.fov=lerp(aa.fov,bb.fov,a);
 const w=Math.min(640,Math.max(1,c.clientWidth)),h=Math.round(w*9/16);if(c.width!==w||c.height!==h)r.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();
 const morph=[];for(let j=0;j<panels.length;j++){const t=lerp(aa.panels[j],bb.panels[j],a);for(const node of morphs[j])node.morphTargetInfluences[0]=t;morph.push(t)}
 for(let j=0;j<leaves.length;j++)leaves[j].scale.setScalar(lerp(aa.leaves[j],bb.leaves[j],a));
 const t=progress*(F-1),k=Math.min(F-2,Math.floor(t)),b=t-k;for(let j=0;j<N;j++){const z=k*N+j;vis[j]=lerp(V[z],V[z+N],b);for(let d=0;d<3;d++)pos[j*3+d]=lerp(P[z*3+d],P[(z+N)*3+d],b)}geom.attributes.position.needsUpdate=true;geom.attributes.alpha.needsUpdate=true;for(let j=0;j<count;j++){const id=j*19;da[j]=vis[id];dp.set(pos.subarray(id*3,id*3+3),j*3)}dg.attributes.position.needsUpdate=true;dg.attributes.alpha.needsUpdate=true;m.uniforms.pixel.value=h;dm.uniforms.pixel.value=h;
 const frame=time+1;let n=-1;if(frame<81)for(let j=0;j<motion.breadFrames.length;j++)if(motion.breadFrames[j]<=frame)n=j;bread.forEach((o,j)=>o.visible=j===n);
 const reveal=THREE.MathUtils.smoothstep(progress,.48,.88);for(const z of staged)z.m.color.copy(z.c).multiplyScalar(.035+.965*reveal);spine.scale.set(1,1,1);spine.geometry.setDrawRange(0,Math.floor(lerp(cues.stem[i],cues.stem[i+1],a)*64)*8*6);for(let j=0;j<lamps.length;j++){const q=cues.lights[j].poses,aa=q[i],bb=q[i+1],l=lamps[j];l.position.fromArray(aa.p).lerp(new THREE.Vector3(...bb.p),a);l.target.position.fromArray(aa.t).lerp(new THREE.Vector3(...bb.t),a);l.intensity=lerp(aa.e,bb.e,a)*.11;}r.render(scene,camera);
 state.renderCount++;Object.assign(state,{progress,frame,morph,leafScales:leaves.map(o=>o.scale.x),breadFrame:n<0?null:motion.breadFrames[n],drawCalls:r.info.render.calls,triangles:r.info.render.triangles});document.querySelector('#seek').value=progress;document.querySelector('#progress').value=Math.round(progress*100)+'%';document.querySelector('#status').textContent=N.toLocaleString()+' partículas · seis mallas deformables · '+state.drawCalls+' draw calls';}
function hash(){let h=2166136261;for(const a of [pos,vis])for(const v of new Uint32Array(a.buffer))h=Math.imul(h^v,16777619);return h>>>0}
function play(d){dir=d;playing=true;last=performance.now();if(d>0&&progress===1)set(0);if(d<0&&progress===0)set(1)}
document.querySelector('#play').onclick=()=>{if(playing)playing=false;else play(1)};document.querySelector('#reverse').onclick=()=>play(-1);document.querySelector('#seek').oninput=e=>{playing=false;set(+e.target.value)};
function tick(t){if(playing){set(progress+dir*Math.max(0,(t-last)/1000)/4);if(progress===0||progress===1)playing=false}last=t;requestAnimationFrame(tick)}requestAnimationFrame(tick);window.lab={state,set:x=>{playing=false;set(x)},hash,play,stop:()=>playing=false};addEventListener('resize',()=>set(progress));set(0);
