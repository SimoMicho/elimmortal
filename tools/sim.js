/* Paste in the browser console: plays bot-vs-enemy fights without drawing, to check balance. */
window.simFight=async(b,h,skill)=>{const G=GAME.G;G.battle=b;G.hero=h;G.chances=1;await GAME.story();GAME.setPhase('fight');const m=G.me,f=G.foe;m.st='free';f.st='free';let fr=0;const H=GAME.held,P=GAME.pressed,used={};
while(fr++<60*140){if(G.phase==='trans'){f.shape('oman2');f.hp=f.maxhp=100;f.set('free');f.inv=30;G.slow=1;G.focusOn=null;GAME.setPhase('fight');G.clock=Math.max(G.clock,80);}if(G.phase!=='fight')break;
const gap=Math.abs(m.x-f.x)-f.d.hw,to=f.x>m.x?'r':'l';for(const k in H)H[k]=0;const threat=f.st==='atk'&&gap<(f.mv.reach||0)+.5&&f.f<f.mv.s+f.mv.a;if(threat&&m._b===undefined)m._b=Math.random()<skill;if(!threat)m._b=undefined;
if(m._b)H.block=1;else if(gap>1.1){H[to]=1;if(Math.random()<.012)P.special=1;if(Math.random()<.004)H.u=1;}else if(Math.random()<.10*(.5+skill))P[['light','light','heavy','weapon','special2'][Math.random()*5|0]]=1;if(m.meter>=100&&gap<2.5&&Math.random()<.05)P.super=1;
if(f.st==='atk'&&f.f===1)used[f.mk]=(used[f.mk]||0)+1;GAME.step();if(!isFinite(m.x+f.x+m.hp+f.hp))throw new Error('NaN');}
for(const k in H)H[k]=0;return{w:f.hp<=0||f.dead?1:0,t:fr/60,mh:m.hp|0,fh:f.hp|0,used};};
window.simAll=async(n)=>{const out={};for(const b of[0,1,2])for(const h of['mokina','corky'])for(const s of[.3,.7]){let w=0,t=0,u={};for(let i=0;i<n;i++){const r=await simFight(b,h,s);w+=r.w;t+=r.t;for(const k in r.used)u[k]=(u[k]||0)+r.used[k];}out[b+h+s]=w+'/'+n+' '+(t/n|0)+'s '+(s===.3?JSON.stringify(u):'');}return out;};
