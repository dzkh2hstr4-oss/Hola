const W=innerWidth,H=innerHeight,cv=document.getElementById('c');cv.width=W;cv.height=H;const x=cv.getContext('2d');
const gc=document.createElement('canvas');gc.width=W;gc.height=H;const gl=gc.getContext('webgl2',{preserveDrawingBuffer:true});
const bc=document.createElement('canvas');bc.width=W;bc.height=H;const bx=bc.getContext('2d');
const DUR=window.DUR=10;const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),ss=(a,b,v)=>{v=cl((v-a)/(b-a));return v*v*(3-2*v)},mix=(a,b,k)=>a+(b-a)*k,eo=v=>1-(1-cl(v))**3;
const rnd=s=>{let a=s*0x9E3779B1|0;return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
const hs=(a,b)=>{const v=Math.sin(a*127.1+b*311.7)*43758.5453;return v-Math.floor(v)};
window.EV=[];let env=[],U={},TX={},prog;
const K=['grito','macro','pasillo','capsula','ojos','tierra'];
function tex(src){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,src);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.MIRRORED_REPEAT],[gl.TEXTURE_WRAP_T,gl.MIRRORED_REPEAT]])gl.texParameteri(gl.TEXTURE_2D,k,v);return t}
const img=u=>new Promise((r,j)=>{const i=new Image;i.onload=()=>r(i);i.onerror=j;i.src=u});
let TB,earth;
async function init(){
 const fs=await(await fetch('shader.glsl')).text(),mk=(t,s)=>{const h=gl.createShader(t);gl.shaderSource(h,s);gl.compileShader(h);if(!gl.getShaderParameter(h,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(h));return h};
 prog=gl.createProgram();gl.attachShader(prog,mk(gl.VERTEX_SHADER,'#version 300 es\nvoid main(){vec2 p=vec2(gl_VertexID%2,gl_VertexID/2)*4.-1.;gl_Position=vec4(p,0,1);}'));gl.attachShader(prog,mk(gl.FRAGMENT_SHADER,fs));gl.linkProgram(prog);gl.useProgram(prog);
 for(let i=0;i<gl.getProgramParameter(prog,gl.ACTIVE_UNIFORMS);i++){const a=gl.getActiveUniform(prog,i);U[a.name]=gl.getUniformLocation(prog,a.name)}
 gl.uniform1i(U.T,0);gl.uniform1i(U.D,1);gl.uniform1i(U.B,2);gl.bindVertexArray(gl.createVertexArray());gl.viewport(0,0,W,H);
 for(const k of K){TX[k]=[tex(await img(`plates/${k}.jpg`)),tex(await img(`plates/${k}_d.png`))]}TB=tex(bc);
 env=await(await fetch('env.json')).json();await Promise.all(['600 40px R','500 40px R','40px M'].map(f=>document.fonts.load(f)));earth=mkEarth(900);window.READY=true;render(0)}
function plate(k,o){const d={C:[384,672],pan:[0,0],zoom:1.04,dolly:0,z0:.5,jaw:1,lid:0,red:0,dark:1,behind:0,boil:1.6,glitch:0,rot:0,flash:0,face:0,...o};
 gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,TB);if(d.behind)gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,bc);
 gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,TX[k][0]);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,TX[k][1]);
 gl.uniform2f(U.R,W,H);for(const q of['C','pan'])gl.uniform2f(U[q],...d[q]);for(const q of['zoom','dolly','z0','t','ts','jaw','lid','red','dark','behind','boil','glitch','rot','flash'])if(U[q])gl.uniform1f(U[q],d[q]);gl.uniform1i(U.face,d.face);
 gl.drawArrays(gl.TRIANGLES,0,3);x.drawImage(gc,0,0)}
