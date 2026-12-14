// Original vector plates. Deterministic, no external images, fonts or dependencies.
import {writeFileSync,mkdirSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
const dir=fileURLToPath(new URL('./art/',import.meta.url));mkdirSync(dir,{recursive:true});
const W=1000,H=1100,ink='#142e32',paper='#f3e6c8',red='#bf492e',gold='#e6a649',pale='#e9c782',dark='#0e2226',teal='#527568';
let seed=712;const rnd=()=>{seed=(1664525*seed+1013904223)>>>0;return seed/4294967296},r=(a,b)=>a+rnd()*(b-a),f=x=>Math.round(x*10)/10;
const P=(d,fill='none',stroke='none',sw=1,extra='')=>'<path d="'+d+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+sw+'" stroke-linecap="round" stroke-linejoin="round" '+extra+'/>';
const C=(x,y,rad,fill,extra='')=>'<circle cx="'+f(x)+'" cy="'+f(y)+'" r="'+f(rad)+'" fill="'+fill+'" '+extra+'/>';
const E=(x,y,rx,ry,fill,extra='')=>'<ellipse cx="'+f(x)+'" cy="'+f(y)+'" rx="'+f(rx)+'" ry="'+f(ry)+'" fill="'+fill+'" '+extra+'/>';
const R=(x,y,w,h,fill,extra='')=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+fill+'" '+extra+'/>';
const G=(s,attr='')=>'<g '+attr+'>'+s+'</g>';
const defs='<defs><pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><path d="M0 0V10" stroke="#142e32" stroke-width="1.8" opacity=".32"/></pattern><pattern id="fine" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-28)"><path d="M0 0V7" stroke="#f3e6c8" stroke-width="1" opacity=".25"/></pattern><pattern id="cross" width="14" height="14" patternUnits="userSpaceOnUse"><path d="M0 0L14 14M14 0L0 14" stroke="#142e32" stroke-width=".8" opacity=".3"/></pattern><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#183238"/><stop offset="1" stop-color="#b97b4b"/></linearGradient><radialGradient id="glow"><stop stop-color="#f4d395"/><stop offset=".75" stop-color="#de9a4b"/><stop offset="1" stop-color="#bf492e"/></radialGradient><linearGradient id="crust" x2=".25" y2="1"><stop stop-color="#f0c577"/><stop offset=".55" stop-color="#d68b3d"/><stop offset="1" stop-color="#9b472e"/></linearGradient></defs>';
function grain(n=2500,opacity=.12,col=ink){let s='';for(let i=0;i<n;i++){let x=r(0,W),y=r(0,H),a=r(.25,1.7);s+=C(x,y,a,col,'opacity="'+f(r(.25,1)*opacity)+'"')}return s}
function specks(n,x,y,rx,ry,col,opa=.7){let s='';for(let i=0;i<n;i++){const a=r(0,6.283),q=Math.sqrt(rnd()),px=x+Math.cos(a)*rx*q,py=y+Math.sin(a)*ry*q;s+=C(px,py,r(.8,3.3),col,'opacity="'+r(.2,opa).toFixed(2)+'"')}return s}
function svg(body,desc){return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1100" role="img"><title>'+desc+'</title>'+defs+body+'</svg>'}
function save(n,b,d){writeFileSync(dir+n+'.svg',svg(b,d),'utf8')}
// field: etched volcanic silhouettes, nested crop contours and individualized wheat stems.
let dawn=R(0,0,W,H,'url(#sky)');
for(let i=0;i<16;i++){let y=60+i*26;dawn+=P('M0 '+y+' Q500 '+(y-26)+' 1000 '+y,'none',paper,.65,'opacity=".20"')}
const skyEnd=dawn.length;save('01-sky',dawn,'Cielo grabado');
dawn+=C(720,292,177,gold);for(let i=0;i<23;i++){let y=128+i*14,dy=y-292,dx=Math.sqrt(Math.max(0,176*176-dy*dy));dawn+=P('M'+f(720-dx)+' '+y+'H'+f(720+dx),'none',red,1.4,'opacity=".34"')}
const sunEnd=dawn.length;save('01-sun',dawn.slice(skyEnd),'Sol separado');
dawn+=P('M0 486 L121 412 218 429 360 312 439 390 515 453 626 384 712 447 804 407 1000 478 V738H0Z','#48645d')+P('M0 547 Q115 523 245 415 Q301 376 360 312 Q345 390 424 468 L535 520 650 495 800 548 1000 500 V740H0Z',ink);
for(let i=0;i<32;i++){const x=r(235,445),y=r(403,505);dawn+=P('M'+f(x)+' '+f(y)+'l'+f(r(15,64))+' '+f(r(20,50)),'none',teal,1.25)}
dawn+=P('M0 593 Q251 499 440 618 T1000 568 V1100H0Z',gold)+P('M0 715 Q288 592 532 702 T1000 659 V1100H0Z',red)+P('M0 796 Q302 706 542 787 T1000 757 V1100H0Z',paper);
for(let i=0;i<31;i++){let y=635+i*15;dawn+=P('M-80 '+y+' C185 '+(y-115)+' 327 '+(y-140)+' 580 '+(y-23)+' S862 '+(y+40)+' 1080 '+(y-45),'none',i<10?ink:red,i<10?2.1:1.9,'opacity=".65"')}
dawn+=P('M0 974 Q311 798 583 892 T1000 885 V1100H0Z',ink);
function wheat(x,y,h,bend,col){let a='M'+x+' '+y+' Q'+f(x+bend*.2)+' '+f(y-h*.55)+' '+f(x+bend)+' '+f(y-h);let s=P(a,'none',col,2.1);for(let k=0;k<7;k++){let t=.46+k*.073,xx=x+bend*t*t,yy=y-h*t;for(const side of [-1,1]){const dx=side*(11+9*(1-t));s+=P('M'+f(xx)+' '+f(yy)+' q'+f(dx*.75)+' -26 '+f(dx)+' -32 q'+f(-dx*.12)+' 25 '+f(-dx)+' 32Z',col);}}return s}
const landEnd=dawn.length;save('01-land',dawn.slice(sunEnd),'Montañas y surcos');
for(let i=0;i<45;i++){const x=r(-20,1020),y=r(1060,1170),h=r(150,420);dawn+=wheat(x,y,h,r(-82,85),i%4===0?gold:paper)}
dawn+=grain(1800,.12,paper);
save('01-wheat',dawn.slice(landEnd),'Espigas y textura de primer plano');
save('01-dawn',dawn,'Amanecer: siluetas volcánicas ilustradas y espigas grabadas');
// dough: tabletop from overhead, hands deliberately illustrated, screenprint flour and folded dough.
let dough=R(0,0,W,H,paper)+R(0,0,W,H,'url(#hatch)','opacity=".20"');
for(let i=0;i<11;i++){const y=i*120-20;dough+=P('M0 '+y+' Q380 '+(y+15)+' 1000 '+(y-12),'none','#cba878',1.5)}
dough+=G(E(511,611,382,354,ink)+E(511,594,368,343,red)+E(511,594,345,321,gold)+E(511,594,319,292,paper)+E(511,594,293,263,'url(#cross)','opacity=".27"'),'');
dough+=specks(420,510,620,305,285,paper,.9);
const bowlEnd=dough.length;save('02-bowl',dough,'Mesa y plato');
const doughShape='M285 618 C268 530 334 424 445 407 C558 382 691 432 738 512 C789 604 727 711 610 756 C501 795 349 750 285 618Z';
dough+=P(doughShape,'#8c4a31',ink,4,'transform="translate(6 18)"')+P(doughShape,'url(#crust)',ink,4);
dough+=P('M311 617 C361 579 404 565 458 579 C539 602 575 632 681 582 C716 565 727 539 738 512 M368 716 C438 677 515 669 573 695 M350 505 Q486 445 631 487','none','#a65632',3);
dough+=P('M340 548 Q409 496 476 497 M555 456 Q647 464 694 523 M416 736 Q505 757 587 727','none',paper,4,'opacity=".85"');
dough+=specks(260,514,589,200,143,paper,.45);
const doughEnd=dough.length;save('02-mass',dough.slice(bowlEnd),'Masa independiente');
const handL='M-60 163 C45 193 108 247 159 310 L245 409 C275 438 296 449 324 461 L409 476 C432 481 439 498 431 509 C419 524 397 515 378 514 L327 509 375 541 C400 559 393 576 379 580 C364 583 352 570 336 561 L286 532 333 572 C352 589 339 607 325 600 L263 555 290 589 C304 607 289 621 273 610 L212 558 C183 536 169 501 150 470 L75 404 -60 327Z';
const handR='M1060 934 C961 902 911 841 860 789 L775 690 C745 661 724 650 696 638 L611 623 C588 618 581 601 589 590 C601 575 623 584 642 585 L693 590 645 558 C620 540 627 523 641 519 C656 516 668 529 684 538 L734 567 687 527 C668 510 681 492 695 499 L757 544 730 510 C716 492 731 478 747 489 L808 541 C837 563 851 598 870 629 L945 695 1060 772Z';
dough+=P(handL,ink,'none',0,'transform="translate(7 12)"')+P(handL,'#e0a765',ink,3)+P(handL,'url(#hatch)','none',0,'opacity=".52"');
dough+=P('M-40 140 L104 229 50 381 -40 330Z',ink)+P('M-40 172 L89 254 M-40 196 L82 278 M-40 220 L74 302 M-40 244 L65 326','none',paper,4);
dough+=P('M156 424 Q193 470 210 513 M253 489 Q280 487 300 497 M288 532L271 512 M331 561L307 539','none','#925632',2.3);
const leftEnd=dough.length;save('02-hand-left',dough.slice(doughEnd),'Mano izquierda independiente');
dough+=P(handR,ink,'none',0,'transform="translate(-8 12)"')+P(handR,'#c78149',ink,3)+P(handR,'url(#hatch)','none',0,'opacity=".50"');
dough+=P('M1055 951 L913 866 963 712 1055 766Z',red)+P('M1060 922L929 836 M1060 895L936 811 M1060 868L946 785','none',paper,4);
dough+=P('M864 675 Q834 633 813 590 M766 610 Q741 612 723 602 M732 567L748 587 M688 539L709 559','none','#8d4b34',2.3);
const rightEnd=dough.length;save('02-hand-right',dough.slice(leftEnd),'Mano derecha independiente');
dough+=specks(135,520,590,242,220,paper,.68)+grain(1350,.1,ink);
save('02-flour',dough.slice(rightEnd),'Harina y textura');
save('02-dough',dough,'Dos manos ilustradas pliegan masa sobre un plato circular');
// oven: carved arch, concentric engraved masonry, warm interior and baked loaves.
let oven=R(0,0,W,H,ink);
oven+=R(0,0,W,H,'url(#fine)','opacity=".5"');
const arch='M109 1010V440 A391 391 0 0 1 891 440V1010Z';
oven+=P(arch,red,dark,6);
for(let i=0;i<23;i++){const a=Math.PI+i*Math.PI/22,x1=500+294*Math.cos(a),y1=438+294*Math.sin(a),x2=500+389*Math.cos(a),y2=438+389*Math.sin(a);oven+=P('M'+f(x1)+' '+f(y1)+'L'+f(x2)+' '+f(y2),'none',ink,3)}
for(let i=0;i<11;i++){const y=443+i*52;oven+=P('M110 '+y+'H211 M790 '+y+'H890','none',ink,3)}
oven+=P('M211 994V440 A289 289 0 0 1 789 440V994Z','#632e27',dark,7)+P('M239 922V445 A261 261 0 0 1 761 445V922Z','url(#glow)');
for(let i=0;i<20;i++){const y=302+i*27;oven+=P('M260 '+y+' Q500 '+(y-29)+' 740 '+y,'none','#a74b2d',1.1,'opacity=".48"')}
oven+=P('M240 920 Q500 790 760 920V996H240Z',dark);
const ovenEnd=oven.length;save('03-arch',oven,'Horno sin hogazas');
function loaf(x,y,s,rot=0){const d='M-139 23 C-155 -18 -108 -70 -18 -76 C72 -79 146 -46 149 1 C149 56 91 85 -6 84 C-85 84 -125 65 -139 23Z';let a=P(d,'#723d2d',ink,3,'transform="translate(0 11)"')+P(d,'url(#crust)',ink,3)+P('M-111 -25 Q-70 -57 -24 -59 M-100 55 Q-49 73 45 63','none',paper,3);for(let i=0;i<3;i++){let k=-72+i*62;a+=P('M'+k+' 40 Q'+(k+25)+' -4 '+(k+9)+' -43 Q'+(k+48)+' -8 '+(k+24)+' 34Z',paper,'#aa5930',2)+P('M'+(k+6)+' 26 Q'+(k+26)+' -9 '+(k+13)+' -35','none','#b46b3f',1.2)}a+=specks(80,0,4,126,65,'#7e422c',.6);return G(a,'transform="translate('+x+' '+y+') rotate('+rot+') scale('+s+')"')}
oven+=loaf(426,735,.86,-13)+loaf(600,744,.71,16)+loaf(500,849,1.15,0);
const breadEnd=oven.length;save('03-loaves',oven.slice(ovenEnd),'Hogazas independientes');
for(let i=0;i<12;i++){const x=r(304,700),y=r(392,638);oven+=P('M'+f(x)+' '+f(y+66)+' C'+f(x-38)+' '+f(y+35)+' '+f(x+32)+' '+f(y+24)+' '+f(x-5)+' '+f(y),'none',paper,r(1.4,3),'opacity=".42"')}
const steamEnd=oven.length;save('03-steam',oven.slice(breadEnd),'Vapor independiente');
oven+=P('M0 1000H1000V1100H0Z',dark)+P('M0 1013H1000 M0 1030H1000','none',gold,2)+grain(1600,.13,paper);
save('03-foreground',oven.slice(steamEnd),'Frente y textura del horno');
save('03-oven',oven,'Arco de horno de pan con hogazas ilustradas y vapor');
// table: intentionally top-down editorial still life, two portions independent as overlay assets.
let table=R(0,0,W,H,red);
for(let i=0;i<33;i++){const x=i*32;table+=P('M'+x+' 0V1100','none',paper,i%4===0?4:1,'opacity=".21"')}
for(let i=0;i<36;i++){const y=i*31;table+=P('M0 '+y+'H1000','none',paper,i%4===0?4:1,'opacity=".21"')}
table+=E(500,572,430,401,ink)+E(500,550,421,394,paper)+E(500,550,388,361,teal)+E(500,550,354,329,paper);
for(let i=0;i<40;i++){let a=i*6.283/40;let x=500+372*Math.cos(a),y=550+345*Math.sin(a);table+=G(P('M0 -11Q12 0 0 11 Q-12 0 0 -11Z',gold,ink,1),'transform="translate('+f(x)+' '+f(y)+') rotate('+f(a*180/Math.PI)+')"')}
table+=E(500,550,292,270,'url(#hatch)','opacity=".18"');
function cup(x,y,s){return G(E(8,12,112,109,dark)+E(0,0,111,107,ink)+E(0,0,99,95,paper)+E(0,0,65,62,'#70442f')+E(-6,-10,54,47,'#9d6640')+P('M-34 -20Q-10 -47 25 -25','none',gold,4)+P('M82 -25Q139 -43 136 8Q130 41 91 29','none',paper,19)+P('M82 -25Q139 -43 136 8Q130 41 91 29','none',ink,2),'transform="translate('+x+' '+y+') scale('+s+')"')}
table+=cup(212,209,.82)+cup(810,900,.87);
table+=P('M-25 852 L221 788 266 946 15 1011Z',paper,ink,3)+P('M-15 875L228 811 M-8 908L237 844 M2 941L246 878','none',teal,4)+P('M779 89 L1020 137 981 305 744 256Z',paper,ink,3)+P('M774 111L1010 158 M764 146L1003 193 M756 181L993 227','none',teal,4);
table+=specks(130,500,570,245,220,'#97512e',.56)+grain(1400,.1,paper);
save('04-table',table,'Mesa vista desde arriba con vajilla, tazas y mantel tejido');
const left='M495 422 C435 389 355 398 306 451 C264 496 259 574 291 629 C327 691 421 710 494 663 L480 639 505 604 483 575 509 544 486 508 506 478Z';
const right='M505 422 C565 389 645 398 694 451 C736 496 741 574 709 629 C673 691 579 710 506 663 L520 639 495 604 517 575 491 544 514 508 494 478Z';
function half(d,side){let x=side<0?403:597;return P(d,ink,'none',0,'transform="translate(0 11)"')+P(d,'url(#crust)',ink,3)+P(d,'url(#hatch)','none',0,'opacity=".38"')+P(side<0?'M495 422L506 478 486 508 509 544 483 575 505 604 480 639 494 663 L461 643 470 603 451 571 478 537 458 506 475 476Z':'M505 422L494 478 514 508 491 544 517 575 495 604 520 639 506 663 L539 643 530 603 549 571 522 537 542 506 525 476Z',paper,'#b46b3f',2)+P('M'+(x-60)+' 527Q'+(x-5)+' 441 '+(x+38)+' 457 Q'+(x+2)+' 491 '+(x-37)+' 549Z',paper,'#ac5f34',2)+specks(110,x,550,77,110,'#78432d',.54)}
save('04-left',half(left,-1),'Mitad izquierda ilustrada de la hogaza');save('04-right',half(right,1),'Mitad derecha ilustrada de la hogaza');
console.log('Original static plates and independent layered assets generated.');
