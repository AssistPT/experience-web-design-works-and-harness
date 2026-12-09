import {makeGallery} from './gallery.js';
import {boot} from './journey.js';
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

async function unpack(name){const resp=await fetchOk(name);return new Uint8Array(await new Response(resp.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer())}
function rgbTex(data,w,h,repeat=false){const rgba=new Uint8Array(w*h*4);for(let i=0;i<w*h;i++){rgba.set(data.subarray(i*3,i*3+3),i*4);rgba[i*4+3]=255}const t=new THREE.DataTexture(rgba,w,h);t.minFilter=repeat?THREE.LinearMipmapLinearFilter:THREE.LinearFilter;t.magFilter=THREE.LinearFilter;t.wrapS=t.wrapT=repeat?THREE.RepeatWrapping:THREE.ClampToEdgeWrapping;t.generateMipmaps=repeat;t.needsUpdate=true;return t}
const pbr={};for(const key of ['stone','bronze']){const c=await texloader.loadAsync('./assets/'+key+'-color.jpg');c.colorSpace=THREE.SRGBColorSpace;c.wrapS=c.wrapT=THREE.RepeatWrapping;c.anisotropy=4;const rhm=rgbTex(await unpack(key+'-rhm.z'),768,768,true);pbr[key]={color:c,rhm}}
const lm=await fetchOk('lightmaps.json').then(x=>x.json()),baked={};for(const key of ['wall','floor']){const m=lm[key],ao=new THREE.DataTexture(await unpack(key+'-ao.z'),...m.size,THREE.RedFormat);ao.minFilter=ao.magFilter=THREE.LinearFilter;ao.needsUpdate=true;const indirect=rgbTex(await unpack(key+'-indirect.z'),...m.size);baked[key]={ao,indirect,scale:m.indirect.scale,lo:new THREE.Vector2(...m.lo),hi:new THREE.Vector2(...m.hi)}}
const bakeReveal={value:0};
function linkLights(mat,weights){
 const prev=mat.onBeforeCompile,cache=mat.customProgramCacheKey.bind(mat);mat.onBeforeCompile=shader=>{prev.call(mat,shader);shader.uniforms.artLightWeights={value:weights};shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nuniform float artLightWeights[8];').replace('#include <lights_fragment_begin>',THREE.ShaderChunk.lights_fragment_begin.replace('getSpotLightInfo( spotLight, geometryPosition, directLight );','getSpotLightInfo( spotLight, geometryPosition, directLight );\n directLight.color *= artLightWeights[ i ];'));};mat.customProgramCacheKey=()=>cache()+'-link-'+weights.join(',');return mat
}
function materialFinish(mat,kind,role){
 const prev=mat.onBeforeCompile;const bronze=kind==='bronze',surf=pbr[bronze?'bronze':'stone'],map=baked[role];
 mat.onBeforeCompile=shader=>{prev.call(mat,shader);Object.assign(shader.uniforms,{artColor:{value:surf.color},artRhm:{value:surf.rhm},artReveal:bakeReveal});
 shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vArtP,vArtN,vArtWorld;').replace('#include <project_vertex>','vArtP=position;vArtN=normalize(normal);vArtWorld=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
 shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vArtP,vArtN,vArtWorld;uniform sampler2D artColor,artRhm;uniform float artReveal;\nvec3 artTri(sampler2D tex){vec3 w=pow(abs(normalize(vArtN)),vec3(4.));w/=max(dot(w,vec3(1.)),.001);vec3 p=vArtP*'+(bronze?'3.8':'2.2')+';return texture2D(tex,p.yz).rgb*w.x+texture2D(tex,p.xz).rgb*w.y+texture2D(tex,p.xy).rgb*w.z;}\nvec3 artPerturb(vec3 p,vec3 n,float h){vec3 dx=dFdx(p),dy=dFdy(p);vec3 r1=cross(dy,n),r2=cross(n,dx);float det=dot(dx,r1);return normalize(abs(det)*n-sign(det)*(dFdx(h)*r1+dFdy(h)*r2));}');
 shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\nvec3 artSample=artTri(artColor);float artLum=dot(artSample,vec3(.2126,.7152,.0722));diffuseColor.rgb*=mix(vec3(1.),clamp(artSample/max(artLum,.025),vec3(.55),vec3(1.6))*clamp(artLum*'+(bronze?'4.8':'6.0')+',.75,1.25),.32);').replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nvec3 artPacked=artTri(artRhm);roughnessFactor=clamp(mix(roughnessFactor,artPacked.r,.35),.28,1.);').replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\n'+(bronze?'metalnessFactor=clamp(mix(metalnessFactor,artPacked.b,.22),.25,.85);':'')).replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nnormal=artPerturb(-vViewPosition,normal,artPacked.g*'+(bronze?'0.0018':'0.005')+');');
 if(map){Object.assign(shader.uniforms,{artAo:{value:map.ao},artIndirect:{value:map.indirect},artScale:{value:map.scale},artLo:{value:map.lo},artHi:{value:map.hi}});
 shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D artAo,artIndirect;uniform vec2 artLo,artHi;uniform float artScale;').replace('#include <aomap_fragment>','#include <aomap_fragment>\nvec2 artUV=clamp(('+ (role==='floor'?'vec2(vArtWorld.x,-vArtWorld.z)':'vArtWorld.xy')+'-artLo)/(artHi-artLo),0.,1.);float ao=mix(1.,texture2D(artAo,artUV).r,artReveal*.52);reflectedLight.directDiffuse*=mix(1.,ao,.27);reflectedLight.indirectDiffuse*=ao;reflectedLight.indirectSpecular*=ao;reflectedLight.indirectDiffuse+=texture2D(artIndirect,artUV).rgb*artScale*diffuseColor.rgb*artReveal*.8;');
 }
 };mat.customProgramCacheKey=()=>kind+'-'+role+'-pbr';return mat
}

