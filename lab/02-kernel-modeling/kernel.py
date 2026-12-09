import bpy, math, os, json, random, bmesh
from mathutils import Vector
from mathutils.noise import noise_vector, noise
from math import sin,cos,pi,exp,sqrt
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
os.makedirs('evidence',exist_ok=True)
os.makedirs('maps',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def angle(a,b):return math.atan2(sin(a-b),cos(a-b))
def surface(t,a,detail):
    # t = polar angle; grain length Z, ventral crease faces -Y.
    u=cos(t);v=sin(t)
    taper=1-.14*u+.06*sin(2.6*u)
    r=v**.82*taper
    x=.67*r*cos(a);y=.48*r*sin(a);z=1.35*u
    front=exp(-(angle(a,-pi/2)/.20)**2)
    broad=exp(-(angle(a,-pi/2)/.49)**2)
    lobe=.055*r*broad*(1-front)
    y+=r*(.32*front-.035*broad)-lobe
    x+=.045*r*sin(4.1*u)+.025*r*cos(a+u*3)
    z+=.03*r*sin(a+u*2)
    # Embryo contour at basal dorsal side; uneven oval patch.
    germ=exp(-((u+.67)/.20)**2-(angle(a,pi/2+.13)/.52)**2)
    y+=.09*germ
    p=Vector((x,y,z))
    radial=Vector((x/.67**2,y/.48**2,z/1.35**2)).normalized()
    # Sculptural medium-scale creases and ridges, directional pericarp striation.
    n=noise(Vector((x*5.4,y*5.4,z*3.8)),noise_basis='PERLIN_ORIGINAL')
    n2=noise(Vector((x*24,y*24,z*8)),noise_basis='PERLIN_ORIGINAL')
    p+=radial*(.016*n+.008*n2)*v
    if detail:
        fine=noise(Vector((x*79,y*79,z*33)),noise_basis='PERLIN_ORIGINAL')
        stria=sin(88*a+4*sin(z*5)+2*n2)*sin(t)**2
        p+=radial*(.0045*fine+.003*stria)*v
    return tuple(p)
def grain(name,ns,na,detail):
    verts=[(0,0,1.35)]
    for j in range(1,ns):
        for i in range(na):verts.append(surface(pi*j/ns,2*pi*i/na,detail))
    bottom=len(verts);verts.append((0,0,-1.35));faces=[];uvs=[]
    def idx(j,i):return 1+(j-1)*na+i%na
    for i in range(na):
        faces.append((0,idx(1,i),idx(1,i+1)));uvs.append(((i+.5)/na,1))
        uvs.extend(((i/na,1-1/ns),((i+1)/na,1-1/ns)))
    for j in range(1,ns-1):
        for i in range(na):
            faces.append((idx(j,i),idx(j+1,i),idx(j+1,i+1),idx(j,i+1)))
            uvs.extend(((i/na,1-j/ns),(i/na,1-(j+1)/ns),((i+1)/na,1-(j+1)/ns),((i+1)/na,1-j/ns)))
    for i in range(na):
        faces.append((idx(ns-1,i),bottom,idx(ns-1,i+1)))
        uvs.extend(((i/na,1/ns),((i+.5)/na,0),((i+1)/na,1/ns)))
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    uv=me.uv_layers.new(name='Pericarp UV')
    for i,v in enumerate(uvs):uv.data[i].uv=v
    # Recalculate outward normals while preserving UV loops.
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    return ob
master=grain('Kernel / authored detailed master',224,256,True)
low=grain('Kernel / optimized UV derivative',56,72,False)
def material(name,col,rough):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough
    return m
m=material('Pericarp / warm dry grain',(.44,.22,.075),.49)
n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
p.inputs['Subsurface Weight'].default_value=.055
p.inputs['Subsurface Radius'].default_value=(.8,.35,.12)
p.inputs['Subsurface Scale'].default_value=.025
coord=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(7,7,2.4);l.new(coord.outputs['Generated'],mapping.inputs[0])
noise1=n.new('ShaderNodeTexNoise');noise1.inputs['Scale'].default_value=3.4;noise1.inputs['Detail'].default_value=4;noise1.inputs['Roughness'].default_value=.68;l.new(mapping.outputs[0],noise1.inputs['Vector'])
ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1]);ramp.color_ramp.elements[0].position=.14;ramp.color_ramp.elements[0].color=(.145,.055,.015,1)
for pos,c in [(.35,(.32,.14,.04,1)),(.59,(.57,.31,.105,1)),(.82,(.77,.49,.21,1))]:ramp.color_ramp.elements.new(pos).color=c
l.new(noise1.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
rough=n.new('ShaderNodeMapRange');rough.inputs['To Min'].default_value=.43;rough.inputs['To Max'].default_value=.68;l.new(noise1.outputs['Fac'],rough.inputs['Value']);l.new(rough.outputs[0],p.inputs['Roughness'])
micro=n.new('ShaderNodeTexNoise');micro.inputs['Scale'].default_value=71;micro.inputs['Detail'].default_value=3;l.new(mapping.outputs[0],micro.inputs['Vector'])
bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.27;bump.inputs['Distance'].default_value=.009;l.new(micro.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],p.inputs['Normal'])
master.data.materials.append(m);low.data.materials.append(m.copy())
# Fine brush hairs are a separate optional mesh, attached to the upper tip.
rng=random.Random(352)
hv=[];hf=[]
for i in range(100):
    a=rng.random()*2*pi;t=.055+rng.random()*.13
    base=Vector(surface(t,a,False));rad=Vector((cos(a),sin(a),.3)).normalized()
    d=Vector((cos(a)*.32,sin(a)*.32,.82)).normalized();length=.025+rng.random()*.07
    side=d.cross(Vector((0,1,0))).normalized();up=d.cross(side).normalized()
    k=len(hv)
    for j in range(4):
        u=j/3;pt=base+d*length*u+rad*.025*u*u;radius=.0018*(1-.90*u)
        for q in range(4):hv.append(tuple(pt+radius*(side*cos(q*pi/2)+up*sin(q*pi/2))))
    for j in range(3):
        for q in range(4):hf.append((k+j*4+q,k+j*4+(q+1)%4,k+(j+1)*4+(q+1)%4,k+(j+1)*4+q))
