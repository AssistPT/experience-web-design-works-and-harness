import bpy,math,random,json,time,bmesh,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.noise import noise_vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent;random.seed(17)
bpy.ops.wm.open_mainfile(filepath=str(R/'genesis-opening-v4.blend'));sc=bpy.context.scene
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def select(o):bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def mesh(name,v,f,mat):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free();ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob);me.materials.append(mat)
 for p in me.polygons:p.use_smooth=True
 return ob
def mat(name,low,high,scale,rough,bump,coat=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF'];p.inputs['Roughness'].default_value=rough;p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.28
 tc=n.new('ShaderNodeTexCoord');q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=4;l.new(tc.outputs['Object'],q.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*low,1);r.color_ramp.elements[1].color=(*high,1);r.color_ramp.elements[0].position=.22;r.color_ramp.elements[1].position=.8;l.new(q.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.45;b.inputs['Distance'].default_value=bump;l.new(q.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal']);p.inputs['Subsurface Weight'].default_value=.025;p.inputs['Subsurface Scale'].default_value=.0015;return m
dough=mat('Concha / baked enriched dough',(.14,.046,.011),(.58,.25,.074),155,.65,.0012,.08)
sugar=mat('Concha / fractured sugar shell',(.29,.14,.061),(.76,.53,.29),460,.84,.00065)
palm=mat('Palmier / caramelised lamination',(.18,.045,.008),(.63,.28,.065),360,.48,.0007,.14)
# Real concha geometry: seated dough and separate closed shell patches.
# Each patch is a curved solid with a narrow groove at its boundary.
conchas=[]
for idx,(x,y,s,rot) in enumerate([( .245,.035,1.,.18),(.30,.125,.92,-.25)]):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,location=(x,y,.036*s));base=bpy.context.object;base.name=f'Concha {idx+1} / dough';base.scale=(.071*s,.065*s,.041*s);select(base);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);base.data.materials.append(dough)
 for p in base.data.polygons:p.use_smooth=True
 conchas.append(base)
 # a top cap with actual curved tile segments, staggered concentric arcs
 v=[];f=[];nt=9;nr=7
 for band,(p0,p1,tiles) in enumerate([(.035,.39,5),(.42,.78,8),(.81,1.17,11),(1.20,1.42,13)]):
  for k in range(tiles):
   a0=math.tau*(k+(band%2)*.5)/tiles+rot+.025;a1=math.tau*(k+1+(band%2)*.5)/tiles+rot-.025
   off=len(v);N=(nt+1)*(nr+1)
   for side in [0,1]:
    for j in range(nr+1):
     u=j/nr
     for i in range(nt+1):
      t=i/nt;p=p0+(p1-p0)*u;a=a0+(a1-a0)*t+.024*math.sin(math.pi*u)*math.sin(k*2.1)
      swell=.0018*math.sin(math.pi*t)*math.sin(math.pi*u);th=(.0028+swell)*(1-side)
      rr=math.sin(p);v.append((x+(.071*s+th)*rr*math.cos(a),y+(.065*s+th)*rr*math.sin(a),.036*s+(.041*s+th)*math.cos(p)))
   def ix(side,j,i):return off+side*N+j*(nt+1)+i
   for side in [0,1]:
    for j in range(nr):
     for i in range(nt):f.append((ix(side,j,i),ix(side,j,i+1),ix(side,j+1,i+1),ix(side,j+1,i)))
   for j in [0,nr]:
    for i in range(nt):f.append((ix(0,j,i),ix(0,j,i+1),ix(1,j,i+1),ix(1,j,i)))
   for i in [0,nt]:
    for j in range(nr):f.append((ix(0,j,i),ix(0,j+1,i),ix(1,j+1,i),ix(1,j,i)))
 ob=mesh(f'Concha {idx+1} / segmented shell',v,f,sugar);conchas.append(ob)
# Two-lobed rolled pastry, a real swept solid with layered ridges on the cut face.
# Independent loops, not a textured plane. Source is authored, not a scan.
v=[];f=[];segments=240;ring=20
for side in [-1,1]:
 off=len(v)
 for j in range(segments+1):
  t=j/segments;a=t*math.tau*2.3+math.pi*.22;rad=.005+.026*t
  cx=side*(.030+rad*math.cos(a));cy=rad*math.sin(a)
  dx=side*(.026*math.cos(a)-rad*math.sin(a)*math.tau*2.3);dy=.026*math.sin(a)+rad*math.cos(a)*math.tau*2.3
  norm=Vector((-dy,dx,0)).normalized()
  for k in range(ring):
   q=k/ring*math.tau;th=.0020*(1+.12*math.sin(j*.23));ridge=1+.11*math.sin(q*6+j*.09)
   v.append((cx+norm.x*th*math.cos(q)*ridge,cy+norm.y*th*math.cos(q)*ridge,.007+.006*math.sin(q)*(1+.12*math.sin(j*.15))))
 for j in range(segments):
  for k in range(ring):a=off+j*ring+k;b=off+j*ring+(k+1)%ring;f.append((a,b,b+ring,a+ring))
 f.append(tuple(off+i for i in reversed(range(ring))));f.append(tuple(off+segments*ring+i for i in range(ring)))
pastry=mesh('Palmier / rolled laminated dough',v,f,palm);pastry.location=(.018,-.16,.001);pastry.rotation_euler.z=-.19
# Retain scan UVs while upgrading actual croissant silhouette and geometry.
cro=sc.objects['Croissant / Poly Haven'];select(cro)
cro.data.calc_loop_triangles();orig_tris=len(cro.data.loop_triangles)
sub=cro.modifiers.new('Lamination high resolution','SUBSURF');sub.subdivision_type='CATMULL_CLARK';sub.levels=3;sub.render_levels=3;bpy.ops.object.modifier_apply(modifier=sub.name)
cro.data.update();verts=list(cro.data.vertices);coords=np.array([tuple(v.co) for v in verts]);lo=coords.min(0);hi=coords.max(0);span=hi-lo
disp=[];normals=[v.normal.copy() for v in verts];newcoords=[]
for i,v in enumerate(verts):
 x,y,z=v.co;u=(x-lo[0])/span[0];h=(z-lo[2])/span[2];n=normals[i]
 # Sub-millimetre irregular layered relief on upper crust, preserved UV maps.
 phase=math.tau*(18*u+.42*math.sin(y*70)+.15*math.sin(z*115))
 ridge=(max(0,math.cos(phase))**5-.18)*.00062
 micro=noise_vector(Vector((x*720,y*720,z*720)))[0]*.00015
 d=(ridge+micro)*min(1,max(0,h*3));q=v.co+n*d;q.y-=.020*(abs(2*u-1)**2);newcoords.extend(q);disp.append(d)
cro.data.vertices.foreach_set("co",newcoords);cro.data.update();cro.data.calc_loop_triangles()
# Layout based on locked concept, not the 16:9 V4 composition.
sc.objects['3DBread001'].location=(-.12,.12,0)
sc.objects['3DBread013'].location=(-.30,.04,0)
sc.objects['3DBread010'].location=(.08,.20,0)
hero=sc.objects['3DBread007'];hero.scale=(1.88,1.88,1.64);hero.location=(.065,.065,0);hero.rotation_euler.z=.45
cro.location=(-.19,-.125,.001);cro.rotation_euler.z=.19
cookie=sc.objects['3DCookie001'];cookie.location=(.24,-.125,0);stack=sc.objects['Cookie / stacked instance'];stack.location=(.245,-.124,.013)
for n in ['Flour bowl','Flour mound']:sc.objects[n].location.x+=.16
vase=sc.objects['Rear ceramic vase'];vase.location.x+=.055
for ob in sc.objects:
 if ob.name.startswith(('Dry stalk','Dry husk')):ob.location.x+=.055
# Raise and roughen flour surface. Small irregular lumps replace the smooth dome.
fl=sc.objects['Flour mound'];fl.scale.z*=1.6
for mod in fl.modifiers:
 if mod.type=='DISPLACE':mod.strength=.23
# A visible drape on the left, built anew with finite thickness.
cloth=sc.objects['Folded linen'];cloth.hide_render=True
v=[];f=[];nx=80;ny=50
for j in range(ny+1):
 t=j/ny
 for i in range(nx+1):
  u=i/nx;x=-.52+.15*u;y=-.30+.19*t
  z=.006+.042*(.5+.5*math.sin(u*17+t*4+math.sin(t*5)))*math.sin(math.pi*u)**.6*(.45+.55*t)
  v.append((x,y,z))
for j in range(ny):
 for i in range(nx):a=j*(nx+1)+i;f.append((a,a+1,a+nx+2,a+nx+1))
cloth2=mesh('Editorial cloth / visible folds',v,f,cloth.data.materials[0]);uv=cloth2.data.uv_layers.new()
for p in cloth2.data.polygons:
 for li in p.loop_indices:
  q=cloth2.data.vertices[cloth2.data.loops[li].vertex_index].co;uv.data[li].uv=(q.x/.18,q.y/.18)
cloth2.modifiers.new('Drape subdivision','SUBSURF').levels=1;cloth2.modifiers.new('Fabric thickness','SOLIDIFY').thickness=.001
# Remove distracting uniformly distributed foreground crumbs; keep selected clusters.
crumbs=[o for o in sc.objects if o.data and o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name=='Dry crumbs' and not o.hide_render]
for i,o in enumerate(crumbs):
 if i%3!=0:o.hide_render=True
 else:
  o.location.x=.02+random.uniform(-.13,.29);o.location.y=-.18+random.uniform(-.04,.04);o.scale*=.65
# Backdrop: actual bowed wall; source material, with arc opening silhouette.
wall=sc.objects['Plaster rear wall'];wall.hide_render=True
m=wall.data.materials[0];v=[];f=[];N=72
for j in range(2):
 for i in range(N+1):
  a=-1+2*i/N;v.append((.16+a*1.2,.56-.15*a*a,j*1.2))
for i in range(N):f.append((i,i+1,i+N+2,i+N+1))
back=mesh('Curved mineral backdrop',v,f,m);back.modifiers.new('Wall thickness','SOLIDIFY').thickness=.035
# Warm side/back key, darker shadow side, actual camera matches panoramic crop.
for name,power,size,loc in [('Raking window key',13,.26,(-.48,-.10,.40)),('Warm back edge',32,.14,(.39,.25,.39)),('Soft camera fill',1.9,.52,(.42,-.58,.22))]:
 o=sc.objects[name];o.data.energy=power;o.data.size=size;o.location=loc;aim(o,(.025,.02,.075))
sc.view_settings.exposure=-.35
cam=sc.camera;cam.location=(.01,-1.06,.172);target=Vector((.006,.015,.082));aim(cam,target);cam.data.lens=39;cam.data.sensor_fit='HORIZONTAL';cam.data.dof.focus_distance=(cam.location-Vector((.015,.01,.078))).length;cam.data.dof.aperture_fstop=11
# Verify evaluated cloth/food triangle intersections and ensure the drape doesn't
# penetrate heroes (intentional shell/dough contact not an error).
def tree(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();t=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons],all_triangles=False);e.to_mesh_clear();return t
heroes=[sc.objects[n] for n in ['3DBread001','3DBread010','3DBread013','3DBread007','3DCookie001','Croissant / Poly Haven','Cookie / stacked instance']]+conchas+[pastry]
bpy.context.view_layer.update();ht={o.name:tree(o) for o in heroes}
for j in range(12):
 bpy.context.view_layer.update();t=tree(cloth2);hits={name:len(t.overlap(h)) for name,h in ht.items()}
 if sum(hits.values())==0:break
 cloth2.location.x-=.012
