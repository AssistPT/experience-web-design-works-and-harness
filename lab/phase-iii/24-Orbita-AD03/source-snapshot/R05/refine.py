from pathlib import Path
p=Path(__file__).parent
web=p/'web'
s=(web/'scene.js').read_text(encoding='utf-8')
h=(web/'index.html').read_text(encoding='utf-8')
old=p/'iteration-01'
old.mkdir(exist_ok=True)
import shutil
for f in ['scene.js','index.html']:shutil.copy2(web/f,old/f)
shutil.copytree(p/'renders',old/'renders',dirs_exist_ok=True)
if (p/'qa.json').exists():shutil.copy2(p/'qa.json',old/'qa.json')
def sub(a,b):
 global s
 if a not in s:raise RuntimeError(a[:100])
 s=s.replace(a,b)
sub('renderer.toneMappingExposure=1.12','renderer.toneMappingExposure=.96')
sub("scene.environmentIntensity=.18","scene.environmentIntensity=.10")
sub("scene.fog=new T.FogExp2('#25150e',.022)","scene.fog=new T.FogExp2('#21120b',.028)")
sub("V(-5,9,7),V(1,0,-4),.82,true","V(-4,7,4),V(1,0,-4),.72,true")
sub("V(4,7,-12),V(0,1,-4),.90","V(5,5,-10),V(1,0,-4),.72")
sub("V(6,3,6),V(1,0,-4),.9","V(6,2,5),V(1,0,-4),.78")
sub("color:0x302015,roughness:.94","color:0x3a2414,roughness:.88")
sub("let shading=.85+.13*Math.sin(u*19+v*7+k)+.07*Math.sin(u*63+v*42)","let shading=.74+.20*Math.sin(u*19+v*7+k)+.10*Math.sin(u*63+v*42)")
sub("const backLeft=bank(-1,-11.0,1.3,.88),backRight=bank(1,-14.0,2.1,.86);backLeft.position.x=-3.5;backLeft.rotation.y=.52;backRight.position.x=5;backRight.rotation.y=-.40;scene.add(backLeft,backRight);","const backLeft=bank(-1,-16.0,1.3,1.15),backRight=bank(1,-16.0,2.1,1.12);backLeft.position.x=-.4;backLeft.rotation.y=.08;backRight.position.x=1.2;backRight.rotation.y=-.08;scene.add(backLeft,backRight);const farWall=bank(1,-22,1.5,1.48);farWall.position.x=-5;farWall.rotation.y=-.22;scene.add(farWall);const rearGlow=spot('#ffc47b',1450,V(-1,4,-14),V(0,2,-18),.85);")
sub("V(-4,-.8,-10.8),V(5.2,-1.0,-12.6)","V(-2.5,-.8,-10.8),V(5.1,-1.0,-11.7)")
sub("g.addColorStop(0,'rgba(17,7,3,.65)');g.addColorStop(.55,'rgba(17,7,3,.28)')","g.addColorStop(0,'rgba(10,4,1,.92)');g.addColorStop(.55,'rgba(10,4,1,.43)')")
sub("sizes[i]*1.15,sizes[i]*.74","sizes[i]*1.13,sizes[i]*.86")
sub("sh.position.set(homes[i].x,-1.578,homes[i].z)","sh.position.set(homes[i].x,-1.58,homes[i].z)")
sub("V(2.0,3.4,1.0),V(-.9,5.7,3.5)","V(2.0,3.7,2.1),V(-.35,5.2,7.4)")
sub("V(1.0,.0,-7.6),V(.4,.0,-9.2)","V(1.5,.20,-7.6),V(.7,.3,-8.7)")
sub("backLeft.position.x=-3.5-2.3*far-(sel===1?2.8*fr:0);backRight.position.x=5+2.0*far+(sel===2?2.8*fr:0);","backLeft.position.x=-.4-1.2*far-(sel===1?2.4*fr:0);backRight.position.x=1.2+1.0*far+(sel===2?2.4*fr:0);backLeft.rotation.y=.08+.18*far;backRight.rotation.y=-.08-.18*far;")
sub("left.position.set(mix(1.0,-7.1,opening),0,mix(0,-.7,opening));right.position.set(mix(-.8,7.1,opening),0,mix(.20,-.5,opening));","left.position.set(mix(1.0,-6.1,opening),0,mix(0,-2.5,opening));right.position.set(mix(-.8,6.4,opening),0,mix(.20,-2.0,opening));")
sub("key.intensity=mix(850,1700,opening);rim.intensity=mix(900,2100,opening);glow.intensity=mix(32,8,opening);","key.intensity=mix(850,1350,opening);rim.intensity=mix(700,1450,opening);glow.intensity=mix(26,4,opening);rearGlow.intensity=mix(220,1450,opening);")
sub("let visibility=i===0||q>.46||sel>=0","let visibility=i===0||q>.67||sel>=0")
# keep all actual UI states, replace abrupt focus transition if selection changes
sub("let lastFocus=-1;","let lastFocus=-1;let focusTransition=0;")
# Use article visibility and less crowded collection typography; no overlay on products.
h=h.replace(".chapter3 h2{font-size:clamp(38px,5.9vw,90px)}",".chapter3 h2{font-size:clamp(38px,5.2vw,79px)}")
h=h.replace("#copy{position:fixed;left:5vw;top:26vh","#copy{position:fixed;left:5vw;top:24vh")
(web/'scene.js').write_text(s,encoding='utf-8')
(web/'index.html').write_text(h,encoding='utf-8')
print('R05 revision 2; previous visual and sources preserved')
