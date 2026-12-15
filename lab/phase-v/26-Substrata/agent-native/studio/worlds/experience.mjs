import {validate,worldTime} from './contract.mjs';import {createRuntime} from './runtime.mjs';
const $=id=>document.getElementById(id);
try{const p=validate(await fetch('./project.json').then(r=>r.json()));const rt=await createRuntime($('stage'),p,{width:960,height:540});let t=0,playing=false,raf;const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
 function seek(x){t=Math.max(0,Math.min(1,x));const v=rt.render(t);$('veil').style.opacity=v.fade;$('caption').querySelector('b').textContent=v.title;$('caption').querySelector('small').textContent=v.subtitle;$('time').value=t;$('progress').textContent=(v.index+1)+' / '+p.worlds.length;return v}
 function jump(n){let i=Math.max(0,Math.min(p.worlds.length-1,rt.stats().index+n));return seek(worldTime(p,i,.22))}
 $('time').oninput=()=>seek(Number($('time').value));$('prev').onclick=()=>jump(-1);$('next').onclick=()=>jump(1);
 $('play').onclick=()=>{playing=!playing;$('play').textContent=playing?'Pause':'Play';if(!playing){cancelAnimationFrame(raf);return}let prev=performance.now();const tick=now=>{if(!playing)return;let x=t+(now-prev)/(1000*p.worlds.reduce((a,w)=>a+w.duration,0));prev=now;seek(x);if(x>=1){playing=false;$('play').textContent='Play';return}raf=requestAnimationFrame(tick)};raf=requestAnimationFrame(tick)};
 window.addEventListener('keydown',e=>{if(e.target.tagName==='INPUT'||e.target.tagName==='BUTTON')return;if(e.key==='ArrowRight')jump(1);if(e.key==='ArrowLeft')jump(-1)});
 if(!reduced)window.addEventListener('wheel',e=>{if(e.target.closest('.navigation'))return;seek(t+Math.sign(e.deltaY)*.025)},{passive:true});
 window.experience={seek,stats:()=>rt.stats(),project:()=>structuredClone(p)};seek(0);$('status').textContent=reduced?'Reduced motion · manual navigation':'Explore / scroll or play';window.ready=true;
}catch(e){window.failure=String(e.stack||e);$('status').textContent='FAILED '+e.message;console.error(e)}

