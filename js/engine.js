/* Small WebGL2 renderer. No libraries, so the game runs from a double-clicked index.html and from any web folder. */
(function () {
'use strict';
const V = {
  add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mul: (a, s) => [a[0] * s, a[1] * s, a[2] * s],
  dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  len: a => Math.hypot(a[0], a[1], a[2]), norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, lerp: (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]
};
const M = {
  id: () => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]),
  mul(a, b) { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; },
  trs(p, e, s) { const r = M.euler(e || [0, 0, 0]); s = s === undefined ? 1 : s; const S = Array.isArray(s) ? s : [s, s, s]; for (let c = 0; c < 3; c++) for (let k = 0; k < 3; k++) r[c * 4 + k] *= S[c]; r[12] = p[0]; r[13] = p[1]; r[14] = p[2]; return r; },
  euler(e) { // Y * X * Z
    const [x, y, z] = e, cx = Math.cos(x), sx = Math.sin(x), cy = Math.cos(y), sy = Math.sin(y), cz = Math.cos(z), sz = Math.sin(z);
    return new Float32Array([cy * cz + sy * sx * sz, cx * sz, -sy * cz + cy * sx * sz, 0, -cy * sz + sy * sx * cz, cx * cz, sy * sz + cy * sx * cz, 0, sy * cx, -sx, cy * cx, 0, 0, 0, 0, 1]);
  },
  basis(x, y, z) { return new Float32Array([x[0], x[1], x[2], 0, y[0], y[1], y[2], 0, z[0], z[1], z[2], 0, 0, 0, 0, 1]); },
  tr(m) { const o = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) o[i * 4 + j] = m[j * 4 + i]; return o; },
  pt: (m, p) => [m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]],
  dir: (m, p) => [m[0] * p[0] + m[4] * p[1] + m[8] * p[2], m[1] * p[0] + m[5] * p[1] + m[9] * p[2], m[2] * p[0] + m[6] * p[1] + m[10] * p[2]],
  persp(f, a, n, r) { const t = 1 / Math.tan(f / 2); return new Float32Array([t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (r + n) / (n - r), -1, 0, 0, 2 * r * n / (n - r), 0]); },
  ortho(w, h, n, f) { return new Float32Array([1 / w, 0, 0, 0, 0, 1 / h, 0, 0, 0, 0, -2 / (f - n), 0, 0, 0, -(f + n) / (f - n), 1]); },
  look(e, t, roll) { const z = V.norm(V.sub(e, t)); let u = [Math.sin(roll || 0), Math.cos(roll || 0), 0]; const x = V.norm(V.cross(u, z)), y = V.cross(z, x); return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -V.dot(x, e), -V.dot(y, e), -V.dot(z, e), 1]); }
};
const VS = `#version 300 es
precision highp float;
layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in vec2 aU; layout(location=3) in vec4 aC; layout(location=4) in uvec4 aJ; layout(location=5) in vec4 aW;
uniform mat4 uVP,uM,uJ[20]; uniform vec3 uC; uniform float uE,uOut; uniform bool uSkin; uniform vec2 uRes;
out vec3 vP,vN,vL; out vec2 vU; out vec4 vC;
void main(){ vec4 p=vec4(uC+aP*uE,1.); vec3 n=aN; vL=p.xyz;
 if(uSkin){ mat4 S=uJ[aJ.x]*aW.x+uJ[aJ.y]*aW.y+uJ[aJ.z]*aW.z+uJ[aJ.w]*aW.w; p=S*p; p/=p.w; n=mat3(S)*n; }
 p=uM*p; n=mat3(uM)*n; vP=p.xyz; vN=n; vU=aU; vC=aC; gl_Position=uVP*p;
 if(uOut>0.){ vec4 q=uVP*vec4(normalize(n),0.); vec2 d=normalize(q.xy+1e-6)*uOut*2./uRes*(aU.y>.96&&aU.y<.98?0.:1.); gl_Position.xy+=d*gl_Position.w; gl_Position.z+=.0008*gl_Position.w; }
}`;
const FS = `#version 300 es
precision highp float; precision highp sampler2DShadow;
in vec3 vP,vN,vL; in vec2 vU; in vec4 vC; out vec4 o;
uniform vec3 uEye,uSunD,uSunC,uSky,uGnd,uFog,uRim,uTint; uniform vec4 uFlash; uniform float uFogD,uT,uAlpha,uDis; uniform bool uTex,uChar; uniform sampler2D uImg; uniform sampler2DShadow uSh; uniform mat4 uLVP; uniform vec4 uPL[8]; uniform vec3 uPC[8]; uniform bool uSil; uniform vec4 uBlob[2];
float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec2 brick(vec3 p,vec3 n,vec2 s){ vec3 a=abs(n); vec2 q=a.z>=a.x&&a.z>=a.y?p.xy:(a.x>=a.y?p.zy:p.xz); q/=s; float r=floor(q.y); q.x+=.5*mod(r,2.); vec2 f=fract(q); vec2 w=fwidth(q)*1.2; vec2 e=.045*vec2(s.y/s.x,1.)*1.2; vec2 b=smoothstep(e-w*.5,e+w+.02,f)*smoothstep(e-w*.5,e+w+.02,1.-f); float far=clamp(max(w.x,w.y)*1.6,0.,1.); return vec2(mix(b.x*b.y,.85,far),h3(vec3(floor(q),r))); }
void main(){
 if(uSil){ o=vec4(uFlash.rgb,uAlpha); return; }
 vec3 N=normalize(vN); if(!gl_FrontFacing) N=-N; vec3 a=vC.rgb*vC.rgb; float em=1.-vC.a,gl=.3,me=0.;
 if(uTex){ vec3 t=texture(uImg,vU).rgb; a*=pow(t,vec3(2.2))*(uChar?.80:1.); gl=.28; } else { gl=vU.x; me=1.-vU.y; /* glTF flips v */ } bool hr=uChar&&!uTex&&me>.02&&me<.04; if(hr) me=0.;
 if(uDis>0.){ float d=ns(vL*9.)*.6+ns(vL*23.)*.4; if(d<uDis) discard; em=max(em,smoothstep(uDis+.09,uDis,d)); a=mix(a,vec3(1.,.25,.1),smoothstep(uDis+.09,uDis,d)); }
 if(!uChar&&!uTex&&gl<.085){
  if(gl<.02){ vec2 b=brick(vP,N,vec2(.95,.48)); a*=(.42+.58*b.x)*(.80+.36*b.y)*(.82+.36*ns(vP*3.1)); gl=.22; }
  else if(gl<.04){ float n=ns(vP*2.3)*.5+ns(vP*9.)*.3; a*=(.86+.25*n)*.62; float s=h3(floor(vP*70.)); a+=step(.9965,s)*.5; gl=.35; }
  else if(gl<.06){ vec2 b=brick(vP,N,vec2(.30,.105)); a=mix(vec3(.30,.27,.25)*.6,a*(.75+.5*b.y),b.x); gl=.12; }
  else { a*=.75+.5*ns(vP*vec3(4.,18.,18.)); gl=.15; }
 }
 vec3 E=normalize(uEye-vP); vec4 s=uLVP*vec4(vP+N*.03,1.); vec3 q=s.xyz*.5+.5; float sh=1.;
 if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.&&q.z<1.){ sh=0.; float bias=.0012; for(int i=-1;i<2;i++)for(int j=-1;j<2;j++) sh+=texture(uSh,vec3(q.xy+vec2(i,j)/2048.*1.3,q.z-bias)); sh/=9.; vec2 e=min(q.xy,1.-q.xy); sh=mix(1.,sh,smoothstep(0.,.06,min(e.x,e.y))); }
 float nl=dot(N,uSunD), d=uChar?smoothstep(-.12,.55,nl):max(nl,0.); d*=sh; float pw=mix(6.,140.,gl*gl); vec3 H=normalize(uSunD+E);
 vec3 L=mix(uGnd,uSky,N.y*.5+.5)*(uChar?.72:.44); vec3 sp=uSunC*pow(max(dot(N,H),0.),pw)*gl*sh*step(0.,nl)*1.2; L+=uSunC*d*(uChar?1.0:.74);
 for(int i=0;i<8;i++){ vec3 r=uPL[i].xyz-vP; float D=length(r); r/=D; float at=max(0.,1.-D/uPL[i].w); at*=at; float k=max(0.,dot(N,r)*.8+.2); L+=uPC[i]*k*at; sp+=uPC[i]*at*pow(max(dot(N,normalize(r+E)),0.),pw)*gl; }
 if(!uChar){ L*=mix(.66,1.,sh); for(int i=0;i<2;i++){ vec2 b=(vP.xz-uBlob[i].xy)/vec2(uBlob[i].z,uBlob[i].z*.55); L*=1.-uBlob[i].w*smoothstep(1.,.15,length(b))*step(.3,N.y)*smoothstep(.5,.2,vP.y); } }
 vec3 F=mix(vec3(.05),a,me); float fr=pow(1.-max(dot(N,E),0.),4.); vec3 R=reflect(-E,N); vec3 env=mix(uGnd,uSky*1.8+uSunC*.12,smoothstep(-.3,.6,R.y));
 if(hr) sp*=.35; vec3 c=a*L*(1.-me*.65)*(uTex?1.:uChar?.92:.98)+sp*mix(vec3(1.),a*2.2,me)+env*(F*me*1.6+fr*gl*(hr?.05:.32));
 if(uChar){ float r=pow(1.-max(dot(N,E),0.),2.6); c+=uRim*r*(hr?.10:1.)*(.35+.65*smoothstep(-.3,.6,N.y+.4*abs(N.x))); }
 c=mix(c*uTint,a*2.0*max(uTint,vec3(.6)),em); c=mix(c,uFlash.rgb,uFlash.a);
 float fg=1.-exp(-max(0.,length(uEye-vP)-7.)*uFogD); c=mix(c,uFog,uChar?fg*.3:fg*(1.-em*.6)); o=vec4(c,uAlpha);
}`;
const QV = `#version 300 es
out vec2 u; void main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); u=p*.5+.5; gl_Position=vec4(p,.99999,1.); }`;
const SKY = `#version 300 es
precision highp float; in vec2 u; out vec4 o; uniform vec3 uR,uU,uF,uA,uB,uCl; uniform vec2 uK; uniform float uT,uBolt,uBx,uStar;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float f(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+vec2(1.7,9.2);a*=.5;}return s;}
void main(){ vec3 d=normalize(uF+uR*(u.x*2.-1.)*uK.x+uU*(u.y*2.-1.)*uK.y); float y=d.y; vec2 p=d.xz/(abs(y)+.22);
 float a=f(p*1.3+vec2(uT*.02,0.)),b=f(p*2.6+a*2.2-vec2(uT*.035,.0)); vec3 c=mix(uB,uA,smoothstep(-.05,.62,y)); c=mix(c,uCl,smoothstep(.42,.82,b)*.8); c*=.62+.7*a;
 vec2 g=d.xy*140./max(.2,abs(d.z)); float st=step(.9975,h(floor(g)))*smoothstep(.55,.3,b)*uStar; c+=st*(.6+.4*sin(uT*3.+h(floor(g))*40.));
 if(uBolt>0.){ float az=d.x/max(.15,abs(d.z)); float w=0.; float x=uBx; for(int i=0;i<5;i++){ float k=pow(2.,float(i)); x+=(n(vec2(y*9.*k+uBx*37.,float(i)*7.))-.5)*.30/k; } float t=abs(az-x); w=.0035/(t+.0012)*smoothstep(.02,.10,y); float x2=x+(y-.42)*.55*step(y,.42)+(n(vec2(y*40.,3.))-.5)*.05; w+=.0016/(abs(az-x2)+.001)*step(y,.42)*smoothstep(.12,.2,y); c+=vec3(.75,.7,1.)*min(w,3.)*uBolt+vec3(.32,.22,.6)*uBolt*(.35+a*.6); }
 o=vec4(max(c,0.),1.); }`;
