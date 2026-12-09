import fs from 'node:fs';const path='preview/main.js';let s=fs.readFileSync(path,'utf8');
const start=s.indexOf('const count=500,'),end=s.indexOf('scene.add(new THREE.HemisphereLight',start);if(start<0||end<0)throw Error('haze block');
const vol=String.raw`const VM=await fetchOk('volume.json').then(x=>x.json()),density=await inflate('density.z'),cells=VM.dims.reduce((a,b)=>a*b,1);
if(density.length!==cells*VM.states)throw Error('density data mismatch');
function densityTex(){const t=new THREE.Data3DTexture(new Uint8Array(cells),...VM.dims);t.format=THREE.RedFormat;t.minFilter=t.magFilter=THREE.LinearFilter;t.unpackAlignment=1;t.needsUpdate=true;return t}
const d0=densityTex(),d1=densityTex();let dk=-1;
const depthTarget=new THREE.WebGLRenderTarget(320,180,{depthBuffer:true});depthTarget.depthTexture=new THREE.DepthTexture(320,180,THREE.UnsignedIntType);
const volScene=new THREE.Scene(),volCam=new THREE.Camera();
const vu={d0:{value:d0},d1:{value:d1},mixT:{value:0},sceneDepth:{value:depthTarget.depthTexture},invP:{value:new THREE.Matrix4()},camWorld:{value:new THREE.Matrix4()},boundsLo:{value:new THREE.Vector3(...VM.lo)},boundsHi:{value:new THREE.Vector3(...VM.hi)},dims:{value:new THREE.Vector3(...VM.dims)},lightPos:{value:new THREE.Vector3()},strength:{value:1.65}};
const volMat=new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,transparent:true,depthTest:false,depthWrite:false,uniforms:vu,
vertexShader:'out vec2 uvScreen;void main(){uvScreen=uv;gl_Position=vec4(position.xy,0.,1.);}',
fragmentShader:`
const frag=String.raw`
precision highp sampler3D;
uniform sampler3D d0,d1;uniform sampler2D sceneDepth;uniform float mixT,strength;uniform mat4 invP,camWorld;uniform vec3 boundsLo,boundsHi,dims,lightPos;
in vec2 uvScreen;out vec4 outColor;
vec3 unproject(float z){vec4 p=invP*vec4(uvScreen*2.-1.,z*2.-1.,1.);return (camWorld*vec4(p.xyz/p.w,1.)).xyz;}
void main(){
 vec3 o=camWorld[3].xyz,rd=normalize(unproject(1.)-o);
 vec3 a=(boundsLo-o)/rd,b=(boundsHi-o)/rd,mn=min(a,b),mx=max(a,b);
 float t0=max(0.,max(mn.x,max(mn.y,mn.z))),t1=min(mx.x,min(mx.y,mx.z));
 float depth=texture(sceneDepth,uvScreen).r;if(depth<.999999)t1=min(t1,length(unproject(depth)-o)-.015);
 if(t1<=t0){outColor=vec4(0.);return;}
 float ds=(t1-t0)/32.,trans=1.;vec3 col=vec3(0.);
 for(int i=0;i<32;i++){
  vec3 p=o+rd*(t0+(float(i)+.5)*ds);
  vec3 uv=((p-boundsLo)/(boundsHi-boundsLo)*(dims-1.)+.5)/dims;
  float den=mix(texture(d0,uv).r,texture(d1,uv).r,mixT);
  float ext=1.-exp(-den*strength*ds);
  vec3 ld=normalize(lightPos-p);float phase=.48+.52*pow(max(0.,dot(rd,ld)),2.);
  col+=trans*ext*vec3(.64,.46,.26)*phase;trans*=1.-ext;
 }
 float alpha=1.-trans;outColor=vec4(col/max(alpha,.00001),alpha);
}
`;
const rest=String.raw`});
const volQuad=new THREE.Mesh(new THREE.PlaneGeometry(2,2),volMat);volQuad.frustumCulled=false;volScene.add(volQuad);
let volumeOn=true;
function drawVolume(k,b,w,h){
 if(!volumeOn||progress<.12||progress>.98)return;
 if(dk!==k){d0.image.data.set(density.subarray(k*cells,(k+1)*cells));d1.image.data.set(density.subarray((k+1)*cells,(k+2)*cells));d0.needsUpdate=d1.needsUpdate=true;dk=k;}
 const dw=Math.ceil(w/2),dh=Math.ceil(h/2);if(depthTarget.width!==dw||depthTarget.height!==dh)depthTarget.setSize(dw,dh);
 points.visible=false;r.setRenderTarget(depthTarget);r.render(scene,camera);r.setRenderTarget(null);points.visible=true;
 vu.mixT.value=b;vu.invP.value.copy(camera.projectionMatrixInverse);vu.camWorld.value.copy(camera.matrixWorld);vu.lightPos.value.copy(lamps[1].position);
 r.autoClear=false;r.render(volScene,volCam);r.autoClear=true;
}
`;
s=s.slice(0,start)+vol+JSON.stringify(frag)+rest+s.slice(end);
const a=s.indexOf('for(let j=0;j<count;j++)'),b=s.indexOf('for(let j=0;j<4;j++)',a);if(a<0||b<0)throw Error('haze update');
s=s.slice(0,a)+'m.uniforms.pixel.value=h;'+s.slice(b);
s=s.replace('r.render(scene,camera);\n state.renderCount++','r.render(scene,camera);const mainCalls=r.info.render.calls,mainTriangles=r.info.render.triangles;drawVolume(k,b,w,h);\n state.renderCount++').replace('drawCalls:r.info.render.calls,triangles:r.info.render.triangles','drawCalls:mainCalls,triangles:mainTriangles');
s=s.replace('hash,play,stop:()=>playing=false','hash,play,stop:()=>playing=false,volume:(on,strength)=>{volumeOn=on;if(strength!==undefined)vu.strength.value=strength;set(progress)}');
fs.writeFileSync(path,s);
