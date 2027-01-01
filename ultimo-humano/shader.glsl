#version 300 es
precision highp float;
uniform sampler2D T,D,B;uniform vec2 R,C,pan;uniform float zoom,dolly,z0,t,ts,jaw,lid,red,dark,behind,boil,glitch,rot,flash;uniform int face;
out vec4 o;const vec2 S=vec2(768.,1344.);
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float lidline=0.;
vec2 warp(vec2 q){ // deformaciones de dibujo: mandíbula y párpados (coordenadas de la placa)
 if(face==1){float w=1.-smoothstep(110.,290.,abs(q.x-395.)),s=(1.-jaw)*108.*w,a=744.,b=850.,e=1015.;
  if(q.y>a&&q.y<b-s)q.y=a+(q.y-a)*(b-a)/(b-s-a);else if(q.y>=b-s&&q.y<e)q.y=b+(q.y-b+s)*(e-b)/(e-b+s);}
 if(face>=2&&lid>0.)for(int i=0;i<2;i++){vec2 c,r;
  if(face==2){c=i==0?vec2(285,516):vec2(530,512);r=vec2(66,42);}else{c=i==0?vec2(187,506):vec2(579,499);r=vec2(108,68);}
  float x=(q.x-c.x)/r.x;if(abs(x)<1.){float k=sqrt(1.-x*x),a=c.y-r.y*k,b=c.y+r.y*.72*k,l=mix(a,b,lid);
   if(q.y>a&&q.y<l){lidline=max(lidline,smoothstep(r.y*.16,r.y*.05,l-q.y));q.y=a-(l-q.y)*.42;}}}
 return q;}
void main(){vec2 p=gl_FragCoord.xy;p.y=R.y-p.y;
 if(glitch>0.){float b=floor(p.y/38.);if(h(vec2(b,floor(t*24.)))<glitch*.5)p.x+=(h(vec2(b,floor(t*24.)+3.))-.5)*150.*glitch;}
 vec2 v=(p-.5*R)/R.y*S.y;float cr=cos(rot),sr=sin(rot);v=mat2(cr,-sr,sr,cr)*v;
 float k=floor(ts);v+=boil*(vec2(n(p/70.+k*7.3),n(p/70.+k*3.1+50.))-.5);
 vec2 q=v/zoom+C;float d=0.;
 for(int i=0;i<7;i++){d=texture(D,warp(q)/S).r;q=(v+pan*(d-z0))/(zoom*(1.+dolly*(d-z0)))+C;}
 lidline=0.;vec2 w=warp(q);d=texture(D,w/S).r;vec3 c=texture(T,w/S).rgb;
 if(lidline>0.)c=mix(c*.92,vec3(.03,.02,.05),lidline);
 if(behind>0.){float m=smoothstep(.085,.05,d);c=mix(c,texture(B,p/R).rgb,m);}
 vec2 e=vec2(5.,0.)/S;vec2 N=vec2(texture(D,w/S-e.xy).r-texture(D,w/S+e.xy).r,texture(D,w/S-e.yx).r-texture(D,w/S+e.yx).r)*14.;
 if(red>0.){float L=dot(N,normalize(vec2(1.,-.25)))+.25*(w.x-384.)/384.,l=dot(c,vec3(.3,.6,.1));   // luz de alarma, corte duro
  float a=smoothstep(.10,.13,L)*step(.1,d),b=1.-smoothstep(.10,.06,d);
  c=mix(c,vec3(1.,.13,.12)*(.18+1.25*l),a*red*.9);c=mix(c,vec3(.85,.05,.08)*(.12+.9*l),b*red*.75);}
 if(behind>0.){float r=step(.4,d)*max(step(texture(D,(w+vec2(7.,-5.))/S).r,.06),step(texture(D,(w+vec2(4.,3.))/S).r,.06));c=mix(c,vec3(1.,.56,.22),r*.95*behind);}
 float g=length((p-.5*R)/R*vec2(1.15,1.));c*=1.-.62*smoothstep(.34,.78,g);c*=dark;c=mix(c,vec3(1.),flash);o=vec4(c,1.);}
