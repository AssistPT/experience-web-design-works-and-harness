"""Bounded CC0 asset acquisition. No executable files extracted."""
import argparse, hashlib, json, pathlib, re, urllib.request, zipfile, shutil
p=argparse.ArgumentParser();p.add_argument("--library",type=pathlib.Path,required=True);p.add_argument("--asset",choices=["Metal013","Concrete036"],required=True);a=p.parse_args()
dest=a.library/a.asset;dest.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.file_digest(p.open("rb"),"sha256").hexdigest()
api=f"https://ambientcg.com/api/v2/full_json?id={a.asset}&include=downloadData"
with urllib.request.urlopen(api,timeout=30) as r:meta=json.load(r)
items=meta["foundAssets"];assert len(items)==1 and items[0]["assetId"]==a.asset
downloads=items[0]["downloadFolders"]["default"]["downloadFiletypeCategories"]["zip"]["downloads"]
record=next(x for x in downloads if x["attribute"]=="1K-JPG")
assert 0<record["size"]<30_000_000 and record["downloadLink"].startswith("https://ambientcg.com/")
archive=dest/record["fileName"]
if not archive.exists():
    tmp=archive.with_suffix(".partial")
    with urllib.request.urlopen(record["downloadLink"],timeout=90) as r,tmp.open("wb") as f:
        total=0
        while b:=r.read(65536):
            total+=len(b);assert total<=record["size"];f.write(b)
    assert total==record["size"];tmp.rename(archive)
assert archive.stat().st_size==record["size"]
maps={}
with zipfile.ZipFile(archive) as z:
    for i in z.infolist():
        name=pathlib.PurePosixPath(i.filename).name
        m=re.fullmatch(re.escape(a.asset)+r"_1K-JPG_(Color|Roughness|Metalness|NormalGL|NormalDX|Displacement|AmbientOcclusion)\.jpg",name,re.I)
        if not m:continue
        assert i.file_size<12_000_000
        b=z.read(i);assert b[:2]==b"\xff\xd8"
        f=dest/name
        if f.exists():assert f.read_bytes()==b
        else:f.write_bytes(b)
        maps[m.group(1)]={"file":name,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
assert {"Color","Roughness","NormalGL"}<=set(maps),str(maps)
doc={"schema":1,"id":a.asset,"provider":"ambientCG","license":"CC0-1.0","licenseUrl":"https://docs.ambientcg.com/license/","source":items[0]["shortLink"],"download":record["downloadLink"],"archiveSha256":sha(archive),"archiveBytes":archive.stat().st_size,"maps":maps,"tags":items[0]["tags"]}
(dest/"asset.json").write_text(json.dumps(doc,indent=2)+"\n",encoding="utf-8")
print(json.dumps(doc))

