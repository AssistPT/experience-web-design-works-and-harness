from pathlib import Path
import shutil
p=Path(__file__).parent
old=p/'iteration-01';old.mkdir(exist_ok=True)
for n in ['index.html','study.js']:shutil.copy2(p/n,old/n)
shutil.copytree(p/'evidence',old/'evidence',dirs_exist_ok=True)
f=p/'study.js';s=f.read_text(encoding='utf-8')
def sub(a,b):
 global s
 if a not in s:raise RuntimeError('missing '+a[:90])
 s=s.replace(a,b)
# Desktop typography and route separation.
sub("type:[95,390,150,-4]","type:[95,360,146,-4]")
sub("route:[-80,655,280,695,345,125,680,170,1030,60,1260,140,1600,440]","route:[-80,650,270,680,515,650,720,600,1040,450,1270,525,1660,340]")
sub("icons:[[80,555,.8],[1300,105,.95],[260,120,.68]]","icons:[[550,605,.75],[1325,103,.78],[355,140,.58]]")
sub("type:[90,250,123,0]","type:[90,315,112,0]")
sub("p:[[580,25,.86,5,1],[-60,605,.95,-6,1],[1060,540,1.02,-7,1],[735,630,.58,11,1]]","p:[[650,-30,.86,5,1],[-60,625,.83,-6,1],[1120,635,.86,-7,1],[800,635,.55,11,1]]")
sub("route:[-60,700,300,690,340,410,660,580,1000,750,1190,190,1660,170]","route:[-60,740,300,700,410,665,660,675,1020,760,1270,410,1660,240]")
sub("icons:[[300,540,.68],[860,440,1.12],[1315,130,.85]]","icons:[[300,650,.58],[880,140,.90],[1460,210,.55]]")
sub("type:[85,210,100,0]","type:[85,287,102,0]")
sub("p:[[380,205,.72,-8,1],[-35,550,.92,1,1],[970,555,.90,0,1],[1100,245,.74,13,1]]","p:[[715,140,.77,-6,1],[-35,550,.92,1,1],[1080,580,.85,0,1],[1550,900,.2,0,0]]")
sub("route:[-100,570,210,340,580,700,790,520,960,370,1320,680,1660,370]","route:[-100,560,200,435,450,610,780,560,1040,490,1330,635,1660,455]")
sub("icons:[[95,420,.7],[1150,90,.8],[1450,230,.62]],stamp:[840,260,.85],label:[[120,765,'02 / LA PAUSA'],[1030,775,'03 / PARA LLEVAR'],[650,490,'01 / COMPARTIR']]","icons:[[95,455,.62],[1240,100,.72],[1440,505,.52]],stamp:[815,410,.75],label:[]")
sub("type:[100,275,133,-2]","type:[90,325,123,-2]")
sub("p:[[420,140,1.09,-8,1]","p:[[665,170,.83,-8,1]")
sub("type:[485,255,122,0]","type:[450,325,111,0]")
sub("p:[[-210,-135,.84,11,1],[-110,560,1.02,-1,1],[1095,585,.87,0,1],[1050,55,.48,-10,1]]","p:[[-385,-170,.78,11,1],[-110,560,.91,-1,1],[1165,630,.78,0,1],[1380,100,.35,-10,1]]")
# Actual mobile composition: no slice crop; leave header and nav clear of artwork.
sub("function layout(){mobile=innerWidth/innerHeight<.9;$('art').setAttribute('viewBox',mobile?'0 0 900 1600':'0 0 1600 900')}","function layout(){mobile=innerWidth/innerHeight<.9;$('art').setAttribute('viewBox',mobile?'0 0 900 1600':'0 0 1600 900');$('art').setAttribute('preserveAspectRatio',mobile?'xMidYMid meet':'xMidYMid slice')}")
sub("type:[54,300,120,0]","type:[64,390,112,0]")
sub("type:[60,300,119,0]","type:[62,390,104,0]")
sub("type:[58,280,123,0]","type:[62,365,114,0]")
sub("type:[55,300,119,0]","type:[62,395,105,0]")
sub("type:[58,490,142,-4]","type:[68,560,126,-4]")
sub("p:[[-120,40,.90,8,1]","p:[[-120,65,.90,8,1]")
sub("type:[90,325,123,-2]","type:[90,325,118,-2]")
sub("v.lines=['UNA','PAUSA','SABROSA.']","v.lines=['UNA','PAUSA','SABROSA.']")
# Keep the background continuous outside the portrait artwork.
sub("$('bg').setAttribute('fill',bg);","$('bg').setAttribute('fill',bg);$('stage').style.background=bg;")
# Make headline legible over paths. Kinetic line movement is staggered and directional, not just a group fade.
sub("$('headline').setAttribute('opacity',opacity);","$('headline').setAttribute('opacity',opacity);$('headline').style.paintOrder='stroke fill';$('headline').style.stroke=bg;$('headline').style.strokeWidth=mobile?'2.5':'5';$('headline').style.strokeLinejoin='round';")
sub("el.setAttribute('letter-spacing',-tv[2]*.064)","el.setAttribute('letter-spacing',-tv[2]*.064);el.setAttribute('transform','translate('+((t<.5?-1:1)*(1-m)*(28+j*16))+' 0)')")
# Routes split into three separate connections near collection and close again on leaving.
sub("let len=$('road').getTotalLength()","let expansion=cl(1-Math.abs(q-2)*1.18);let branches=$('branches');branches.setAttribute('opacity',expansion);let centers=mobile?[[245,1170],[485,630],[755,1250]]:[[270,660],[1160,355],[1320,710]];[...branches.children].forEach((path,j)=>{let origin=mobile?[450,830]:[780,560],end=centers[j];let x=lerp(origin[0],end[0],expansion),y=lerp(origin[1],end[1],expansion);path.setAttribute('d','M'+origin[0]+' '+origin[1]+' Q'+x+' '+origin[1]+' '+x+' '+y);path.setAttribute('stroke',j===selection?'#e52c2d':ink)});let len=$('road').getTotalLength()")
f.write_text(s,encoding='utf-8')
h=p/'index.html';s=h.read_text(encoding='utf-8')
s=s.replace('<g id="decor"','<g id="branches" fill="none" stroke-width="8" stroke-linecap="round" stroke-dasharray="10 16"><path/><path/><path/></g><g id="decor"')
# footer has explicit contrasting paper/ink strip and remains readable regardless of photo crop.
s=s.replace('nav{bottom:3.2vh;align-items:end;border-top:1px solid currentColor;padding-top:11px}','nav{bottom:3.2vh;align-items:end;border-top:1px solid currentColor;padding:10px 12px;background:#f9e8c7;border-radius:3px;color:#123a9f;box-shadow:0 2px 10px #123a9f16}')
s=s.replace('header .center{font-size:10px;','header .center{background:#f9e8c7;color:#123a9f;padding:5px 9px;border-radius:2px;font-size:10px;')
s=s.replace('#notice{position:fixed;left:4.1vw;bottom:1vh;font-size:8px;','#notice{position:fixed;left:4.1vw;bottom:1vh;font-size:8px;')
h.write_text(s,encoding='utf-8')
print('R06 visual refinement 02: type, routes, photos, mobile, legibility')
