import * as T from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
try{
 const spector=new SPECTOR.Spector();spector.spyCanvases();const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(640,360);document.body.append(r.domElement);
 const scene=new T.Scene();scene.background=new T.Color(0x101c26);scene.add(new T.HemisphereLight(0xc4e9ed,0x322219,2));const light=new T.DirectionalLight(0xffd7a1,3);light.position.set(4,6,6);scene.add(light);const m=await new GLTFLoader().loadAsync('/generated/observatory.glb');scene.add(m.scene);const c=new T.PerspectiveCamera(36,16/9,.1,60);c.position.set(7,3.2,8);c.lookAt(0,1.7,0);
 const loop=()=>{r.render(scene,c);requestAnimationFrame(loop)};loop();
 window.captureReady=true;window.inspectFrame=()=>{spector.onCapture.add(c=>{window.frameCapture=c;window.captureDone=true});spector.captureCanvas(r.domElement)};
}catch(e){window.captureError=String(e.stack||e)}