const PV = `#version 300 es
precision highp float; layout(location=0) in vec4 aA; layout(location=1) in vec4 aC; layout(location=2) in vec4 aX; uniform mat4 uVP; uniform vec3 uR,uU; out vec2 q; out vec4 c; flat out float k; out float vAdd;
void main(){ vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; q=p; c=aC; k=aX.w; vAdd=aX.z; float s=sin(aX.x),r=cos(aX.x); vec2 e=vec2(p.x*aX.y,p.y); e=vec2(e.x*r-e.y*s,e.x*s+e.y*r)*aA.w; gl_Position=uVP*vec4(aA.xyz+uR*e.x+uU*e.y,1.); }`;
const PF = `#version 300 es
precision highp float; in vec2 q; in vec4 c; flat in float k; in float vAdd; out vec4 o; uniform float uT;
void main(){ float r=length(q),a; if(k<.5) a=smoothstep(1.,0.,r); else if(k<1.5) a=smoothstep(1.,.3,abs(q.y))*smoothstep(1.,.2,abs(q.x)); else if(k<2.5) a=smoothstep(.12,0.,abs(r-.82))+.15*smoothstep(1.,.0,r)*step(r,.9);
 else if(k<3.5){ float t=atan(q.y,q.x); a=smoothstep(.1,0.,r-(.32+.62*pow(abs(cos(t*4.)),6.))); } else { float t=atan(q.y,q.x); float n=fract(sin(dot(floor(q*4.),vec2(12.9,78.2)))*43758.5); a=smoothstep(1.,.35,r+.25*sin(t*5.+k)*.5)*(.75+.25*n); }
 a=clamp(a,0.,1.)*c.a; if(a<.004) discard; o=vec4(c.rgb*a,a*(1.-vAdd)); }`;