// ---------- Tierra rota, pintada en plano ----------
function mkEarth(n){const c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d'),I=g.createImageData(n,n),r=n*.46;
 const v=(a,b,c)=>hs(a+c*57,b+c*131),no=(X,Y,Z)=>{const i=Math.floor(X),j=Math.floor(Y),k=Math.floor(Z),f=X-i,q=Y-j,w=Z-k,s=u=>u*u*(3-2*u),l=(z)=>mix(mix(v(i,j,z),v(i+1,j,z),s(f)),mix(v(i,j+1,z),v(i+1,j+1,z),s(f)),s(q));return mix(l(k),l(k+1),s(w))};
 const fb=(a,b,c)=>no(a,b,c)*.55+no(a*2.1,b*2.1,c*2.1)*.28+no(a*4.3,b*4.3,c*4.3)*.17;const bx0=[.42,-.52,.74];
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){const a=(i-n/2)/r,b=(j-n/2)/r,q=a*a+b*b;if(q>1)continue;const z=Math.sqrt(1-q),m=fb(a*2.2+9,b*2.2+4,z*2.2),dd=Math.hypot(a-bx0[0],b-bx0[1],z-bx0[2]),e=dd+(fb(a*5+1,b*5,z*5)-.5)*.42,L=-a*.55-b*.35+z*.72;
  let C=m>.53?[96,120,92]:[34,92,150];if(fb(a*3+20,b*6,z*3)>.6)C=[190,214,226];const s=L>.62?1.18:L>.25?.8:L>-.05?.46:.2;C=C.map(u=>u*s);
  const cr=Math.abs(fb(a*3.1+40,b*3.1+7,z*3.1)-.5),w=.030*Math.max(0,1.45-dd*.75);if(cr<w*1.9)C=[150,34,16];if(cr<w)C=[255,138,40];if(cr<w*.4)C=[255,232,150];
  if(e<.60)C=[20,10,20];if(e<.565)C=[120,26,16];if(e<.49)C=[226,72,22];if(e<.38)C=[255,150,44];if(e<.25)C=[255,236,170];
  const o=(j*n+i)*4;I.data[o]=C[0];I.data[o+1]=C[1];I.data[o+2]=C[2];I.data[o+3]=255}
 g.putImageData(I,0,0);return c}
function drawEarth(t,cx,cy,s){const g=bx;g.fillStyle='#04060f';g.fillRect(0,0,W,H);const r=rnd(4);
 for(let i=0;i<150;i++){const a=r();g.fillStyle=`rgba(190,220,255,${.25+.7*r()})`;const z=1+2.6*a*a;g.fillRect(r()*W,r()*H*.8,z,z)}
 const R=s*.46,ex=cx+R*.42,ey=cy-R*.52;
 for(const[k,c]of[[2.25,'#150c20'],[1.75,'#2b1020'],[1.3,'#55181c']]){g.fillStyle=c;g.beginPath();for(let i=0;i<=40;i++){const a=i/40*6.283,q=R*.62*k*(1+.10*Math.sin(a*5+k*9+Math.floor(t*8)*.35)+.06*Math.sin(a*11+k));g.lineTo(ex+Math.cos(a)*q,ey+Math.sin(a)*q*.9)}g.fill()}
 g.strokeStyle='#3fb4e6';g.lineWidth=7;g.beginPath();g.arc(cx,cy,R+4,2.2,4.55);g.stroke();
 g.drawImage(earth,cx-s/2,cy-s/2,s,s);
 const q=rnd(21);for(let i=0;i<64;i++){const a=-1.05+(q()-.5)*2.5,d0=q(),sz=(7+34*q()**3)*s/900,sp=.25+q()*.9,d=R*(.18+1.25*d0)+(t-7.9)*sp*46,px=ex+Math.cos(a)*d,py=ey+Math.sin(a)*d,ro=q()*6+t*(q()-.5)*1.6;
  const P=[];const n=5+Math.floor(q()*3);for(let k=0;k<n;k++)P.push([k/n*6.283,sz*(.65+.6*q())]);
  const pa=(ox,oy,c)=>{g.fillStyle=c;g.beginPath();for(const[u,v]of P)g.lineTo(px+ox+Math.cos(u+ro)*v,py+oy+Math.sin(u+ro)*v);g.fill()};
  pa(0,0,'#0a0a16');g.save();g.beginPath();for(const[u,v]of P)g.lineTo(px+Math.cos(u+ro)*v*.86,py+Math.sin(u+ro)*v*.86);g.clip();g.fillStyle='#33405c';g.fillRect(px-60,py-60,120,120);pa(-sz*.45,sz*.45,d0<.55?'#ff8a2e':'#7c8fb0');g.restore()}}
