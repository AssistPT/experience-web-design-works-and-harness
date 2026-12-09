import fs from 'node:fs';let s=fs.readFileSync('site/genesis.js','utf8');function rep(a,b){if(!s.includes(a))throw Error('missing '+a.slice(0,80));s=s.replace(a,b)}
rep("import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';","import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';\nimport {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';\nimport {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';");
rep("const tl=new THREE.TextureLoader(),load=new GLTFLoader();","const tl=new THREE.TextureLoader(),load=new GLTFLoader();load.setMeshoptDecoder(MeshoptDecoder);load.setKTX2Loader(new KTX2Loader().setTranscoderPath('./assets/basis/').detectSupport(r));");
rep("group.add(stems,grains,awns);",String.raw`// Imported textured wheat patch with deterministic placement and actual source LOD1.
const wheat=await load.loadAsync('./assets/wheat-patch.glb');wheat.scene.updateMatrixWorld(true);
const bb=new THREE.Box3().setFromObject(wheat.scene),sz=bb.getSize(new THREE.Vector3()),ctr=bb.getCenter(new THREE.Vector3());const meshes=[];wheat.scene.traverse(o=>{if(o.isMesh)meshes.push(o)});
const patches=54;for(const source of meshes){const instances=new THREE.InstancedMesh(source.geometry,source.material,patches);for(let i=0;i<patches;i++){const x=-7.7+(i%9)*1.03+(rnd()-.5)*.3,z=-5.8+Math.floor(i/9)*.94+(rnd()-.5)*.24;const k=1.65/Math.max(.001,sz.y);dummy.position.set(x,-1.05-bb.min.y*k,z);dummy.scale.setScalar(k*(.86+rnd()*.20));dummy.rotation.set(0,rnd()*Math.PI*2,0);dummy.updateMatrix();instances.setMatrixAt(i,dummy.matrix.clone().multiply(source.matrixWorld));}group.add(instances);}
`);
rep("macro.rotation.set(.2,-.2,-.6);scene.add(macro);","macro.rotation.set(.2,-.2,-.6);scene.add(macro);");
rep("const soilTex=new THREE.CanvasTexture", "const soilTex=new THREE.CanvasTexture");
rep("const fireMat=new THREE.MeshBasicMaterial({color:0xd97722});","const masonry=await tl.loadAsync('./assets/stone-color.jpg');masonry.colorSpace=THREE.SRGBColorSpace;masonry.wrapS=masonry.wrapT=THREE.RepeatWrapping;masonry.repeat.set(3,3);brick.map=masonry;brick.bumpMap=masonry;brick.bumpScale=.065;stone.map=masonry;stone.bumpMap=masonry;stone.bumpScale=.04;const fireMat=new THREE.MeshBasicMaterial({color:0xd97722});");
rep("const v=THREE.MathUtils.smoothstep(t,.12,.24)","const v=THREE.MathUtils.smoothstep(t,.12,.24)");
rep("stalks,grains:stalks*per,oven:true","wheatPatches:patches,oven:true");
rep("macro.visible=t<.24","macro.visible=t<.24");
rep("const hemi=new THREE.HemisphereLight(0xffe3b5,0x4a2c18,1.7)","const hemi=new THREE.HemisphereLight(0xffe3b5,0x4a2c18,.88)");
rep("const sun=new THREE.DirectionalLight(0xffd499,2.7)","const sun=new THREE.DirectionalLight(0xffd499,2.0)");
rep("const kernel=grainGeo();","const kernel=grainGeo();const grainSurface=await tl.loadAsync('./assets/stone-color.jpg');grainSurface.colorSpace=THREE.SRGBColorSpace;husk.roughness=.79;husk.onBeforeCompile=shader=>{shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\\nvarying vec3 kernelP;').replace('#include <begin_vertex>','#include <begin_vertex>\\nkernelP=position;');shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\\nvarying vec3 kernelP;').replace('#include <color_fragment>','#include <color_fragment>\\nfloat v=sin(kernelP.y*230.+sin(kernelP.z*135.)*3.);diffuseColor.rgb*=.88+.12*v;');};");
fs.writeFileSync('site/genesis.js',s);
let g=fs.readFileSync('site/gallery.js','utf8');g=g.replace("arch(x,-1.73,3.75,4.15);","if(mode==='materia')arch(x,-1.73,3.75,4.15);else{box(.065,3.9,.07,x-1.9,.9,-1.75,gold);box(.065,3.9,.07,x+1.9,.9,-1.75,gold);box(3.85,.07,.07,x,2.85,-1.75,gold)}");fs.writeFileSync('site/gallery.js',g);
