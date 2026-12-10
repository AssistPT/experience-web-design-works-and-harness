import bpy,math,random,json,time,bmesh,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.noise import noise_vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent;random.seed(61)
bpy.ops.wm.open_mainfile(filepath=str(R/'genesis-opening-v5-refined.blend'));s=bpy.context.scene
def mesh(name,vs,fs,mat):
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update();bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(name,m);s.collection.objects.link(o);m.materials.append(mat)
 for f in m.polygons:f.use_smooth=True
 return o
def material(name,colors,scale,bump,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF'];p.inputs['Roughness'].default_value=rough
 tc=n.new('ShaderNodeTexCoord');q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=4;q.inputs['Roughness'].default_value=.72;l.new(tc.outputs['Object'],q.inputs['Vector'])
 r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.18;r.color_ramp.elements[0].color=(*colors[0],1);r.color_ramp.elements[1].position=.82;r.color_ramp.elements[1].color=(*colors[1],1);l.new(q.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color'])
 micro=n.new('ShaderNodeTexNoise');micro.inputs['Scale'].default_value=scale*4;micro.inputs['Detail'].default_value=2;l.new(tc.outputs['Object'],micro.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.55;b.inputs['Distance'].default_value=bump;l.new(micro.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal']);return m,r
# Closed sculpted loaf with a curved, asymmetrical split and lifted ear.
old=s.objects['3DBread007'];old.hide_render=True
crust,r=material('V6 / blistered toasted crust',[(.095,.024,.006),(.53,.22,.054)],115,.0012,.64)
crumb,_=material('V6 / porous scored crumb',[(.28,.105,.027),(.74,.49,.22)],245,.0018,.84)
ear,_=material('V6 / caramelised ear',[(.055,.012,.003),(.30,.085,.015)],165,.0009,.69)
v=[];f=[];score=[];N=256;M=128
# Independent local mesh with physical dimensions in meters, flat bottom.
for j in range(1,M):
 phi=math.pi*j/M
 for i in range(N):
  a=math.tau*i/N;x=.123*math.sin(phi)*math.cos(a);y=.079*math.sin(phi)*math.sin(a)
  z=.049+.049*math.cos(phi);z=max(.002,z)
  q=Vector((x,y,z));rnd=noise_vector(q*83)[0];fine=noise_vector(q*310)[1]
  x*=1+.025*rnd;y*=1+.035*rnd
  top=max(0,(z-.047)/.051);center=.014*math.sin(x*20)-.010;dist=y-center
  taper=max(0,1-(abs(x)/.109)**6)*top**1.5
  valley=math.exp(-(dist/.0075)**2)*.014*taper
  lip=math.exp(-((dist-.012)/.0048)**2)*.010*taper
  z+=(-valley+lip)+(.0019*rnd+.0005*fine)*min(1,z/.014)
  v.append((x,y,z));score.append((abs(dist),taper,dist))
for j in range(M-2):
 for i in range(N):
  a=j*N+i;b=j*N+(i+1)%N;f.append((a,b,b+N,a+N))
topidx=len(v);v.append((0,0,.086));score.append((0,1,0));bottomidx=len(v);v.append((0,0,.002));score.append((1,0,0))
for i in range(N):f.append((topidx,(i+1)%N,i));f.append((bottomidx,(M-2)*N+i,(M-2)*N+(i+1)%N))
loaf=mesh('V6 / scored sourdough hero',v,f,crust);loaf.data.materials.append(crumb);loaf.data.materials.append(ear)
# Material transition follows physical incision, not a painted flat stripe.
for p in loaf.data.polygons:
 c=p.center;x,y,z=c;d=y-(.014*math.sin(x*20)-.010)
 if abs(x)<.105 and z>.055:
  if abs(d)<.0075:p.material_index=1
  elif .009<d<.015:p.material_index=2
loaf.location=old.location;loaf.rotation_euler=old.rotation_euler
# Preserve original UV scan but soften gloss and strengthen actual upper ridges.
cro=s.objects['Croissant / Poly Haven'];cro.data.update();arr=np.empty(len(cro.data.vertices)*3,np.float32);cro.data.vertices.foreach_get('co',arr);xyz=arr.reshape(-1,3);norm=np.array([tuple(v.normal) for v in cro.data.vertices]);lo=xyz.min(0);span=xyz.max(0)-lo;u=(xyz[:,0]-lo[0])/span[0];h=(xyz[:,2]-lo[2])/span[2];phase=math.tau*(13*u+.48*np.sin(xyz[:,1]*72)+.22*np.sin(xyz[:,2]*96));relief=(np.maximum(0,np.cos(phase))**6-.22)*.00125*np.clip((h-.1)*2,0,1);xyz+=norm*relief[:,None];cro.data.vertices.foreach_set('co',arr);cro.data.update()
for m in cro.data.materials:
 if not m or not m.use_nodes:continue
 p=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if p:
  for key in ['Roughness','Coat Weight']:
   for link in list(p.inputs[key].links):m.node_tree.links.remove(link)
  p.inputs['Roughness'].default_value=.48;p.inputs['Coat Weight'].default_value=.035
# Palmier: two continuous laminated scrolls with a common folded base, not separated rings.
palm=s.objects['Palmier / rolled laminated dough'];palm.hide_render=True
pastry,_=material('V6 / laminated caramel',[(.16,.041,.009),(.61,.27,.062)],190,.00085,.59)
v=[];f=[];K=24;J=220
for side in [-1,1]:
 off=len(v)
 for j in range(J+1):
  t=j/J;a=math.tau*1.85*t+math.pi*.65;r=.003+.028*t
  cx=side*(.026+r*math.cos(a));cy=r*math.sin(a)+.006
  dx=side*(.028*math.cos(a)-r*math.sin(a)*math.tau*1.85);dy=.028*math.sin(a)+r*math.cos(a)*math.tau*1.85
  n=Vector((-dy,dx,0)).normalized()
  for k in range(K):
   q=k/K*math.tau;w=.0031*(1+.12*math.sin(t*31));ridge=1+.13*math.cos(q*8+t*15)
   v.append((cx+n.x*w*math.cos(q)*ridge,cy+n.y*w*math.cos(q)*ridge,.012+(.010+.0015*math.sin(t*18))*math.sin(q)))
 for j in range(J):
  for k in range(K):a=off+j*K+k;b=off+j*K+(k+1)%K;f.append((a,b,b+K,a+K))
 f.append(tuple(off+i for i in reversed(range(K))));f.append(tuple(off+J*K+i for i in range(K)))
p=mesh('V6 / palmier laminated folds',v,f,pastry);p.location=palm.location;p.rotation_euler=palm.rotation_euler
# Flour mound: actual granular agglomerates sampled on evaluated surface, not white plastic.
fl=s.objects['Flour mound'];fl.scale.z*=.52
fm,_=material('V6 / flour granular ivory',[(.48,.36,.23),(.88,.79,.63)],520,.00038,.94)
fl.data.materials.clear();fl.data.materials.append(fm)
bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();ev=fl.evaluated_get(deps);me=ev.to_mesh();tri=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(f.vertices) for f in me.polygons]);ev.to_mesh_clear()
# A joined set of irregular octahedra (coarse flour agglomerates, not individual grains).
v=[];f=[];grains=0
for i in range(4500):
 x=fl.location.x+random.uniform(-.068,.068);y=fl.location.y+random.uniform(-.068,.068);hit,n,idx,dist=tri.ray_cast(Vector((x,y,.25)),Vector((0,0,-1)),.30)
 if hit is None or n.z<.25:continue
 radius=random.uniform(.00028,.0012);z=hit.z+radius*.32;off=len(v)
 v.extend([(x+radius,y,z),(x-radius,y,z),(x,y+radius*.8,z),(x,y-radius*.8,z),(x,y,z+radius*.8),(x,y,z-radius*.5)])
 for face in [(4,0,2),(4,2,1),(4,1,3),(4,3,0),(5,2,0),(5,1,2),(5,3,1),(5,0,3)]:f.append(tuple(off+k for k in face))
 grains+=1
mesh('V6 / flour surface agglomerates',v,f,fm)
# Reintroduce background architecture without adding a distracting new hero.
wall=s.objects['Plaster rear wall'];back=s.objects['Curved mineral backdrop'];m=wall.data.materials[0]
# Three rear pilasters behind the food; beveled real geometry, at the left edge.
for i in range(3):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-.55+i*.085,.43,.26));o=bpy.context.object;o.name='V6 / rear plaster pilaster '+str(i+1);o.scale=(.017,.028,.52);o.data.materials.append(m);be=o.modifiers.new('Worn arris','BEVEL');be.width=.045;be.segments=3
# Preserve the locked V5 camera, exposure, sample count and resolution.
bpy.context.view_layer.update()
def tree(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();t=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons]);e.to_mesh_clear();return t
def topology(o):
 bm=bmesh.new();bm.from_mesh(o.data);n=sum(not e.is_manifold for e in bm.edges);bm.free();o.data.calc_loop_triangles();return {'triangles':len(o.data.loop_triangles),'nonmanifold_edges':n}
