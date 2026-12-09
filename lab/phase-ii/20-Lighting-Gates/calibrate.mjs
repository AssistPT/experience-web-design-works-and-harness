import fs from 'node:fs';const path='preview/main.js';let s=fs.readFileSync(path,'utf8');function rep(a,b){if(!s.includes(a))throw Error('missing '+a);s=s.replace(a,b)}
rep("const bakeReveal={value:0};","const bakeReveal={value:0};");
rep("clamp(artLum*'+(bronze?'4.8':'6.0')+',.60,1.3),.65)","clamp(artLum*'+(bronze?'4.8':'6.0')+',.75,1.25),.32)");
rep("artPacked.r,.7","artPacked.r,.35");
rep("artPacked.b,.45","artPacked.b,.22");
rep("(bronze?'0.003':'0.009')","(bronze?'0.0018':'0.005')");
rep("artReveal*.75","artReveal*.52");
rep("mix(1.,ao,.38)","mix(1.,ao,.27)");
rep("const rgb=gold?[.29,.13,.031]:grain?[.52,.31,.105]:[.028,.034,.043]","const rgb=gold?[.36,.16,.035]:grain?[.61,.39,.15]:[.033,.040,.051]");
rep("metalness:gold?.65:.02,roughness:gold?.37:.8","metalness:gold?.65:.05,roughness:gold?.37:.73");
rep("floor:role==='floor',role","floor:role==='floor',role,weights,originalWeights:[...weights]");
rep("const reveal=THREE.MathUtils.smoothstep(progress,.48,.88);bakeReveal.value=reveal;for(const z of staged)z.m.color.copy(z.c).multiplyScalar(z.floor?(.0001+.35*reveal):(.015+.985*reveal));","const reveal=THREE.MathUtils.smoothstep(progress,.48,.88);bakeReveal.value=reveal;const late=THREE.MathUtils.smoothstep(progress,.56,.83);for(const z of staged){for(let j=0;j<8;j++)z.weights[j]=lerp(z.originalWeights[j],1,late);z.m.color.copy(z.c).multiplyScalar(z.floor?(.0001+.08*reveal):(.035+.965*reveal));}");
fs.writeFileSync(path,s);