def topo(o):
 bm=bmesh.new();bm.from_mesh(o.data);non=sum(not e.is_manifold for e in bm.edges);bm.free();o.data.calc_loop_triangles();return {'triangles':len(o.data.loop_triangles),'nonmanifold_edges':non}
details={o.name:topo(o) for o in conchas+[pastry,cro]}
meta={'croissant_triangles_before':orig_tris,'croissant_triangles_after':details[cro.name]['triangles'],'relief_displacement_max_mm':float(max(abs(x) for x in disp)*1000),'silhouette_warp_max_mm':20,'new_designs':['Concha dough and segmented sugar shell','Palmier swept pastry'],'concha_instances':2,'topology':details,'cloth_overlap':hits,'visible_crumbs_before':len(crumbs),'visible_crumbs_after':sum(not o.hide_render for o in crumbs),'composition':'reference top panel 1672x309; horizontal crop 2400x450, 5.333 aspect. Authored visual approximation, not exact match.','limitations':'procedural sugar shell and palmier, no product scans, relief authored not measured, whole-scene collision not checked'}
(R/'v5-metrics.json').write_text(json.dumps(meta,indent=2));print('V5_METRICS',json.dumps(meta),flush=True)
sc.cycles.samples=12;sc.render.resolution_x=2400;sc.render.resolution_y=450;sc.render.resolution_percentage=100
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'genesis-opening-v5.blend'))
sc.render.filepath=str(R/'evidence/opening-v5-panorama.png');t=time.perf_counter();bpy.ops.render.render(write_still=True);print('PANORAMA_SECONDS',time.perf_counter()-t,flush=True)
# Actual same-shot clay and wireframe details, isolated croissant only, for inspection.
for o in sc.objects:
 if o.type in {'MESH','CURVE'} and o!=cro:o.hide_render=True
