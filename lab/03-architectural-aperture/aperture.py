import bpy, math, os, json, bmesh
from mathutils import Vector
from math import sin,cos,pi
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
os.makedirs('evidence',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
# Study of a fabricated architectural aperture: profiled stone, stepped reveal,
# continuous bronze inlay, separated modules and actual recesses. Units in metres.
assets=[]
def plain(name,col,rough,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    return m
def pbr(name,id,col,rough,metal=0,normal=.45):
    m=plain(name,col,rough,metal);n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
    tc=n.new('ShaderNodeTexCoord')
    for suffix,slot in [('Color','Base Color'),('Roughness','Roughness'),('NormalGL','Normal'),('Metalness','Metallic')]:
        path=os.path.join(root,'source',id+'_'+suffix+'.jpg')
        if not os.path.exists(path):continue
        t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(path,check_existing=True);t.extension='REPEAT'
        t.image.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color';l.new(tc.outputs['UV'],t.inputs['Vector'])
        if suffix=='NormalGL':
            nn=n.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=normal;l.new(t.outputs['Color'],nn.inputs['Color']);l.new(nn.outputs['Normal'],p.inputs[slot])
        else:l.new(t.outputs['Color'],p.inputs[slot])
        assets.append(os.path.basename(path))
    return m
stone=pbr('Travertine / honed', 'Travertine004',(.70,.59,.44),.58,0,.48)
metal=pbr('Brushed champagne bronze','Metal063',(.66,.41,.19),.33,.8,.22)
# Tint measured metal source through an explicit multiplier, not a replacement flat color.
n=metal.node_tree.nodes;l=metal.node_tree.links;p=n.get('Principled BSDF')
old=p.inputs['Base Color'].links[0].from_socket
mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.85;mix.inputs[2].default_value=(.78,.49,.24,1)
l.new(old,mix.inputs[1]);l.new(mix.outputs[0],p.inputs['Base Color'])
joint=plain('Recessed dark gasket',(.032,.024,.017),.71,.12)
opal=plain('Translucent warm inlay',(.83,.60,.30),.28,.12)
p=opal.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.57,.21,1);p.inputs['Emission Strength'].default_value=2.4
floor_mat=pbr('Honed dark marble','Marble020',(.27,.25,.23),.63,0,.16)
# A single continuous reference spine, floor-to-floor. True circular arch with
# tangent-matched vertical jambs; segment boundaries measured by arc length.
R=1.02;H=1.55;L=2*H+pi*R
def spine(s):
    if s<=H:return Vector((-R,0,s)),Vector((-1,0,0))
    if s<H+pi*R:
        a=pi-(s-H)/R;return Vector((R*cos(a),0,H+R*sin(a))),Vector((cos(a),0,sin(a)))
    return Vector((R,0,max(0,L-s))),Vector((1,0,0))
objects=[]
def sweep(name,s0,s1,profile,mat,step=.024,bevel=.004):
    count=max(2,math.ceil((s1-s0)/step));N=len(profile);v=[];f=[];uv=[]
    lens=[0]
    for k in range(N):lens.append(lens[-1]+math.dist(profile[k],profile[(k+1)%N]))
    for j in range(count+1):
        s=s0+(s1-s0)*j/count;c,n=spine(s)
        for r,y in profile:v.append(tuple(c+n*r+Vector((0,y,0))))
    for j in range(count):
        for k in range(N):
            f.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
            uv.extend(((lens[k]/.60,(s0+(s1-s0)*j/count)/.60),(lens[k+1]/.60,(s0+(s1-s0)*j/count)/.60),(lens[k+1]/.60,(s0+(s1-s0)*(j+1)/count)/.60),(lens[k]/.60,(s0+(s1-s0)*(j+1)/count)/.60)))
    f.extend([tuple(range(N-1,-1,-1)),tuple(count*N+k for k in range(N))])
    for _ in range(2):uv.extend([(r/.60,y/.60) for r,y in profile])
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    layer=me.uv_layers.new(name='Measured strip UV')
    for i,u in enumerate(uv):layer.data[i].uv=u
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.data.materials.append(mat)
    # Preserve hard section changes; bevel actual edges, then weighted normals.
    for poly in me.polygons:poly.use_smooth=True
    if bevel:
        b=o.modifiers.new('Manufacturing edge radius','BEVEL');b.width=bevel;b.segments=3;b.limit_method='ANGLE';b.angle_limit=.26
        w=o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=40
    o['role']='fabricated arch profile';objects.append(o);return o
# Profile coordinates (radial offset, depth). Compound curved/stepped section,
# silhouette narrowed at the inside and rounded toward the front.
stone_profile=[(.10,-.37),(.145,-.395),(.21,-.405),(.32,-.405),(.39,-.39),(.445,-.355),(.49,-.29),(.505,-.20),(.505,.28),(.465,.34),(.12,.34),(.095,.26),(.095,.15),(.14,.08),(.14,-.14),(.10,-.22)]
# Separate structural pieces rather than fake color seams.
bounds=[0,.77,H,H+pi*R/5,H+2*pi*R/5,H+3*pi*R/5,H+4*pi*R/5,H+pi*R,H+pi*R+.78,L]
for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
    g=.0035
    sweep('Stone segment %02d'%(i+1),a+g,b-g,stone_profile,stone,bevel=.006)
sweep('Recessed continuous structural backing',.008,L-.008,[(.155,-.35),(.46,-.35),(.46,.29),(.155,.29)],joint,bevel=.002)
# Three distinct bands: outer edge metal, thin luminous slot, deep bronze reveal.
sweep('Outer bronze fascia',.012,L-.012,[(.405,-.357),(.459,-.335),(.476,-.29),(.463,-.274),(.422,-.29),(.398,-.33)],metal,bevel=.004)
sweep('Ventral bronze reveal',.012,L-.012,[(.048,-.30),(.098,-.30),(.098,.19),(.058,.245),(.035,.22),(.035,-.245)],metal,bevel=.004)
sweep('Recessed opal line',.014,L-.014,[(.037,-.21),(.048,-.21),(.048,.18),(.037,.18)],opal,bevel=.001)
# Visible short metal termination details and a real floor plinth.
def box(name,loc,size,mat,bevel=.015,include=True):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    b=o.modifiers.new('Edge radius','BEVEL');b.width=bevel;b.segments=4
    w=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');w.keep_sharp=True
    if include:objects.append(o)
    return o
for side in (-1,1):
    box('Bronze foot '+str(side),(side*1.30,0,.045),(.63,.86,.09),metal,.012)
    box('Shadow joint under foot '+str(side),(side*1.30,0,.01),(.65,.88,.026),joint,.006)
box('Floating architectural sample plinth',(0,0,-.10),(3.55,1.20,.18),floor_mat,.035)
# Neutral stage outside the export. Light and depth visible through actual aperture.
stage=box('Studio floor',(0,0,-.24),(200,200,.10),plain('Studio floor / warm charcoal',(.065,.055,.046),.68),.003,False)
world=bpy.data.worlds.new('Neutral studio HDRI');world.use_nodes=True;n=world.node_tree.nodes
tex=n.new('ShaderNodeTexEnvironment');tex.image=bpy.data.images.load(os.path.join(root,'source','studio.hdr'));world.node_tree.links.new(tex.outputs['Color'],n.get('Background').inputs['Color']);n.get('Background').inputs['Strength'].default_value=.26;sc.world=world
def area(name,loc,target,power,size,color,shape='DISK',sy=None):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape=shape;d.size=size
    if sy:d.size_y=sy
    o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Large raking softbox',(-3.5,-4.5,4.9),(0,0,1.4),1250,3.1,(1,.89,.75),'RECTANGLE',4.1)
area('Narrow metallic highlight',(3.1,-1.4,3.2),(1.2,0,1.5),720,.7,(.91,.96,1),'RECTANGLE',3.6)
area('Back rim',(-.3,2.8,4.1),(0,0,1.7),1400,2.0,(1,.67,.37))
area('Soft fill',(0,-5,1.7),(0,0,1.4),130,4.0,(.85,.90,1))
cd=bpy.data.cameras.new('Architectural portrait 55mm');cam=bpy.data.objects.new('Architectural portrait 55mm',cd);sc.collection.objects.link(cam);sc.camera=cam
def camera(loc,look,lens):
    cam.location=loc;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens
camera((3.9,-7.6,3.45),(0,0,1.25),57)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=32;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
sc.render.resolution_x=840;sc.render.resolution_y=840;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX'
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'aperture-master.blend'))
def render(name):sc.render.filepath=os.path.join(root,'evidence',name+'.png');bpy.ops.render.render(write_still=True)
render('hero-pbr')
# Identical camera and lighting; only material map connections removed.
originals=[(o,list(o.data.materials)) for o in objects]
flat={}
for o,ms in originals:
    for i,old in enumerate(ms):
        if old not in flat:
            m=old.copy();p=m.node_tree.nodes.get('Principled BSDF')
            for k in ['Base Color','Normal','Roughness','Metallic']:
                for l in list(p.inputs[k].links):m.node_tree.links.remove(l)
            flat[old]=m
        o.data.materials[i]=flat[old]
