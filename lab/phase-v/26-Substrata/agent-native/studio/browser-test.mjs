import fs from 'node:fs';import path from 'node:path';import {spawn} from 'node:child_process';import {createRequire} from 'node:module';import {fileURLToPath} from 'node:url';import {createHash} from 'node:crypto';import assert from 'node:assert/strict';
const here=path.dirname(fileURLToPath(import.meta.url)),root=path.resolve(process.argv[2]),out=path.resolve(process.argv[3]);fs.mkdirSync(out);
const req=createRequire(path.join(root,'Toolchain/AgentCLI/package.json')),{chromium}=req('playwright');
const browserExe=process.argv[4]??'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const server=spawn(process.execPath,[path.join(here,'server.mjs'),'0',path.join(out,'workspace')],{windowsHide:true,stdio:['ignore','pipe','pipe']});
const url=await new Promise((ok,bad)=>{const timer=setTimeout(()=>bad(Error('server startup timeout')),10000);server.stdout.on('data',d=>{const m=String(d).match(/STUDIO_URL=(http:\/\/127\.0\.0\.1:\d+)/);if(m){clearTimeout(timer);ok(m[1])}});server.on('error',bad);server.on('exit',c=>bad(Error('server exit '+c)))});
let browser;
try{
 browser=await chromium.launch({executablePath:browserExe,headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-background-networking']});const ctx=await browser.newContext({viewport:{width:1440,height:900},deviceScaleFactor:1});const page=await ctx.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
 await page.goto(url);await page.waitForFunction(()=>window.studioReady||window.studioError,{},{timeout:90000});assert.equal(await page.evaluate(()=>window.studioError),undefined,JSON.stringify(errors));
 const inspect=await page.evaluate(()=>studio.inspect());assert.equal(inspect.skins,1);assert.ok(inspect.animations>=1);assert.equal(inspect.physicsBodies,18);assert.equal(inspect.catalog,8);
 const first=await page.evaluate(()=>studio.renderAt(0));assert.ok(first.triangles>10000&&first.calls>0,JSON.stringify(first));
 await page.screenshot({path:path.join(out,'studio.png')});
 const shots=[];for(const [name,t] of [['opening',0],['midpoint',.5],['closing',1]]){const stats=await page.evaluate(t=>studio.renderAt(t),t);const p=path.join(out,name+'.png');await page.locator('canvas').screenshot({path:p});const hash=createHash('sha256').update(fs.readFileSync(p)).digest('hex');shots.push({name,t,stats,sha256:hash})}
 assert.equal(new Set(shots.map(x=>x.sha256)).size,3);
 await page.locator('#roughness').fill('0.65');await page.locator('#shader').fill('0.92');await page.locator('#time').fill('0.5');
 await page.locator('#captureKey').click();assert.equal(await page.evaluate(()=>studio.getState().camera.length),4);
 await page.locator('#azimuth').fill('80');await page.locator('#applyCamera').click();assert.ok(Math.abs((await page.evaluate(()=>studio.getState().camera.find(k=>k.t===.5).p[0]))-5)>0.1);await page.locator('#save').click();await page.waitForFunction(()=>document.getElementById('status').textContent.includes('Saved / revision 1'));await page.reload();await page.waitForFunction(()=>window.studioReady||window.studioError,{},{timeout:90000});assert.equal(await page.evaluate(()=>window.studioError),undefined);let saved=await page.evaluate(()=>studio.getState());assert.equal(saved.roughness,.65);assert.equal(saved.shader,.92);assert.equal(saved.camera.length,4);
 const stale=await page.evaluate(async scene=>(await fetch('/api/scene',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({rev:0,scene})})).status,saved);assert.equal(stale,409);
 const invalid=await page.evaluate(async scene=>(await fetch('/api/scene',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({rev:1,scene:{...scene,roughness:9}})})).status,saved);assert.equal(invalid,400);
 await page.locator('#reset').click();assert.equal(await page.evaluate(()=>studio.getState().roughness),.29);
 const backend=await page.evaluate(()=>studio.inspect());const gpuPage=await ctx.newPage();let gpu;try{await gpuPage.goto(url+'/?gpu=1');await gpuPage.waitForFunction(()=>window.studioReady||window.studioError,{},{timeout:60000});gpu=await gpuPage.evaluate(()=>window.studioReady?{status:'pass',...studio.inspect(),stats:studio.stats()}:{status:'unavailable',error:window.studioError})}catch(e){gpu={status:'unavailable',error:e.message}}finally{await gpuPage.close()}
 const result={status:'pass',inspect,first,shots,persistence:{revision:1,staleRejected:true,invalidRejected:true},gpu,errors:errors.filter(s=>!s.includes('409')&&!s.includes('400')&&!s.includes('favicon'))};
 assert.equal(result.errors.length,0,JSON.stringify(result.errors));fs.writeFileSync(path.join(out,'browser.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
}catch(e){fs.writeFileSync(path.join(out,'failure.txt'),String(e.stack));throw e}finally{if(browser)await browser.close();server.kill()}

