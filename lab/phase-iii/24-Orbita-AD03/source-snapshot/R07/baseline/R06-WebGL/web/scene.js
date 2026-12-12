import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const $=id=>document.getElementById(id),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=T.MathUtils.lerp,ss=(a,b,x)=>T.MathUtils.smoothstep(x,a,b),V=(x,y,z)=>new T.Vector3(x,y,z);
const query=new URLSearchParams(location.search), manual=query.has('manual');
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:manual,powerPreference:'high-performance'});
renderer.setPixelRatio(1);renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.AgXToneMapping;renderer.toneMappingExposure=.96;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;$('world').prepend(renderer.domElement);
const scene=new T.Scene();scene.background=new T.Color('#21130e');scene.fog=new T.FogExp2('#21120b',.028);
const camera=new T.PerspectiveCamera(44,16/9,.05,100);const pmrem=new T.PMREMGenerator(renderer),room=new RoomEnvironment();scene.environment=pmrem.fromScene(room,.05).texture;scene.environmentIntensity=.10;room.dispose();
function spot(color,power,pos,target,angle=.75,shadow=false){let l=new T.SpotLight(color,power,0,angle,.78,2);l.position.copy(pos);l.target.position.copy(target);scene.add(l,l.target);if(shadow){l.castShadow=true;l.shadow.mapSize.set(2048,2048);l.shadow.camera.near=.2;l.shadow.camera.far=42;l.shadow.normalBias=.025;l.shadow.bias=-.0001;l.shadow.radius=4;}return l}
let key=spot('#ffd3a0',1700,V(-4,7,4),V(1,0,-4),.72,true),rim=spot('#ffbd72',2100,V(5,5,-10),V(1,0,-4),.72),fill=spot('#f5e3cc',240,V(6,2,5),V(1,0,-4),.78);
const glow=new T.PointLight('#ffb45c',35,18,2);glow.position.set(1.4,2.8,0);scene.add(glow);
const ground=new T.Mesh(new T.PlaneGeometry(160,160),new T.MeshStandardMaterial({color:0x3a2414,roughness:.88}));ground.rotation.x=-Math.PI/2;ground.position.y=-1.6;ground.receiveShadow=true;scene.add(ground);
let seed=53;const rnd=()=>((seed=Math.imul(seed,1664525)+1013904223|0)>>>0)/4294967296;
const grain=document.createElement('canvas');grain.width=grain.height=512;const ctx=grain.getContext('2d');let im=ctx.createImageData(512,512);for(let j=0;j<512;j++)for(let i=0;i<512;i++){let n=(rnd()-.5)*33+9*Math.sin(i*.081+j*.052)+5*Math.sin(i*.22-j*.29);let k=(j*512+i)*4;im.data[k]=cl(180+n,0,255);im.data[k+1]=cl(158+n,0,255);im.data[k+2]=cl(134+n,0,255);im.data[k+3]=255}ctx.putImageData(im,0,0);for(let k=0;k<750;k++){let x=rnd()*512,y=rnd()*512;ctx.fillStyle='rgba(70,37,17,'+(.05+rnd()*.18)+')';ctx.beginPath();ctx.ellipse(x,y,1+rnd()*5,.4+rnd()*1.2,rnd()*Math.PI,0,Math.PI*2);ctx.fill()}let texture=new T.CanvasTexture(grain);texture.colorSpace=T.SRGBColorSpace;texture.wrapS=texture.wrapT=T.RepeatWrapping;texture.anisotropy=4;
const crustMat=new T.MeshStandardMaterial({map:texture,vertexColors:true,roughness:.86,side:T.DoubleSide,bumpMap:texture,bumpScale:.07});
const palette=['#c1864a','#865024','#e5b97c','#a76632','#d39b57','#794525','#c58b4c'].map(c=>new T.Color(c));
// A layered, broken crust landscape: two interlocking banks. Their broken seam is an opening, not a product platform.
function bank(side,depth,phase,scale=1){
 const geos=[],nu=depth>0?48:36,nv=depth>0?22:18;
 for(let k=0;k<7;k++){
  let pos=[],uv=[],col=[],idx=[];let c=palette[k];
  for(let i=0;i<=nu;i++){let u=i/nu,y=-2.0+u*8.0;let seam=1.20+1.08*Math.sin(u*3.8+phase)+.32*Math.sin(u*10.7+phase)+.12*Math.sin(u*35+k*.55);
   for(let j=0;j<=nv;j++){let v=j/nv,edge=seam+(k*.115)*(1+.25*Math.sin(u*9));let x=side*(edge+v*(7.7+2.4*u));let z=depth+k*.23+.95*Math.sin(u*4.6+v*2.4+phase)+.88*Math.sin(v*4.2+u*4+phase)+.12*Math.sin(u*20+v*17+k);z+=v*v*1.0;pos.push(x*scale,y*scale,z*scale);uv.push(v*3,u*4);let shading=.74+.20*Math.sin(u*19+v*7+k)+.10*Math.sin(u*63+v*42);col.push(c.r*shading,c.g*shading,c.b*shading);}
  }
  for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){let a=i*(nv+1)+j;idx.push(a,a+1,a+nv+2,a,a+nv+2,a+nv+1)}
  let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setIndex(idx);g.computeVertexNormals();geos.push(g);
 }
 let m=new T.Mesh(mergeGeometries(geos),crustMat);m.castShadow=true;m.receiveShadow=true;return m;
}
const left=bank(-1,2.1,.5),right=bank(1,2.1,-.6);scene.add(left,right);
const backLeft=bank(-1,-16.0,1.3,1.15),backRight=bank(1,-16.0,2.1,1.12);backLeft.position.x=-.4;backLeft.rotation.y=.08;backRight.position.x=1.2;backRight.rotation.y=-.08;scene.add(backLeft,backRight);const farWall=bank(1,-22,1.5,1.48);farWall.position.x=-5;farWall.rotation.y=-.22;scene.add(farWall);const rearGlow=spot('#ffc47b',1450,V(-1,4,-14),V(0,2,-18),.85);
// Low folded fragments frame the floor only at the far edges; no platforms beneath the food.
let lowLeft=bank(-1,0,1.8,.54),lowRight=bank(1,0,2.9,.48);lowLeft.position.set(-.3,-.6,-8.2);lowRight.position.set(2.2,-.7,-8.8);scene.add(lowLeft,lowRight);
const loader=new GLTFLoader();loader.setMeshoptDecoder(MeshoptDecoder);
const homes=[V(1.8,-.65,-4.7),V(-2.5,-.8,-10.8),V(5.1,-1.0,-11.7)],sizes=[6.15,3.45,3.8],names=['Hojaldre','Pastel','Galleta'],ids=['02','01','03'];
const heroes=[null,null,null];let selected=-1,focus=0,focusGoal=0,scrollGoal=0,p=0,ready=false,otherPromise=null,loadingOther=false;
const shadowTex=(()=>{let c=document.createElement('canvas');c.width=c.height=128;let x=c.getContext('2d'),g=x.createRadialGradient(64,64,4,64,64,60);g.addColorStop(0,'rgba(10,4,1,.92)');g.addColorStop(.55,'rgba(10,4,1,.43)');g.addColorStop(1,'rgba(17,7,3,0)');x.fillStyle=g;x.fillRect(0,0,128,128);return new T.CanvasTexture(c)})();
async function loadHero(i){if(heroes[i])return heroes[i];let {scene:o}=await loader.loadAsync('./hero-'+ids[i]+'.glb');let box=new T.Box3().setFromObject(o),size=box.getSize(V(0,0,0)),center=box.getCenter(V(0,0,0)),wrap=new T.Group();o.position.sub(center);wrap.add(o);wrap.scale.setScalar(sizes[i]/Math.max(size.x,size.y,size.z));wrap.rotation.y=[-.50,.20,.32][i];wrap.traverse(x=>{if(x.isMesh){x.castShadow=true;x.receiveShadow=true;for(let m of Array.isArray(x.material)?x.material:[x.material])if(m.map)m.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())}});wrap.position.copy(homes[i]);scene.add(wrap);let bounds=new T.Box3().setFromObject(wrap);wrap.position.y+=-1.56-bounds.min.y;homes[i].y=wrap.position.y;
let sh=new T.Mesh(new T.PlaneGeometry(sizes[i]*1.13,sizes[i]*.86),new T.MeshBasicMaterial({map:shadowTex,transparent:true,depthWrite:false}));sh.rotation.x=-Math.PI/2;sh.position.set(homes[i].x,-1.58,homes[i].z);scene.add(sh);wrap.userData.shadow=sh;heroes[i]=wrap;return wrap}
async function others(){if(!otherPromise){loadingOther=true;otherPromise=Promise.allSettled([loadHero(1),loadHero(2)]).then(r=>{if(r.some(x=>x.status==='rejected')){$('notice').textContent='Algunas referencias no están disponibles.';}dirty=true;return r;}).finally(()=>loadingOther=false);}return otherPromise;}
const pathP=[V(-.8,2.3,12.6),V(-.2,2.15,10.3),V(.8,2.1,6.3),V(1.7,2.0,2.0),V(2.0,3.7,2.1),V(-.35,5.2,7.4)];
const pathT=[V(1.1,1.2,0),V(1.3,.9,-1.3),V(1.7,.3,-4.7),V(1.8,-.3,-4.7),V(1.5,.20,-7.6),V(.7,.3,-8.7)];
const curve=new T.CatmullRomCurve3(pathP,false,'centripetal'),aim=new T.CatmullRomCurve3(pathT,false,'centripetal');
const articles=[...document.querySelectorAll('#copy article')],buttons=[...document.querySelectorAll('[data-i]')];
const media=matchMedia('(prefers-reduced-motion: reduce)');let reduced=media.matches;function syncReduced(){ $('reduce').setAttribute('aria-pressed',String(reduced));$('reduce').textContent=reduced?'Activar movimiento':'Reducir movimiento';}syncReduced();media.addEventListener('change',e=>{reduced=e.matches;syncReduced();dirty=true;});let lastFocus=-1;let branch=[0,0,0],dirty=true,rendered=0;
function layout(){let w=innerWidth,h=innerHeight;renderer.setSize(w,h);camera.aspect=w/h;camera.updateProjectionMatrix()}
function draw(q,f=focus,sel=selected,manualBranch=null){
 q=cl(q);const opening=ss(.08,.50,q),far=ss(.60,.92,q),fr=ss(0,1,f),weightsB=manualBranch||branch;
 left.position.set(mix(1.0,-6.1,opening),0,mix(0,-2.5,opening));right.position.set(mix(-.8,6.4,opening),0,mix(.20,-2.0,opening));left.rotation.y=mix(.06,.78,opening);right.rotation.y=mix(-.04,-.70,opening);left.rotation.z=-.09*opening;right.rotation.z=.09*opening;
 backLeft.position.x=-.4-1.2*far-2.4*weightsB[1];backRight.position.x=1.2+1.0*far+2.4*weightsB[2];backLeft.rotation.y=.08+.18*far;backRight.rotation.y=-.08-.18*far;
 let inner=ss(.53,.84,q);lowLeft.position.x=mix(-.3,-6.4,inner)-1.9*weightsB[1];lowRight.position.x=mix(2.2,7.4,inner)+1.9*weightsB[2];lowLeft.rotation.y=.78*inner;lowRight.rotation.y=-.72*inner;
 for(let i=0;i<heroes.length;i++){const h=heroes[i];if(!h)continue;let visibility=true;h.visible=visibility;h.userData.shadow.visible=visibility;h.rotation.y=[-.5,.2,.32][i]+.15*far+.45*weightsB[i];}
 const cp=curve.getPoint(q),ct=aim.getPoint(q);let baseCP=cp.clone(),baseCT=ct.clone();for(let i=0;i<3;i++){if(!heroes[i]||weightsB[i]<.00001)continue;let h=homes[i];let dst=h.clone().add(V(i===1?-1.8:1.4,2.7,i===0?5.9:5.0)),tgt=h.clone().add(V(-1.15,.2,0));cp.addScaledVector(dst.sub(baseCP),weightsB[i]);ct.addScaledVector(tgt.sub(baseCT),weightsB[i]);}
 // portrait: move back and aim higher, retaining timeline and selected family.
 if(camera.aspect<1){const aspect=camera.aspect;let mixFocus=Math.max(...weightsB);if(mixFocus>.001){let i=weightsB.indexOf(mixFocus),h=homes[i];let mobileTarget=h.clone().add(V(0,.25,0));let mobilePos=h.clone().add(V(.15,2.9,Math.max(6.8,sizes[i]/aspect*1.1)));cp.lerp(mobilePos,mixFocus);ct.lerp(mobileTarget,mixFocus);}else{cp.z+=2.3;ct.y+=.65;}}
 camera.position.copy(cp);camera.lookAt(ct);camera.fov=mix(44,42,opening);camera.updateProjectionMatrix();
 key.intensity=mix(850,1350,opening);rim.intensity=mix(700,1450,opening);glow.intensity=mix(26,4,opening);rearGlow.intensity=mix(220,1450,opening);
 let a0=1-ss(.15,.29,q),a1=ss(.31,.43,q)*(1-ss(.58,.69,q)),a2=ss(.71,.85,q);let weights=[a0*(1-fr),a1*(1-fr),a2*(1-fr),fr];for(let i=0;i<4;i++){articles[i].style.opacity=weights[i];articles[i].style.transform='translate3d(0,'+((1-weights[i])*44)+'px,0)';articles[i].setAttribute('aria-hidden',weights[i]<.35?'true':'false')}
 if(sel!==lastFocus&&sel>=0){$('focus-title').textContent=names[sel]+'.';$('focus-description').textContent=['Capas doradas, una forma que invita a descubrir.','Texturas suaves y contrastes de horneado.','Una silueta familiar, una superficie crujiente.'][sel];lastFocus=sel}
 for(let i=0;i<3;i++)buttons[i].setAttribute('aria-pressed',sel===i&&fr>.1?'true':'false');$('index').textContent='0'+(q<.28?1:q<.77?2:3)+' / 03';$('rail').firstElementChild.style.top=(78*q)+'%';$('hint').textContent=fr>.1?'Desplaza para regresar ↑':q<.4?'Desplaza para revelar ↓':'Elige una perspectiva';renderer.render(scene,camera);rendered++;
}
let scrollH=()=>Math.max(1,document.documentElement.scrollHeight-innerHeight);
function scrollToQ(q){window.scrollTo(0,cl(q)*scrollH())}
let internalScroll=false;
let chooseToken=0;async function choose(i){if(i<0||i>2)return false;const token=++chooseToken;await others();if(token!==chooseToken||!heroes[i])return false;selected=i;focusGoal=1;scrollGoal=Math.max(scrollGoal,.90);internalScroll=true;scrollToQ(scrollGoal);setTimeout(()=>internalScroll=false,150);if(reduced){p=scrollGoal;focus=1;branch=branch.map((_,j)=>j===i?1:0);draw(p)}return true}
window.addEventListener('scroll',()=>{if(manual)return;scrollGoal=cl(scrollY/scrollH());if(scrollGoal>.33)others().catch(e=>{$('notice').textContent='No se cargaron todas las referencias. Puedes continuar con el alimento disponible.';console.warn(e)});if(!internalScroll&&focusGoal){focusGoal=0;}},{passive:true});
window.addEventListener('resize',()=>{let q=scrollGoal;layout();internalScroll=true;scrollToQ(q);setTimeout(()=>internalScroll=false,150);draw(p)});
buttons.forEach((b,i)=>b.addEventListener('click',()=>choose(i).catch(console.error)));
const ray=new T.Raycaster();renderer.domElement.addEventListener('pointerup',e=>{if(p<.65||e.button!==0)return;ray.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,-e.clientY/innerHeight*2+1),camera);const h=heroes.filter(Boolean);let hit=ray.intersectObjects(h,true)[0];if(!hit)return;let o=hit.object;while(o&&!h.includes(o))o=o.parent;let idx=heroes.indexOf(o);if(idx>=0)choose(idx).catch(console.error)});
$('reduce').addEventListener('click',()=>{reduced=!reduced;$('reduce').setAttribute('aria-pressed',String(reduced));$('reduce').textContent=reduced?'Activar movimiento':'Reducir movimiento';if(reduced){p=scrollGoal;focus=focusGoal;branch=branch.map((_,j)=>focusGoal&&selected===j?1:0);draw(p)}});
let prev=0;function tick(t){let dt=Math.min(.06,(t-prev)/1000||.016);prev=t;if(!manual&&ready){let moving=Math.abs(p-scrollGoal)>.0001||Math.abs(focus-focusGoal)>.0001||branch.some((v,j)=>Math.abs(v-(focusGoal&&selected===j?1:0))>.0001);if(!moving&&!dirty){requestAnimationFrame(tick);return;}dirty=false;let a=reduced?1:1-Math.exp(-8*dt);p=mix(p,scrollGoal,a);focus=mix(focus,focusGoal,a);branch=branch.map((v,j)=>mix(v,focusGoal&&selected===j?1:0,a));if(focusGoal===0&&focus<.0005){focus=0;selected=-1;}draw(p)}requestAnimationFrame(tick)}
renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();ready=false;document.dispatchEvent(new CustomEvent('r06fallback',{detail:'Se perdió el contexto gráfico.'}));});layout();try{await loadHero(0);}catch(e){document.dispatchEvent(new CustomEvent('r06fallback',{detail:'No se pudo cargar el alimento principal.'}));throw e;}ready=true;$('loading').hidden=true;draw(0,0,-1);if(query.has('raw'))document.body.classList.add('raw');if(!manual)requestAnimationFrame(tick);
window.__r05={ready:true,others,draw:(q,f=0,s=-1)=>{p=scrollGoal=q;focus=focusGoal=f;selected=s;branch=branch.map((_,j)=>j===s?f:0);draw(q,f,s,branch)},choose,stats:()=>{let g=renderer.getContext(),ext=g.getExtension('WEBGL_debug_renderer_info');return {p,scrollGoal,focus,focusGoal,selected,loaded:heroes.filter(Boolean).length,rendered,renderer:ext?g.getParameter(ext.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER),webgl2:g instanceof WebGL2RenderingContext,triangles:renderer.info.render.triangles,drawCalls:renderer.info.render.calls,position:camera.position.toArray(),error:g.getError(),width:renderer.domElement.width,height:renderer.domElement.height}},raw:on=>document.body.classList.toggle('raw',on)};
