import fs from 'node:fs';const u=new URL('./index.html',import.meta.url);let h=fs.readFileSync(u,'utf8');
function swap(a,b){if(!h.includes(a))throw Error('Missing '+a);h=h.replace(a,b)}
const plate=(name,parts,alt)=>'<figure class="pane '+name+'"><div class="artwork" role="img" aria-label="'+alt+'">'+parts.map(([f,c])=>'<img class="layer '+c+'" src="art/'+f+'.svg" alt="">').join('')+'</div></figure>';
swap('<figure class="pane"><img src="art/01-dawn.svg" alt="Amanecer sobre montañas y campos de espigas." fetchpriority="high"></figure>',plate('dawn-pane',[['01-sky','sky'],['01-sun','sun'],['01-land','land'],['01-wheat','wheat']],'El sol asciende sobre las montañas y espigas.'));
swap('<figure class="pane"><img src="art/02-dough.svg" alt="Manos plegando una masa."></figure>',plate('dough-pane',[['02-bowl','bowl'],['02-mass','mass'],['02-hand-left','hand-a'],['02-hand-right','hand-b'],['02-flour','flour']],'Las manos se acercan y comprimen la masa.'));
swap('<figure class="pane"><img src="art/03-oven.svg" alt="Horno de ladrillo con hogazas."></figure>',plate('oven-pane',[['03-arch','arch'],['03-loaves','loaves'],['03-steam','steam'],['03-foreground','oven-front']],'El calor del horno eleva las hogazas.'));
swap('<figure class="pane last-pane"><img','<figure class="pane last-pane"><img');
swap('GRABADO DIGITAL / SERIE I','GRABADO EN MOVIMIENTO / SERIE I');
fs.writeFileSync(u,h,'utf8');