names=['3DBread001','3DBread010','3DBread013','3DCookie001','Croissant / Poly Haven','Cookie / stacked instance']+[o.name for o in s.objects if o.name.startswith('Concha ')]+[loaf.name,p.name]
cloth=tree(s.objects['Editorial cloth / visible folds']);hits={name:len(cloth.overlap(tree(s.objects[name]))) for name in names}
cam=s.camera;deps=bpy.context.evaluated_depsgraph_get();T=np.array(cam.calc_matrix_camera(deps,x=s.render.resolution_x,y=s.render.resolution_y)@cam.matrix_world.inverted());cov={}
for name in ['Croissant / Poly Haven',p.name,'3DCookie001','Cookie / stacked instance']:
 o=s.objects[name];a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a);h=np.c_[a.reshape(-1,3),np.ones(len(a)//3)]@np.array(o.matrix_world).T@T.T;xy=h[:,:2]/np.maximum(h[:,3,None],1e-9);cov[name]=float(((np.abs(xy)<=1)&(h[:,3,None]>0)).all(1).mean())
metrics={'topology':{o.name:topology(o) for o in [loaf,p,cro]},'flour_agglomerates':grains,'croissant_added_relief_max_mm':float(max(abs(relief))*1000),'cloth_overlap':hits,'coverage':cov,'min_foreground_coverage':min(cov.values()),'resolution':[s.render.resolution_x,s.render.resolution_y],'samples':s.cycles.samples,'limitations':'Authored geometry, not product scan. No all-scene collision audit or artistic equivalence metric. Flour agglomerates not individual grains.'}
(R/'v6-metrics.json').write_text(json.dumps(metrics,indent=2));print('V6_METRICS',json.dumps(metrics),flush=True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'genesis-opening-v6.blend'))
s.render.filepath=str(R/'evidence/opening-v6.png');t=time.perf_counter();bpy.ops.render.render(write_still=True);metrics['render_seconds']=time.perf_counter()-t;(R/'v6-metrics.json').write_text(json.dumps(metrics,indent=2));print('V6_DONE',metrics['render_seconds'],flush=True)
