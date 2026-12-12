from pathlib import Path
import shutil
p=Path(__file__).parent
old=p/'gesture-iteration-01';old.mkdir(exist_ok=True)
for n in ['encounter.html','encounter.js']:shutil.copy2(p/n,old/n)
shutil.copytree(p/'gesture-evidence',old/'evidence',dirs_exist_ok=True)
f=p/'encounter.js';s=f.read_text(encoding='utf-8')
def sub(a,b):
 global s
 if a not in s:raise RuntimeError('missing '+a[:100])
 s=s.replace(a,b)
# Keep the first user scroll: initial layout is not a resize restoration.
sub("function resize(){resizeUntil=performance.now()+300;","function resize(){resizeUntil=ready?performance.now()+300:0;")
sub("let pointer=[0,0],pointerGoal=[0,0],drag=false;","let pointer=[0,0],pointerGoal=[0,0],drag=false,swapFrom=-1,swap=1;")
sub("let from=chapter===2&&q>.92?1:0;let progress=q;","let from=swapFrom>=0?swapFrom:0;let progress=swapFrom>=0?swap:q;")
sub("float radius=mix(-.13,2.6,e);","float farthest=length(vec2(max(center.x,1.-center.x)*res.x/res.y,max(center.y,1.-center.y)*1.42))+.14;float radius=mix(-.13,farthest,e);")
sub("float progress=smoothstep(.07,.78,q);float e=progress*progress*(3.-2.*progress);","float e=smoothstep(.08,.84,q);")
sub("p=lerp(p,goal,k);pointer=","p=lerp(p,goal,k);if(swapFrom>=0){swap=lerp(swap,1,k);if(swap>.9998){swap=1;swapFrom=-1}}pointer=")
sub("if(Math.abs(p-goal)>.0002||pointer.some","if(swapFrom>=0||Math.abs(p-goal)>.0002||pointer.some")
sub("function choose(i){selected=i;goal=Math.min(goal,.22);p=Math.min(p,.22);setGoal(.83)}","function choose(i){if(i===selected&&p>.8)return;if(p>.76){swapFrom=[2,3,4][selected];swap=0;}else{swapFrom=-1;swap=1;}selected=i;setGoal(.86)}")
sub("if(manual||performance.now()<resizeUntil)return;goal=cl(scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight));schedule()","if(manual||performance.now()<resizeUntil)return;goal=cl(scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight));if(performance.now()>internalUntil&&goal<.73){swapFrom=-1;swap=1}schedule()")
sub("draw:(q,s=0)=>{selected=s;goal=q;draw(q)}","draw:(q,s=0)=>{selected=s;goal=q;swapFrom=-1;swap=1;draw(q)}")
# Clarify what the effect is, not a claimed physical 3D environment.
f.write_text(s,encoding='utf-8')
print('Gesture 02: calibrated occlusion radius, first scroll, branch switching.')
