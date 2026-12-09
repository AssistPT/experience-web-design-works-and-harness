import bpy,numpy as np,json,math,zlib,time
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent;A=R/'preview'/'public'/'assets'
B=R.parent/'17-Kinetic-Vault'
bpy.ops.wm.open_mainfile(filepath=str(B/'vault-master.blend'))
sc=bpy.context.scene;bread=sc.objects['Bread 007 / source scan'];cut=sc.objects['Erosion volume / animated solid tool']
# Original mesh is in Blender world space (unmodified original topology).
verts=np.array([tuple(bread.matrix_world@v.co) for v in bread.data.vertices])
faces=[tuple(p.vertices) for p in bread.data.polygons]
tree=BVHTree.FromPolygons([Vector(v) for v in verts],faces,all_triangles=False)
lo=verts.min(0)-.03;hi=verts.max(0)+.03
# Uniform grid occupancy from paired surface ray crossings. 128 x 96 x 80.
# Record ray parity defects rather than silently pretending exact solid geometry.
nx,ny,nz=128,96,80
xs=np.linspace(lo[0],hi[0],nx);ys=np.linspace(lo[1],hi[1],ny);zs=np.linspace(lo[2],hi[2],nz)
occ=np.zeros((nz,ny,nx),np.uint8);odd=0;nonempty=0
for k,z in enumerate(zs):
 for j,y in enumerate(ys):
  x=float(lo[0]-.1);hits=[]
  for _ in range(100):
   h=tree.ray_cast(Vector((x,float(y),float(z))),Vector((1,0,0)),float(hi[0]+.1-x))
   if h[0] is None:break
   hits.append(h[0].x);x=h[0].x+1e-5
   if x>hi[0]:break
  if len(hits)%2:odd+=1
  if hits:nonempty+=1
  for a,b in zip(hits[::2],hits[1::2]):occ[k,j,(xs>=a)&(xs<=b)]=255
(A/'occupancy.z').write_bytes(zlib.compress(occ.tobytes(),9))
# Exact authored front grid, preserved from Blender cutter vertices.
grid=np.array([tuple(v.co) for v in cut.data.vertices]);front=grid[grid[:,0]>-3.0];ys2=np.unique(front[:,1]);zs2=np.unique(front[:,2])
assert len(ys2)*len(zs2)==len(front),(len(front),len(ys2),len(zs2))
front=front[np.lexsort((front[:,1],front[:,2]))];field=front[:,0].reshape(len(zs2),len(ys2))
fmin=float(field.min());fmax=float(field.max());enc=np.rint((field-fmin)/(fmax-fmin)*65535).astype(np.uint16)
# PNG-free two-channel byte encoding for WebGL linear interpolation.
rg=np.stack([enc>>8,enc&255],axis=-1).astype(np.uint8);(A/'front.u8').write_bytes(rg.tobytes())
ad=cut.animation_data;bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot);fc=next(f for f in bag.fcurves if f.data_path=='location' and f.array_index==0)
offsets=[fc.evaluate(f) for f in range(1,122)]
# Compare estimated volume with exact Blender Boolean on matched frames.
from mathutils import Vector
import bmesh
vol=[]
for f in [1,21,31,41,51,61,71,81]:
 sc.frame_set(f);bpy.context.view_layer.update();ev=bread.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();bm=bmesh.new();bm.from_mesh(me);exact=abs(bm.calc_volume()) if len(bm.faces) else 0;bm.free();ev.to_mesh_clear()
 # use bilinear field interpolation at each row of occupancy grid
 tmp=np.array([np.interp(ys,ys2,row) for row in field])
 fronts=np.array([np.interp(zs,zs2,tmp[:,j]) for j in range(ny)]).T+offsets[f-1]
 approx=float(((occ>0)&(xs[None,None,:]<=fronts[:,:,None])).sum()*np.prod((hi-lo)/[nx-1,ny-1,nz-1]))
 vol.append({'frame':f,'exact':exact,'estimated':approx})
meta={'dims':[nx,ny,nz],'lo':lo.tolist(),'hi':hi.tolist(),'frontDims':[len(ys2),len(zs2)],'frontLo':[float(ys2[0]),float(zs2[0])],'frontHi':[float(ys2[-1]),float(zs2[-1])],'frontMin':fmin,'frontMax':fmax,'offsets':offsets,'odd_rows':odd,'nonempty_rows':nonempty,'volume_comparison':vol,'scope':'sampled occupancy and continuous visual clipping/cap; not exact boolean topology at runtime'}
(A/'erosion.json').write_text(json.dumps(meta));(R/'erosion-metrics.json').write_text(json.dumps(meta,indent=2))
# Cache-based 3D density for micropolvo; no change to original particle motion.
C=np.load(R.parent/'15-Matter-Receiver'/'receiver-cache.npz');P=C['positions'][:,:10000];V=C['visibility'][:,:10000]
# use Three world coords to keep sampling simple
P=P[:,:,[0,2,1]].copy();P[:,:,2]*=-1
vmin=P.min((0,1))-.20;vmax=P.max((0,1))+.20
dx,dy,dz=80,44,36;dims=np.array([dx,dy,dz]);dens=[]
for points,weights in zip(P,V):
 a=(points-vmin)/(vmax-vmin)*(dims-1);i=np.floor(a).astype(int);r=a-i
 d=np.zeros((dz,dy,dx),np.float32)
 for zz in [0,1]:
  for yy in [0,1]:
   for xx in [0,1]:
    ij=i+[xx,yy,zz];ijk=np.clip(ij,0,dims-1)
    w=weights*(r[:,0] if xx else 1-r[:,0])*(r[:,1] if yy else 1-r[:,1])*(r[:,2] if zz else 1-r[:,2])
    np.add.at(d,(ijk[:,2],ijk[:,1],ijk[:,0]),w)
 # separable smoothing, two passes, no wrap at bounds
 for _ in range(2):
  for axis in range(3):
   pad=[(0,0)]*3;pad[axis]=(1,1);p=np.pad(d,pad)
   sl=[slice(None)]*3;sl[axis]=slice(0,-2);a=p[tuple(sl)];sl[axis]=slice(1,-1);b=p[tuple(sl)];sl[axis]=slice(2,None);c=p[tuple(sl)]
   d=(a+2*b+c)*.25
 dens.append(d)
D=np.array(dens);scale=float(np.quantile(D[D>0],.995));Q=np.rint(np.clip(D/scale,0,1)*255).astype(np.uint8)
(A/'density.z').write_bytes(zlib.compress(Q.tobytes(),9))
vm={'dims':[dx,dy,dz],'lo':vmin.tolist(),'hi':vmax.tolist(),'states':len(Q),'densityScale':scale,'nonzero_cells':[int(np.count_nonzero(q)) for q in Q],'source_points':10000,'method':'trilinear splat actual cached centers, visibility weighted, separable smoothing; compressed byte density'}
(A/'volume.json').write_text(json.dumps(vm));(R/'density-metrics.json').write_text(json.dumps(vm,indent=2))
print('FIELD_READY',json.dumps({'odd_rows':odd,'nonempty_rows':nonempty,'volume':vol,'density_bytes':(A/'density.z').stat().st_size,'occupancy_bytes':(A/'occupancy.z').stat().st_size}),flush=True)
