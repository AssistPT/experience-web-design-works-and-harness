from pathlib import Path
import json,struct,hashlib,subprocess
from PIL import Image
p=Path(__file__).parent
def glb(path):
 b=path.read_bytes(); n,t=struct.unpack_from('<II',b,12);j=json.loads(b[20:20+n]); views=j.get('bufferViews',[]);im={x['bufferView'] for x in j.get('images',[]) if 'bufferView' in x}
 # Compressed views may refer to byte intervals in the same underlying buffer; count union, not accessor estimates.
 def intervals(indices):
  iv=[]
  for i in indices:
   v=views[i];ext=v.get('extensions',{}).get('EXT_meshopt_compression')
   if ext and ext.get('buffer',0)==0:iv.append((ext.get('byteOffset',0),ext.get('byteOffset',0)+ext['byteLength']))
   elif v.get('buffer',0)==0:iv.append((v.get('byteOffset',0),v.get('byteOffset',0)+v['byteLength']))
  result=[]
  for a,z in sorted(iv):
   if result and a<=result[-1][1]:result[-1][1]=max(z,result[-1][1])
   else:result.append([a,z])
  return sum(z-a for a,z in result)
 image_bytes=intervals(im);geom=intervals(set(range(len(views)))-im)
 return {'file':path.name,'bytes':len(b),'embedded_image_bytes':image_bytes,'other_buffer_view_bytes':geom,'other_bytes':len(b)-image_bytes-geom,'morph_primitives':sum(bool(k.get('targets')) for m in j.get('meshes',[]) for k in m['primitives'])}
