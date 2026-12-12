from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).parent
im=Image.open(p/'hero-master.png').convert('RGB')
assert im.size==(1920,1080),im.size
d=ImageDraw.Draw(im)
fontdir=Path(r'C:\Windows\Fonts')
def f(n,sz):return ImageFont.truetype(str(fontdir/n),sz)
ink=(244,231,204);muted=(213,188,151)
d.text((88,51),'PAN TRILLIZOS',font=f('segoeuib.ttf',26),fill=ink)
d.text((88,86),'EL SALVADOR',font=f('segoeui.ttf',15),fill=muted)
d.text((1825,58),'ÓRBITA / PLIEGUE DE LOS MOMENTOS',font=f('segoeui.ttf',17),fill=ink,anchor='ra')
d.line((88,111,1832,111),fill=(148,122,89),width=1)
title='El sabor toma '
a=f('georgia.ttf',100);b=f('georgiai.ttf',100);x=90;y=139
d.text((x,y),title,font=a,fill=ink)
d.text((x+int(d.textlength(title,font=a)),y),'forma.',font=b,fill=(223,184,119))
d.text((96,264),'Tres familias, una forma de compartir.',font=f('segoeui.ttf',25),fill=muted)
d.line((88,995,1832,995),fill=(148,122,89),width=1)
for i,t in enumerate(['01   PAN DULCE','02   HOJALDRE','03   GALLETAS']):
 d.text((91+315*i,1010),t,font=f('segoeuib.ttf' if i==1 else 'segoeui.ttf',18),fill=ink if i==1 else muted)
d.text((1825,1009),'DESPLAZA PARA DESPLEGAR  →',font=f('segoeuib.ttf',18),fill=ink,anchor='ra')
im.save(p/'hero-composicion-1920.jpg',quality=96,subsampling=0)
im.resize((960,540),Image.Resampling.LANCZOS).save(p/'hero-composicion-preview.jpg',quality=90)
print('COMPOSITE',im.size)
