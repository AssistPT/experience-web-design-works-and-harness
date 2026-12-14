import hashlib,json,pathlib,zipfile
here=pathlib.Path(__file__).resolve().parent
archive=here/"evidence"/"ani02-native.zip"
root=here.parent.parent
digest=lambda b:hashlib.sha256(b).hexdigest()
assert digest(archive.read_bytes())=="0142294fde1818ac177c28a74286a0feccb4ebc930696029313da39698b5ff97"
count=0
with zipfile.ZipFile(archive) as z:
    for asset in ("turbine","growth","strata"):
        m=json.loads(z.read(asset+"/manifest.json"))
        assert m["status"]=="pass" and m["sourceSha256"]==digest((root/"assets"/(asset+".blend")).read_bytes())
        for a in m["artifacts"]:
            b=z.read(asset+"/"+a["path"])
            assert len(b)==a["bytes"] and digest(b)==a["sha256"]
            if a["path"]=="export.glb": assert digest(b)==digest((root/"assets"/(asset+".glb")).read_bytes())
            count+=1
    b=json.loads(z.read("comparison/benchmark.json"))
    for a in [*b["images"]["native"],*b["images"]["upstream"]]:
        data=z.read("comparison/"+a["file"])
        assert len(data)==a["bytes"] and digest(data)==a["sha256"];count+=1
    assert all(x["rmse"]==0 and x["max_abs"]==0 for x in b["pixels"]["pairs"].values())
print(json.dumps({"pass":True,"files":count,"canonical_glb_exports_identical":3,"scope":"archived CI evidence integrity, not replay"}))

