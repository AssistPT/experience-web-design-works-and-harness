from pathlib import Path
import shutil
p=Path(__file__).parent; web=p/'web'
s=(web/'scene.js').read_text(encoding='utf-8')
old=p/'iteration-02';old.mkdir(exist_ok=True)
for f in ['scene.js','index.html']:shutil.copy2(web/f,old/f)
shutil.copytree(p/'renders',old/'renders',dirs_exist_ok=True)
for f in ['qa.json','motion-8s.mp4']:
 if (p/f).exists():shutil.copy2(p/f,old/f)
def sub(a,b):
 global s
 if a not in s:raise RuntimeError('missing '+a[:100])
 s=s.replace(a,b)
sub('const geos=[],nu=52,nv=28;','const geos=[],nu=depth>0?48:36,nv=depth>0?22:18;')
sub("let lowLeft=bank(-1,-5,1.8,.45),lowRight=bank(1,-7,2.9,.38);lowLeft.rotation.z=-.88;lowLeft.position.set(-5,-1.15,-2);lowRight.rotation.z=.85;lowRight.position.set(6,-1.25,-1.5);scene.add(lowLeft,lowRight);","let lowLeft=bank(-1,0,1.8,.54),lowRight=bank(1,0,2.9,.48);lowLeft.position.set(-.3,-.6,-8.2);lowRight.position.set(2.2,-.7,-8.8);scene.add(lowLeft,lowRight);")
sub("let lastFocus=-1;let focusTransition=0;","let lastFocus=-1;let branch=[0,0,0];")
sub("function draw(q,f=focus,sel=selected){","function draw(q,f=focus,sel=selected,manualBranch=null){")
sub("const opening=ss(.08,.50,q),far=ss(.60,.92,q),fr=ss(0,1,f);","const opening=ss(.08,.50,q),far=ss(.60,.92,q),fr=ss(0,1,f),weightsB=manualBranch||branch;")
sub("backLeft.position.x=-.4-1.2*far-(sel===1?2.4*fr:0);backRight.position.x=1.2+1.0*far+(sel===2?2.4*fr:0);","backLeft.position.x=-.4-1.2*far-2.4*weightsB[1];backRight.position.x=1.2+1.0*far+2.4*weightsB[2];")
sub("lowLeft.position.x=-5-2.8*opening;lowRight.position.x=6+2.8*opening;","let inner=ss(.53,.84,q);lowLeft.position.x=mix(-.3,-6.4,inner)-1.9*weightsB[1];lowRight.position.x=mix(2.2,7.4,inner)+1.9*weightsB[2];lowLeft.rotation.y=.78*inner;lowRight.rotation.y=-.72*inner;")
sub("let visibility=i===0||q>.67||sel>=0;","let visibility=true;")
sub("+(sel===i?.45*fr:0)","+.45*weightsB[i]")
sub("if(sel>=0&&heroes[sel]){let h=homes[sel];let dst=h.clone().add(V(sel===1?-1.8:1.4,2.7,sel===0?5.9:5.0));let tgt=h.clone().add(V(-1.15,.2,0));cp.lerp(dst,fr);ct.lerp(tgt,fr);}","let baseCP=cp.clone(),baseCT=ct.clone();for(let i=0;i<3;i++){if(!heroes[i]||weightsB[i]<.00001)continue;let h=homes[i];let dst=h.clone().add(V(i===1?-1.8:1.4,2.7,i===0?5.9:5.0)),tgt=h.clone().add(V(-1.15,.2,0));cp.addScaledVector(dst.sub(baseCP),weightsB[i]);ct.addScaledVector(tgt.sub(baseCT),weightsB[i]);}")
sub("let a0=1-ss(.16,.36,q),a1=ss(.18,.40,q)*(1-ss(.63,.82,q)),a2=ss(.66,.88,q);","let a0=1-ss(.15,.29,q),a1=ss(.31,.43,q)*(1-ss(.58,.69,q)),a2=ss(.71,.85,q);")
sub("weights[i])*35","weights[i])*44")
sub("if(reduced){p=scrollGoal;focus=1;draw(p)}","if(reduced){p=scrollGoal;focus=1;branch=branch.map((_,j)=>j===i?1:0);draw(p)}")
sub("if(reduced){p=scrollGoal;focus=focusGoal;draw(p)}","if(reduced){p=scrollGoal;focus=focusGoal;branch=branch.map((_,j)=>focusGoal&&selected===j?1:0);draw(p)}")
sub("focus=mix(focus,focusGoal,a);if(focusGoal===0","focus=mix(focus,focusGoal,a);branch=branch.map((v,j)=>mix(v,focusGoal&&selected===j?1:0,a));if(focusGoal===0")
sub("selected=s;draw(q,f,s)","selected=s;branch=branch.map((_,j)=>j===s?f:0);draw(q,f,s,branch)")
# Asynchronous secondary requests are intentionally deferred. Physical inner folds hide them after loading.
# Fix selection while previous async request is still pending by latest-wins token.
sub("async function choose(i){if(i<0||i>2)return false;await others();selected=i;","let chooseToken=0;async function choose(i){if(i<0||i>2)return false;const token=++chooseToken;await others();if(token!==chooseToken)return false;selected=i;")
(web/'scene.js').write_text(s,encoding='utf-8')
print('R05 iteration 03 complete')
