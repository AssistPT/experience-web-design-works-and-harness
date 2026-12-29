import { createServer } from 'vite';
import { chromium } from 'playwright-core';
import { writeFile, readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { createHash } from 'node:crypto';
import { existsSync } from 'node:fs';

const root = resolve(import.meta.dirname,'../..');
const folder = resolve(root,'refinement/strata/dcc/umbral-veta-r1.5');
const executablePath = process.env.STRATA_BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
if (!existsSync(executablePath)) throw new Error('Set STRATA_BROWSER to a Chromium browser.');
const server = await createServer({root, server:{host:'127.0.0.1',port:4328,strictPort:true}});
await server.listen();
let browser;
const result = {profiles:{}, errors:[]};
try {
  browser = await chromium.launch({
    executablePath,
    args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-crash-reporter']
  });
  result.browser = browser.version();
  for (const [profile, width, height] of [['desktop',1920,1080],['mobile',720,1280]]) {
    const page = await browser.newPage({viewport:{width,height}});
    page.on('pageerror',error => result.errors.push(error.message));
    page.on('response',response => {
      if (response.status() >= 400) result.errors.push(response.status()+' '+response.url());
    });
    await page.goto('http://127.0.0.1:4328/');
    const sweep = await page.evaluate(async profile => {
      const { createPlayer } = await import('/refinement/strata/bench/review-live.js');
      const stage = document.createElement('div');
      stage.style.cssText = 'position:fixed;inset:0;background:black';
      document.body.replaceChildren(stage);
      const player = await createPlayer(stage);
      window.drawFrame = p => player.draw(profile,p);
      const {clearance} = await import('/scripts/assets/check-strata-clearance.js');
      return clearance(player.scene, player.curves, profile);
    },profile);
    const records = [];
    const mobile = profile === 'mobile';
    for (const p of [0,.25,.5,.75,.9,1,.85,.55,.57,.66,.74,.5,.25,0]) {
      const calls = await page.evaluate(value => window.drawFrame(value),p);
      if (!calls || calls > (mobile ? 55 : 80)) throw new Error('Draw budget '+calls);
      if (records.length < 6 && [0,.5,1].includes(p)) {
        const name = mobile ? ({0:'umbral-mobile',0.5:'mid-mobile',1:'veta-mobile'})[p]
                            : 'p'+String(Math.round(p*100)).padStart(3,'0');
        await page.locator('canvas').screenshot({path:resolve(folder,'renders/web-'+name+'.png')});
      }
      records.push({p,calls});
    }
    const renderer = await page.evaluate(() => {
      const gl = document.querySelector('canvas').getContext('webgl2');
      const info = gl.getExtension('WEBGL_debug_renderer_info');
      return info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
    });
    result.profiles[profile] = {width,height,renderer,records,sweep};
    await page.close();
  }
  const glb = await readFile(resolve(folder,'export/umbral-veta-r1.5-opt.glb'));
  result.bytes = glb.length;
  result.sha256 = createHash('sha256').update(glb).digest('hex');
  await writeFile(resolve(folder,'metrics.json'), JSON.stringify(result,null,2));
  console.log(JSON.stringify(result));
  if (result.errors.length) process.exitCode = 1;
} finally {
  await browser?.close();
  await server.close();
}
