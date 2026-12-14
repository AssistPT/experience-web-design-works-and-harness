import fs from 'node:fs';const u=new URL('./motion.js',import.meta.url);let s=fs.readFileSync(u,'utf8');
s=s.replace('function measure(){const header=', 'function measure(preserve=false){const saved=lastP;const header=');
s=s.replace('geometry=sections.map(s=>s.getBoundingClientRect().top+scrollY-offset);lastP=NaN;schedule()', 'geometry=sections.map(s=>s.getBoundingClientRect().top+scrollY-offset);if(preserve&&Number.isFinite(saved)){const i=Math.min(2,Math.floor(saved));scrollTo(0,mix(geometry[i],geometry[i+1],saved-i))}lastP=NaN;schedule()');
s=s.replace('p=clamp(p,0,3);const base=', 'p=clamp(p,0,3);if(Math.abs(p-Math.round(p))<.001)p=Math.round(p);const base=');
s=s.replace('addEventListener("resize",measure,{passive:true})','addEventListener("resize",()=>measure(true),{passive:true})');
s=s.replace('d.addEventListener("toggle",measure)','d.addEventListener("toggle",()=>measure())');fs.writeFileSync(u,s);
const q=new URL('./compare.cjs',import.meta.url);let t=fs.readFileSync(q,'utf8');t=t.replace('await p.locator(\'nav a[href="#mesa"]\').click();await wait(100);const resized=', 'await wait(100);const resized=');fs.writeFileSync(q,t);