hm=bpy.data.meshes.new('Apical brush hairs');hm.from_pydata(hv,[],hf);hm.update();hair=bpy.data.objects.new('Apical brush / optional detail',hm);sc.collection.objects.link(hair);hair.data.materials.append(material('Dry fine hairs',(.48,.32,.14),.72))
# Selected-to-active tangent normal bake. High mesh materials retain small bump detail.
bpy.ops.object.select_all(action='DESELECT');master.select_set(True);low.select_set(True);bpy.context.view_layer.objects.active=low
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=24;sc.cycles.use_denoising=True
sc.render.bake.use_selected_to_active=True;sc.render.bake.cage_extrusion=.065;sc.render.bake.max_ray_distance=.12;sc.render.bake.margin=12
lm=low.data.materials[0];ln=lm.node_tree.nodes;ll=lm.node_tree.links
img=bpy.data.images.new('Baked kernel tangent normal',1024,1024,alpha=False);img.colorspace_settings.name='Non-Color'
it=ln.new('ShaderNodeTexImage');it.image=img;ln.active=it
bpy.ops.object.bake(type='NORMAL');img.filepath_raw=os.path.join(root,'maps','kernel_normal.png');img.file_format='PNG';img.save()
print('NORMAL_BAKED',flush=True)
# Bake material base color using low surface's own material; no direct/indirect illumination.
master.select_set(False);sc.render.bake.use_selected_to_active=False
color=bpy.data.images.new('Baked kernel base color',1024,1024,alpha=False)
ci=ln.new('ShaderNodeTexImage');ci.image=color;ln.active=ci
sc.render.bake.use_pass_direct=False;sc.render.bake.use_pass_indirect=False;sc.render.bake.use_pass_color=True
bpy.ops.object.bake(type='DIFFUSE');color.filepath_raw=os.path.join(root,'maps','kernel_color.png');color.file_format='PNG';color.save()
print('COLOR_BAKED',flush=True)
lp=ln.get('Principled BSDF')
for input_name in ['Base Color','Normal','Roughness']:
    for link in list(lp.inputs[input_name].links):ll.remove(link)
ll.new(ci.outputs['Color'],lp.inputs['Base Color']);nm=ln.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=1;ll.new(it.outputs['Color'],nm.inputs['Color']);ll.new(nm.outputs['Normal'],lp.inputs['Normal']);lp.inputs['Roughness'].default_value=.53
# Studio camera, actual neutral clay and beauty pairs at identical viewpoint and lighting.
world=bpy.data.worlds.new('Dark neutral studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.14,.15,.18,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.18;sc.world=world
def area(name,loc,power,size,color):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
area('Raking key',(-3.8,-4.5,4),650,2.7,(1,.88,.70));area('Rim',(2.2,3,3.6),850,2.4,(1,.78,.47));area('Cool soft fill',(3.4,-2.8,.6),145,3.5,(.8,.88,1))
cd=bpy.data.cameras.new('Reference portrait');cam=bpy.data.objects.new('Reference portrait',cd);sc.collection.objects.link(cam);sc.camera=cam
def camera(loc,lens=68):
    cam.location=loc;cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens
camera((2.2,-7.8,1.35))
sc.render.resolution_x=760;sc.render.resolution_y=760;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX'
def render(name):sc.render.filepath=os.path.join(root,'evidence',name+'.png');bpy.ops.render.render(write_still=True)
def show(high):master.hide_render=not high;low.hide_render=high;hair.hide_render=not high
show(True);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'kernel-master.blend'))
render('master-beauty');show(False);render('low-beauty')
show(True);clay=material('Neutral clay',(.43,.43,.43),.63);sc.view_layers[0].material_override=clay;render('master-clay');camera((2.2,7.8,-1.35));render('dorsal-clay')
sc.view_layers[0].material_override=None;camera((2.2,-7.8,1.35))
# Export only optimized shell with actual baked maps. Brush hairs not included.
bpy.ops.object.select_all(action='DESELECT');low.hide_set(False);low.select_set(True);bpy.context.view_layer.objects.active=low;show(False)
bpy.ops.export_scene.gltf(filepath=os.path.join(root,'kernel-low.glb'),export_format='GLB',use_selection=True,export_apply=True)
def stats(o):
    me=o.data;me.calc_loop_triangles();bm=bmesh.new();bm.from_mesh(me);non=sum(not e.is_manifold for e in bm.edges);bm.free()
    return {'vertices':len(me.vertices),'triangles':len(me.loop_triangles),'nonmanifold_edges':non,'uv_layers':len(me.uv_layers)}
metrics={'reference':'FAO Botany of the wheat plant; artistic approximation, not measured scan','units':'enlarged art-study dimensions, not physical wheat size','master':stats(master),'optimized':stats(low),'maps':['1024 tangent normal selected-to-active','1024 diffuse color only'],'glb_bytes':os.path.getsize('kernel-low.glb'),'optional_brush':'master render only; omitted from low GLB','quality':'pending human visual evaluation','limitations':'procedural authored mesh, not hand-sculpted or scan; roughness constant in low; no runtime parity yet'}
with open('evidence/metrics.json','w') as f:json.dump(metrics,f,indent=2)
print('KERNEL_READY',json.dumps(metrics),flush=True)
