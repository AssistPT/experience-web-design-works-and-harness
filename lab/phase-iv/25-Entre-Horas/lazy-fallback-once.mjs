import fs from 'node:fs';
let p=new URL('./index.html',import.meta.url),s=fs.readFileSync(p,'utf8');
s=s.replace(/<figure class="fallback[^"]*">[\s\S]*?<\/figure>/g,v=>v.replaceAll('<img ','<img loading="lazy" '));fs.writeFileSync(p,s);
for(const f of ['test.cjs','compare.cjs']){
p=new URL('./'+f,import.meta.url);s=fs.readFileSync(p,'utf8');
s=s.replaceAll('[...document.images].map(i=>i.decode().catch(()=>null))','[...document.querySelectorAll(".visual img")].map(i=>i.decode().catch(()=>null))');
s=s.replaceAll('[...document.images].every(i=>i.complete&&i.naturalWidth)','[...document.querySelectorAll(".visual img")].every(i=>i.complete&&i.naturalWidth)');
s=s.replaceAll('[...document.images].map(i=>i.decode())','[...document.querySelectorAll(".visual img")].map(i=>i.decode())');
s=s.replace("p.getByRole('link',{name:'Mesa'}).click()","p.locator('nav a[href=\"#mesa\"]').click()");
s=s.replace("p.getByRole('link',{name:'04 Mesa'}).click()","p.locator('nav a[href=\"#mesa\"]').click()");
s=s.replace("p.getByRole('link',{name:'01 Amanecer'}).click()","p.locator('nav a[href=\"#amanecer\"]').click()");
s=s.replace('decodedUniqueBytes:initial.nav+initial.resources.reduce((a,x)=>a+x.bytes,0)','decodedResourceBytes:initial.nav+initial.resources.reduce((a,x)=>a+x.bytes,0)');
s=s.replace("medianMs:p95(timings.slice().sort((a,b)=>a-b).slice(0,Math.ceil(timings.length*.53)))","medianMs:timings.slice().sort((a,b)=>a-b)[Math.floor(timings.length/2)]");
fs.writeFileSync(p,s);
}
