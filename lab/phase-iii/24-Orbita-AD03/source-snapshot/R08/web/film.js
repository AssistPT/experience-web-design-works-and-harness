import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const $=s=>document.getElementById(s),cl=(x)=>Math.max(0,Math.min(1,x)),smooth=(a,b,x)=>T.MathUtils.smoothstep(x,a,b),V=(a)=>new T.Vector3(...a),Q=(a)=>new T.Quaternion(...a);
const manual=new URLSearchParams(location.search).has('manual'),stage=$('stage');
let r,scene,cam,model,states,ready=false,p=0,goal=0,choice=0,branch=0,frames=0,last=0,dirty=true,internal=false,reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
function fallback(msg){$('status').hidden=false;$('status').innerHTML='';const h=document.createElement('div');h.textContent=msg;const a=document.createElement('a');a.href=$('catalog').href;a.textContent='Consultar catálogo';h.append(document.createElement('br'),a);$('status').append(h)}
try{
r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:manual,powerPreference:'high-performance'});r.setPixelRatio(1);r.outputColorSpace=T.SRGBColorSpace;r.toneMapping=T.AgXToneMapping;r.toneMappingExposure=.78;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;stage.prepend(r.domElement);
scene=new T.Scene();scene.background=new T.Color('#d8c5a0');cam=new T.PerspectiveCamera(44,16/9,.05,120);
const pm=new T.PMREMGenerator(r),room=new RoomEnvironment();scene.environment=pm.fromScene(room,.05).texture;scene.environmentIntensity=.14;room.dispose();
function lamp(col,power,pos,target,shadow){const l=new T.SpotLight(col,power,0,.9,.75,2);l.position.copy(V(pos));l.target.position.copy(V(target));scene.add(l,l.target);if(shadow){l.castShadow=true;l.shadow.mapSize.set(2048,2048);l.shadow.camera.near=.1;l.shadow.camera.far=30;l.shadow.normalBias=.01;l.shadow.bias=-.00005;l.shadow.radius=3}return l}
lamp('#ffd5a1',430,[-5,5.5,3],[-1.7,.9,0],true);lamp('#dbeaff',45,[-1,6,-4],[0,.8,0],false);lamp('#ffdfba',260,[4,5,1],[1.8,.9,0],false);lamp('#ffc580',130,[-.8,3.8,-2],[-1.8,1,0],false);
const gl=new GLTFLoader();gl.setMeshoptDecoder(MeshoptDecoder);states=await fetch('./states.json').then(x=>{if(!x.ok)throw Error('Missing states');return x.json()});
model=(await gl.loadAsync('./scene.glb')).scene;scene.add(model);
model.traverse(o=>{if(o.isMesh){o.castShadow=!o.name.startsWith('Floor');o.receiveShadow=true;for(const m of Array.isArray(o.material)?o.material:[o.material]){if(m.map)m.map.anisotropy=Math.min(8,r.capabilities.getMaxAnisotropy());if(o.name.includes('Leaf'))m.side=T.DoubleSide}}});
let nodes={};for(const k of Object.keys(states[0].objects)){nodes[k]=model.getObjectByName(k)||model.getObjectByName(T.PropertyBinding.sanitizeNodeName(k));if(!nodes[k])throw Error('Missing '+k)}
function layout(){r.setSize(stage.clientWidth,stage.clientHeight);cam.aspect=stage.clientWidth/Math.max(1,stage.clientHeight);cam.updateProjectionMatrix();dirty=true}
function draw(q,b=branch){q=cl(q);const x=q*(states.length-1),i=Math.floor(x),j=Math.min(i+1,states.length-1),t=x-i,a=states[i],z=states[j];
for(const [name,o]of Object.entries(nodes)){o.position.copy(V(a.objects[name].pos).lerp(V(z.objects[name].pos),t));o.quaternion.copy(Q(a.objects[name].quat).slerp(Q(z.objects[name].quat),t))}
cam.position.copy(V(a.cam.pos).lerp(V(z.cam.pos),t));cam.quaternion.copy(Q(a.cam.quat).slerp(Q(z.cam.quat),t));cam.fov=T.MathUtils.lerp(a.cam.fov,z.cam.fov,t);
const f=smooth(.55,.88,q)*b;let plate=nodes['Shared pastry and plate'],chair=nodes['Chair.002'];
// Alternate decision is physical: keep the plate at the shared center and invite a chair, instead of delivering the plate to the work place.
plate.position.x=T.MathUtils.lerp(plate.position.x,0,f);chair.position.x-=.48*f;chair.position.z-=.38*f;chair.rotateY(.45*f);
if(f>.001){let target=V([.05,1.0,0]),cp=V([-.4,4.9,7.5]);cam.position.lerp(cp,f);let m=new T.Matrix4().lookAt(cam.position,target,V([0,1,0]));cam.quaternion.slerp(new T.Quaternion().setFromRotationMatrix(m),f)}
if(cam.aspect<1.35){cam.fov=Math.min(86,cam.fov*(1+Math.max(0,1.35-cam.aspect)*.58))}
cam.updateProjectionMatrix();$('progress').value=Math.round(q*1000);$('chapter').textContent=(q<.20?'01':q<.54?'02':'03')+' / 03';
$('kicker').textContent=q<.20?'01 · Un lugar':q<.54?'02 · Abrir espacio':'03 · El encuentro';
$('note').textContent=q<.20?'A veces, un momento empieza cuando hacemos espacio para alguien más.':q<.54?'Lo que nos separaba se convierte en lo que nos une.':b>.5?'Un lugar para los dos. El pan queda al centro.':'La merienda llega al otro lado.';
r.render(scene,cam);frames++;}
function select(i){choice=i;$('pause').setAttribute('aria-pressed',String(!i));$('share').setAttribute('aria-pressed',String(!!i));dirty=true;if(reduced){branch=choice;draw(p)}}
function scrollToProgress(v){goal=cl(v);internal=true;scrollTo(0,goal*Math.max(1,document.documentElement.scrollHeight-innerHeight));requestAnimationFrame(()=>internal=false);dirty=true}
$('progress').oninput=e=>scrollToProgress(+e.target.value/1000);$('pause').onclick=()=>select(0);$('share').onclick=()=>select(1);
function sync(){ $('reduce').setAttribute('aria-pressed',String(reduced));$('reduce').textContent=reduced?'Activar movimiento':'Reducir movimiento';dirty=true}
$('reduce').onclick=()=>{reduced=!reduced;sync()};matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',e=>{reduced=e.matches;sync()});sync();
addEventListener('scroll',()=>{if(!manual&&!internal){goal=cl(scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight));dirty=true}},{passive:true});
addEventListener('resize',()=>{const q=goal;layout();if(!manual)scrollToProgress(q);draw(p)});
r.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();ready=false;fallback('No se puede continuar con el contexto gráfico.')});
layout();ready=true;$('status').hidden=true;draw(0,0);
function tick(t){const dt=Math.min(.06,(t-last)/1000||.016);last=t;if(ready&&!manual){let moving=Math.abs(p-goal)>.00008||Math.abs(branch-choice)>.00008;if(moving||dirty){const a=reduced?1:1-Math.exp(-9*dt);p=T.MathUtils.lerp(p,goal,a);branch=T.MathUtils.lerp(branch,choice,a);if(Math.abs(p-goal)<.00008)p=goal;if(Math.abs(branch-choice)<.00008)branch=choice;dirty=false;draw(p)}}requestAnimationFrame(tick)}
if(!manual)requestAnimationFrame(tick);
window.__r08={ready:true,draw:(q,b=0)=>{p=goal=q;branch=choice=b;select(b);draw(q,b)},stats:()=>({p,goal,branch,choice,frames,plate:nodes['Shared pastry and plate'].position.toArray(),hinge:nodes['Shared place hinge'].quaternion.toArray(),chair:nodes['Chair.002'].position.toArray(),camera:cam.position.toArray(),triangles:r.info.render.triangles,calls:r.info.render.calls,error:r.getContext().getError(),width:r.domElement.width,height:r.domElement.height})};
}catch(e){fallback('No se pudo cargar la previsualización.');console.error(e);window.__r08={error:String(e)}}