// ---------- capas de dibujo ----------
function dust(t,n,sd,sp=1,col='190,235,255'){const r=rnd(sd);for(let i=0;i<n;i++){const z=r(),X=((r()+t*(.012+.03*z)*sp*(r()-.35))%1+1)%1*W,Y=((r()-t*(.01+.035*z)*sp)%1+1)%1*H,s=1.2+z*z*7;x.fillStyle=`rgba(${col},${(.16+.5*r())*(1-z*.55)})`;x.beginPath();x.arc(X+Math.sin(t*1.3+i)*9,Y,s,0,7);x.fill()}}
function breath(t,t0,X,Y,s,dir=-.5){const k=(t-t0)/1.25;if(k<0||k>1)return;const r=rnd(77+Math.floor(t0*9)),f=Math.floor(t*12);x.save();x.globalAlpha=.5*ss(0,.14,k)*(1-ss(.5,1,k));x.fillStyle='#bfeaff';x.beginPath();for(let i=0;i<13;i++){const a=dir+(r()-.5)*1.1,d=s*(.2+2.6*eo(k)*r()),q=s*(.16+.5*k)*(.5+.7*r())*(1+.1*hs(i,f));const px=X+Math.cos(a)*d,py=Y+Math.sin(a)*d+s*.3;x.moveTo(px+q,py);x.arc(px,py,q,0,7)}x.fill();x.restore()}
function speed(t,cx,cy,a){const f=Math.floor(t*12),r=rnd(900+f);x.save();x.globalAlpha=a;for(let i=0;i<54;i++){const an=r()*6.283,w=.006+.026*r(),d=W*(.47+.30*r());x.fillStyle=r()<.72?'#05060f':'#ff4038';x.beginPath();x.moveTo(cx+Math.cos(an)*d,cy+Math.sin(an)*d*1.45);x.lineTo(cx+Math.cos(an-w)*W*1.9,cy+Math.sin(an-w)*W*1.9);x.lineTo(cx+Math.cos(an+w)*W*1.9,cy+Math.sin(an+w)*W*1.9);x.fill()}x.restore()}
const fog=(t,y,a)=>{for(let l=0;l<3;l++){x.fillStyle=`rgba(${[90,160,200].map(v=>v+l*22)},${a*(.5+.2*l)})`;x.beginPath();x.moveTo(-9,H);for(let X=-9;X<=W+20;X+=20)x.lineTo(X,y+l*90+34*Math.sin(X*.006+t*(.7+.3*l)+l*2)+18*Math.sin(X*.017-t*1.1+l));x.lineTo(W+20,H);x.fill()}};
const SUB=[[.05,1.95,'¡NO SOY EL PRIMERO','QUE DESPIERTA!'],[3.07,4.72,'Año','2189.'],[4.95,5.98,'Desperté','solo.'],[6.15,7.78,'Y no recuerdo','cómo llegué acá.'],[8.2,9.1,'Y la Tierra…',''],[9.12,9.86,'','ya no está.']];
window.TEXTS=t=>SUB.filter(s=>t>=s[0]&&t<s[1]).map(s=>({id:s[2]+s[3],text:s[2]+' '+s[3],x0:200,y0:1470,x1:880,y1:1540}));
function subs(t){for(const[a,b,p,q]of SUB)if(t>=a&&t<b){const k=eo((t-a)/.12);x.save();x.globalAlpha=k;x.font='600 58px R';const s=p&&q?' ':'',w1=x.measureText(p+s).width,w=w1+x.measureText(q).width,X=W/2-w/2,Y=1518+(1-k)*14;x.lineJoin='round';x.lineWidth=11;x.strokeStyle='#04060e';x.strokeText(p+s+q,X,Y);x.fillStyle='#fff';x.fillText(p+s,X,Y);x.fillStyle=a<1?'#ff5a4c':'#7fe3ff';x.fillText(q,X+w1,Y);x.restore()}}
const hud=(s,X,Y,z,c='#9fe8ff',f='M')=>{x.font=`${z}px ${f}`;x.fillStyle=c;x.fillText(s,X,Y)},type=(s,t,t0,v=34)=>s.slice(0,Math.max(0,Math.floor((t-t0)*v)));
function screen(t,t0){const u=t-t0;x.fillStyle='rgba(3,10,26,.72)';x.fillRect(0,0,W,H);
 x.save();x.translate(W/2,H/2);const z=1+.07*eo(u/1);x.scale(z,z);x.rotate(-.035+.02*u);x.translate(-W/2,-H/2);
 x.strokeStyle='rgba(120,220,255,.09)';x.lineWidth=2;for(let i=0;i<W;i+=72){x.beginPath();x.moveTo(i,300);x.lineTo(i,1400);x.stroke()}for(let j=300;j<=1400;j+=72){x.beginPath();x.moveTo(0,j);x.lineTo(W,j);x.stroke()}
 x.strokeStyle='#5fd0f5';x.lineWidth=5;for(const[a,b,c,d]of[[110,360,1,1],[970,360,-1,1],[110,1340,1,-1],[970,1340,-1,-1]]){x.beginPath();x.moveTo(a+60*c,b);x.lineTo(a,b);x.lineTo(a,b+60*d);x.stroke()}
 hud('ESTACIÓN HÉLADE-9  //  2189',150,430,30,'#5fd0f5');hud('SUJETO',150,520,34,'#5fd0f5');x.fillStyle='#eafaff';x.font='600 132px R';x.fillText(type('DANIEL',t,t0+.02,60),150,640);
 x.beginPath();x.strokeStyle='#8ff0ff';x.lineWidth=6;x.lineJoin='round';for(let i=0;i<=cl(u/.75)*780;i+=4){const q=(i%195)/195,y=q>.42&&q<.47?-95*(q-.42)/.05:q>=.47&&q<.53?-95+165*(q-.47)/.06:q>=.53&&q<.57?70*(1-(q-.53)/.04):6*Math.sin(i*.07);x.lineTo(150+i,810+y)}x.stroke();
 hud('PULSO 141',150,930,38);hud('CO2 4,1 %',520,930,38);
 hud('MEMORIA',150,1030,34,'#5fd0f5');x.strokeStyle='#5fd0f5';x.lineWidth=4;x.strokeRect(150,1054,780,46);x.fillStyle='#ff3b38';x.fillRect(158,1062,14,30);
 if(u>.28){const on=Math.floor(u*12)%3<2;x.fillStyle=on?'#ff3b38':'#8c1a22';x.fillRect(150,1150,780,120);x.font='600 84px R';x.fillStyle='#fff';x.fillText('DESPERTAR N.º 848',188,1240)}
 x.restore();x.fillStyle='rgba(0,0,0,.20)';for(let j=(t*90)%7;j<H;j+=7)x.fillRect(0,j,W,2.4);}
