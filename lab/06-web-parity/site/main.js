import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {EXRLoader} from 'three/addons/loaders/EXRLoader.js';
const canvas=document.querySelector('canvas'),r=new THREE.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true});
r.setPixelRatio(1);r.outputColorSpace=THREE.SRGBColorSpace;r.toneMapping=THREE.AgXToneMapping;r.toneMappingExposure=Math.pow(2,-.18);
const scene=new THREE.Scene();scene.background=new THREE.Color(0x10141a);
const camera=new THREE.PerspectiveCamera(35,4/3,.01,100);
const load=async p=>{const a=await fetch(p);if(!a.ok)throw Error(p+' '+a.status);return a};
const base='./assets/';
const [gltf,exr,metrics,cam,raw]=await Promise.all([new GLTFLoader().loadAsync(base+'lightmap-proxy.glb'),new EXRLoader().loadAsync(base+'irradiance.exr'),load(base+'lightmap.json').then(x=>x.json()),load(base+'camera.json').then(x=>x.json()),load(base+'positions.f32').then(x=>x.arrayBuffer())]);
exr.flipY=true;exr.colorSpace=THREE.LinearSRGBColorSpace;exr.needsUpdate=true;
const arch=gltf.scene,lit=new THREE.MeshBasicMaterial({map:exr,color:new THREE.Color(.8,.8,.8)}),flat=new THREE.MeshBasicMaterial({color:new THREE.Color(.8,.8,.8)});arch.traverse(o=>{if(o.isMesh)o.material=lit});scene.add(arch);
const data=new Float32Array(raw),N=6000,F=41;if(data.length!==N*F*3)throw Error('wrong cache size');
const geo=new THREE.IcosahedronGeometry(.012,0),mat=new THREE.MeshStandardMaterial({color:new THREE.Color(.55,.28,.075),metalness:.32,roughness:.31,emissive:new THREE.Color(.5,.23,.035),emissiveIntensity:.13});
const points=new THREE.InstancedMesh(geo,mat,N);points.frustumCulled=false;scene.add(points);
const ambient=new THREE.HemisphereLight(0xd9e2ef,0x332211,1.25);scene.add(ambient);for(const [pos,c,int] of [[[-3,4,4],0xffbd75,4],[[3,3,-2],0x85aaff,3],[[0,0,5],0xffe5bb,.8]]){const l=new THREE.DirectionalLight(c,int);l.position.set(...pos);scene.add(l)}
const tmp=new THREE.Object3D();let mode='light',baked=true,p=0,dir=1,playing=false,last=0;
const seek=document.querySelector('#seek'),status=document.querySelector('#state');
const diagnostics={ready:true,mode,progress:p,particles:N,frames:F,drawCalls:0,triangles:0,webgl:r.getContext() instanceof WebGL2RenderingContext};
function cameraAt(a,b,t){camera.position.fromArray(a.position).lerp(new THREE.Vector3(...b.position),t);camera.up.fromArray(a.up).lerp(new THREE.Vector3(...b.up),t).normalize();camera.lookAt(new THREE.Vector3(...a.target).lerp(new THREE.Vector3(...b.target),t));camera.fov=THREE.MathUtils.lerp(a.fov,b.fov,t);camera.updateProjectionMatrix()}
function draw(){let w=Math.round(canvas.clientWidth),h=Math.round(w*3/4);r.setSize(w,h,false);camera.aspect=w/h;arch.visible=mode==='light';points.visible=mode==='motion';if(arch.visible){cameraAt(metrics.camera,metrics.camera,0);arch.traverse(o=>{if(o.isMesh)o.material=baked?lit:flat});scene.background.set(0x000000);r.toneMappingExposure=Math.pow(2,-.18)}else{const x=p*(F-1),i=Math.min(F-2,Math.floor(x)),f=x-i;cameraAt(cam.poses[i],cam.poses[i+1],f);for(let j=0;j<N;j++){const a=(i*N+j)*3,b=a+N*3;tmp.position.set(data[a]+(data[b]-data[a])*f,data[a+1]+(data[b+1]-data[a+1])*f,data[a+2]+(data[b+2]-data[a+2])*f);tmp.scale.setScalar(.76+.38*((j*173)%101)/100);tmp.updateMatrix();points.setMatrixAt(j,tmp.matrix)}points.instanceMatrix.needsUpdate=true;scene.background.set(0x10141a);r.toneMappingExposure=1}
r.render(scene,camera);Object.assign(diagnostics,{mode,progress:p,baked,drawCalls:r.info.render.calls,triangles:r.info.render.triangles});seek.value=p;document.querySelector('#progress').value=Math.round(p*100)+'%';status.textContent=mode==='light'?(baked?'EXR lineal · iluminación horneada':'Material plano · sin luz'):'6000 instancias · simulación cacheada';}
function set(v){p=Math.max(0,Math.min(1,v));draw()}
document.querySelector('#light').onclick=()=>{mode='light';playing=false;draw()};
document.querySelector('#motion').onclick=()=>{mode='motion';playing=false;draw()};
document.querySelector('#flat').onclick=()=>{baked=!baked;draw()};
document.querySelector('#play').onclick=()=>{mode='motion';playing=!playing;last=performance.now();draw()};
document.querySelector('#reverse').onclick=()=>{mode='motion';dir*=-1;playing=true;last=performance.now();draw()};
seek.oninput=()=>{mode='motion';playing=false;set(+seek.value)};
function frame(t){if(playing){const dt=Math.min(.1,(t-last)/1000);set(p+dir*dt/4);if(p===0||p===1)playing=false}last=t;requestAnimationFrame(frame)}requestAnimationFrame(frame);
window.lab={diagnostics,set:v=>{mode='motion';playing=false;set(v)},light:v=>{mode='light';baked=v;playing=false;draw()},play:d=>{mode='motion';dir=d;playing=true;last=performance.now();draw()},stop:()=>{playing=false},snapshot:()=>{const x=new Uint32Array(points.instanceMatrix.array.buffer);let hash=2166136261;for(const v of x)hash=Math.imul(hash^v,16777619);return hash>>>0}};addEventListener('resize',draw);draw();