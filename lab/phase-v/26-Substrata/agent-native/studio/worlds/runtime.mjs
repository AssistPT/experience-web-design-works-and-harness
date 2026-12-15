import * as T from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {RGBELoader} from 'three/addons/loaders/RGBELoader.js';import {clone} from 'three/addons/utils/SkeletonUtils.js';import {validate,timeline,sample} from './contract.mjs';
export async function createRuntime(host,project,{width=960,height=540}={}){
 let p=validate(project),active=-1,scene,objects=[],worldMesh=[],last=null;const cache=new Map(),loader=new GLTFLoader();
 const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'low-power'});renderer.setSize(width,height,false);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;host.append(renderer.domElement);
 const hdr=await new RGBELoader().loadAsync('./assets/studio.hdr');hdr.mapping=T.EquirectangularReflectionMapping;const pmrem=new T.PMREMGenerator(renderer),env=pmrem.fromEquirectangular(hdr);hdr.dispose();pmrem.dispose();
 const camera=new T.PerspectiveCamera(40,width/height,.1,100);
 async function load(id){if(!cache.has(id))cache.set(id,await loader.loadAsync('./assets/'+id+'.glb'));return cache.get(id)}
 await Promise.all(['observatory','turbine','growth','strata'].map(load));
 function disposeScene(){if(!scene)return;for(const obj of objects){if(obj.mixer){obj.mixer.stopAllAction();obj.mixer.uncacheRoot(obj.group.children[0])}for(const mat of obj.mats)mat.dispose();}for(const x of worldMesh){x.geometry.dispose();x.material.dispose()}objects=[];worldMesh=[]}
 function decor(geo,mat,position,rot=0){const m=new T.Mesh(geo,mat);m.position.set(...position);m.rotation.x=rot;scene.add(m);worldMesh.push(m);return m}
 function build(i){disposeScene();active=i;const w=p.worlds[i];scene=new T.Scene();scene.background=new T.Color(w.background);scene.fog=new T.FogExp2(w.background,.046);scene.environment=env.texture;scene.environmentIntensity=.62;renderer.toneMappingExposure=w.exposure;
 scene.add(new T.HemisphereLight(0xcde4eb,0x251b15,1.1));const key=new T.SpotLight(0xffd5aa,145,30,.85,.65,1.6);key.position.set(-5,8,5);key.target.position.set(0,1.6,0);scene.add(key,key.target);const fill=new T.PointLight(w.accent,125,22,1.7);fill.position.set(5,4,-4);scene.add(fill);
 decor(new T.CircleGeometry(28,96),new T.MeshStandardMaterial({color:0x26353b,metalness:.28,roughness:.74}),[0,-.06,0],-Math.PI/2);
 decor(new T.CylinderGeometry(3.25,3.45,.16,96),new T.MeshStandardMaterial({color:0x26383d,metalness:.6,roughness:.42}),[0,.02,0]);
 for(let j=0;j<3;j++)decor(new T.TorusGeometry(3.35+j*.37,.016,6,100),new T.MeshBasicMaterial({color:j===1?w.accent:0x3e5156}),[0,.12,0],Math.PI/2);
 // Reusable template: normalized mesh bounds, independent cloned materials, source geometry untouched.
 for(const o of w.objects){const source=cache.get(o.asset),g=clone(source.scene),b=new T.Box3().setFromObject(g),center=b.getCenter(new T.Vector3()),size=b.getSize(new T.Vector3()),f=1/Math.max(size.x,size.y,size.z);g.scale.setScalar(f);g.position.copy(center.multiplyScalar(-f));let mats=[];g.traverse(m=>{if(m.isMesh){const adjust=old=>{let mat=old.clone();if(mat.color)mat.color.multiply(new T.Color(o.tint));if('metalness' in mat)mat.metalness=o.metallic;if('roughness'in mat)mat.roughness=o.roughness;mats.push(mat);return mat};m.material=Array.isArray(m.material)?m.material.map(adjust):adjust(m.material)}});
 const group=new T.Group();group.add(g);group.position.set(...o.position);group.rotation.set(...o.rotation);group.scale.setScalar(o.scale);scene.add(group);let mixer=null;if(source.animations.length){mixer=new T.AnimationMixer(g);source.animations.forEach(c=>mixer.clipAction(c).play())}objects.push({id:o.id,group,mats,mixer,spec:o})}
 }
 function render(t){const v=timeline(p,t);if(active!==v.index)build(v.index);const w=p.worlds[active],k=sample(w.camera,v.local);camera.position.set(...k.p);camera.lookAt(...k.target);camera.fov=k.fov;camera.updateProjectionMatrix();for(const o of objects){o.group.rotation.y=o.spec.rotation[1]+v.local*w.duration*o.spec.spin;if(o.mixer)o.mixer.setTime(v.local*w.duration)}renderer.render(scene,camera);last={...v,world:w.id,title:w.title,subtitle:w.subtitle,objects:objects.length,triangles:renderer.info.render.triangles,calls:renderer.info.render.calls,width,height,overBudget:renderer.info.render.triangles>180000};return last}
 return {render,setProject(s){p=validate(s);active=-1;return structuredClone(p)},getProject:()=>structuredClone(p),stats:()=>last,canvas:renderer.domElement,dispose(){disposeScene();env.dispose();renderer.dispose()}}
}

