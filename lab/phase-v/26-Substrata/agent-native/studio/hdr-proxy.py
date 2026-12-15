import bpy,sys,pathlib,json
src=pathlib.Path(sys.argv[sys.argv.index("--")+1]);out=pathlib.Path(sys.argv[sys.argv.index("--")+2])
im=bpy.data.images.load(str(src));size=list(im.size);im.scale(1024,512);im.file_format="HDR";im.filepath_raw=str(out);im.save()
assert out.stat().st_size>10000
print(json.dumps({"input":size,"output":[1024,512],"bytes":out.stat().st_size}))

