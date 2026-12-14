import hashlib, json, os, pathlib, statistics, subprocess, sys, time
base=pathlib.Path(__file__).resolve().parent
blender=pathlib.Path(sys.argv[1]).resolve(); upstream=pathlib.Path(sys.argv[2]).resolve(); out=pathlib.Path(sys.argv[3]).resolve()
out.mkdir()
subprocess.run([sys.executable,str(base/"dcc_compare.py"),str(upstream),str(out)],check=True)
def invoke(script,args,label):
    log=out/(label+".log"); t=time.perf_counter()
    with log.open("x",encoding="utf-8") as f:
        result=subprocess.run([str(blender),"--background","--factory-startup","--disable-autoexec","--python-exit-code","31","--threads","2","--python",str(script),*args],cwd=out,stdout=f,stderr=subprocess.STDOUT,timeout=180)
    if result.returncode: raise RuntimeError(f"{label} failed, inspect {log}")
    return (time.perf_counter()-t)*1000
def check_png(p):
    b=p.read_bytes(); assert b[:8]==b"\x89PNG\r\n\x1a\n" and int.from_bytes(b[16:20],"big")==320 and int.from_bytes(b[20:24],"big")==240 and len(b)>1000
    return {"file":p.name,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
times={"native":[],"upstream":[]}; files={"native":[],"upstream":[]}
for i in range(2):
    for method in (("native","upstream") if i==0 else ("upstream","native")):
        target=out/f"{method}-{i}.png"
        if method=="native":
            ms=invoke(base/"dcc_fixture_native.py",["--",str(target)],f"{method}-{i}")
        else:
            ms=invoke(out/"upstream.py",[],f"{method}-{i}")
            (out/"fixture.png").rename(target)
        files[method].append(check_png(target)); times[method].append(ms)
invoke(base/"dcc_pixels.py",["--",*[str(out/f"{m}-{i}.png") for m in ("native","upstream") for i in range(2)],str(out/"pixels.json")],"pixel-check")
report={"backend":subprocess.check_output([str(blender),"--version"],text=True).splitlines()[0],"runs_ms":times,"median_ms":{k:statistics.median(v) for k,v in times.items()},"images":files,"pixels":json.loads((out/"pixels.json").read_text()),"scope":"same bounded cube, PBR material, camera, point light, Cycles 8 samples, 320x240, native bpy vs pinned upstream generated bpy; two process runs each, includes startup/render/write; no tokens or artistic score"}
(out/"benchmark.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print("ANI02_BENCHMARK",json.dumps(report))
