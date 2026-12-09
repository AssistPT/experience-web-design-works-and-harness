import fs from 'node:fs';const path='preview/main.js';let s=fs.readFileSync(path,'utf8');
const start=s.indexOf('const bread=[];'),end=s.indexOf('const pos=',start);if(start<0||end<0)throw Error('bread block');
const replacement=String.raw`const E=await fetchOk('erosion.json').then(x=>x.json());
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
original.scene.traverse(o=>{if(o.isMesh)o.material=Array.isArray(o.material)?o.material.map(()=>crust):crust});
const cp=[],ci=[];const [fw,fh]=E.frontDims;
for(let j=0;j<fh;j++)for(let i=0;i<fw;i++){const k=2*(j*fw+i),x=E.frontMin+(E.frontMax-E.frontMin)*(rawFront[k]*256+rawFront[k+1])/65535;cp.push(x,THREE.MathUtils.lerp(E.frontLo[1],E.frontHi[1],j/(fh-1)),-THREE.MathUtils.lerp(E.frontLo[0],E.frontHi[0],i/(fw-1)))}
for(let j=0;j<fh-1;j++)for(let i=0;i<fw-1;i++){const k=j*fw+i;ci.push(k,k+1,k+fw,k+1,k+fw+1,k+fw)}
const cg=new THREE.BufferGeometry();cg.setAttribute('position',new THREE.Float32BufferAttribute(cp,3));cg.setIndex(ci);cg.computeVertexNormals();
const cap=new THREE.Mesh(cg,erosionMat(detail(new THREE.MeshStandardMaterial({color:new THREE.Color(.49,.32,.15),roughness:.88,side:THREE.DoubleSide}),.42,84),true));cap.frustumCulled=false;scene.add(cap);
`;
s=s.slice(0,start)+replacement+s.slice(end);
const a=s.indexOf('const frame=time+1;let n=-1;'),b=s.indexOf('const reveal=',a);if(a<0||b<0)throw Error('frame block');
s=s.slice(0,a)+"const frame=time+1;cutX.value=lerp(E.offsets[i],E.offsets[i+1],a);cap.position.x=cutX.value;original.scene.visible=frame<81;cap.visible=frame<81;\n "+s.slice(b);
s=s.replace('breadFrame:n<0?null:motion.breadFrames[n]','breadFrame:frame<81?frame:null,cutX:cutX.value');
fs.writeFileSync(path,s);
