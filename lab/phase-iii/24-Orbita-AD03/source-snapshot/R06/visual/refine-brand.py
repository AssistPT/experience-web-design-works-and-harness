from pathlib import Path
import shutil
p=Path(__file__).parent
old=p/'iteration-02';old.mkdir(exist_ok=True)
for n in ['index.html','study.js','motion-6s.mp4']:shutil.copy2(p/n,old/n)
shutil.copytree(p/'evidence',old/'evidence',dirs_exist_ok=True)
h=p/'index.html';s=h.read_text(encoding='utf-8')
s=s.replace('<div class="brand">Pan<br>Trillizos<span>El Salvador · Desde 1993</span></div>','<div class="brand" aria-label="Pan Trillizos"><img src="assets/brand/logo.png" alt="Pan Trillizos — EST. 2012"><span>Historia desde 1993</span></div>')
s=s.replace('header .brand span{display:block;','header .brand{background:#f9e8c7;color:#123a9f;padding:6px 10px 7px;border-radius:3px;line-height:1}header .brand img{width:clamp(85px,9.5vw,140px);height:auto;display:block}header .brand span{display:block;').replace('margin-top:8px;font-weight:800','margin-top:3px;font-weight:800')
s=s.replace('<g id="photos">','<g id="brand-photo" opacity="0"><rect x="-10" y="-10" width="520" height="565" rx="5" fill="#f9e8c7"/><image href="assets/brand/cookies.jpg" width="500" height="500"/><text x="22" y="530" fill="#123a9f" font-size="17" font-weight="800" letter-spacing="1">REFERENCIA DEL SITIO OFICIAL</text></g><g id="photos">')
s=s.replace('<div id="notice">R06 / ESTUDIO VISUAL PRIVADO · IMÁGENES SINTÉTICAS ILUSTRATIVAS · NO SKU OFICIALES</div>','<div id="notice">R06 / PREPRODUCCIÓN PRIVADA · IMÁGENES ILUSTRATIVAS Y REFERENCIA OFICIAL IDENTIFICADA · NO SKU CERTIFICADOS</div>')
s=s.replace('<span id="hint">Desplaza','<span id="hint">Desplaza') # no layout change
h.write_text(s,encoding='utf-8')
f=p/'study.js';s=f.read_text(encoding='utf-8')
s=s.replace("route:[-70,690,350,710,410,270,800,350,1090,415,1320,660,1700,480]","route:[-70,690,350,740,510,680,800,650,1090,610,1320,660,1700,480]")
s=s.replace("route:[-70,510,180,100,450,600,780,645,1130,690,1330,80,1690,300]","route:[-70,530,180,370,450,740,780,690,1130,675,1330,80,1690,300]")
s=s.replace("v.lines=['LLEVA','CONTIGO','EL SABOR.'];v.sub='Un momento que viaja contigo.';","v.lines=['LLEVA','CONTIGO','EL SABOR.'];v.sub='Explora la línea de pan dulce.';for(let i=0;i<4;i++)v.p[i][4]*=(1-b);")
s=s.replace("for(let j=0;j<4;j++)tr($(photos[j]),arr(a.p[j],b.p[j],t));","for(let j=0;j<4;j++)tr($(photos[j]),arr(a.p[j],b.p[j],t));let photoWeight=cl(1-Math.abs(q-3)*1.6)*choice[2];let photoPos=mobile?[200,830,1.03,-6,photoWeight]:[1000,230,1.02,-7,photoWeight];photoPos[1]+=70*(1-photoWeight);tr($('brand-photo'),photoPos);")
s=s.replace("c===2?'Elige un momento'","c===2?'Pan dulce · Catálogo 2024'")
f.write_text(s,encoding='utf-8')
print('R06 visual iteration 03: official mark and photo, provenance, typography.')