// ---------- montaje ----------
const CUT=[0,.62,1.22,2.0,2.24,3.3,4.84,6.02,6.95,7.92,9.08,9.87];
window.render=t=>{x.globalAlpha=1;x.fillStyle='#000';x.fillRect(0,0,W,H);const ts=Math.floor(t*8),t12=Math.floor(t*12)/12,b={t,ts};
 const e=env[Math.min(env.length-1,Math.floor(t12*24))]||0,sh=(a,f=1)=>[(hs(Math.floor(t*24*f),1)-.5)*a,(hs(Math.floor(t*24*f),2)-.5)*a];
 if(t<CUT[3]){const jaw=.46+.58*e,al=.35+.65*(Math.sin(t*15)>0?1:0),[sx,sy]=sh(26);let o;
  if(t<CUT[1]){const k=t/.62;o={zoom:1.09+.13*eo(k),C:[392+sx*.5,650+sy*.5],dolly:.25*k,rot:-.03}}
  else if(t<CUT[2]){const k=(t-CUT[1])/.6;o={zoom:1.5+.14*k,C:[392+sx*.5,610+sy*.5],dolly:.2*k,rot:.05,pan:[24*(k-.5),0]}}
  else{const k=(t-CUT[2])/.78;o={zoom:1.22+.42*k*k,C:[395+sx*.7,660+70*k+sy*.7],dolly:.3*k,rot:-.04*k}}
  plate('grito',{...b,...o,face:1,jaw,red:al,boil:3,flash:t<.045?.8:0,glitch:t>1.86?1:0});speed(t,W/2,H*.46,.9);dust(t*3,40,3,3,'255,170,150')}
 else if(t<CUT[4]){}
 else if(t<CUT[5]){const u=t-CUT[4],q=Math.floor(u*8)/8,lid=u<.12?1:u<.25?.62:u<.37?.28:(u>.70&&u<.78)?1:(u>.78&&u<.86)?.45:0,[sx,sy]=u>.36?sh(3,.5):[0,0];
  plate('macro',{...b,face:3,lid,zoom:1.24+.12*u,C:[384+sx,560+sy],dolly:.10*u,dark:.35+.65*ss(0,.4,u),pan:[10*(u-.5),0],boil:2.2});dust(t,40,5)}
 else if(t<CUT[6]){const u=t-CUT[5],k=u/1.54,fl=hs(Math.floor(t*12),9)>.84?.72:1;
  plate('pasillo',{...b,C:[396,600],zoom:1.16-.05*k,dolly:-.20*k+.16,z0:.1,pan:[-26+52*k,-10*k],dark:fl,boil:1.4,rot:.012*Math.sin(u*1.4)});fog(t,1560,.16);dust(t,90,7,1.3);
  hud('HÉLADE-9 / CUBIERTA C',70,150,30,'#8fdcf5');hud(type('OCUPANTES: 1',t,CUT[5]+.25),70,194,30,'#8fdcf5')}
 else if(t<CUT[7]){const u=t-CUT[6];plate('capsula',{...b,zoom:1.21+.13*u,C:[412-12*u,585],dolly:.16*u,pan:[-30+46*u,0],boil:1.8,rot:-.02+.03*u});breath(t,CUT[6]+.30,735,985,92,.15);
  x.fillStyle='rgba(190,235,255,.10)';x.save();x.translate(-500+u*1100,0);x.transform(1,0,-.35,1,0,0);x.fillRect(300,0,150,H);x.fillRect(480,0,40,H);x.restore();dust(t,55,9)}
 else if(t<CUT[8]){plate('ojos',{...b,zoom:1.35,C:[408,600],dark:.55,boil:2,face:2});screen(t,CUT[7])}
 else if(t<CUT[9]){const u=t-CUT[8],lid=(u>.34&&u<.42)?1:(u>.42&&u<.5)?.5:0;plate('ojos',{...b,face:2,lid,zoom:1.15+.24*u*u+.06*u,C:[404,612-10*u],dolly:.22*u,pan:[20*(u-.5),0],boil:1.9});breath(t,CUT[8]+.12,560,1235,84,-.15);dust(t,50,11);
  if(u>.55){x.fillStyle=`rgba(255,120,40,${.16*ss(.55,.97,u)})`;x.fillRect(0,0,W,H)}}
 else if(t<CUT[10]){const u=t-CUT[9],k=u/1.16,[sx,sy]=sh(20*Math.exp(-u*7));drawEarth(t,640+22*k,610-8*k,980+70*k);
  plate('tierra',{...b,behind:1,C:[392+sx,610+sy],zoom:1.30-.13*eo(k),dolly:.14-.14*k,z0:.5,pan:[24-48*k,0],boil:1.4,flash:u<.04?.5:0});dust(t,60,13,1,'255,200,160')}
 else if(t<CUT[11]){const u=t-CUT[10];drawEarth(t,540,800+20*u,1500+170*u);x.drawImage(bc,0,0);const[sx]=sh(4);
  x.strokeStyle='#ff3b38';x.lineWidth=5;const s=eo(u/.2),r=mix(620,430,s);for(const[a,c]of[[-1,-1],[1,-1],[1,1],[-1,1]]){x.beginPath();x.moveTo(540+a*r,800+c*(r-90));x.lineTo(540+a*r,800+c*r);x.lineTo(540+a*(r-90),800+c*r);x.stroke()}
  if(u>.12){x.fillStyle=Math.floor(u*12)%4<3?'#ff3b38':'#9c1f26';x.fillRect(325,1232,430,66);x.font='600 46px R';x.fillStyle='#fff';x.fillText('TIERRA: SIN SEÑAL',372,1280)}
  hud('POBLACIÓN: 0',398,1720,46,'#ffb39a');dust(t,70,15,1.4,'255,190,140')}
 subs(t)};
window.EV=CUT.map((t,i)=>({t,type:'cut'+i}));init();
