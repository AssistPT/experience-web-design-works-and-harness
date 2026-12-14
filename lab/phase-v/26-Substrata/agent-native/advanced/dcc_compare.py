# Inspect the actual pinned upstream source generator without installing or executing generated bpy.
import ast, hashlib, json, pathlib, subprocess, sys, time
root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
pin="34f519533bc175d2fe287ab8316b0dd99bb9cc43"
actual=subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()
if actual!=pin: raise RuntimeError("upstream revision mismatch")
if subprocess.check_output(["git","-C",str(root),"status","--porcelain"],text=True).strip(): raise RuntimeError("upstream worktree modified")
source=root/"blender"/"agent-harness"; sys.path.insert(0,str(source))
from cli_anything.blender.core.scene import create_scene
from cli_anything.blender.core.objects import add_object
from cli_anything.blender.core.materials import create_material, assign_material
from cli_anything.blender.utils.bpy_gen import generate_full_script
from cli_anything.blender.core.lighting import add_camera, add_light
t=time.perf_counter()
p=create_scene(name="ANI fixture",resolution_x=320,resolution_y=240,engine="CYCLES",samples=8)
add_object(p,mesh_type="cube",name="Fixture")
create_material(p,name="Copper",color=[0.36,0.17,0.07,1],metallic=0.65,roughness=0.38)
assign_material(p,0,0)
add_camera(p,name="FixtureCamera",location=[4,-6,3],rotation=[67.4,0,33.7],focal_length=50,set_active=True)
add_light(p,light_type="POINT",name="Key",location=[2,-3,5],color=[1,0.82,0.65],power=1000)
code=generate_full_script(p,str(out/"fixture.png"))
ast.parse(code)
(out/"upstream.py").write_text(code,encoding="utf-8")
report={"upstream":actual,"elapsed_ms":(time.perf_counter()-t)*1000,"script_sha256":hashlib.sha256(code.encode()).hexdigest(),"lines":len(code.splitlines()),"ast_valid":True,"backend_executed":False,"comparison_scope":"CLI-Anything JSON scene to bpy source. Native master path retains .blend directly. Not equal task or measured render comparison."}
(out/"generator.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