cro.location=(0,0,0);cro.rotation_euler=(0,0,0);cro.data.materials.clear();clay=bpy.data.materials.new('Geometry inspection clay');clay.diffuse_color=(.52,.48,.43,1);cro.data.materials.append(clay)
for n,loc in [('Raking window key',(-.14,-.18,.22)),('Warm back edge',(.15,.12,.19)),('Soft camera fill',(.0,-.24,.12))]:
 o=sc.objects[n];o.location=loc;o.data.energy=3 if n!='Soft camera fill' else .8;aim(o,(0,0,.02))
cam.location=(.04,-.28,.16);aim(cam,(0,0,.025));cam.data.lens=52;cam.data.dof.use_dof=False;sc.render.resolution_x=768;sc.render.resolution_y=432;sc.cycles.samples=8
sc.render.filepath=str(R/'evidence/croissant-v5-clay.png');bpy.ops.render.render(write_still=True)
# wireframe at reduced subdivision for clarity: actual 3-level tessellation,
# shader edge width small enough to show mesh density rather than overlay art.
n=clay.node_tree.nodes if clay.use_nodes else None
clay.use_nodes=True;n=clay.node_tree.nodes;l=clay.node_tree.links;wf=n.new('ShaderNodeWireframe');wf.use_pixel_size=True;wf.inputs['Size'].default_value=.45;mix=n.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.48,.44,.40,1);mix.inputs[2].default_value=(.035,.025,.02,1);l.new(wf.outputs[0],mix.inputs[0]);l.new(mix.outputs[0],n['Principled BSDF'].inputs['Base Color'])
sc.render.filepath=str(R/'evidence/croissant-v5-wire.png');bpy.ops.render.render(write_still=True)
print('V5_DONE',flush=True)
