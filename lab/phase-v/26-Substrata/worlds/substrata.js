import * as T from 'three';
import {V,random,material,mesh,terrain,cast,lineTube,pointsField,light,atmosphere,smooth,canyonWall,archBlocks,mineralSurface} from '../runtime/geometry.js';
export const meta={name:'SUBSTRATA',subtitle:'A signal beneath the surface',chapters:[{title:'01 / The descent',name:'Beneath the surface',copy:'Follow the fractured seam into the earth.'},{title:'02 / The archive',name:'A machine that remembers',copy:'Activate the resonator. Its outer mechanism unfolds and releases the signal.'},{title:'03 / The bloom',name:'Life after silence',copy:'The signal arrives in a living mineral garden.'}],duration:24,assets:['strata-lod','turbine','growth','growth-lod'],background:0x152529,fog:.035,audio:[55,82.5,110],bounds:[.33,.70]};
export function build(scene,assets){
 const group=new T.Group();scene.add(group);const rnd=random(318);
 const base=material(0x26393b,.78,.15),metal=material(0x9a6941,.37,.72),pale=material(0x748b87,.5,.28),glow=material(0x9ae8d3,.38,.1,0x46dfb2,1.15),warm=material(0xd9ad60,.4,.2,0xff9c39,1.25);
 const floor=terrain({width:74,length:132,segments:100,height:2.3,seed:9,centerZ:-30,colorA:0x233239,colorB:0x6b7162,channel:3.4,flatten:[{x:0,z:-33,inner:6.8,fade:3},{x:0,z:-75,inner:12,fade:3}]});group.add(floor);
 // Chapter 1: cliffs cut by a narrow luminous seam, uneven geology and erosion terraces.
 const a=[];for(let i=0;i<110;i++){const side=i%2?1:-1,z=22-rnd()*43,x=side*(6.2+rnd()*12);a.push({p:[x,-.8,z],r:[(rnd()-.5)*.16,rnd()*6.28,(rnd()-.5)*.15],s:[.8+rnd()*1.3,.65+rnd()*1.8,.8+rnd()*1.3],color:i%3?0x8ca09b:0x566e70})}
 const canyon=new T.Group();group.add(canyon);cast(assets['strata-lod'],a.length,i=>a[i],canyon);for(const side of [-1,1])canyonWall(side,mineralSurface(material(0xb5c2bd,.82,.12)),canyon);
 for(let i=0;i<12;i++){let z=17-i*3.1;lineTube([[-4.9,.02,z],[-2.7,.025,z-.9],[0,.02,z-1.3],[2.2,.025,z-1.9],[5,.02,z-2.3]],.023,i%3===0?glow:metal,group,20)}
 const seam=lineTube([[0,.07,22],[-.6,.08,14],[1.1,.08,5],[-.8,.08,-5],[0,.08,-16],[0,.08,-24]],.065,glow,group,100);
 // Chapter 2: a vaulted archival chamber with ribs, conductive rails, and a DCC turbine.
 const zc=-33,blockMat=mineralSurface(material(0x899b96,.72,.23)),archMat=material(0x506565,.49,.6),ribMat=material(0x243236,.63,.45);
 for(let i=0;i<8;i++){const z=zc+12-i*3.5;if(i%2===0)archBlocks(z,9,.95,.6,27,group,blockMat);let pts=[];for(let k=0;k<=24;k++){let th=k*Math.PI/24;pts.push([Math.cos(th)*8.9,Math.sin(th)*8.9+.3,z])}lineTube(pts,.23,ribMat,group,48);lineTube(pts.map(v=>[v[0]*.94,v[1]*.94,v[2]-.18]),.052,i%2?metal:archMat,group,48);for(const sign of [-1,1]){mesh(new T.BoxGeometry(.32,.18,2.8),warm,[sign*8.3,.25,z],group)}}
 const dais=mesh(new T.CylinderGeometry(5.6,6.2,.48,80),base,[0,-.02,zc],group);
 for(let i=0;i<4;i++){const o=mesh(new T.TorusGeometry(4.3+i*.4,.035,6,96),i===1?warm:metal,[0,.25,zc],group);o.rotation.x=-Math.PI/2}
 const rotor=new T.Group();rotor.position.set(0,3.8,zc-3);group.add(rotor);
 const turbine=assets.turbine.clone(true);turbine.rotation.x=Math.PI/2;rotor.add(turbine);
 const halo=mesh(new T.TorusGeometry(3.22,.043,10,128),warm,[0,0,.1],rotor);
 const shell=new T.Group();rotor.add(shell);
 for(let i=0;i<18;i++){let a=i*Math.PI*2/18;let o=mesh(new T.BoxGeometry(.18,1.15,.25),metal,[Math.cos(a)*3.5,Math.sin(a)*3.5,0],shell);o.rotation.z=a-Math.PI/2;}
 for(let i=0;i<6;i++){let a=i*Math.PI/3;lineTube([[Math.cos(a)*3.7,3.8+Math.sin(a)*3.7,zc-3],[Math.cos(a)*5.5,3.8+Math.sin(a)*5.5,zc-6],[Math.cos(a)*7,3.8+Math.sin(a)*4.4,zc-9]],.095,metal,group,25)}
 const ring=mesh(new T.TorusGeometry(1.15,.085,12,90),glow,[0,0,.4],rotor);
 const center=mesh(new T.IcosahedronGeometry(.69,3),material(0x8bdfce,.19,.25,0x53aead,1.05),[0,0,.1],rotor);
 // Chapter 3: a garden of branching crystalline growths around a submerged basin.
 const zz=-75, pool=mesh(new T.CircleGeometry(11.3,96),new T.ShaderMaterial({uniforms:{uTime:{value:0},uEnergy:{value:0}},vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 vUv; uniform float uTime,uEnergy;void main(){vec2 p=(vUv-.5)*2.;float r=length(p);float w=sin(42.*r-uTime*5.+sin(p.x*12.))*sin(28.*p.y+uTime*2.);float a=pow(.5+.5*w,6.);vec3 c=mix(vec3(.025,.095,.10),vec3(.07,.32,.29),a*(.5+uEnergy*.5));c+=vec3(.12,.32,.27)*pow(max(0.,1.-r),3.);gl_FragColor=vec4(c,1.);}' }),[0,-.11,zz],group);pool.rotation.x=-Math.PI/2;
 const growths=[];for(let i=0;i<44;i++){const a=rnd()*6.283,r=10+rnd()*12;const x=Math.cos(a)*r,z=zz+Math.sin(a)*r;if(Math.abs(x)<6&&z>zz-3)continue;growths.push({p:[x,-.14,z],r:[0,rnd()*6.28,0],s:[.4+rnd()*.8,.45+rnd()*1.1,.4+rnd()*.8],color:i%4?0x568a87:0xa8c9b6})}
 const garden=new T.Group();group.add(garden);const grow=cast(assets['growth-lod'],growths.length,i=>growths[i],garden);
 const landmark=new T.Group();landmark.position.set(0,0,zz-10);garden.add(landmark);const main=assets.growth.clone(true);main.scale.setScalar(1.8);landmark.add(main);
 const stems=[];for(let i=0;i<32;i++){let a=i*2.399963,rr=2.6+Math.sqrt(i)*.59,h=.55+(i%7)*.24;let x=Math.cos(a)*rr,z=zz+Math.sin(a)*rr;lineTube([[x,-.03,z],[x*.96,h*.5,z+.2],[x*.9,h,z+.35]],.034,glow,group,20);stems.push(mesh(new T.IcosahedronGeometry(.11+(i%3)*.045,1),glow,[x*.9,h,z+.35],group))}
 for(let i=0;i<3;i++){let o=mesh(new T.TorusGeometry(4.5+i*2.1,.027,6,128),glow,[0,.025+i*.015,zz],group);o.rotation.x=-Math.PI/2}
 const particles=[pointsField({parent:group,center:[0,5,3],bounds:[27,13,42],color:0x8cbca5,count:1300}),pointsField({parent:group,center:[0,4,zc],bounds:[16,8,26],color:0xe5ae64,count:900,seed:20}),pointsField({parent:group,center:[0,5,zz],bounds:[34,12,35],color:0x7fe6c3,count:1800,seed:81})];
 const fog=[atmosphere(group,[-5,4,2],11,0x2d6b6f),atmosphere(group,[0,5,zc-8],12,0xb3702a),atmosphere(group,[3,7,zz-9],17,0x1c8b71)];
 scene.add(new T.HemisphereLight(0x91c3c5,0x24221d,2.05));const sun=new T.DirectionalLight(0xc3e4d9,2.3);sun.position.set(-9,18,6);scene.add(sun);light(group,0x8faea5,19,[1,6,8]);light(group,0x85c7c0,15,[-5,7,14]);light(group,0xffb961,24,[0,6,zc-1]);light(group,0x42e3ae,23,[0,7,zz]);light(group,0x5b8bcc,17,[-8,3,zz+5]);
 const signalPath=new T.CatmullRomCurve3([[0,3.8,zc-3],[1,1.4,zc-9],[-.8,1.1,-49],[1.4,.7,-57],[0,.5,zz],[0,5.8,zz-10]].map(v=>V(...v)));
 const pulse=mesh(new T.IcosahedronGeometry(.18,2),material(0xe8fff2,.35,0,0x8fffd3,2.5),[0,0,0],group);
 const conduit=mesh(new T.TubeGeometry(signalPath,100,.042,6,false),new T.MeshBasicMaterial({color:0x73bfac,transparent:true,opacity:.15}),null,group);
 const petals=[];for(let i=0;i<12;i++){let a=i*Math.PI/6;let pet=mesh(new T.BoxGeometry(.10,1.18,.18),metal,[Math.cos(a)*3.33,Math.sin(a)*3.33,.2],rotor);pet.rotation.z=a-Math.PI/2;petals.push({o:pet,a})}
 const cameraKeys=[[0,[0,4.2,19],[0,3.6,-4]],[.18,[-2.1,2.7,0],[.4,3.1,-18]],[.33,[0,2.5,-18],[0,3.5,-34]],[.48,[.3,3.4,-25],[0,3.8,zc-3]],[.60,[3.8,4.8,-37],[0,3.5,zc-3]],[.70,[0,4.3,-51],[0,3.9,zz]],[.85,[-2.8,5.4,-62],[0,2.7,zz-3]],[1,[2.5,8.2,-66],[0,2.5,zz-6]]];
 return {cameraKeys,chapters:meta.chapters,chapterStops:[0,.48,.85],target:rotor.position.clone(),soundPositions:[V(0,3,-4),V(0,4,zc),V(0,4,zz)], update({p,energy,camera}){const t=p*24;canyon.visible=p<.68;garden.visible=p>.50;const travel=smooth((p-.43)/.57);pulse.visible=energy>.02&&p>.40;pulse.position.copy(signalPath.getPoint(travel));pulse.scale.setScalar(.6+energy*.9);conduit.material.opacity=.08+energy*.45;for(const {o,a} of petals){o.position.set(Math.cos(a)*(3.33+energy*.8),Math.sin(a)*(3.33+energy*.8),energy*.35);o.rotation.z=a-Math.PI/2+energy*.34;}rotor.rotation.z=t*.21+energy*.85;turbine.scale.setScalar(1+energy*.10);shell.scale.setScalar(1+energy*.19);ring.scale.setScalar(1+energy*.46);center.rotation.set(t*.31,t*.22,t*.14);center.scale.setScalar(1+energy*.33);pool.material.uniforms.uTime.value=t;pool.material.uniforms.uEnergy.value=energy;for(const u of particles){u.uTime.value=t;u.uEnergy.value=energy}for(let i=0;i<stems.length;i++){stems[i].scale.setScalar(.72+.28*Math.sin(t*2+i)+energy*.55)}landmark.scale.set(1+energy*.15,.65+energy*.5,1+energy*.15);fog.forEach(o=>{o.quaternion.copy(camera.quaternion);o.material.uniforms.t.value=t});grow.forEach(o=>{o.material.emissive?.setHex(0x174a37);o.material.emissiveIntensity=.05+energy*.18});},dispose(){group.removeFromParent()}};
}