function detail(mat,amount,scale){
 mat.onBeforeCompile=shader=>{
 shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vGrain;').replace('#include <begin_vertex>','#include <begin_vertex>\nvGrain=position;');
 shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vGrain;\nfloat grain(vec3 p){return fract(sin(dot(floor(p),vec3(12.9898,78.233,37.719)))*43758.5453); }').replace('#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb*=1.0+'+amount.toFixed(3)+'*(grain(vGrain*'+scale.toFixed(2)+')-.5);');
 };mat.customProgramCacheKey=()=>amount+'-'+scale;return mat;
}
g.scene.traverse(o=>{if(!o.isMesh)return;const ms=Array.isArray(o.material)?o.material:[o.material];const names=o.name+' '+(o.parent?.name||'');const role=/Continuous gallery floor/i.test(names)?'floor':/Receiving niche/i.test(names)?'wall':/Matter receiver/i.test(names)?'leaf':'panel';
 const weights=role==='leaf'?[0,0,0,1,1,1,0,0]:role==='panel'?[0,0,0,1,1,0,1,1]:[0,0,0,1,1,0,0,0];
 const replacements=ms.map(m=>{const name=m.name||'';const gold=/bronze|brass|metal/i.test(name),grain=/grain relief/i.test(name);const rgb=gold?[.36,.16,.035]:grain?[.61,.39,.15]:[.033,.040,.051];const q=new THREE.MeshStandardMaterial({color:new THREE.Color(...rgb),metalness:gold?.65:.05,roughness:gold?.37:.73});materialFinish(q,gold?'bronze':'stone',role);linkLights(q,weights);staged.push({m:q,c:new THREE.Color(...rgb),floor:role==='floor',role,weights,originalWeights:[...weights]});return q});o.material=Array.isArray(o.material)?replacements:replacements[0]});
