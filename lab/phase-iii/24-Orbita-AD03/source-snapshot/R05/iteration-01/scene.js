import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const $=id=>document.getElementById(id),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=T.MathUtils.lerp,ss=(a,b,x)=>T.MathUtils.smoothstep(x,a,b),V=(x,y,z)=>new T.Vector3(x,y,z);
const query=new URLSearchParams(location.search), manual=query.has('manual');
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:manual,powerPreference:'high-performance'});
renderer.setPixelRatio(1);renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.AgXToneMapping;renderer.toneMappingExposure=1.12;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;$('world').prepend(renderer.domElement);
const scene=new T.Scene();scene.background=new T.Color('#21130e');scene.fog=new T.FogExp2('#25150e',.022);
const camera=new T.PerspectiveCamera(44,16/9,.05,100);const pmrem=new T.PMREMGenerator(renderer),room=new RoomEnvironment();scene.environment=pmrem.fromScene(room,.05).texture;scene.environmentIntensity=.18;room.dispose();
function spot(color,power,pos,target,angle=.75,shadow=false){let l=new T.SpotLight(color,power,0,angle,.78,2);l.position.copy(pos);l.target.position.copy(target);scene.add(l,l.target);if(shadow){l.castShadow=true;l.shadow.mapSize.set(2048,2048);l.shadow.camera.near=.2;l.shadow.camera.far=42;l.shadow.normalBias=.025;l.shadow.bias=-.0001;l.shadow.radius=4;}return l}
let key=spot('#ffd3a0',1700,V(-5,9,7),V(1,0,-4),.82,true),rim=spot('#ffbd72',2100,V(4,7,-12),V(0,1,-4),.90),fill=spot('#f5e3cc',240,V(6,3,6),V(1,0,-4),.9);
const glow=new T.PointLight('#ffb45c',35,18,2);glow.position.set(1.4,2.8,0);scene.add(glow);
const ground=new T.Mesh(new T.PlaneGeometry(160,160),new T.MeshStandardMaterial({color:0x302015,roughness:.94}));ground.rotation.x=-Math.PI/2;ground.position.y=-1.6;ground.receiveShadow=true;scene.add(ground);
let seed=53;const rnd=()=>((seed=Math.imul(seed,1664525)+1013904223|0)>>>0)/4294967296;
const grain=document.createElement('canvas');grain.width=grain.height=512;const ctx=grain.getContext('2d');let im=ctx.createImageData(512,512);for(let j=0;j<512;j++)for(let i=0;i<512;i++){let n=(rnd()-.5)*33+9*Math.sin(i*.081+j*.052)+5*Math.sin(i*.22-j*.29);let k=(j*512+i)*4;im.data[k]=cl(180+n,0,255);im.data[k+1]=cl(158+n,0,255);im.data[k+2]=cl(134+n,0,255);im.data[k+3]=255}ctx.putImageData(im,0,0);for(let k=0;k<750;k++){let x=rnd()*512,y=rnd()*512;ctx.fillStyle='rgba(70,37,17,'+(.05+rnd()*.18)+')';ctx.beginPath();ctx.ellipse(x,y,1+rnd()*5,.4+rnd()*1.2,rnd()*Math.PI,0,Math.PI*2);ctx.fill()}let texture=new T.CanvasTexture(grain);texture.colorSpace=T.SRGBColorSpace;texture.wrapS=texture.wrapT=T.RepeatWrapping;texture.anisotropy=4;
const crustMat=new T.MeshStandardMaterial({map:texture,vertexColors:true,roughness:.86,side:T.DoubleSide,bumpMap:texture,bumpScale:.07});
const palette=['#c1864a','#865024','#e5b97c','#a76632','#d39b57','#794525','#c58b4c'].map(c=>new T.Color(c));
// A layered, broken crust landscape: two interlocking banks. Their broken seam is an opening, not a product platform.
function bank(side,depth,phase,scale=1){
 const geos=[],nu=52,nv=28;
 for(let k=0;k<7;k++){
  let pos=[],uv=[],col=[],idx=[];let c=palette[k];
  for(let i=0;i<=nu;i++){let u=i/nu,y=-2.0+u*8.0;let seam=1.20+1.08*Math.sin(u*3.8+phase)+.32*Math.sin(u*10.7+phase)+.12*Math.sin(u*35+k*.55);
   for(let j=0;j<=nv;j++){let v=j/nv,edge=seam+(k*.115)*(1+.25*Math.sin(u*9));let x=side*(edge+v*(7.7+2.4*u));let z=depth+k*.23+.95*Math.sin(u*4.6+v*2.4+phase)+.88*Math.sin(v*4.2+u*4+phase)+.12*Math.sin(u*20+v*17+k);z+=v*v*1.0;pos.push(x*scale,y*scale,z*scale);uv.push(v*3,u*4);let shading=.85+.13*Math.sin(u*19+v*7+k)+.07*Math.sin(u*63+v*42);col.push(c.r*shading,c.g*shading,c.b*shading);}
  }
  for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){let a=i*(nv+1)+j;idx.push(a,a+1,a+nv+2,a,a+nv+2,a+nv+1)}
  let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setIndex(idx);g.computeVertexNormals();geos.push(g);
 }
 let m=new T.Mesh(mergeGeometries(geos),crustMat);m.castShadow=true;m.receiveShadow=true;return m;
}
const left=bank(-1,2.1,.5),right=bank(1,2.1,-.6);scene.add(left,right);
const backLeft=bank(-1,-11.0,1.3,.88),backRight=bank(1,-14.0,2.1,.86);backLeft.position.x=-3.5;backLeft.rotation.y=.52;backRight.position.x=5;backRight.rotation.y=-.40;scene.add(backLeft,backRight);
// Low folded fragments frame the floor only at the far edges; no platforms beneath the food.
let lowLeft=bank(-1,-5,1.8,.45),lowRight=bank(1,-7,2.9,.38);lowLeft.rotation.z=-.88;lowLeft.position.set(-5,-1.15,-2);lowRight.rotation.z=.85;lowRight.position.set(6,-1.25,-1.5);scene.add(lowLeft,lowRight);
const loader=new GLTFLoader();loader.setMeshoptDecoder(MeshoptDecoder);
const homes=[V(1.8,-.65,-4.7),V(-4,-.8,-10.8),V(5.2,-1.0,-12.6)],sizes=[6.15,3.45,3.8],names=['Hojaldre','Pastel','Galleta'],ids=['02','01','03'];
const heroes=[null,null,null];let selected=-1,focus=0,focusGoal=0,scrollGoal=0,p=0,ready=false,otherPromise=null,loadingOther=false;
const shadowTex=(()=>{let c=document.createElement('canvas');c.width=c.height=128;let x=c.getContext('2d'),g=x.createRadialGradient(64,64,4,64,64,60);g.addColorStop(0,'rgba(17,7,3,.65)');g.addColorStop(.55,'rgba(17,7,3,.28)');g.addColorStop(1,'rgba(17,7,3,0)');x.fillStyle=g;x.fillRect(0,0,128,128);return new T.CanvasTexture(c)})();
async function loadHero(i){if(heroes[i])return heroes[i];let {scene:o}=await loader.loadAsync('./hero-'+ids[i]+'.glb');let box=new T.Box3().setFromObject(o),size=box.getSize(V(0,0,0)),center=box.getCenter(V(0,0,0)),wrap=new T.Group();o.position.sub(center);wrap.add(o);wrap.scale.setScalar(sizes[i]/Math.max(size.x,size.y,size.z));wrap.rotation.y=[-.50,.20,.32][i];wrap.traverse(x=>{if(x.isMesh){x.castShadow=true;x.receiveShadow=true;for(let m of Array.isArray(x.material)?x.material:[x.material])if(m.map)m.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())}});wrap.position.copy(homes[i]);scene.add(wrap);let bounds=new T.Box3().setFromObject(wrap);wrap.position.y+=-1.56-bounds.min.y;homes[i].y=wrap.position.y;
let sh=new T.Mesh(new T.PlaneGeometry(sizes[i]*1.15,sizes[i]*.74),new T.MeshBasicMaterial({map:shadowTex,transparent:true,depthWrite:false}));sh.rotation.x=-Math.PI/2;sh.position.set(homes[i].x,-1.578,homes[i].z);scene.add(sh);wrap.userData.shadow=sh;heroes[i]=wrap;return wrap}
async function others(){if(!otherPromise){loadingOther=true;otherPromise=Promise.all([loadHero(1),loadHero(2)]).finally(()=>loadingOther=false);}return otherPromise;}
const pathP=[V(-.8,2.3,12.6),V(-.2,2.15,10.3),V(.8,2.1,6.3),V(1.7,2.0,2.0),V(2.0,3.4,1.0),V(-.9,5.7,3.5)];
const pathT=[V(1.1,1.2,0),V(1.3,.9,-1.3),V(1.7,.3,-4.7),V(1.8,-.3,-4.7),V(1.0,.0,-7.6),V(.4,.0,-9.2)];
const curve=new T.CatmullRomCurve3(pathP,false,'centripetal'),aim=new T.CatmullRomCurve3(pathT,false,'centripetal');
const articles=[...document.querySelectorAll('#copy article')],buttons=[...document.querySelectorAll('[data-i]')];
let reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;let lastFocus=-1;
function layout(){let w=innerWidth,h=innerHeight;renderer.setSize(w,h);camera.aspect=w/h;camera.updateProjectionMatrix()}
function draw(q,f=focus,sel=selected){
 q=cl(q);const opening=ss(.08,.50,q),far=ss(.60,.92,q),fr=ss(0,1,f);
 left.position.set(mix(1.0,-7.1,opening),0,mix(0,-.7,opening));right.position.set(mix(-.8,7.1,opening),0,mix(.20,-.5,opening));left.rotation.y=mix(.06,.78,opening);right.rotation.y=mix(-.04,-.70,opening);left.rotation.z=-.09*opening;right.rotation.z=.09*opening;
 backLeft.position.x=-3.5-2.3*far-(sel===1?2.8*fr:0);backRight.position.x=5+2.0*far+(sel===2?2.8*fr:0);
 lowLeft.position.x=-5-2.8*opening;lowRight.position.x=6+2.8*opening;
 for(let i=0;i<heroes.length;i++){const h=heroes[i];if(!h)continue;let visibility=i===0||q>.46||sel>=0;h.visible=visibility;h.userData.shadow.visible=visibility;h.rotation.y=[-.5,.2,.32][i]+.15*far+(sel===i?.45*fr:0);}
 const cp=curve.getPoint(q),ct=aim.getPoint(q);if(sel>=0&&heroes[sel]){let h=homes[sel];let dst=h.clone().add(V(sel===1?-1.8:1.4,2.7,sel===0?5.9:5.0));let tgt=h.clone().add(V(-1.15,.2,0));cp.lerp(dst,fr);ct.lerp(tgt,fr);}
 // portrait: move back and aim higher, retaining timeline and selected family.
 if(camera.aspect<1){cp.z+=2.3;ct.y+=.65;}
 camera.position.copy(cp);camera.lookAt(ct);camera.fov=mix(44,42,opening);camera.updateProjectionMatrix();
 key.intensity=mix(850,1700,opening);rim.intensity=mix(900,2100,opening);glow.intensity=mix(32,8,opening);
 let a0=1-ss(.16,.36,q),a1=ss(.18,.40,q)*(1-ss(.63,.82,q)),a2=ss(.66,.88,q);let weights=[a0*(1-fr),a1*(1-fr),a2*(1-fr),fr];for(let i=0;i<4;i++){articles[i].style.opacity=weights[i];articles[i].style.transform='translate3d(0,'+((1-weights[i])*35)+'px,0)';articles[i].setAttribute('aria-hidden',weights[i]<.35?'true':'false')}
 if(sel!==lastFocus&&sel>=0){$('focus-title').textContent=names[sel]+'.';$('focus-description').textContent=['Capas doradas, una forma que invita a descubrir.','Texturas suaves y contrastes de horneado.','Una silueta familiar, una superficie crujiente.'][sel];lastFocus=sel}
 for(let i=0;i<3;i++)buttons[i].setAttribute('aria-pressed',sel===i&&fr>.1?'true':'false');$('index').textContent='0'+(q<.28?1:q<.77?2:3)+' / 03';$('rail').firstElementChild.style.top=(78*q)+'%';$('hint').textContent=fr>.1?'Desplaza para regresar ↑':q<.4?'Desplaza para revelar ↓':'Elige una perspectiva';renderer.render(scene,camera);
}
let scrollH=()=>Math.max(1,document.documentElement.scrollHeight-innerHeight);
function scrollToQ(q){window.scrollTo(0,cl(q)*scrollH())}
let internalScroll=false;
async function choose(i){if(i<0||i>2)return false;await others();selected=i;focusGoal=1;scrollGoal=Math.max(scrollGoal,.90);internalScroll=true;scrollToQ(scrollGoal);setTimeout(()=>internalScroll=false,150);if(reduced){p=scrollGoal;focus=1;draw(p)}return true}
window.addEventListener('scroll',()=>{if(manual)return;scrollGoal=cl(scrollY/scrollH());if(scrollGoal>.33)others().catch(console.error);if(!internalScroll&&focusGoal){focusGoal=0;}},{passive:true});
window.addEventListener('resize',()=>{let q=scrollGoal;layout();internalScroll=true;scrollToQ(q);setTimeout(()=>internalScroll=false,150);draw(p)});
buttons.forEach((b,i)=>b.addEventListener('click',()=>choose(i).catch(console.error)));
const ray=new T.Raycaster();renderer.domElement.addEventListener('pointerup',e=>{if(p<.65||e.button!==0)return;ray.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,-e.clientY/innerHeight*2+1),camera);const h=heroes.filter(Boolean);let hit=ray.intersectObjects(h,true)[0];if(!hit)return;let o=hit.object;while(o&&!h.includes(o))o=o.parent;let idx=heroes.indexOf(o);if(idx>=0)choose(idx).catch(console.error)});
$('reduce').addEventListener('click',()=>{reduced=!reduced;$('reduce').setAttribute('aria-pressed',String(reduced));$('reduce').textContent=reduced?'Activar movimiento':'Reducir movimiento';if(reduced){p=scrollGoal;focus=focusGoal;draw(p)}});
let prev=0;function tick(t){let dt=Math.min(.06,(t-prev)/1000||.016);prev=t;if(!manual&&ready){let a=reduced?1:1-Math.exp(-8*dt);p=mix(p,scrollGoal,a);focus=mix(focus,focusGoal,a);if(focusGoal===0&&focus<.0005){focus=0;selected=-1;}draw(p)}requestAnimationFrame(tick)}
layout();await loadHero(0);ready=true;$('loading').hidden=true;draw(0,0,-1);if(query.has('raw'))document.body.classList.add('raw');if(!manual)requestAnimationFrame(tick);
window.__r05={ready:true,others,draw:(q,f=0,s=-1)=>{p=scrollGoal=q;focus=focusGoal=f;selected=s;draw(q,f,s)},choose,stats:()=>{let g=renderer.getContext(),ext=g.getExtension('WEBGL_debug_renderer_info');return {p,scrollGoal,focus,focusGoal,selected,loaded:heroes.filter(Boolean).length,renderer:ext?g.getParameter(ext.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER),webgl2:g instanceof WebGL2RenderingContext,triangles:renderer.info.render.triangles,drawCalls:renderer.info.render.calls,position:camera.position.toArray(),error:g.getError(),width:renderer.domElement.width,height:renderer.domElement.height}},raw:on=>document.body.classList.toggle('raw',on)};
