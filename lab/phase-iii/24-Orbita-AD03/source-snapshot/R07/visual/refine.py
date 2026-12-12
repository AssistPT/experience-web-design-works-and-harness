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
# Stable resize: scroll restoration must not cancel active user selection.
sub("function size(){let old=goal;canvas.width=innerWidth;canvas.height=innerHeight;if(!manual){window.scrollTo(0,old*Math.max(1,document.documentElement.scrollHeight-innerHeight));}dirty=true;schedule()}","let resizingUntil=0;function size(){let old=goal;canvas.width=innerWidth;canvas.height=innerHeight;if(!manual){resizingUntil=performance.now()+350;window.scrollTo(0,old*Math.max(1,document.documentElement.scrollHeight-innerHeight));}dirty=true;if(manual&&ready)draw(p);else schedule()}")
sub("if(!internal)selected=-1;schedule()","if(!internal&&performance.now()>resizingUntil)selected=-1;schedule()")
# Remove partially transparent images writing depth. Opaque surface-to-surface reveal using a spatial mask.
sub("uniform float crop;uniform float ratio;void main(){vec2 p=vec2(uv.x,1.0-uv.y);","uniform float crop;uniform float ratio;uniform float reveal;uniform float mode;void main(){float seam=uv.x+.16*sin(uv.y*6.28318);if(mode>0.5&&mode<1.5&&seam<reveal)discard;if(mode>1.5&&seam>reveal)discard;vec2 p=vec2(uv.x,1.0-uv.y);")
sub("'vignette','crop'])","'vignette','crop','reveal','mode'])")
sub("function panel(i,b,t,o=1,rel=.06,light=1,crop=1){","function panel(i,b,t,o=1,rel=.06,light=1,crop=1,reveal=0,mode=0){")
sub("gl.uniform1f(loc.crop,crop);gl.drawArrays","gl.uniform1f(loc.crop,crop);gl.uniform1f(loc.reveal,reveal);gl.uniform1f(loc.mode,mode);gl.depthMask(o>.98);gl.drawArrays")
sub("gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);","gl.depthMask(true);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);")
sub("let heroW=m?1.04:2*a*.99,heroH=m?.85:1.06;let yy=m?-.03:-.07;","let heroW=m?1.03:2*a*1.02,heroH=m?.94:1.30;let yy=m?-.035:-.045;")
sub("let hAlpha=1-smooth(.26,.43,q);panel(0,[0,yy,heroW*(1+.15*s),heroH],[.12*s,.70*s,.03+s*.65],hAlpha,.045,.98,m?.39:1);","let wipe=mix(-.18,1.18,smooth(.12,.42,q));let hAlpha=q<.43?1:0;panel(0,[0,yy,heroW,heroH],[0,.14*s,.03+s*.2],hAlpha,.042,.99,m?.28:1,wipe,1);")
sub("let tableAlpha=smooth(.12,.31,q)*(1-smooth(.51,.73,q));panel(1,[0,m?-.01:-.02,m?1.1:2*a*.94,m?.82:.87],[0,mix(-.95,.07,s),mix(.85,.02,s)],tableAlpha,.035,1,m?.7:1);","let tableAlpha=q>=.12&&q<.52?1:0;panel(1,[0,yy,heroW,heroH],[0,mix(-.08,.03,s),.10],tableAlpha,.035,1,m?.29:1,wipe,2);")
# At the center the segments form a common physical image; only after selection do they rotate and leave the shared seam.
sub("let local=weights[i],x=(i-1)*(m?.13:a*.64)*explode,y=m?(.24-i*.27)*explode:-.02;let width=m?.72:a*.59,height=m?.43:.93;","let local=weights[i],x=(i-1)*(m?.10:a*.67),y=m?(.28-i*.29):-.045;let width=m?.84:a*.67,height=m?.46:1.20;")
sub("x=mix(x,m?0:.08,focus);y=mix(y,m?-.02:-.04,focus);width=mix(width,m?.82:a*1.23,focus);height=mix(height,m?.84:1.10,focus);let turn=(i-1)*-.48*explode*(1-focus);let z=.38*(1-explode)+(1-focus)*f*.55-focus*.25;let alpha=smooth(.34,.64,q)*(1-end)*(1-f*.78*(1-local));panel(i+2,[x,y,width,height],[turn,-.08*(1-focus),z],alpha,.065,.88+.12*focus,m?1:.94);","x=mix(x,m?0:.44,focus);y=mix(y,m?-.04:-.04,focus);width=mix(width,m?.83:1.17,focus);height=mix(height,m?.87:1.34,focus);let turn=(i-1)*-.22*explode*(1-focus)+(i-sel)*.35*f*(1-local);let z=(1-focus)*f*.75-focus*.18;let alpha=(q>.45?smooth(.45,.53,q):0)*(1-end)*(1-f*.92*(1-local));panel(i+2,[x,y,width,height],[turn,-.03*(1-focus),z],alpha,.04,.95+.05*focus,1);")
sub("let g=smooth(.82,.98,q);panel(5,[0,m?-.01:-.06,m?1.0:a*1.45,m?.83:1.16],[mix(-.4,0,g),0,.22*(1-g)-.12],g,.045,1,m?.60:1);","let g=smooth(.82,.98,q);panel(5,[0,m?-.01:-.045,m?1.0:2*a*.95,m?.83:1.26],[mix(-.22,0,g),0,.22*(1-g)-.12],g,.045,1,m?.57:1);")
# Different typographic positions based on narrative, no forced photo-caption overlap.
sub("document.body.classList.toggle('dark',dark);","document.body.classList.toggle('dark',dark);document.body.dataset.chapter=String(ch);")
sub("$('caption')","$('caption')") if False else None
sub("$('subtitle').textContent=ch===3","$('caption').textContent=['Una mesa, distintas maneras de estar juntos.','Tres contextos, un gesto compartido.','Elige dónde sentarte.','El pan acompaña la conversación.','La próxima vez empieza contigo.'][ch];$('subtitle').textContent=ch===3")
# No simultaneous 3D blending of images with partial opacity where they obscure one another.
f.write_text(s,encoding='utf-8')
h=p/'index.html';s=h.read_text(encoding='utf-8')
s=s.replace('<strong>PAN TRILLIZOS<span>ÓRBITA / ESTUDIO R07</span></strong>','<strong class="brand"><img src="brand/logo.png" alt="Pan Trillizos, EST. 2012"><span>ÓRBITA / ESTUDIO R07</span></strong>')
s=s.replace('</style>','''header .brand{background:#f4e8cf;color:#102f52;padding:4px 9px 7px;border-radius:2px}header .brand img{width:108px;height:auto;display:block}header .brand span{font-size:8px;margin-top:3px}#title{top:12%;align-items:start}#title h1{font-size:clamp(34px,4.5vw,74px);line-height:.92;letter-spacing:-.065em}#title p{padding:8px 10px;background:#f4e8cf;color:#102f52;text-align:left;font-size:11px}body[data-chapter="3"] #title{top:23%;left:4.5vw;right:57%;display:block}body[data-chapter="3"] #title p{margin-top:15px;max-width:19ch}body[data-chapter="3"] #label{max-width:25ch;bottom:20%;font-size:20px}#label{background:rgba(244,232,207,.92);color:#102f52;padding:7px 12px}body.dark #label{background:#113452;color:#f4e8cf}body.dark #title p{background:#113452;color:#f4e8cf}#bottom{justify-content:space-between}#chapter{flex:1}#hint{white-space:nowrap}@media(max-width:650px){header .brand img{width:86px}#title h1{font-size:clamp(34px,10.5vw,53px)}body[data-chapter="3"] #title{top:15%;left:6vw;right:6vw}body[data-chapter="3"] #title p{display:none}body[data-chapter="3"] #label{bottom:17%;max-width:80vw;font-size:15px}#label{font-size:14px;padding:5px 8px}}</style>''')
h.write_text(s,encoding='utf-8')
print('R07 iteration 02: spatial wipe, continuity, real logo and resize state.')