const spinePoints=Array.from({length:65},(_,i)=>{const t=i/64;return new THREE.Vector3(4.02+.10*t+.045*Math.sin(t*Math.PI),-.68+3.13*t,-(.78-.035*Math.sin(t*Math.PI)))});
const spine=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(spinePoints),64,.028,8,false),new THREE.MeshStandardMaterial({color:new THREE.Color(.37,.17,.04),metalness:.65,roughness:.4}));scene.add(spine);linkLights(spine.material,[0,0,0,1,1,1,0,0]);
const E=await fetchOk('erosion.json').then(x=>x.json());
async function inflate(name){const resp=await fetchOk(name);return new Uint8Array(await new Response(resp.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer())}
const rawFront=new Uint8Array(await fetchOk('front.u8').then(x=>x.arrayBuffer())),occ=await inflate('occupancy.z');
const frontTex=new THREE.DataTexture(rawFront,...E.frontDims,THREE.RGFormat);frontTex.minFilter=frontTex.magFilter=THREE.LinearFilter;frontTex.unpackAlignment=1;frontTex.needsUpdate=true;
const occupancy=new THREE.Data3DTexture(occ,...E.dims);occupancy.format=THREE.RedFormat;occupancy.minFilter=occupancy.magFilter=THREE.LinearFilter;occupancy.unpackAlignment=1;occupancy.needsUpdate=true;
const cutX={value:E.offsets[0]};
const uniforms={cutX,frontTex:{value:frontTex},frontLo:{value:new THREE.Vector2(...E.frontLo)},frontHi:{value:new THREE.Vector2(...E.frontHi)},frontDims:{value:new THREE.Vector2(...E.frontDims)},frontRange:{value:new THREE.Vector2(E.frontMin,E.frontMax)},occ:{value:occupancy},occLo:{value:new THREE.Vector3(...E.lo)},occHi:{value:new THREE.Vector3(...E.hi)},occDims:{value:new THREE.Vector3(...E.dims)}};
const frontGL='uniform float cutX;uniform sampler2D frontTex;uniform vec2 frontLo,frontHi,frontDims,frontRange;varying vec3 vCut;float front(vec2 p){vec2 uv=((p-frontLo)/(frontHi-frontLo)*(frontDims-1.)+.5)/frontDims;vec2 b=texture2D(frontTex,uv).rg;return mix(frontRange.x,frontRange.y,(b.x*65280.+b.y*255.)/65535.)+cutX;}';
function erosionMat(mat,cap){
 const original=mat.onBeforeCompile;mat.onBeforeCompile=shader=>{original.call(mat,shader);Object.assign(shader.uniforms,uniforms);shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vCut;').replace('#include <project_vertex>','vCut=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
 shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\n'+frontGL+(cap?'uniform highp sampler3D occ;uniform vec3 occLo,occHi,occDims;':'')).replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\n'+(cap?'vec3 bp=vec3(vCut.x,-vCut.z,vCut.y);vec3 uv=((bp-occLo)/(occHi-occLo)*(occDims-1.)+.5)/occDims;if(any(lessThan(uv,vec3(0.)))||any(greaterThan(uv,vec3(1.)))||texture(occ,uv).r<.5)discard;':'if(vCut.x>front(vec2(-vCut.z,vCut.y)))discard;'));
 };mat.customProgramCacheKey=()=>cap?'continuous-cap':'continuous-crust';return mat;
}
const original=await loader.loadAsync('./assets/bread-001.glb');scene.add(original.scene);
const crust=erosionMat(new THREE.MeshStandardMaterial({map:albedo,normalMap:normal,normalScale:new THREE.Vector2(.65,.65),roughness:.62,metalness:0}),false);
linkLights(crust,[1,1,1,0,0,0,0,0]);original.scene.traverse(o=>{if(o.isMesh)o.material=Array.isArray(o.material)?o.material.map(()=>crust):crust});
const cp=[],ci=[];const [fw,fh]=E.frontDims;
for(let j=0;j<fh;j++)for(let i=0;i<fw;i++){const k=2*(j*fw+i),x=E.frontMin+(E.frontMax-E.frontMin)*(rawFront[k]*256+rawFront[k+1])/65535;cp.push(x,THREE.MathUtils.lerp(E.frontLo[1],E.frontHi[1],j/(fh-1)),-THREE.MathUtils.lerp(E.frontLo[0],E.frontHi[0],i/(fw-1)))}
for(let j=0;j<fh-1;j++)for(let i=0;i<fw-1;i++){const k=j*fw+i;ci.push(k,k+1,k+fw,k+1,k+fw+1,k+fw)}
const cg=new THREE.BufferGeometry();cg.setAttribute('position',new THREE.Float32BufferAttribute(cp,3));cg.setIndex(ci);cg.computeVertexNormals();
const cap=new THREE.Mesh(cg,erosionMat(detail(new THREE.MeshStandardMaterial({color:new THREE.Color(.49,.32,.15),roughness:.88,side:THREE.DoubleSide}),.42,84),true));cap.frustumCulled=false;scene.add(cap);linkLights(cap.material,[1,1,1,0,0,0,0,0]);
const pos=new Float32Array(N*3),vis=new Float32Array(N),geom=new THREE.BufferGeometry();geom.setAttribute('position',new THREE.BufferAttribute(pos,3).setUsage(THREE.DynamicDrawUsage));geom.setAttribute('alpha',new THREE.BufferAttribute(vis,1).setUsage(THREE.DynamicDrawUsage));
const radii=new Float32Array(N),layers=new Float32Array(N);for(let j=0;j<N;j++){radii[j]=style[j*2];layers[j]=style[j*2+1]}geom.setAttribute('radius',new THREE.BufferAttribute(radii,1));geom.setAttribute('kind',new THREE.BufferAttribute(layers,1));
const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{pixel:{value:360}},vertexShader:'attribute float alpha;attribute float radius;attribute float kind;varying float a;varying float k;uniform float pixel;void main(){a=alpha;k=kind;vec4 mv=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*mv;float sz=radius*pixel*projectionMatrix[1][1]/max(.1,-mv.z);gl_PointSize=clamp(sz*(kind==0.?1.15:1.65),.75,10.);}',fragmentShader:'varying float a;varying float k;void main(){float d=length(gl_PointCoord-.5);if(d>.5||a<.01||k>1.5)discard;float edge=1.-smoothstep(.24,.5,d);vec3 col=mix(vec3(.72,.54,.32),vec3(.85,.62,.32),step(.5,k));gl_FragColor=vec4(col*(1.-.4*d),a*edge*(k<.5?.58:.96));}'});
const shardAsset=await loader.loadAsync('./assets/shards.glb'),shardIds=await fetchOk('shards.json').then(x=>x.json());const shardMeshes=[];for(let j=0;j<4;j++){const node=shardAsset.parser.json.nodes.findIndex(n=>n.name==='Extracted crust and crumb prototype '+j);if(node<0)throw Error('missing shard '+j);const o=await shardAsset.parser.getDependency('node',node);let mesh;o.traverse(x=>{if(x.isMesh)mesh=x});if(!mesh)throw Error('no shard mesh');const inst=new THREE.InstancedMesh(mesh.geometry,new THREE.MeshStandardMaterial({color:new THREE.Color(.53,.31,.13),roughness:.84}),shardIds[j].length);inst.frustumCulled=false;inst.instanceMatrix.setUsage(THREE.DynamicDrawUsage);scene.add(inst);shardMeshes.push(inst)}const shardDummy=new THREE.Object3D();
const points=new THREE.Points(geom,m);points.frustumCulled=false;scene.add(points);
const VM=await fetchOk('volume.json').then(x=>x.json()),density=await inflate('density.z'),cells=VM.dims.reduce((a,b)=>a*b,1);
if(density.length!==cells*VM.states)throw Error('density data mismatch');
function densityTex(){const t=new THREE.Data3DTexture(new Uint8Array(cells),...VM.dims);t.format=THREE.RedFormat;t.minFilter=t.magFilter=THREE.LinearFilter;t.unpackAlignment=1;t.needsUpdate=true;return t}
const d0=densityTex(),d1=densityTex();let dk=-1;
const depthTarget=new THREE.WebGLRenderTarget(320,180,{depthBuffer:true});depthTarget.depthTexture=new THREE.DepthTexture(320,180,THREE.UnsignedIntType);
const volScene=new THREE.Scene(),volCam=new THREE.Camera();const volTarget=new THREE.WebGLRenderTarget(320,180,{depthBuffer:false});const compositeScene=new THREE.Scene(),compositeMaterial=new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,uniforms:{volume:{value:volTarget.texture}},vertexShader:'varying vec2 uvScreen;void main(){uvScreen=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 uvScreen;uniform sampler2D volume;void main(){gl_FragColor=texture2D(volume,uvScreen);}'});const composite=new THREE.Mesh(new THREE.PlaneGeometry(2,2),compositeMaterial);composite.frustumCulled=false;compositeScene.add(composite);
const vu={d0:{value:d0},d1:{value:d1},mixT:{value:0},sceneDepth:{value:depthTarget.depthTexture},invP:{value:new THREE.Matrix4()},camWorld:{value:new THREE.Matrix4()},boundsLo:{value:new THREE.Vector3(...VM.lo)},boundsHi:{value:new THREE.Vector3(...VM.hi)},dims:{value:new THREE.Vector3(...VM.dims)},lightPos:{value:new THREE.Vector3()},strength:{value:.65}};
const volMat=new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,transparent:false,depthTest:false,depthWrite:false,uniforms:vu,
vertexShader:'out vec2 uvScreen;void main(){uvScreen=uv;gl_Position=vec4(position.xy,0.,1.);}',
fragmentShader:"\nprecision highp sampler3D;\nuniform sampler3D d0,d1;uniform sampler2D sceneDepth;uniform float mixT,strength;uniform mat4 invP,camWorld;uniform vec3 boundsLo,boundsHi,dims,lightPos;\nin vec2 uvScreen;out vec4 outColor;\nvec3 unproject(float z){vec4 p=invP*vec4(uvScreen*2.-1.,z*2.-1.,1.);return (camWorld*vec4(p.xyz/p.w,1.)).xyz;}\nvoid main(){\n vec3 o=camWorld[3].xyz,rd=normalize(unproject(1.)-o);\n vec3 a=(boundsLo-o)/rd,b=(boundsHi-o)/rd,mn=min(a,b),mx=max(a,b);\n float t0=max(0.,max(mn.x,max(mn.y,mn.z))),t1=min(mx.x,min(mx.y,mx.z));\n float depth=texture(sceneDepth,uvScreen).r;if(depth<.999999)t1=min(t1,length(unproject(depth)-o)-.015);\n if(t1<=t0){outColor=vec4(0.);return;}\n float ds=(t1-t0)/24.,trans=1.;vec3 col=vec3(0.);\n for(int i=0;i<24;i++){\n  vec3 p=o+rd*(t0+(float(i)+.5)*ds);\n  vec3 uv=((p-boundsLo)/(boundsHi-boundsLo)*(dims-1.)+.5)/dims;\n  float den=mix(texture(d0,uv).r,texture(d1,uv).r,mixT);\n  float ext=1.-exp(-den*strength*ds);\n  vec3 ld=normalize(lightPos-p);float phase=.48+.52*pow(max(0.,dot(rd,ld)),2.);\n  col+=trans*ext*vec3(.64,.46,.26)*phase;trans*=1.-ext;\n }\n float alpha=1.-trans;outColor=vec4(col/max(alpha,.00001),alpha);\n}\n"});
const volQuad=new THREE.Mesh(new THREE.PlaneGeometry(2,2),volMat);volQuad.frustumCulled=false;volScene.add(volQuad);
let volumeOn=true;
function drawVolume(k,b,w,h){
 if(!volumeOn||progress<.12||progress>.98)return;
 if(dk!==k){d0.image.data.set(density.subarray(k*cells,(k+1)*cells));d1.image.data.set(density.subarray((k+1)*cells,(k+2)*cells));d0.needsUpdate=d1.needsUpdate=true;dk=k;}
 const dw=Math.ceil(w/2),dh=Math.ceil(h/2);if(depthTarget.width!==dw||depthTarget.height!==dh)depthTarget.setSize(dw,dh);
 points.visible=false;r.setRenderTarget(depthTarget);r.render(scene,camera);r.setRenderTarget(null);points.visible=true;
 vu.mixT.value=b;vu.invP.value.copy(camera.projectionMatrixInverse);vu.camWorld.value.copy(camera.matrixWorld);vu.lightPos.value.copy(lamps[1].position);
 if(volTarget.width!==dw||volTarget.height!==dh)volTarget.setSize(dw,dh);r.setRenderTarget(volTarget);r.render(volScene,volCam);r.setRenderTarget(null);r.autoClear=false;r.render(compositeScene,volCam);r.autoClear=true;
}
scene.add(new THREE.HemisphereLight(0xd7e5ff,0x3b2517,.36));
const lamps=cues.lights.map(q=>{const l=new THREE.SpotLight(new THREE.Color(...q.color),0,35,.8,.75,1.6);scene.add(l,l.target);return l});
const gallery=await makeGallery(scene,'materia');gallery.root.visible=false;
let progress=0,playing=false,dir=1,last=0;const state={ready:true,progress:0,points:N,frame:1,renderCount:0,drawCalls:0,triangles:0};
const lerp=THREE.MathUtils.lerp;
function set(x){progress=Math.max(0,Math.min(1,x));const time=progress*120,i=Math.min(119,Math.floor(time)),a=time-i,aa=motion.frames[i],bb=motion.frames[i+1];camera.position.fromArray(aa.position).lerp(new THREE.Vector3(...bb.position),a);camera.up.fromArray(aa.up).lerp(new THREE.Vector3(...bb.up),a).normalize();camera.lookAt(new THREE.Vector3(...aa.target).lerp(new THREE.Vector3(...bb.target),a));camera.fov=lerp(aa.fov,bb.fov,a);
 const w=Math.min(960,Math.max(1,c.clientWidth)),h=Math.round(w*c.clientHeight/Math.max(1,c.clientWidth));if(c.width!==w||c.height!==h)r.setSize(w,h,false);camera.aspect=w/h;camera.fov=THREE.MathUtils.radToDeg(2*Math.atan(Math.tan(THREE.MathUtils.degToRad(camera.fov/2))*Math.max(1,(16/9)/camera.aspect)));camera.updateProjectionMatrix();
 const morph=[];for(let j=0;j<panels.length;j++){const t=lerp(aa.panels[j],bb.panels[j],a);for(const node of morphs[j])node.morphTargetInfluences[0]=t;morph.push(t)}
 for(let j=0;j<leaves.length;j++)leaves[j].scale.setScalar(lerp(aa.leaves[j],bb.leaves[j],a));
 const t=progress*(F-1),k=Math.min(F-2,Math.floor(t)),b=t-k;for(let j=0;j<N;j++){const z=k*N+j;vis[j]=lerp(V[z],V[z+N],b);for(let d=0;d<3;d++)pos[j*3+d]=lerp(P[z*3+d],P[(z+N)*3+d],b)}geom.attributes.position.needsUpdate=true;geom.attributes.alpha.needsUpdate=true;m.uniforms.pixel.value=h;for(let j=0;j<4;j++){const inst=shardMeshes[j];for(let k=0;k<shardIds[j].length;k++){const id=shardIds[j][k];shardDummy.position.fromArray(pos,id*3);shardDummy.rotation.set(id*1.73+progress*2,id*.87+progress*1.3,id*2.13);shardDummy.scale.setScalar(radii[id]*vis[id]);shardDummy.updateMatrix();inst.setMatrixAt(k,shardDummy.matrix)}inst.instanceMatrix.needsUpdate=true;}
 const frame=time+1;cutX.value=lerp(E.offsets[i],E.offsets[i+1],a);cap.position.x=cutX.value;original.scene.visible=frame<81;cap.visible=frame<81;
 const reveal=THREE.MathUtils.smoothstep(progress,.48,.88);bakeReveal.value=reveal;const late=THREE.MathUtils.smoothstep(progress,.56,.83);for(const z of staged){for(let j=0;j<8;j++)z.weights[j]=lerp(z.originalWeights[j],1,late);z.m.color.copy(z.c).multiplyScalar(z.floor?(.0001+.08*reveal):(.035+.965*reveal));}spine.scale.set(1,1,1);spine.geometry.setDrawRange(0,Math.floor(lerp(cues.stem[i],cues.stem[i+1],a)*64)*8*6);for(let j=0;j<lamps.length;j++){const q=cues.lights[j].poses,aa=q[i],bb=q[i+1],l=lamps[j];l.position.fromArray(aa.p).lerp(new THREE.Vector3(...bb.p),a);l.target.position.fromArray(aa.t).lerp(new THREE.Vector3(...bb.t),a);l.intensity=lerp(aa.e,bb.e,a)*.095;}r.render(scene,camera);const mainCalls=r.info.render.calls,mainTriangles=r.info.render.triangles;drawVolume(k,b,w,h);
 state.renderCount++;Object.assign(state,{progress,frame,morph,leafScales:leaves.map(o=>o.scale.x),breadFrame:frame<81?frame:null,cutX:cutX.value,drawCalls:mainCalls,triangles:mainTriangles});}
function hash(){let h=2166136261;for(const a of [pos,vis])for(const v of new Uint32Array(a.buffer))h=Math.imul(h^v,16777619);return h>>>0}
function play(d){dir=d;playing=true;last=performance.now();if(d>0&&progress===1)set(0);if(d<0&&progress===0)set(1)}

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
