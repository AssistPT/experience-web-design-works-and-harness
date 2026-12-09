import fs from 'node:fs';let s=fs.readFileSync('preview/main.js','utf8');function rep(a,b){if(!s.includes(a))throw Error('missing '+a.slice(0,120));s=s.replace(a,b)}
// Preserve authored timeline, geometry and original color pipeline. Load baked
// maps and surface textures before creating materials; no runtime light baking.
rep('const staged=[];','const staged=[];');
const load=String.raw`
async function unpack(name){const resp=await fetchOk(name);return new Uint8Array(await new Response(resp.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer())}
function rgbTex(data,w,h,repeat=false){const rgba=new Uint8Array(w*h*4);for(let i=0;i<w*h;i++){rgba.set(data.subarray(i*3,i*3+3),i*4);rgba[i*4+3]=255}const t=new THREE.DataTexture(rgba,w,h);t.minFilter=repeat?THREE.LinearMipmapLinearFilter:THREE.LinearFilter;t.magFilter=THREE.LinearFilter;t.wrapS=t.wrapT=repeat?THREE.RepeatWrapping:THREE.ClampToEdgeWrapping;t.generateMipmaps=repeat;t.needsUpdate=true;return t}
const pbr={};for(const key of ['stone','bronze']){const c=await texloader.loadAsync('./assets/'+key+'-color.jpg');c.colorSpace=THREE.SRGBColorSpace;c.wrapS=c.wrapT=THREE.RepeatWrapping;c.anisotropy=4;const rhm=rgbTex(await unpack(key+'-rhm.z'),768,768,true);pbr[key]={color:c,rhm}}
const lm=await fetchOk('lightmaps.json').then(x=>x.json()),baked={};for(const key of ['wall','floor']){const m=lm[key],ao=new THREE.DataTexture(await unpack(key+'-ao.z'),...m.size,THREE.RedFormat);ao.minFilter=ao.magFilter=THREE.LinearFilter;ao.needsUpdate=true;const indirect=rgbTex(await unpack(key+'-indirect.z'),...m.size);baked[key]={ao,indirect,scale:m.indirect.scale,lo:new THREE.Vector2(...m.lo),hi:new THREE.Vector2(...m.hi)}}
const bakeReveal={value:0};
function linkLights(mat,weights){
 const prev=mat.onBeforeCompile,cache=mat.customProgramCacheKey.bind(mat);mat.onBeforeCompile=shader=>{prev.call(mat,shader);shader.uniforms.artLightWeights={value:weights};shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nuniform float artLightWeights[8];').replace('#include <lights_fragment_begin>',THREE.ShaderChunk.lights_fragment_begin.replace('getSpotLightInfo( spotLight, geometryPosition, directLight );','getSpotLightInfo( spotLight, geometryPosition, directLight );\n directLight.color *= artLightWeights[ i ];'));};mat.customProgramCacheKey=()=>cache()+'-link-'+weights.join(',');return mat
}
function materialFinish(mat,kind,role){
 const prev=mat.onBeforeCompile;const bronze=kind==='bronze',surf=pbr[bronze?'bronze':'stone'],map=baked[role];
 mat.onBeforeCompile=shader=>{prev.call(mat,shader);Object.assign(shader.uniforms,{artColor:{value:surf.color},artRhm:{value:surf.rhm},artReveal:bakeReveal});
 shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vArtP,vArtN,vArtWorld;').replace('#include <project_vertex>','vArtP=position;vArtN=normalize(normal);vArtWorld=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
 shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vArtP,vArtN,vArtWorld;uniform sampler2D artColor,artRhm;uniform float artReveal;\nvec3 artTri(sampler2D tex){vec3 w=pow(abs(normalize(vArtN)),vec3(4.));w/=max(dot(w,vec3(1.)),.001);vec3 p=vArtP*'+(bronze?'3.8':'2.2')+';return texture2D(tex,p.yz).rgb*w.x+texture2D(tex,p.xz).rgb*w.y+texture2D(tex,p.xy).rgb*w.z;}\nvec3 artPerturb(vec3 p,vec3 n,float h){vec3 dx=dFdx(p),dy=dFdy(p);vec3 r1=cross(dy,n),r2=cross(n,dx);float det=dot(dx,r1);return normalize(abs(det)*n-sign(det)*(dFdx(h)*r1+dFdy(h)*r2));}');
 shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\nvec3 artSample=artTri(artColor);float artLum=dot(artSample,vec3(.2126,.7152,.0722));diffuseColor.rgb*=mix(vec3(1.),clamp(artSample/max(artLum,.025),vec3(.55),vec3(1.6))*clamp(artLum*'+(bronze?'4.8':'6.0')+',.60,1.3),.65);').replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nvec3 artPacked=artTri(artRhm);roughnessFactor=clamp(mix(roughnessFactor,artPacked.r,.7),.28,1.);').replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\n'+(bronze?'metalnessFactor=clamp(mix(metalnessFactor,artPacked.b,.45),.25,.85);':'')).replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nnormal=artPerturb(-vViewPosition,normal,artPacked.g*'+(bronze?'0.003':'0.009')+');');
 if(map){Object.assign(shader.uniforms,{artAo:{value:map.ao},artIndirect:{value:map.indirect},artScale:{value:map.scale},artLo:{value:map.lo},artHi:{value:map.hi}});
 shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D artAo,artIndirect;uniform vec2 artLo,artHi;uniform float artScale;').replace('#include <aomap_fragment>','#include <aomap_fragment>\nvec2 artUV=clamp(('+ (role==='floor'?'vec2(vArtWorld.x,-vArtWorld.z)':'vArtWorld.xy')+'-artLo)/(artHi-artLo),0.,1.);float ao=mix(1.,texture2D(artAo,artUV).r,artReveal*.75);reflectedLight.directDiffuse*=mix(1.,ao,.38);reflectedLight.indirectDiffuse*=ao;reflectedLight.indirectSpecular*=ao;reflectedLight.indirectDiffuse+=texture2D(artIndirect,artUV).rgb*artScale*diffuseColor.rgb*artReveal*.8;');
 }
 };mat.customProgramCacheKey=()=>kind+'-'+role+'-pbr';return mat
}
`;
rep("function detail(mat,amount,scale){",load+"\nfunction detail(mat,amount,scale){");
const old=s.slice(s.indexOf('g.scene.traverse(o=>{if(!o.isMesh)return;'),s.indexOf('const spinePoints='));
if(!old.includes('staged.push'))throw Error('stage block');
s=s.replace(old,String.raw`g.scene.traverse(o=>{if(!o.isMesh)return;const ms=Array.isArray(o.material)?o.material:[o.material];const names=o.name+' '+(o.parent?.name||'');const role=/Continuous gallery floor/i.test(names)?'floor':/Receiving niche/i.test(names)?'wall':/Matter receiver/i.test(names)?'leaf':'panel';
 const weights=role==='leaf'?[0,0,0,1,1,1,0,0]:role==='panel'?[0,0,0,1,1,0,1,1]:[0,0,0,1,1,0,0,0];
 const replacements=ms.map(m=>{const name=m.name||'';const gold=/bronze|brass|metal/i.test(name),grain=/grain relief/i.test(name);const rgb=gold?[.29,.13,.031]:grain?[.52,.31,.105]:[.028,.034,.043];const q=new THREE.MeshStandardMaterial({color:new THREE.Color(...rgb),metalness:gold?.65:.02,roughness:gold?.37:.8});materialFinish(q,gold?'bronze':'stone',role);linkLights(q,weights);staged.push({m:q,c:new THREE.Color(...rgb),floor:role==='floor',role});return q});o.material=Array.isArray(o.material)?replacements:replacements[0]});
`);
rep('scene.add(spine);','scene.add(spine);linkLights(spine.material,[0,0,0,1,1,1,0,0]);');
rep("original.scene.traverse(o=>{if(o.isMesh)o.material=Array.isArray(o.material)?o.material.map(()=>crust):crust});","linkLights(crust,[1,1,1,0,0,0,0,0]);original.scene.traverse(o=>{if(o.isMesh)o.material=Array.isArray(o.material)?o.material.map(()=>crust):crust});");
rep('cap.frustumCulled=false;scene.add(cap);','cap.frustumCulled=false;scene.add(cap);linkLights(cap.material,[1,1,1,0,0,0,0,0]);');
rep('const reveal=THREE.MathUtils.smoothstep(progress,.48,.88);','const reveal=THREE.MathUtils.smoothstep(progress,.48,.88);bakeReveal.value=reveal;');
rep('z.floor?(.0001+.08*reveal):(.035+.965*reveal)','z.floor?(.0001+.35*reveal):(.015+.985*reveal)');
fs.writeFileSync('preview/main.js',s);