const TV = `#version 300 es
precision highp float; layout(location=0) in vec3 aP; layout(location=1) in vec4 aC; uniform mat4 uVP; out vec4 c; void main(){ c=aC; gl_Position=uVP*vec4(aP,1.); }`;
const TF = `#version 300 es
precision highp float; in vec4 c; out vec4 o; void main(){ o=vec4(c.rgb*c.a,0.); }`;
const DOWN = `#version 300 es
precision highp float; in vec2 u; out vec4 o; uniform sampler2D uImg; uniform vec2 uPx; uniform float uTh;
void main(){ vec3 c=vec3(0.); for(int i=0;i<4;i++){ vec2 d=(vec2(i&1,i>>1)*2.-1.)*uPx; c+=min(texture(uImg,u+d).rgb,vec3(12.)); } c*=.25; if(uTh>0.){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(uTh,uTh+.9,l); } o=vec4(c,1.); }`;
const UP = `#version 300 es
precision highp float; in vec2 u; out vec4 o; uniform sampler2D uImg; uniform vec2 uPx; void main(){ vec3 c=texture(uImg,u).rgb*4.; for(int i=0;i<4;i++){ vec2 d=(vec2(i&1,i>>1)*2.-1.)*uPx; c+=texture(uImg,u+d).rgb*2.; } for(int i=0;i<4;i++){ vec2 d=i<2?vec2(float(i)*4.-2.,0.):vec2(0.,float(i)*4.-10.); c+=texture(uImg,u+d*uPx).rgb; } o=vec4(c/16.,1.); }`;
const FIN = `#version 300 es
precision highp float; in vec2 u; out vec4 o; uniform sampler2D uImg,uBl; uniform vec4 uFl; uniform float uCa,uSat,uT; uniform vec2 uCen;
vec3 A(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){ vec2 d=u-uCen; vec3 c; if(uCa>.001){ c=vec3(0.); for(int i=0;i<6;i++){ float k=float(i)/6.; c+=vec3(texture(uImg,u-d*uCa*(k+.15)).r,texture(uImg,u-d*uCa*k).g,texture(uImg,u-d*uCa*max(0.,k-.1)).b)/6.; } } else c=texture(uImg,u).rgb;
 c+=texture(uBl,u).rgb*.10; c=A(c*.74); c=pow(c,vec3(1./2.2)); float l=dot(c,vec3(.3,.6,.1)); c=mix(vec3(l),c,uSat); c=mix(c,c*c*(3.-2.*c),.25); vec2 v=u-.5; c*=1.-dot(v,v)*.75; c=mix(c,uFl.rgb,uFl.a); c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9,78.2))+uT)*43758.5)-.5)/255.; o=vec4(c,1.); }`;

