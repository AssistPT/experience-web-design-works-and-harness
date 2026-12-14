// Original synthesized ambient beds; user gesture required. Three positional sources.
import * as T from 'three';
export class Soundscape{
 constructor(camera,frequencies=[55,82.5,110]){this.frequencies=frequencies;this.listener=new T.AudioListener();camera.add(this.listener);this.sources=[];this.enabled=false;this.analyser=this.listener.context.createAnalyser();this.analyser.fftSize=1024;this.listener.getInput().connect(this.analyser);this.buffer=new Float32Array(this.analyser.fftSize);}
 async enable(positions){const ctx=this.listener.context;await ctx.resume();if(this.sources.length){this.enabled=true;this.listener.setMasterVolume(.55);return}let len=ctx.sampleRate*8;
 for(let i=0;i<positions.length;i++){const buf=ctx.createBuffer(1,len,ctx.sampleRate),d=buf.getChannelData(0);let s=123+i*19,lp=0;for(let j=0;j<len;j++){let t=j/ctx.sampleRate;s=(1664525*s+1013904223)>>>0;lp=.991*lp+.009*(s/4294967296*2-1);let f=this.frequencies[i];let a=.55+.45*Math.sin(2*Math.PI*t/8);d[j]=(.11*Math.sin(2*Math.PI*f*t)+.05*Math.sin(2*Math.PI*f*1.5*t)+.55*lp)*a*.65}
 const node=new T.PositionalAudio(this.listener);node.setBuffer(buf);node.setLoop(true);node.setRefDistance(12);node.setRolloffFactor(.6);node.setVolume(.22);node.position.copy(positions[i]);node.play();this.sources.push(node)}
 this.listener.setMasterVolume(.55);this.enabled=true}
 attach(scene){this.sources.forEach(s=>scene.add(s))}
 update(chapter,energy){if(!this.enabled)return;for(let i=0;i<this.sources.length;i++)this.sources[i].setVolume((i===chapter ? .25 : .055)*(1+energy*.24))}
 mute(){this.enabled=false;this.listener.setMasterVolume(0)}
 stats(){this.analyser.getFloatTimeDomainData(this.buffer);const rms=Math.sqrt(this.buffer.reduce((a,v)=>a+v*v,0)/this.buffer.length);return {enabled:this.enabled,context:this.listener.context.state,sources:this.sources.length,playing:this.sources.filter(s=>s.isPlaying).length,rms}}
}
