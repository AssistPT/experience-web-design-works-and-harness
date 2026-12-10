import bpy,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent
names=['Croissant / Poly Haven','Palmier / rolled laminated dough','3DCookie001','Cookie / stacked instance']
def stats(file):
 bpy.ops.wm.open_mainfile(filepath=str(R/file));s=bpy.context.scene;c=s.camera;deps=bpy.context.evaluated_depsgraph_get();T=np.array(c.calc_matrix_camera(deps,x=s.render.resolution_x,y=s.render.resolution_y)@c.matrix_world.inverted())
 coverage={}
 for name in names:
  o=s.objects[name];p=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',p);h=np.c_[p.reshape(-1,3),np.ones(len(p)//3)]@np.array(o.matrix_world).T@T.T;xy=h[:,:2]/np.maximum(h[:,3,None],1e-9);coverage[name]=float(((np.abs(xy)<=1)&(h[:,3,None]>0)).all(1).mean())
 def tree(o):
  e=o.evaluated_get(deps);m=e.to_mesh();t=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons],all_triangles=False);e.to_mesh_clear();return t
 t=tree(s.objects['Editorial cloth / visible folds']);heroes=[s.objects[n] for n in ['3DBread001','3DBread010','3DBread013','3DBread007','3DCookie001','Croissant / Poly Haven','Cookie / stacked instance']]+[o for o in s.objects if o.name.startswith(('Concha ','Palmier /'))]
 hits={o.name:len(t.overlap(tree(o))) for o in heroes}
 return {'coverage':coverage,'cloth_overlap':hits,'min_foreground_coverage':min(coverage.values())}
d={'initial':stats('genesis-opening-v5.blend'),'refined':stats('genesis-opening-v5-refined.blend'),'method':'exact camera projection for all base-mesh vertices of four foreground objects; evaluated cloth BVH intersection against 11 food components; not rendered visibility or all-scene collision'}
(R/'v5-validation.json').write_text(json.dumps(d,indent=2));print(json.dumps(d),flush=True)
