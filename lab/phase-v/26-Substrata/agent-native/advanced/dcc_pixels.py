import bpy, sys, json, math, pathlib
args=sys.argv[sys.argv.index("--")+1:]
files=[pathlib.Path(p) for p in args[:-1]]; out=pathlib.Path(args[-1])
data=[]
for f in files:
    im=bpy.data.images.load(str(f),check_existing=False)
    assert tuple(im.size)==(320,240), f"bad dimensions {f}"
    px=list(im.pixels[:]); rgb=[x for i,x in enumerate(px) if i%4!=3]
    assert max(rgb)-min(rgb)>.05, f"blank image {f}"
    data.append((f.name,px))
def compare(a,b):
    assert len(a)==len(b)
    diff=[(x-y)**2 for i,(x,y) in enumerate(zip(a,b)) if i%4!=3]
    return {"rmse":math.sqrt(sum(diff)/len(diff)),"max_abs":math.sqrt(max(diff))}
pairs={"native_repeat":compare(data[0][1],data[1][1]),"upstream_repeat":compare(data[2][1],data[3][1]),"native_vs_upstream":compare(data[0][1],data[2][1])}
with out.open("x",encoding="utf-8") as f:json.dump({"size":[320,240],"pairs":pairs,"scope":"Blender loaded PNG RGB pixels; no artist rating"},f,indent=2)
# A numerical difference is a valid experimental result, not a fabricated failure or equality.