assets=[glb(p/'web'/f'hero-{i}.glb') for i in ['02','01','03']]
old=glb(p.parent/'R04-R2'/'web'/'fold.glb')
qa=json.loads((p/'qa.json').read_text(encoding='utf-8'))
bench=json.loads((p/'benchmark/results.json').read_text(encoding='utf-8'))
ff=Path.home()/'CreativeLab/toolchain/ffmpeg/ffmpeg-9.1-full_build/bin/ffprobe.exe'
result=subprocess.run([str(ff),'-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,r_frame_rate,duration','-of','json',str(p/'motion-8s.mp4')],capture_output=True,text=True,check=True)
video=json.loads(result.stdout)['streams'][0]
frames=sorted((p/'motion').glob('frame-*.jpg'))
unique=len({hashlib.sha256(x.read_bytes()).hexdigest() for x in frames})
report={'assets':assets,'initial_asset_bytes':assets[0]['bytes'],'all_asset_bytes':sum(x['bytes'] for x in assets),'r04_original':old,'initial_requests':qa['initialRequests'],'video':video,'unique_frames':unique,'hero_size':Image.open(p/'renders/hero-1920.jpg').size,'reveal_size':Image.open(p/'renders/reveal-1920.jpg').size,'renderer':qa['initial']['renderer'],'initial_triangles_render_counter':qa['initial']['triangles'],'initial_calls_render_counter':qa['initial']['drawCalls'],'peak_sampled_triangles_render_counter':max(x['triangles'] for x in qa['shots']),'peak_sampled_calls_render_counter':max(x['drawCalls'] for x in qa['shots']),'benchmark':bench,'limitations':['Render counters can include shadow passes; no steady-state FPS certification.','Procedural architectural surfaces are not photogrammetric pastry.','2K runtime assets are derived from preserved masters, not proof of equal texture detail.','No official SKU identification.']}
(p/'R05-results.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
def figure(file,caption):
 assert (p/file).is_file(),file
 return f'<figure><a href="{file}"><img src="{file}" alt="{caption}" loading="lazy"></a><figcaption>{caption}</figcaption></figure>'
states=''.join(figure(f'renders/{n}.jpg',c) for n,c in [('01-opening','01 · Umbral'),('02-fracture','02 · Fractura'),('03-reveal','03 · Aparición'),('04-discovery','04 · Segunda apertura'),('05-collection','05 · Colección'),('06-focus-1','06 · Encuadre seleccionado')])
comparison=''.join(figure(f'benchmark/{n}.jpg',c) for n,c in [('oryzo-initial','Oryzo · encuadre inicial capturado'),('igloo-initial','Igloo · estado inicial parcial'),('planetono-initial','Planetoño · pantalla de entrada, no recorrido evaluado')])
page='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Órbita AD-03 R05 / Revisión privada</title><style>
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#1e1510;color:#f2e2c7;font:16px/1.55 "Segoe UI",sans-serif}main{max-width:1440px;margin:auto;padding:4vw 5vw}small{color:#d6a56d;text-transform:uppercase;letter-spacing:.16em}h1,h2{font-family:Georgia,serif;font-weight:400;line-height:1;letter-spacing:-.05em;margin:.35em 0 .5em}h1{font-size:clamp(48px,7vw,100px)}h2{font-size:clamp(36px,4vw,60px)}p{max-width:82ch}nav{display:flex;gap:18px;flex-wrap:wrap;padding:16px 0}a{color:#edc18c;text-underline-offset:4px}section{padding:3vw 0;border-top:1px solid #aa825355}figure{margin:0}img,video{display:block;width:100%;height:auto}figcaption{color:#d1b797;font-size:13px;padding:8px 0 18px}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.three{grid-template-columns:repeat(3,minmax(0,1fr))}.stat{color:#d6a56d}video{max-width:1080px}code{overflow-wrap:anywhere}@media(max-width:700px){.grid,.three{grid-template-columns:1fr}}
</style><main><header><small>Preproducción privada / AD-03 R05</small><h1>Umbral del sabor.</h1><p>Una estructura partida revela un alimento protagonista y abre nuevas perspectivas hacia referencias gastronómicas secundarias. El concepto no está aprobado para producción. Las capturas son de la prueba WebGL real, no de una aplicación final ni de un nuevo render Cycles.</p><nav><a href="#hero">Hero</a><a href="#event">Acontecimiento</a><a href="#interaction">Interacción</a><a href="#comparison">Benchmark</a><a href="#verdict">Dictamen</a></nav></header>
<section id="hero"><small>A / Hero</small><h2>Detrás del sabor.</h2>'''+figure('renders/hero-1920.jpg','Captura nativa WebGL · 1920 × 1080 · composición con interfaz real')+figure('renders/reveal-1920.jpg','Aparición del protagonista · 1920 × 1080')+'''</section><section id="event"><small>B / Acontecimiento continuo</small><h2>La fractura y la segunda revelación.</h2><div class="grid">'''+states+'''</div><video controls preload="metadata" src="motion-8s.mp4"></video><p>192 estados renderizados a 24 FPS; no crossfade de imágenes. El vídeo muestra la geometría sin DOM, mientras las capturas incluyen los elementos tipográficos reales. No equivale a una certificación de FPS sostenidos.</p></section>
<section id="interaction"><small>C / Interacción representativa</small><h2>Desplazamiento y elección espacial.</h2><p>Ejecuta <strong>ABRIR-R05.cmd</strong> desde el Explorador de Windows. El servidor escucha únicamente en 127.0.0.1 y se detiene al cerrar la consola. El estudio admite scroll en ambas direcciones, interrupción, selección mediante controles o raycasting, transición amortiguada entre perspectivas, tipografía ligada al recorrido y modo de movimiento reducido.</p><div class="grid three">'''+''.join(figure(f'renders/06-focus-{i}.jpg',f'Perspectiva {i+1}') for i in range(3))+'''</div><p class="stat">Carga inicial de modelo: 4,08 MB. Tres modelos optimizados: 11,28 MB. La carga completa de aplicación incluye además código, texturas de entorno y otros recursos.</p><nav><a href="qa.json">Pruebas Chrome</a><a href="R05-results.json">Análisis de activos y vídeo</a><a href="web/scene.js">Fuente de escena</a><a href="web/validate-02.txt">Validación GLB hero</a></nav></section>
<section id="comparison"><small>Benchmark / 1440 × 810</small><h2>Referentes de producción.</h2><div class="grid three">'''+comparison+'''</div><p>Oryzo ofrece una referencia visual directa de materialidad y jerarquía; Igloo quedó en una fase inicial, Planetoño en su entrada y Rainforest no cargó por un error de certificado. No se certifica equivalencia visual ni interacción completa con esos tres referentes.</p></section>
<section id="verdict"><small>Dictamen</small><h2>Exploración validada, arte insuficiente.</h2><p>La revelación principal y la segunda apertura superan el aplanamiento R04. Aun así, las superficies recuerdan a láminas de madera o papel, el alimento principal pierde naturalidad por la iluminación y la composición de colección aún separa tres objetos en un escenario demasiado simple. El objetivo artístico no se ha alcanzado. Se preservan las iteraciones anteriores y los masters DCC. No hay aprobación ni autorización de producción.</p><p>Los nombres Hojaldre, Pastel y Galleta identifican referencias de exploración; no certifican familias oficiales. El catálogo público confirma pan dulce, pero no se comprobó todo su contenido. No se publica material privado.</p><p>Referencias: <a href="https://lusion.co/projects/oryzo_ai/">Oryzo</a>, <a href="https://igloo.inc/">Igloo</a>, <a href="https://immersive-g.com/projects/rain-forest-food/">Rainforest Foods</a>, <a href="https://tubikstudio.com/works/planetono">Planetoño</a>, <a href="https://heyzine.com/flip-book/953a20c885.html">catálogo oficial enlazado</a>.</p></section></main></html>'''
(p/'REVIEW-R05.html').write_text(page,encoding='utf-8')
(p/'ABRIR-R05.cmd').write_text('@echo off\r\ncd /d "%~dp0"\r\nnode review.cjs serve\r\npause\r\n',encoding='ascii')
# Persist integrity for current evidence plus all frames; preserve separate snapshots.
files=[]
for x in sorted(p.rglob('*')):
 if x.is_file() and x.name!='manifest-sha256.json':
  files.append({'path':x.relative_to(p).as_posix(),'bytes':x.stat().st_size,'sha256':hashlib.sha256(x.read_bytes()).hexdigest()})
(p/'manifest-sha256.json').write_text(json.dumps(files,indent=2),encoding='utf-8')
print('REVIEW_READY',len(files),json.dumps({k:report[k] for k in ['assets','r04_original','initial_asset_bytes','all_asset_bytes','video','unique_frames','hero_size','initial_triangles_render_counter','peak_sampled_triangles_render_counter','peak_sampled_calls_render_counter']},ensure_ascii=False))
