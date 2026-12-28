// Efectos y música del corto, sin conexión: mismo módulo Audio_ sobre un OfflineAudioContext con reloj virtual
const {chromium}=require('playwright'),fs=require('fs');const S=__dirname+'/../';
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,400)));
await p.addInitScript(()=>{window.vt=0;const O=OfflineAudioContext;window.AudioContext=class extends O{constructor(){super(2,48000*window.DUR,48000);window.AC=this}get currentTime(){return window.vt}resume(){}};window.DUR=300});
await p.route('**/three.min.js',r=>r.fulfill({body:fs.readFileSync(S+'npm/package/build/three.min.js'),contentType:'text/javascript'}));await p.route('**/fonts.g*/**',r=>r.abort());
await p.goto('file:///home/user/Hola/prototipos/atraco-lowpoly.html');await p.waitForFunction(()=>window.Corto,null,{timeout:60000});
const b64=await p.evaluate(async()=>{const C=Corto,A=C.Audio_;window.requestAnimationFrame=()=>0;window.DUR=Math.ceil(C.TOTAL+1);A.init();let was=0,n=0;
 for(let T=0;T<C.TOTAL;T+=1/60){vt=T;let i=C.SCENES.length-1;while(i&&T<C.SCENES[i].start)i--;const s=C.SCENES[i],v=T-s.start;A.tick(s,was<s.start?-1:(was-s.start)*s.rate,v*s.rate,true,v);was=T}
 const r=await AC.startRendering(),L=r.getChannelData(0),R=r.getChannelData(1),o=new Int16Array(L.length*2);for(let i=0;i<L.length;i++){o[i*2]=Math.max(-1,Math.min(1,L[i]))*32767;o[i*2+1]=Math.max(-1,Math.min(1,R[i]))*32767}
 const u=new Uint8Array(o.buffer);let t='';for(let i=0;i<u.length;i+=32768)t+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(t)});
fs.writeFileSync(S+'voz/fx.pcm',Buffer.from(b64,'base64'));await b.close()})()
