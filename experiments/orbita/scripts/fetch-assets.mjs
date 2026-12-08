// Download authorized CC0 source assets; no private brand imagery.
import fs from 'node:fs/promises';import path from 'node:path';import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const assets=JSON.parse(await fs.readFile(path.join(root,'assets.json'),'utf8'));
async function get(url){let r=await fetch(url,{headers:{'User-Agent':'Pan-Trillizos-RD/1.0'}});if(!r.ok)throw Error(url+' '+r.status);return Buffer.from(await r.arrayBuffer())}
for(const a of assets){let file=path.join(root,'public',a.path);await fs.mkdir(path.dirname(file),{recursive:true});let b;try{b=await fs.readFile(file)}catch{}if(!b||crypto.createHash('md5').update(b).digest('hex')!==a.md5){b=await get(a.url);if(crypto.createHash('md5').update(b).digest('hex')!==a.md5)throw Error('Integrity '+a.path);await fs.writeFile(file,b)}console.log('verified '+a.path)}
await fs.mkdir(path.join(root,'public/media'),{recursive:true});
for(const [family,name] of [['Fraunces:wght@400..900','fraunces'],['Manrope:wght@400..800','manrope']]){
try{let css=await fetch('https://fonts.googleapis.com/css2?family='+encodeURIComponent(family)+'&display=swap',{headers:{'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'}}).then(r=>r.text());let urls=[...css.matchAll(/url\((https:\/\/[^)]+\.woff2)\)/g)];if(!urls.length)throw Error('no woff2');let font=await get(urls.at(-1)[1]);await fs.writeFile(path.join(root,'public/media',name+'.woff2'),font);let lic=await get('https://raw.githubusercontent.com/google/fonts/main/ofl/'+name+'/OFL.txt');await fs.writeFile(path.join(root,'public/media',name+'-OFL.txt'),lic)}catch(e){console.warn('Font fallback: '+e.message)}}
