from pathlib import Path
from PIL import Image
import json,hashlib,subprocess
import numpy as np
p=Path(__file__).parent
qa=json.loads((p/'web/qa.json').read_text(encoding='utf-8'))
opt=json.loads((p/'web/compressed-qa.json').read_text(encoding='utf-8'))
frames=sorted((p/'motion').glob('frame-*.jpg'))
assert len(frames)==192
hashes={hashlib.sha256(x.read_bytes()).hexdigest() for x in frames}
ff=Path.home()/'CreativeLab/toolchain/ffmpeg/ffmpeg-9.1-full_build/bin/ffprobe.exe'
res=subprocess.run([str(ff),'-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,r_frame_rate,duration','-of','json',str(p/'motion-8s.mp4')],capture_output=True,text=True,check=True)
video=json.loads(res.stdout)['streams'][0]
mae=[]
for index,f in enumerate([1,25,58,98,145,192]):
 a=np.asarray(Image.open(p/'web'/f'web-{index+1:02}.png').convert('RGB'),dtype=np.float32)
 b=np.asarray(Image.open(p/'web'/f'compressed-{f:03}.png').convert('RGB'),dtype=np.float32)
 mae.append(float(np.abs(a-b).mean()))
stats={'unique_motion_frames':len(hashes),'video':video,'compressed_frame_mae_rgb_0_255':mae,'web':qa,'compressed':opt,'hero_dimensions':list(Image.open(p/'hero-master.png').size),'composite_dimensions':list(Image.open(p/'hero-composicion-1920.jpg').size)}
(p/'R04-check.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
def figure(file,caption):
 assert (p/file).is_file(),file
 return f'<figure><a href="{file}"><img src="{file}" loading="lazy" alt="{caption}"></a><figcaption>{caption}</figcaption></figure>'
states=''.join(figure(f'state-{i:02}.png',f'{i:02} · {s}') for i,s in enumerate(['Expectativa','Acercamiento','Intervención','Despliegue','Colección','Resolución'],1))
looks=''.join(figure('lookdev/'+n+'.png',c) for n,c in [('01-soft','Luz suave'),('02-chiaroscuro','Contraste direccional'),('03-warm-rim','Contraluz cálida')])
details=''.join(figure(f'lookdev/detail-{i:02}.png',c) for i,c in enumerate(['Pastel de zanahoria CC0 · 2K','Croissant CC0 · 4K','Oreja histórica · ilustrativa'],1))
parity=''.join(figure(n,c) for n,c in [('state-01.png','Cycles · estado inicial'),('web/web-01.png','WebGL · mismo estado inicial'),('state-05.png','Cycles · despliegue'),('web/web-05.png','WebGL · mismo despliegue'),('web/web-05.png','WebGL · GLB original'),('web/compressed-145.png','WebGL · GLB comprimido')])
focus=''.join(figure(f'web/Hero{i:02}-focus.png',f'Encuadre de familia {i}') for i in range(1,4))
page='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Órbita AD-03 R04 | revisión privada</title><style>
*{box-sizing:border-box}body{margin:0;background:#18150f;color:#f0e2c7;font:16px/1.55 "Segoe UI",sans-serif}main{max-width:1510px;margin:auto;padding:4vw 4.5vw}h1,h2{font-family:Georgia,serif;font-weight:400;line-height:1.02;letter-spacing:-.045em}h1{font-size:clamp(48px,7vw,100px);margin:.25em 0}h2{font-size:clamp(34px,4vw,60px);margin:.25em 0 .5em}p{max-width:92ch}small{letter-spacing:.14em;text-transform:uppercase;color:#c3aa78}section{padding:4vw 0;border-top:1px solid #c3aa7840}figure{margin:0}figure img{display:block;width:100%;height:auto;background:#231b13}figcaption{font-size:13px;color:#d9c5a2;padding:9px 0 16px}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.two{grid-template-columns:repeat(2,minmax(0,1fr))}a{color:#eacb93;text-underline-offset:4px}nav{display:flex;gap:18px;flex-wrap:wrap;padding:16px 0}video{width:100%;max-width:1080px;display:block}.note{color:#d8bf94}header{padding-bottom:3vw}ul{padding-left:1.5em}@media(max-width:760px){.grid,.two{grid-template-columns:1fr}}
</style><main><header><small>Creative production / AD-03 R04 · revisión no aprobada</small><h1>Pliegue de los momentos</h1><p>Una sola estructura laminada se despliega para revelar tres familias. Investigación aislada sobre Núcleo escultórico. No es una aplicación de producción ni una propuesta aprobada. Los alimentos son ilustrativos; no se acreditan como SKU oficiales.</p><nav><a href="#hero">Hero</a><a href="#look">Materiales</a><a href="#transform">Transformación</a><a href="#motion">Movimiento</a><a href="#parity">Transferencia web</a><a href="#status">Dictamen</a></nav></header>
<section id="hero"><small>01 / Hero master</small><h2>El sabor toma forma.</h2>'''+figure('hero-composicion-1920.jpg','Composición gráfica original sobre un render nativo Cycles de 1920 × 1080')+'''<nav><a href="hero-master.png">Render DCC sin tipografía superpuesta</a><a href="R04-study.blend">Escena editable de Blender</a></nav><p>La geometría y los rótulos físicos son reales en DCC; la cabecera y la composición editorial de esta lámina son una propuesta gráfica, no una interfaz funcional final.</p></section>
<section id="look"><small>02 / Look development</small><h2>Luz, superficie y alimento.</h2><p>Variantes de iluminación con cámara fija. Los primeros planos emplean el mismo esquema relativo para los tres recursos.</p><div class="grid">'''+looks+'''</div><div class="grid">'''+details+'''</div></section>
<section id="transform"><small>03 / Transformación espacial</small><h2>Del pliegue a la colección.</h2><div class="grid">'''+states+'''</div><p>La superficie y sus estratos deforman su geometría mediante 22 morph targets; los productos y la cámara siguen la misma línea temporal de Blender.</p></section>
<section id="motion"><small>04 / Motion study continuo</small><h2>Ocho segundos.</h2><video controls preload="metadata" src="motion-8s.mp4"></video><p>192 fotogramas reales WebGL2, 24 FPS, 960 × 540. Sin crossfades entre capturas estáticas. Resolución de estudio, no master audiovisual. La grabación offline no equivale a una medición sostenida de 24 FPS en todos los equipos.</p></section>
<section id="parity"><small>05 / Puente DCC–WebGL</small><h2>La misma geometría, dos renderizadores.</h2><div class="grid two">'''+parity+'''</div><div class="grid">'''+focus+'''</div><p>El GLB conserva escala, UV, materiales básicos y morph targets. Cycles mantiene mejor iluminación, contacto y microdetalle. Se probó una reducción de 47,43 MB a 33,67 MB; todavía excesivo para carga inicial comercial.</p><nav><a href="web/qa.json">Pruebas de navegador</a><a href="web/compressed-qa.json">Pruebas GLB comprimido</a><a href="R04-check.json">Video y comparativas</a><a href="web/validate-compressed.txt">Validación glTF</a></nav><p>Para ejecutar la prueba interactiva aislada, abre <strong>ABRIR-ESTUDIO-WEB.cmd</strong> en esta misma carpeta. Sirve exclusivamente en 127.0.0.1 y se cierra con su consola.</p></section>
<section id="status"><small>Dictamen de investigación</small><h2>Avance técnico verificable; arte no aprobado.</h2><p>Se reemplazó el showroom por una geometría continua y se cerró la brecha de transferencia de forma representativa. No obstante, la superficie todavía parece un expositor gráfico; el acontecimiento de apertura no alcanza un impacto extraordinario, la luz web pierde profundidad y los productos no tienen autenticidad comercial certificada. No se solicita aprobación artística hasta corregir estas carencias. R01–R03 y la primera R04 permanecen conservadas; no se publica ni se modifica el harness.</p><p>Referencias: <a href="https://lusion.co/projects/oryzo_ai/">Oryzo / Lusion</a>, <a href="https://igloo.inc/">Igloo</a>, <a href="https://immersive-g.com/projects/rain-forest-food/">Rainforest Foods / Immersive Garden</a>. Recursos: <a href="https://polyhaven.com/a/croissant">croissant</a>, <a href="https://polyhaven.com/a/carrot_cake">carrot cake</a> (CC0); oreja heredada, uso interno.</p></section></main></html>'''
(p/'REVIEW-R04.html').write_text(page,encoding='utf-8')
(p/'ABRIR-ESTUDIO-WEB.cmd').write_text('@echo off\r\ncd /d "%~dp0"\r\nnode serve-and-check.cjs --serve\r\npause\r\n',encoding='ascii')
files=[]
for x in sorted(p.rglob('*')):
 if x.is_file() and 'motion' not in x.relative_to(p).parts and x.name!='manifest-sha256.json':
  files.append({'file':x.relative_to(p).as_posix(),'size':x.stat().st_size,'sha256':hashlib.sha256(x.read_bytes()).hexdigest()})
(p/'manifest-sha256.json').write_text(json.dumps(files,indent=2),encoding='utf-8')
print('REVIEW_DONE',len(files),'VIDEO',video,'UNIQUE',len(hashes),'MAE',mae)