render('hero-flat')
for o,ms in originals:
    for i,m in enumerate(ms):o.data.materials[i]=m
clay=plain('Clay',(.47,.47,.47),.67);sc.view_layers[0].material_override=clay;render('hero-clay');sc.view_layers[0].material_override=None
camera((2.55,-3.4,2.62),(1.12,-.18,1.65),90);render('joint-macro')
# Real topology evidence for the profile at the same close view.
wire=plain('Wireframe',(.40,.40,.40),.62);n=wire.node_tree.nodes;l=wire.node_tree.links;p=n.get('Principled BSDF')
wf=n.new('ShaderNodeWireframe');wf.use_pixel_size=True;wf.inputs['Size'].default_value=.65;mix=n.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.42,.42,.42,1);mix.inputs[2].default_value=(.015,.015,.015,1);l.new(wf.outputs[0],mix.inputs[0]);l.new(mix.outputs[0],p.inputs['Base Color'])
sc.view_layers[0].material_override=wire;render('joint-wireframe');sc.view_layers[0].material_override=None
# Check evaluated geometry and export standalone asset. PBR maps preserved;
# bronze multiplier is Blender-only and is not guaranteed to survive glTF.
deps=bpy.context.evaluated_depsgraph_get();stats=[]
for o in objects:
    ev=o.evaluated_get(deps);me=ev.to_mesh();me.calc_loop_triangles()
    bm=bmesh.new();bm.from_mesh(me);non=sum(not e.is_manifold for e in bm.edges);bm.free()
    stats.append({'name':o.name,'triangles':len(me.loop_triangles),'nonmanifold_edges':non});ev.to_mesh_clear()
bpy.ops.object.select_all(action='DESELECT')
for o in objects:o.select_set(True)
bpy.context.view_layer.objects.active=objects[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(root,'aperture.glb'),export_format='GLB',use_selection=True,export_apply=True)
metrics={'objects':len(objects),'triangles_evaluated':sum(x['triangles'] for x in stats),'nonmanifold_edges_evaluated':sum(x['nonmanifold_edges'] for x in stats),'arch_path_metres':L,'materials':sorted(set(assets)),'glb_bytes':os.path.getsize('aperture.glb'),'renders':['hero-pbr','hero-flat','hero-clay','joint-macro','joint-wireframe'],'objects_detail':stats,'limitations':'original procedural fabricated profile, not actual manufacturing drawings; no light bake yet; Blender bronze tint multiplier may not export; glTF parity not validated'}
with open('evidence/metrics.json','w') as f:json.dump(metrics,f,indent=2)
print('APERTURE_READY',json.dumps({k:v for k,v in metrics.items() if k!='objects_detail'}),flush=True)
