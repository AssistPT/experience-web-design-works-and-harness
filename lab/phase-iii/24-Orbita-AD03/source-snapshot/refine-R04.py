from pathlib import Path
import numpy as np
from PIL import Image
root=Path(__file__).parent
src=root/'R04'/'r04.py'
dst=root/'R04-R2'
for p in ['web','lookdev','motion','textures']: (dst/p).mkdir(parents=True,exist_ok=True)
s=src.read_text(encoding='utf-8')
def sub(a,b):
 global s
 if a not in s: raise RuntimeError('Missing patch: '+a[:100])
 s=s.replace(a,b)
# move the hero forward, open the three volumes and use quieter strata with a matte grain
sub("(.028,.085,.043),.52","(.024,.052,.028),.72")
sub("(.71,.57,.36),.71","(.57,.42,.24),.78")
sub("(.23,.072,.024),.68","(.27,.108,.035),.74")
sub("(.52,.27,.082),.61","(.46,.24,.075),.71")
sub("(.038,.021,.013),.78","(.025,.017,.012),.86")
sub("y=(1.45-0.78*opened)*sin(2*pi*(u-.06))+.36*sin(4*pi*u)","y=(.86-.50*opened)*sin(2*pi*(u-.06))+.17*sin(4*pi*u)")
sub("z=.48+(1-opened)*(.82+.76*sin(2*pi*u+.65))**2+.22*opened","z=.63+(1-opened)*(.55+.48*sin(2*pi*u+.65))**2+.12*opened")
sub("k=math.exp(-((u-a)/.095)**4)","k=math.exp(-((u-a)/.12)**4)")
sub("h=(.61+(.78 if a==.50 else .22)*(1-opened))","h=(.64+(.18 if a==.50 else .09)*(1-opened))")
sub("width=(1.18+.28*cos(6*pi*(u-.18))+.14*opened)","width=(1.44+.16*cos(6*pi*(u-.18))+.20*opened)")
sub("fold=(.08+.70*(1-well)*(1-.56*opened))","fold=(.045+.39*(1-well)*(1-.78*opened))")
sub("v*width*(1+.055*depth)","v*width*(1+.016*depth)")
sub("depth*.082","depth*.091")
sub("(0,0,-.38),(200,200,.35)","(0,0,-.195),(200,200,.35)")
sub("anchors=[(.18,cro,'Hero01','HOJALDRE',2.25,-.40),(.50,cake,'Hero02','PAN DULCE',2.10,.12),(.82,ore,'Hero03','GALLETAS',2.03,.30)]","anchors=[(.18,cake,'Hero01','PAN DULCE',1.89,.08),(.50,cro,'Hero02','HOJALDRE',3.02,-.55),(.82,ore,'Hero03','GALLETAS',2.0,.23)]")
sub("surf(u,-.74,t)","surf(u,-.84,t)")
sub("caption,(0,0,0),.21,labelmat","caption,(0,0,0),.17,labelmat")
sub("cam_pose((4.5,-11,6.4),(0,0,1.15),42,9)","cam_pose((.65,-13.8,8.1),(0,0,.93),40,10)")
sub("(1,0,(4.5,-11,6.4),(0,0,1.15),42),\n (25,.05,(2.2,-8.5,4.7),(0,0,1.22),39),\n (58,.24,(1.8,-8.6,5.8),(-.35,0,1.0),38),\n (98,.78,(.4,-11,8.0),(0,0,.85),35),\n (145,1,(-2.8,-12.8,9.7),(0,0,.65),36),\n (192,1,(-4,-13.8,7.6),(0,0,.7),38)","(1,0,(.65,-13.8,8.1),(0,0,.93),40),\n (25,.05,(.9,-10.8,6.2),(0,0,1.04),39),\n (58,.24,(2.4,-11,6.8),(0,0,.94),37),\n (98,.78,(.4,-13,8.2),(0,0,.76),35),\n (145,1,(-.9,-16,11.6),(0,0,.65),37),\n (192,1,(-2.3,-16,8.8),(0,0,.65),36)")
# top uses an original baked UV tile, shared by DCC and browser
sub("# three distinct reference assets","def image_material(mat,filename):\n n=mat.node_tree.nodes;l=mat.node_tree.links;b=n.get('Principled BSDF');tx=n.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(out/'textures'/filename),check_existing=True);tx.extension='REPEAT';l.new(tx.outputs['Color'],b.inputs['Base Color'])\nimage_material(topmat,'olive-grain.png')\n# three distinct reference assets")
sub("uv.data[li].uv=(idx//(nv+1)/nu,idx%(nv+1)/nv)","uv.data[li].uv=(4*idx//(nv+1)/nu,idx%(nv+1)/nv)") # correct floor grouping below
sub("4*idx//(nv+1)/nu","4*(idx//(nv+1))/nu")
# reduce strong highlights and preserve warm edges
sub("keylight.data.energy=3700;filllight.data.energy=180;rimlight.data.energy=2150;sc.view_settings.exposure=-.3","keylight.data.energy=3200;filllight.data.energy=250;rimlight.data.energy=1900;sc.view_settings.exposure=-.34")
sub("sc.frame_set(25);render(out/'hero-master.png'","sc.frame_set(1);render(out/'hero-master.png'")
# avoid creating a redundant camera from inherited helpers? harmless; unused camera not exported.
rng=np.random.default_rng(23);N=1024
def noise(sz):
 a=Image.fromarray(np.uint8(rng.random((sz,sz))*255))
 return np.asarray(a.resize((N,N),Image.Resampling.BICUBIC)).astype('float32')/255-.5
n=.72*noise(48)+.20*noise(180)+.08*noise(N)
base=np.array([45,66,44],dtype=float)
a=np.uint8(np.clip(base[None,None,:]+n[:,:,None]*np.array([26,31,25]),0,255))
Image.fromarray(a).save(dst/'textures'/'olive-grain.png')
(dst/'r04.py').write_text(s,encoding='utf-8')
print('R04-R2 prepared. Original R04 untouched.')
