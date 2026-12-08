"""Local audiovisual evidence pipeline. No upload, no automatic aesthetic judgment."""
import argparse, hashlib, json, math, subprocess, html, time
from pathlib import Path
import cv2, numpy as np
from scenedetect import detect, ContentDetector
from faster_whisper import WhisperModel

ap=argparse.ArgumentParser()
ap.add_argument("video",type=Path)
ap.add_argument("--out",type=Path,required=True)
ap.add_argument("--source",required=True,help="Original URL or local provenance")
ap.add_argument("--rights",required=True,help="Permission / permitted use")
ap.add_argument("--interval",type=float,default=3)
ap.add_argument("--max-frames",type=int,default=120)
ap.add_argument("--model",choices=["tiny","base","small"],default="base")
ap.add_argument("--language",default=None)
ap.add_argument("--no-audio",action="store_true")
a=ap.parse_args()
if not a.video.is_file() or a.interval<=0 or not 6<=a.max_frames<=600: ap.error("valid input, positive interval, 6–600 frames required")
tools=Path.home()/"Documents"/"Creative-Audiovisual-Tools"
out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);(out/"frames").mkdir()
started=time.monotonic()
def run(args):return subprocess.check_output([str(x) for x in args],stderr=subprocess.STDOUT)
def save(name,obj): (out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
meta=json.loads(run([tools/"bin"/"ffprobe.exe","-v","error","-show_format","-show_streams","-of","json",a.video]))
duration=float(meta["format"]["duration"])
if not math.isfinite(duration) or duration<=0:raise ValueError("Invalid duration")
video=next(s for s in meta["streams"] if s["codec_type"]=="video")
audio=any(s["codec_type"]=="audio" for s in meta["streams"])
cuts=detect(str(a.video),ContentDetector(threshold=27),start_in_scene=True)
scenes=[{"start":x.seconds,"end":y.seconds} for x,y in cuts] or [{"start":0,"end":duration}]
# Reserve half the budget for temporal coverage; remaining slots for cut neighborhoods.
step=max(a.interval,duration/max(1,a.max_frames//2))
times={round(min(duration-.04,i*step),3) for i in range(math.ceil(duration/step))}
times={max(0,t) for t in times}; times.add(max(0,round(duration-.12,3)))
extra=set()
for s in scenes:
    x,y=s["start"],s["end"]
    extra.update(round(max(0,min(duration-.04,t)),3) for t in (x+.08,(x+y)/2,y-.12))
remaining=sorted(extra-times)
n=max(0,a.max_frames-len(times))
if n and remaining:
    times.update(remaining[min(len(remaining)-1,int(i*len(remaining)/min(n,len(remaining))))] for i in range(min(n,len(remaining))))
times=sorted(times)
cap=cv2.VideoCapture(str(a.video));frames=[];prev=None;prev_t=None
for t in times:
    cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,im=cap.read()
    if not ok:continue
    h,w=im.shape[:2];scale=min(1,960/w);im=cv2.resize(im,(round(w*scale),round(h*scale)),interpolation=cv2.INTER_AREA)
    name=f"frames/{len(frames):04d}_{t:010.3f}.jpg"
    # imencode + write avoids Windows Unicode filename issues.
    ok,buf=cv2.imencode(".jpg",im,[cv2.IMWRITE_JPEG_QUALITY,88])
    if not ok:continue
    (out/name).write_bytes(buf.tobytes())
    gray=cv2.resize(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(320,180))
    motion=None
    if prev is not None:
        # Difference between samples, not true camera velocity or optical flow.
        motion=round(float(cv2.absdiff(prev,gray).mean())/255,4)
    frames.append({"time":t,"file":name,"sample_delta":motion,"previous_time":prev_t})
    prev=gray;prev_t=t
cap.release()
segments=[];language=None;status="skipped" if a.no_audio else "no audio" if not audio else "pending"
if audio and not a.no_audio:
    m=WhisperModel(a.model,device="cpu",compute_type="int8",cpu_threads=4,download_root=str(tools/"models"))
    pcm=run([tools/"bin"/"ffmpeg.exe","-v","error","-i",a.video,"-vn","-ac","1","-ar","16000","-f","f32le","-"])
    waveform=np.frombuffer(pcm,dtype=np.float32).copy()
    ss,info=m.transcribe(waveform,language=a.language,beam_size=3,vad_filter=True,word_timestamps=True)
    language=info.language
    for s in ss:
        segments.append({"start":s.start,"end":s.end,"text":s.text.strip(),"avg_logprob":s.avg_logprob,"words":[{"start":w.start,"end":w.end,"text":w.word,"probability":w.probability} for w in (s.words or [])]})
    status="transcribed" if segments else "no speech detected"
for f in frames:
    t=f["time"];f["speech"]=[i for i,s in enumerate(segments) if s["start"]-.3<=t<=s["end"]+.3]
    f["scene"]=next((i for i,s in enumerate(scenes) if s["start"]<=t<s["end"]),None)
with a.video.open("rb") as fp: digest=hashlib.file_digest(fp,"sha256").hexdigest()
report={"source":a.source,"rights":a.rights,"input":a.video.name,"sha256":digest,"duration":duration,"video":{"width":video.get("width"),"height":video.get("height"),"fps":video.get("avg_frame_rate")},"audio_status":status,"language":language,"transcription_model":a.model if status=="transcribed" else None,"scenes":scenes,"frames":frames,"segments":segments,"sampling":{"interval_requested":a.interval,"effective_interval":step,"max_frames":a.max_frames},"limitations":["Frame timestamps are requested sampling positions, not verified exact presentation timestamps.","ContentDetector can miss slow transitions and misidentify flashes.","Sample difference is not camera speed or easing.","Transcript may contain errors; non-speech audio is not semantically interpreted.","No automatic art-direction inference or exact implementation reconstruction."],"elapsed_seconds":round(time.monotonic()-started,2)}
save("evidence.json",report)
def stamp(t):
    ms=round(t*1000);return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d}.{ms%1000:03d}"
(out/"transcript.vtt").write_text("WEBVTT\n\n"+"\n\n".join(f"{stamp(s['start'])} --> {stamp(s['end'])}\n{s['text']}" for s in segments),encoding="utf-8")
esc=html.escape
cards="".join(f'<article><img loading="lazy" src="{f["file"]}"><b>{stamp(f["time"])}</b><small>Escena {f["scene"] if f["scene"] is not None else "?"}</small><p>{esc(" ".join(segments[i]["text"] for i in f["speech"]))}</p></article>' for f in frames)
trans="".join(f'<p><b>{stamp(s["start"])}–{stamp(s["end"])}</b> {esc(s["text"])}</p>' for s in segments)
(out/"review.html").write_text(f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Revisión audiovisual</title><style>body{{font:15px/1.5 system-ui;background:#f3f0e9;color:#29251f;margin:0;padding:4vw}}main{{max-width:1400px;margin:auto}}section{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:16px}}article{{background:white;padding:12px}}img{{width:100%;display:block}}b,small{{display:block}}p{{max-width:90ch}}</style><main><h1>Revisión audiovisual</h1><p>{esc(a.source)} · {duration:.1f}s · {len(scenes)} escenas detectadas · {len(frames)} muestras · {esc(status)}</p><p>Evidencia automática; interpretación artística pendiente. Los tiempos de imagen son solicitados, no PTS verificados.</p><h2>Fotogramas sincronizados</h2><section>{cards}</section><h2>Transcripción</h2>{trans}<p><a href="evidence.json">Datos y limitaciones</a> · <a href="transcript.vtt">Subtítulos</a></p></main></html>''',encoding="utf-8")
print(json.dumps({"out":str(out),"frames":len(frames),"scenes":len(scenes),"segments":len(segments),"language":language,"elapsed":report["elapsed_seconds"]},ensure_ascii=False))
