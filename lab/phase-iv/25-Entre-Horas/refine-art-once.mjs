import fs from 'node:fs';
const p=new URL('./make-art.mjs',import.meta.url);let s=fs.readFileSync(p,'utf8');
function before(needle,addition){if(s.split(needle).length!==2)throw Error('Nonunique '+needle);s=s.replace(needle,addition+'\n'+needle)}
before("dawn+=C(720,292,177,gold);","const skyEnd=dawn.length;save('01-sky',dawn,'Cielo grabado');");
before("dawn+=P('M0 486","const sunEnd=dawn.length;save('01-sun',dawn.slice(skyEnd),'Sol separado');");
before("for(let i=0;i<45;i++)","const landEnd=dawn.length;save('01-land',dawn.slice(sunEnd),'Montañas y surcos');");
before("save('01-dawn',","save('01-wheat',dawn.slice(landEnd),'Espigas y textura de primer plano');");
before("const doughShape=","const bowlEnd=dough.length;save('02-bowl',dough,'Mesa y plato');");
before("const handL=","const doughEnd=dough.length;save('02-mass',dough.slice(bowlEnd),'Masa independiente');");
before("dough+=P(handR,ink","const leftEnd=dough.length;save('02-hand-left',dough.slice(doughEnd),'Mano izquierda independiente');");
before("dough+=specks(135","const rightEnd=dough.length;save('02-hand-right',dough.slice(leftEnd),'Mano derecha independiente');");
before("save('02-dough',","save('02-flour',dough.slice(rightEnd),'Harina y textura');");
before("function loaf(","const ovenEnd=oven.length;save('03-arch',oven,'Horno sin hogazas');");
before("for(let i=0;i<12;i++){const x=r(304","const breadEnd=oven.length;save('03-loaves',oven.slice(ovenEnd),'Hogazas independientes');");
before("oven+=P('M0 1000","const steamEnd=oven.length;save('03-steam',oven.slice(breadEnd),'Vapor independiente');");
before("save('03-oven',","save('03-foreground',oven.slice(steamEnd),'Frente y textura del horno');");
s=s.replace("Six vector plates generated.","Original static plates and independent layered assets generated.");
fs.writeFileSync(p,s,'utf8');
