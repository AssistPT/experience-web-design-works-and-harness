import fs from 'node:fs';const path='preview/main.js';let s=fs.readFileSync(path,'utf8');
function rep(a,b){if(!s.includes(a))throw Error('missing '+a);s=s.replace(a,b)}
rep("const volScene=new THREE.Scene(),volCam=new THREE.Camera();","const volScene=new THREE.Scene(),volCam=new THREE.Camera();const volTarget=new THREE.WebGLRenderTarget(320,180,{depthBuffer:false});const compositeScene=new THREE.Scene(),compositeMaterial=new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,uniforms:{volume:{value:volTarget.texture}},vertexShader:'varying vec2 uvScreen;void main(){uvScreen=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 uvScreen;uniform sampler2D volume;void main(){gl_FragColor=texture2D(volume,uvScreen);}'});const composite=new THREE.Mesh(new THREE.PlaneGeometry(2,2),compositeMaterial);composite.frustumCulled=false;compositeScene.add(composite);");
rep('strength:{value:1.65}','strength:{value:.65}');
rep('glslVersion:THREE.GLSL3,transparent:true,depthTest:false','glslVersion:THREE.GLSL3,transparent:false,depthTest:false');
rep('float ds=(t1-t0)/32.','float ds=(t1-t0)/24.');
rep('for(int i=0;i<32;i++)','for(int i=0;i<24;i++)');
rep('r.autoClear=false;r.render(volScene,volCam);r.autoClear=true;','if(volTarget.width!==dw||volTarget.height!==dh)volTarget.setSize(dw,dh);r.setRenderTarget(volTarget);r.render(volScene,volCam);r.setRenderTarget(null);r.autoClear=false;r.render(compositeScene,volCam);r.autoClear=true;');
fs.writeFileSync(path,s);
