from pathlib import Path
p=Path(__file__).parent/'technical-baseline'/'web'
f=p/'scene.js';s=f.read_text(encoding='utf-8')
def sub(a,b):
 global s
 if a not in s:raise RuntimeError('missing '+a[:100])
 s=s.replace(a,b)
# Isolated baseline repair only. R05 untouched.
sub("let reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;","const media=matchMedia('(prefers-reduced-motion: reduce)');let reduced=media.matches;function syncReduced(){ $('reduce').setAttribute('aria-pressed',String(reduced));$('reduce').textContent=reduced?'Activar movimiento':'Reducir movimiento';}syncReduced();media.addEventListener('change',e=>{reduced=e.matches;syncReduced();dirty=true;});")
sub("let lastFocus=-1;let branch=[0,0,0];","let lastFocus=-1;let branch=[0,0,0],dirty=true,rendered=0;")
sub("if(camera.aspect<1){cp.z+=2.3;ct.y+=.65;}","if(camera.aspect<1){const aspect=camera.aspect;let mixFocus=Math.max(...weightsB);if(mixFocus>.001){let i=weightsB.indexOf(mixFocus),h=homes[i];let mobileTarget=h.clone().add(V(0,.25,0));let mobilePos=h.clone().add(V(.15,2.9,Math.max(6.8,sizes[i]/aspect*1.1)));cp.lerp(mobilePos,mixFocus);ct.lerp(mobileTarget,mixFocus);}else{cp.z+=2.3;ct.y+=.65;}}")
sub("renderer.render(scene,camera);\n}","renderer.render(scene,camera);rendered++;\n}")
sub("if(!manual&&ready){let a=reduced?1:1-Math.exp(-8*dt);","if(!manual&&ready){let moving=Math.abs(p-scrollGoal)>.0001||Math.abs(focus-focusGoal)>.0001||branch.some((v,j)=>Math.abs(v-(focusGoal&&selected===j?1:0))>.0001);if(!moving&&!dirty){requestAnimationFrame(tick);return;}dirty=false;let a=reduced?1:1-Math.exp(-8*dt);")
sub("if(scrollGoal>.33)others().catch(console.error);","if(scrollGoal>.33)others().catch(e=>{$('notice').textContent='No se cargaron todas las referencias. Puedes continuar con el alimento disponible.';console.warn(e)});")
sub("loadingOther=false);}","loadingOther=false);}") if False else None
sub("otherPromise=Promise.all([loadHero(1),loadHero(2)]).finally(()=>loadingOther=false);","otherPromise=Promise.allSettled([loadHero(1),loadHero(2)]).then(r=>{if(r.some(x=>x.status==='rejected')){$('notice').textContent='Algunas referencias no están disponibles.';}dirty=true;return r;}).finally(()=>loadingOther=false);")
sub("await others();if(token!==chooseToken)return false;selected=i;","await others();if(token!==chooseToken||!heroes[i])return false;selected=i;")
sub("layout();await loadHero(0);ready=true;","layout();try{await loadHero(0);}catch(e){document.dispatchEvent(new CustomEvent('r06fallback',{detail:'No se pudo cargar el alimento principal.'}));throw e;}ready=true;")
sub("loaded:heroes.filter(Boolean).length,renderer:","loaded:heroes.filter(Boolean).length,rendered,renderer:")
sub("layout();try{","renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();ready=false;document.dispatchEvent(new CustomEvent('r06fallback',{detail:'Se perdió el contexto gráfico.'}));});layout();try{")
f.write_text(s,encoding='utf-8')
h=p/'index.html';s=h.read_text(encoding='utf-8')
s=s.replace('<script type="module" src="./scene.js"></script>','''<script>function fallback(message){if(window.__r05?.ready&&!message)return;let l=document.getElementById('loading');l.hidden=false;l.innerHTML='';let div=document.createElement('div');div.style.cssText='max-width:80vw;text-align:center;padding:24px;line-height:1.7';let title=document.createElement('h2');title.textContent='Pan Trillizos';title.style.fontSize='32px';let text=document.createElement('p');text.textContent=message||'La experiencia 3D no está disponible en este dispositivo.';let retry=document.createElement('button');retry.textContent='Reintentar';retry.onclick=()=>location.reload();let a=document.createElement('a');a.textContent='  Consultar catálogo';a.href='https://heyzine.com/flip-book/953a20c885.html';a.style.color='#f5e5ca';div.append(title,text,retry,a);l.append(div)}document.addEventListener('r06fallback',e=>fallback(e.detail));window.addEventListener('error',()=>{if(!window.__r05?.ready)fallback()});window.addEventListener('unhandledrejection',()=>{if(!window.__r05?.ready)fallback()});setTimeout(()=>{if(!window.__r05?.ready)fallback('La carga no terminó. Puedes reintentar o consultar el catálogo.')},15000)</script><script type="module" src="./scene.js"></script>''')
# mobile text separate from food, use bottom-third composition instead of desktop width.
s=s.replace('#copy{top:17vh;width:87vw;left:6vw}','#copy{top:15vh;width:88vw;left:6vw}').replace('h1,h2{font-size:clamp(43px,11vw,72px)}','h1,h2{font-size:clamp(38px,9.5vw,66px)}')
h.write_text(s,encoding='utf-8')
print('R06 baseline patches written; R05 unchanged')