let gl, P = {}, W = 0, H = 0, fb = {}, shTex, shFb, quadVao, partVao, partBuf, trVao, trBuf, scale = 1;
const models = {}, MAXP = 2600, pdata = new Float32Array(MAXP * 12), tdata = new Float32Array(6000 * 7);
function prog(v, f) {
  const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error('Shader: ' + gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error('Link: ' + gl.getProgramInfoLog(p));
  const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n.replace('[0]', '')] = gl.getUniformLocation(p, n); } return { p, u };
}
function tex(w, h, int, fmt, type, filt) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, int, w, h, 0, fmt, type, null); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filt); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filt); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; }
function target(w, h) { const t = tex(w, h, HF.i, gl.RGBA, HF.t, gl.LINEAR), f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h }; }
let HF;
function init(canvas) {
  gl = canvas.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: false }); if (!gl) throw new Error('This browser has no WebGL 2, which the game needs.');
  HF = gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float') ? { i: gl.RGBA16F, t: gl.HALF_FLOAT } : { i: gl.RGBA8, t: gl.UNSIGNED_BYTE }; gl.getExtension('OES_texture_float_linear');
  P.main = prog(VS, FS); P.sky = prog(QV, SKY); P.part = prog(PV, PF); P.trail = prog(TV, TF); P.down = prog(QV, DOWN); P.up = prog(QV, UP); P.fin = prog(QV, FIN);
  shTex = tex(2048, 2048, gl.DEPTH_COMPONENT24, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL);
  shFb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, shFb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, shTex, 0);
  quadVao = gl.createVertexArray(); partVao = gl.createVertexArray(); partBuf = gl.createBuffer(); gl.bindVertexArray(partVao); gl.bindBuffer(gl.ARRAY_BUFFER, partBuf); gl.bufferData(gl.ARRAY_BUFFER, pdata.byteLength, gl.DYNAMIC_DRAW);
  for (let i = 0; i < 3; i++) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 48, i * 16); gl.vertexAttribDivisor(i, 1); }
  trVao = gl.createVertexArray(); trBuf = gl.createBuffer(); gl.bindVertexArray(trVao); gl.bindBuffer(gl.ARRAY_BUFFER, trBuf); gl.bufferData(gl.ARRAY_BUFFER, tdata.byteLength, gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 28, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 28, 12); gl.bindVertexArray(null);
}
function resize(w, h) {
  if (w === W && h === H) return; W = w; H = h; for (const k in fb) { const f = fb[k]; if (Array.isArray(f)) f.forEach(x => { gl.deleteTexture(x.t); gl.deleteFramebuffer(x.f); }); else { if (f.t) gl.deleteTexture(f.t); (f.r || []).forEach(r => gl.deleteRenderbuffer(r)); gl.deleteFramebuffer(f.f); } }
  const s = Math.min(4, (gl.getInternalformatParameter(gl.RENDERBUFFER, HF.i, gl.SAMPLES) || [0])[0] || 0), ms = { f: gl.createFramebuffer(), r: [gl.createRenderbuffer(), gl.createRenderbuffer()] }; gl.bindFramebuffer(gl.FRAMEBUFFER, ms.f);
  gl.bindRenderbuffer(gl.RENDERBUFFER, ms.r[0]); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, s, HF.i, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, ms.r[0]);
  gl.bindRenderbuffer(gl.RENDERBUFFER, ms.r[1]); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, s, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, ms.r[1]);
  fb = { ms, hdr: target(w, h), bl: [] }; let a = w, b = h; for (let i = 0; i < 6; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); fb.bl.push(target(a, b)); }
}
async function load(name) {
  if (models[name]) return models[name]; const src = window.MODELS[name]; if (!src) throw new Error('Missing model ' + name);
  if (typeof DecompressionStream === 'undefined') throw new Error('this browser is too old for the game. On iPhone or iPad, update to iOS 16.4 or later.');
  const s = atob(src.data), z = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) z[i] = s.charCodeAt(i); src.data = null;
  const raw = await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); const m = { name, joints: src.meta.joints, meshes: [] }; window.MODELS[name] = null;
  for (const q of src.meta.meshes) {
    const vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(raw, q.v, q.n * 28), gl.STATIC_DRAW);
    const at = (l, n, t, nz, o) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, t, nz, 28, o); }; at(0, 4, gl.UNSIGNED_SHORT, true, 0); at(1, 4, gl.BYTE, true, 8); at(2, 2, gl.UNSIGNED_SHORT, true, 12); at(3, 4, gl.UNSIGNED_BYTE, true, 16); gl.enableVertexAttribArray(4); gl.vertexAttribIPointer(4, 4, gl.UNSIGNED_BYTE, 28, 20); at(5, 4, gl.UNSIGNED_BYTE, true, 24);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint8Array(raw, q.i, q.ni * 4), gl.STATIC_DRAW); gl.bindVertexArray(null);
    const o = { vao, n: q.ni, c: q.c, e: q.e, tex: null };
    if (q.img) { const bm = await createImageBitmap(new Blob([new Uint8Array(raw, q.img[0], q.img[1])], { type: q.img[2] })); o.tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, o.tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, bm); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); const an = gl.getExtension('EXT_texture_filter_anisotropic'); if (an) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 8); }
    m.meshes.push(o);
  }
  return models[name] = m;
}
const particles = [], trails = [];
function draw(items, pass) {
  const p = P.main, u = p.u;
  for (const it of items) {
    if (pass === 'shadow' && it.noShadow) continue; if (pass === 'outline' && (!it.outline || it.dissolve > 0)) continue;
    gl.uniformMatrix4fv(u.uM, false, it.m); gl.uniform1i(u.uSkin, it.skin ? 1 : 0); if (it.skin) gl.uniformMatrix4fv(u.uJ, false, it.skin); gl.uniform1i(u.uChar, it.char ? 1 : 0);
    gl.uniform1f(u.uOut, pass === 'outline' ? it.outline * H / 900 : 0); gl.uniform1i(u.uSil, pass === 'outline' ? 1 : 0); gl.uniform1f(u.uAlpha, it.alpha === undefined ? 1 : it.alpha); gl.uniform1f(u.uDis, it.dissolve || 0);
    if (pass === 'outline') { const c = it.outCol || [.012, .008, .02]; gl.uniform4f(u.uFlash, c[0], c[1], c[2], 1); } else { const f = it.flash || [0, 0, 0, 0]; gl.uniform4f(u.uFlash, f[0], f[1], f[2], f[3]); const t = it.tint || [1, 1, 1]; gl.uniform3f(u.uTint, t[0], t[1], t[2]); }
    for (const q of it.model.meshes) { gl.uniform3f(u.uC, q.c[0], q.c[1], q.c[2]); gl.uniform1f(u.uE, q.e); gl.uniform1i(u.uTex, q.tex ? 1 : 0); if (q.tex) { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, q.tex); } gl.bindVertexArray(q.vao); gl.drawElements(gl.TRIANGLES, q.n, gl.UNSIGNED_INT, 0); }
  }
}
function fsq(p, t, set) { gl.bindFramebuffer(gl.FRAMEBUFFER, t ? t.f : null); gl.viewport(0, 0, t ? t.w : W, t ? t.h : H); gl.useProgram(p.p); set(p.u); gl.bindVertexArray(quadVao); gl.drawArrays(gl.TRIANGLES, 0, 3); }
/* scene: {items, cam:{eye,at,fov,roll}, env:{...}, time, fx:{flash,ca,sat,cen}} */
function render(sc) {
  const e = sc.env, cam = sc.cam, u = P.main.u, view = M.look(cam.eye, cam.at, cam.roll), pr = M.persp(cam.fov, W / H, .1, 160), VP = M.mul(pr, view);
  const R = [view[0], view[4], view[8]], U = [view[1], view[5], view[9]], Fw = [-view[2], -view[6], -view[10]], sd = V.norm(e.sunDir), c0 = [sc.focus || 0, 1.5, 0], LVP = M.mul(M.ortho(9, 6, .5, 40), M.look(V.add(c0, V.mul(sd, 18)), c0));
  gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.disable(gl.BLEND); gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK); gl.useProgram(P.main.p); gl.uniform1i(u.uImg, 0); gl.uniform1i(u.uSh, 1); gl.uniform2f(u.uRes, W, H);
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, null); gl.bindFramebuffer(gl.FRAMEBUFFER, shFb); gl.viewport(0, 0, 2048, 2048); gl.clear(gl.DEPTH_BUFFER_BIT); gl.uniformMatrix4fv(u.uVP, false, LVP); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(2, 3); gl.colorMask(false, false, false, false); draw(sc.items, 'shadow'); gl.colorMask(true, true, true, true); gl.disable(gl.POLYGON_OFFSET_FILL);
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, shTex); gl.bindFramebuffer(gl.FRAMEBUFFER, fb.ms.f); gl.viewport(0, 0, W, H); gl.clearColor(e.fog[0], e.fog[1], e.fog[2], 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.uniformMatrix4fv(u.uVP, false, VP); gl.uniformMatrix4fv(u.uLVP, false, LVP); gl.uniform3fv(u.uEye, cam.eye); gl.uniform3fv(u.uSunD, sd); const b = sc.bolt || 0; gl.uniform3fv(u.uSunC, e.sun.map(x => x * (1 + b * .5))); gl.uniform3fv(u.uSky, e.sky.map((x, i) => x + b * [.25, .2, .45][i])); gl.uniform3fv(u.uGnd, e.gnd); gl.uniform3fv(u.uFog, e.fog); gl.uniform1f(u.uFogD, e.fogD); gl.uniform3fv(u.uRim, e.rim); gl.uniform1f(u.uT, sc.time); const bl = new Float32Array(8); (sc.blobs || []).slice(0, 2).forEach((b, i) => bl.set(b, i * 4)); for (let i = 0; i < 2; i++) if (!bl[i * 4 + 2]) bl[i * 4 + 2] = 1; gl.uniform4fv(u.uBlob, bl);
  const pl = new Float32Array(32), pc = new Float32Array(24); (sc.lights || []).slice(0, 8).forEach((l, i) => { pl.set([l.p[0], l.p[1], l.p[2], l.r], i * 4); pc.set(l.c, i * 3); }); for (let i = (sc.lights || []).length; i < 8; i++) pl[i * 4 + 3] = .001; gl.uniform4fv(u.uPL, pl); gl.uniform3fv(u.uPC, pc);
  const op = sc.items.filter(i => i.alpha === undefined || i.alpha >= 1), al = sc.items.filter(i => i.alpha < 1); draw(op, 'main'); gl.cullFace(gl.FRONT); draw(op, 'outline'); gl.cullFace(gl.BACK);
  if (!sc.noSky) { gl.depthFunc(gl.LEQUAL); gl.depthMask(false); gl.useProgram(P.sky.p); const s = P.sky.u, t = Math.tan(cam.fov / 2); gl.uniform3fv(s.uR, R); gl.uniform3fv(s.uU, U); gl.uniform3fv(s.uF, Fw); gl.uniform2f(s.uK, t * W / H, t); gl.uniform3fv(s.uA, e.skyTop); gl.uniform3fv(s.uB, e.skyLow); gl.uniform3fv(s.uCl, e.cloud); gl.uniform1f(s.uT, sc.time); gl.uniform1f(s.uBolt, b); gl.uniform1f(s.uBx, sc.boltX || 0); gl.uniform1f(s.uStar, e.stars || 0); gl.bindVertexArray(quadVao); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.depthMask(true); gl.depthFunc(gl.LESS); }
  gl.enable(gl.BLEND); if (al.length) { gl.useProgram(P.main.p); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE); draw(al, 'main'); }
  gl.depthMask(false); gl.disable(gl.CULL_FACE);
  let tn = 0; for (const t of trails) { const q = t.pts; for (let i = 1; i < q.length && tn < 5990; i++) { const a = q[i - 1], c = q[i], f0 = a.l, f1 = c.l; const put = (p, f, k) => { tdata.set([p[0], p[1], p[2], t.c[0], t.c[1], t.c[2], f * k], tn * 7); tn++; }; put(a.a, f0, .05); put(a.b, f0, 1); put(c.a, f1, .05); put(c.a, f1, .05); put(a.b, f0, 1); put(c.b, f1, 1); } }
  if (tn) { gl.useProgram(P.trail.p); gl.blendFunc(gl.ONE, gl.ONE); gl.uniformMatrix4fv(P.trail.u.uVP, false, VP); gl.bindVertexArray(trVao); gl.bindBuffer(gl.ARRAY_BUFFER, trBuf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, tdata.subarray(0, tn * 7)); gl.drawArrays(gl.TRIANGLES, 0, tn); }
  let n = 0; for (const q of particles) { if (n >= MAXP) break; const f = q.life / q.max, a = q.fade ? Math.min(1, f * q.fade) : f; pdata.set([q.p[0], q.p[1], q.p[2], q.s * (q.grow ? 1 + (1 - f) * q.grow : 1), q.c[0], q.c[1], q.c[2], (q.a === undefined ? 1 : q.a) * a, q.rot || 0, q.str || 1, q.add === undefined ? 1 : q.add, q.k || 0], n * 12); n++; }
  if (n) { gl.useProgram(P.part.p); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.uniformMatrix4fv(P.part.u.uVP, false, VP); gl.uniform3fv(P.part.u.uR, R); gl.uniform3fv(P.part.u.uU, U); gl.bindVertexArray(partVao); gl.bindBuffer(gl.ARRAY_BUFFER, partBuf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, pdata.subarray(0, n * 12)); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n); }
  gl.depthMask(true); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST);
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER, fb.ms.f); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, fb.hdr.f); gl.blitFramebuffer(0, 0, W, H, 0, 0, W, H, gl.COLOR_BUFFER_BIT, gl.NEAREST);
  gl.activeTexture(gl.TEXTURE0); let s = fb.hdr; for (let i = 0; i < 6; i++) { const t = fb.bl[i], z = s; fsq(P.down, t, q => { gl.bindTexture(gl.TEXTURE_2D, z.t); gl.uniform1i(q.uImg, 0); gl.uniform2f(q.uPx, .5 / t.w, .5 / t.h); gl.uniform1f(q.uTh, i ? 0 : 1.05); }); s = t; }
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); for (let i = 5; i > 0; i--) fsq(P.up, fb.bl[i - 1], q => { gl.bindTexture(gl.TEXTURE_2D, fb.bl[i].t); gl.uniform1i(q.uImg, 0); gl.uniform2f(q.uPx, 1 / fb.bl[i].w, 1 / fb.bl[i].h); }); gl.disable(gl.BLEND);
  const fx = sc.fx || {}; fsq(P.fin, null, q => { gl.bindTexture(gl.TEXTURE_2D, fb.hdr.t); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, fb.bl[0].t); gl.uniform1i(q.uImg, 0); gl.uniform1i(q.uBl, 1); const f = fx.flash || [0, 0, 0, 0]; gl.uniform4f(q.uFl, f[0], f[1], f[2], f[3]); gl.uniform1f(q.uCa, fx.ca || 0); gl.uniform1f(q.uSat, fx.sat === undefined ? 1.12 : fx.sat); gl.uniform2f(q.uCen, .5, .5); gl.uniform1f(q.uT, sc.time % 10); });
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, null); return VP;
}
window.ENG = { V, M, init, resize, load, render, models, particles, trails, size: () => [W, H], gl: () => gl };
})();
