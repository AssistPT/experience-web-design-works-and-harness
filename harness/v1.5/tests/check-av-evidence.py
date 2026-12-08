import json,re
from pathlib import Path
root=Path(__file__).resolve().parent.parent
def normalize(s):return re.sub(r"[^\w\s]","",s.lower()).split()
expected={"english-base":"The first scene introduces the product. The second scene changes the composition. The final scene reveals the brand.","spanish-small":"La primera escena presenta el producto. La segunda escena cambia la composición. La escena final revela la marca."}
results=[]
for name in [*expected,"visual-only"]:
 p=root/"evidence"/name
 r=json.loads((p/"evidence.json").read_text(encoding="utf-8"))
 tests={"three_scenes":len(r["scenes"])==3,"cuts":all(abs(s["start"]-i*4)<.1 for i,s in enumerate(r["scenes"])),"bounded_frames":0<len(r["frames"])<=r["sampling"]["max_frames"],"frames_exist":all((p/f["file"]).is_file() for f in r["frames"]),"review_exists":(p/"review.html").is_file() and (p/"transcript.vtt").is_file(),"alignment_indexes_valid":all(0<=i<len(r["segments"]) for f in r["frames"] for i in f["speech"])}
 if name in expected:tests["known_words_exact"]=normalize(" ".join(s["text"] for s in r["segments"]))==normalize(expected[name]);tests["speech_linked"]=any(f["speech"] for f in r["frames"]);tests["transcribed"]=r["audio_status"]=="transcribed"
 else:tests["skipped_audio"]=r["audio_status"]=="skipped" and not r["segments"]
 results.append({"fixture":name,"tests":tests,"elapsed_seconds":r["elapsed_seconds"],"frames":len(r["frames"])})
(root/"evidence"/"av-test-results.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
print(json.dumps(results,indent=2));assert all(all(r["tests"].values()) for r in results)
