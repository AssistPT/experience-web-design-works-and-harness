from pathlib import Path
import json, subprocess, hashlib, html
from PIL import Image, ImageDraw, ImageFont
root=Path(__file__).parent
fontpath=Path(r'C:\Windows\Fonts\segoeui.ttf')
def font(n):return ImageFont.truetype(str(fontpath),n)
names=['Núcleo escultórico','Coreografía de encuentros','Escala y contexto']
states=['Apertura','Intervención','Transformación','Descubrimiento','Culminación','Resolución']
ff=Path.home()/'CreativeLab/toolchain/ffmpeg/ffmpeg-9.1-full_build/bin/ffmpeg.exe'
for mode in range(1,4):
 p=root/f'R02-0{mode}'
 sheet=Image.new('RGB',(1920,880),'#172820')
 draw=ImageDraw.Draw(sheet)
 draw.text((32,22),f'ÓRBITA / AD-03 — {mode:02}  {names[mode-1]}',font=font(31),fill='#f4e3c6')
 draw.text((32,64),'Preproducción · Cycles CPU · 6 estados reales · activos ilustrativos',font=font(19),fill='#d7c3a4')
 for i,st in enumerate(states):
  im=Image.open(p/f'frame-{i+1:02}.png').convert('RGB');im.thumbnail((608,342))
  x=24+(i%3)*632;y=110+(i//3)*375
  sheet.paste(im,(x,y))
  draw.text((x,y+344),f'{i+1:02} / {st}',font=font(19),fill='#f4e3c6')
 sheet.save(root/f'storyboard-{mode:02}.jpg',quality=92)
 # timed animatic of discrete rendered frames; deliberately not interpolated
 concat=p/'storyboard-frames.txt'
 concat.write_text(''.join(f"file 'frame-{i:02}.png'\nduration 1.4\n" for i in range(1,7))+"file 'frame-06.png'\n",encoding='ascii')
 cmd=[str(ff),'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),'-r','24','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(root/f'storyboard-{mode:02}.mp4')]
 subprocess.run(cmd,check=True)
 print('REVIEW_BOARD',mode,flush=True)
# file manifest for visual evidence; include all completed render files
entries=[]
for p in sorted(root.rglob('*')):
 if p.is_file() and p.suffix.lower() in {'.blend','.png','.jpg','.mp4','.py','.json','.cjs'}:
  entries.append({'path':str(p.relative_to(root)).replace('\\','/'),'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(root/'evidence-manifest.json').write_text(json.dumps(entries,indent=2),encoding='utf-8')
cards=[]
for i,(name,desc) in enumerate(zip(names,[
'Una escultura de cerámica se despliega y revela estaciones: el catálogo forma parte de su geometría. El recurso central permanece. El estudio R03 prueba una envolvente arquitectónica de gran escala.',
'El visitante elige una relación entre dos familias; la disposición de platos y el tejido que los enlaza cambian. Las elecciones se verificaron en el estudio WebGL anterior, no en la nueva escena DCC.',
'Una misma pieza conserva su identidad desde el contexto hasta el detalle. El material CC0 4K permite una aproximación mayor; falta demostrar una transformación narrativa que vaya más allá del zoom.'
]),1):
 p=f'R02-0{i}';ref=f'R03-0{i}';hero=['vault-hero.png','convergence-corrected.png','macro-4k.png'][i-1]
 refblock=f'<figure><img src="{ref}/{hero}"><figcaption>R03 / refinamiento aislado · <a href="{ref}/study.blend">Escena editable</a></figcaption></figure>' if (root/ref/hero).exists() else ''
 frames=''.join(f'<figure><a href="{p}/frame-{j+1:02}.png"><img src="{p}/frame-{j+1:02}.png"></a><figcaption>{j+1:02} · {st}</figcaption></figure>' for j,st in enumerate(states))
 cards.append(f'<section><small>CAMPO {i:02} / ESTUDIO</small><h2>{html.escape(name)}</h2><p>{html.escape(desc)}</p>{refblock}<div class="frames">{frames}</div><div class="media"><video controls preload="metadata" src="storyboard-{i:02}.mp4"></video><div><a href="{p}/study.blend">Abrir Blender R02</a><br><a href="0{i}/study.blend">Baseline R01</a><br><a href="storyboard-{i:02}.jpg">Lámina completa</a><p>Animatic de seis estados discretos; no es una animación continua renderizada.</p></div></div></section>')
page='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Órbita AD-03 | Creative Production</title><style>
*{box-sizing:border-box}body{margin:0;background:#14261e;color:#f7e7cc;font:16px/1.6 "Segoe UI",sans-serif}main{max-width:1440px;margin:auto;padding:5vw 4vw}header{padding-bottom:4vw;border-bottom:1px solid #b8aa8c55}h1,h2{font-family:Georgia,serif;font-weight:400;line-height:1.02;letter-spacing:-.055em}h1{font-size:clamp(54px,8vw,116px);margin:.18em 0}h2{font-size:clamp(38px,4.5vw,65px);margin:.3em 0}small{letter-spacing:.16em;text-transform:uppercase;color:#c6aa7a}p{max-width:90ch}a{color:#ead1a1;text-underline-offset:4px}section{margin:5vw 0;padding-bottom:4vw;border-bottom:1px solid #b8aa8c55}.frames{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}figure{margin:0 0 12px}figure img{display:block;width:100%;height:auto;border:1px solid #baa17a35}figcaption{font-size:13px;color:#dac8a8;padding:6px 0}.media{display:grid;grid-template-columns:2fr 1fr;gap:24px;align-items:start}.media video{width:100%;max-width:800px}nav a{margin-right:20px}footer{color:#d3c1a6;font-size:14px}@media(max-width:720px){.frames,.media{grid-template-columns:1fr 1fr}.media video{grid-column:1/-1}}
</style><main><header><small>LABORATORIO PRIVADO / DIRECCIÓN EN INVESTIGACIÓN</small><h1>Órbita AD-03</h1><p>Blender / Cycles — estudios DCC reales, no arte aprobado. Tres mecanismos, dos ciclos de revisión y refinamientos de toma. Los modelos ilustrativos no son SKU oficiales.</p><nav><a href="../../assets-private/transfer-20261211/Orbita_AD03_Preproduccion/Orbita_AD03_estudio/estudio.html">Estudio WebGL recuperado</a><a href="browser/qa.json">Prueba de navegación</a><a href="evidence-manifest.json">Integridad de archivos</a></nav></header>'''+''.join(cards)+'''<footer><strong>Dictamen:</strong> material de investigación, no propuesta final. Aún falta calidad de producto y escenografía, integración de tipografía y coreografía de navegación de las nuevas escenas, y benchmark competitivo. No se ha creado aprobación ni desplegado ningún candidato. Las versiones anteriores permanecen intactas.</footer></main></html>'''
(root/'REVIEW.html').write_text(page,encoding='utf-8')
print('REVIEW_DONE',len(entries),flush=True)
