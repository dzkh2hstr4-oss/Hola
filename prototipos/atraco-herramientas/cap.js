// cap.js DESDE HASTA SALIDA [fps] [ancho] : dibuja fotogramas exactos y los manda a ffmpeg. MODO=hoja t1 t2… para una hoja de prueba
const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');const S=__dirname+'/../';
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
const W=+(process.env.W||1080),H=W*16/9,p=await b.newPage({viewport:{width:1280,height:900}});
p.on('pageerror',e=>console.log('PAGEERR',e.stack.slice(0,500)));
const f64=f=>fs.readFileSync(f).toString('base64');
const M=S+'claude-0/a/00000000-0000-0000-0000-000000000000/scratchpad/artifact-files/a6d30168-2f75-4f62-b436-646d6f183696/pub/fonts__Montserrat-Bold.woff2';
const css=`@font-face{font-family:"Lilita One";src:url(data:font/woff2;base64,${f64(S+'npm/lil/package/files/lilita-one-latin-400-normal.woff2')})}@font-face{font-family:"Montserrat";font-weight:700;src:url(data:font/woff2;base64,${f64(M)})}`;
await p.route('**/three.min.js',r=>r.fulfill({body:fs.readFileSync(S+'npm/package/build/three.min.js'),contentType:'text/javascript'}));
await p.route('**/fonts.googleapis.com/**',r=>r.fulfill({body:css,contentType:'text/css'}));await p.route('**/fonts.gstatic.com/**',r=>r.abort());
await p.goto('file:///home/user/Hola/prototipos/atraco-lowpoly.html');await p.evaluate(()=>Promise.all([document.fonts.load('400 40px "Lilita One"','AÓ$'),document.fonts.load('700 40px "Montserrat"','Añ10')]));
await p.waitForFunction(()=>window.Corto&&Corto.SCENES.every(s=>s.S),null,{timeout:90000});
await p.evaluate(([W,H])=>{const C=Corto,R=C.renderer;document.getElementById('stage').remove();window.requestAnimationFrame=()=>0;R.setPixelRatio(1);R.setSize(W,H,false);C.camera.aspect=9/16;C.camera.updateProjectionMatrix();
 const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d'),k=W/1080;x.textAlign='center';x.textBaseline='alphabetic';x.lineJoin='round';
 window.foto=(t,q=.95)=>{const r=C.Director.render(t);x.shadowColor='transparent';x.drawImage(R.domElement,0,0);const s=C.chunkAt(r.s,r.v);
  if(s){const z=(s.fin?237:64)*k,y=(s.fin?960:1300)*k+z*.35;x.font=`700 ${z}px Montserrat`;x.letterSpacing=.3*k+'px';
   const sh=(b,o,c,f)=>{x.shadowBlur=b*k;x.shadowOffsetY=o*k;x.shadowColor=c;x.fillStyle='#000';x.fillText(s.text,W/2,y)};sh(28,4,'rgba(0,0,0,.55)');sh(8,2,'rgba(0,0,0,.9)');sh(4,0,'#000');x.shadowColor='transparent';x.shadowOffsetY=0;
   x.lineWidth=5*k;x.strokeStyle='rgba(0,0,0,.55)';x.strokeText(s.text,W/2,y);x.fillStyle='#fff';x.fillText(s.text,W/2,y)}
  return c.toDataURL('image/jpeg',q).slice(23)}},[W,H]);
const A=process.argv.slice(2);
if(process.env.MODO==='hoja'){const im=[];for(const t of A.slice(1))im.push(await p.evaluate(t=>foto(t),+t));const q=await b.newPage({viewport:{width:6*300,height:Math.ceil(im.length/6)*533}});await q.setContent('<body style="margin:0;font-size:0">'+im.map(i=>`<img width=300 src="data:image/jpeg;base64,${i}">`).join(''));await q.waitForTimeout(300);await q.screenshot({path:A[0]});await b.close();return}
const [d,h,out]=[+A[0],+A[1],A[2]];const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709','-threads','1',out],{stdio:['pipe','inherit','inherit']});
const t0=Date.now();for(let n=d;n<h;n++){const j=Buffer.from(await p.evaluate(t=>foto(t),n/30),'base64');if(!ff.stdin.write(j))await new Promise(r=>ff.stdin.once('drain',r));if((n-d)%50===0)console.log(out.split('/').pop(),n-d,'/',h-d,((Date.now()-t0)/1000).toFixed(0)+'s')}
ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log('FIN',out);await b.close()})()
