from pathlib import Path
root=Path(__file__).parent
p=root/'R04-R2'/'web'/'index.html'
s=p.read_text(encoding='utf-8')
def sub(a,b):
 global s
 if a not in s:raise RuntimeError('missing '+a[:100])
 s=s.replace(a,b)
sub('<title>R04 | prueba de transferencia DCC–WebGL</title>','<title>R04 | prueba de transferencia DCC–WebGL</title><link rel="icon" href="data:,">')
sub('left:5%;bottom:11%;width:45%','left:5%;top:13%;width:62%')
sub('font:normal clamp(30px,5vw,84px)/.98 Georgia','font:normal clamp(30px,5.4vw,90px)/.92 Georgia')
sub('El sabor<br>toma forma.','El sabor toma forma.')
sub("scene.environmentIntensity=.32","scene.environmentIntensity=.17")
sub("function light(name,col,power,pos,cast){const l=new THREE.DirectionalLight(col,power);l.name=name;l.position.set(...pos);l.target.position.set(0,1,0);scene.add(l,l.target);if(cast){l.castShadow=true;l.shadow.mapSize.set(2048,2048);Object.assign(l.shadow.camera,{left:-12,right:12,top:9,bottom:-9,near:.1,far:40});l.shadow.normalBias=.027;l.shadow.bias=-.0001;l.shadow.radius=3}return l}\n light('Key','#ffe1ae',3.8,[-5,8,6],true);light('Fill','#d5ecff',.40,[4,6,1],false);light('Rim','#ffd6a0',2.2,[2,7,-5],false);","function light(name,col,power,pos,cast){const l=new THREE.SpotLight(col,power,0,.87,.88,2);l.name=name;l.position.set(...pos);l.target.position.set(0,1,0);scene.add(l,l.target);if(cast){l.castShadow=true;l.shadow.mapSize.set(2048,2048);l.shadow.camera.near=.4;l.shadow.camera.far=38;l.shadow.normalBias=.018;l.shadow.bias=-.0001;l.shadow.radius=4}return l}\n light('Key','#ffe1ae',460,[-5,8,6],true);light('Fill','#d5ecff',48,[4,6,1],false);light('Rim','#ffd6a0',280,[2,7,-5],false);")
# Add named-family controls for a representative selection proof, not a full commercial experience.
sub('<button id="reduce">Movimiento reducido</button>','<button data-anchor="Hero01">01</button><button data-anchor="Hero02">02</button><button data-anchor="Hero03">03</button><button id="reduce">Movimiento reducido</button>')
sub("window.addEventListener('resize',()=>{resize();setFrame(idx+1)});","function focusHero(name){stop();setFrame(145);const o=model.getObjectByName(name);if(!o)return false;const t=new THREE.Vector3();o.getWorldPosition(t);camera.position.copy(t).add(new THREE.Vector3(.8,3.8,5.8));camera.lookAt(t.x,t.y+.12,t.z);camera.fov=35;camera.updateProjectionMatrix();renderer.render(scene,camera);return true}document.querySelectorAll('[data-anchor]').forEach(el=>el.onclick=()=>focusHero(el.dataset.anchor));window.addEventListener('resize',()=>{resize();setFrame(idx+1)});")
sub("window.__r04={setFrame,stats:","window.__r04={setFrame,focusHero,stats:")
p.write_text(s,encoding='utf-8')
# record favicon handling on the original comparison, without touching its rendered files
p2=root/'test-r04-web.cjs'
s=p2.read_text(encoding='utf-8')
s=s.replace("let u=decodeURIComponent(new URL(req.url,'http://127.0.0.1').pathname),base=","let u=decodeURIComponent(new URL(req.url,'http://127.0.0.1').pathname);if(u==='/favicon.ico'){res.writeHead(204).end();return}let base=")
s=s.replace("await p.evaluate(()=>{window.__r04.capture(false);window.__r04.setFrame(1)});","const intervals=await p.evaluate(async()=>{let a=[],last=0;await new Promise(resolve=>{function tick(t){if(last)a.push(t-last);last=t;window.__r04.setFrame(a.length*3+1);if(a.length<63)requestAnimationFrame(tick);else resolve()}requestAnimationFrame(tick)});a.sort((a,b)=>a-b);return{samples:a.length,median:a[31],p95:a[Math.floor(a.length*.95)],max:a.at(-1)}});console.log('RAF',JSON.stringify(intervals));await p.evaluate(()=>{window.__r04.capture(false);window.__r04.setFrame(1)});")
s=s.replace("let video=null;if(mode==='motion')","let focus=null;if(revision==='R04-R2'){focus=[];for(const n of ['Hero01','Hero02','Hero03']){let ok=await p.evaluate(n=>{window.__r04.capture(true);return window.__r04.focusHero(n)},n);const v=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/png'));focus.push({name:n,ok,hash:hash(v)});await p.screenshot({path:path.join(web,n+'-focus.png')})}await p.evaluate(()=>{window.__r04.capture(false);window.__r04.setFrame(1)});}let video=null;if(mode==='motion')")
s=s.replace("const qa={init,timing,reverseExact:hash(a)===hash(z),errors,video}","const qa={init,timing,intervals,focus,reverseExact:hash(a)===hash(z),errors,video}")
p2.write_text(s,encoding='utf-8')
print('R04-R2 browser lighting and isolated family focus revised.')
