/* Browser-console helpers used while testing: run(seconds) advances the game even in a hidden tab. */
window.run=async s=>{for(let i=0;i<s*60;i++){GAME.tick(1/60);if(i%4===0)await new Promise(r=>setTimeout(r,4));}};
window.until=async(p,max)=>{for(let i=0;i<max*4&&GAME.G.phase!==p;i++)await run(.25);return GAME.G.phase;};
window.killFoe=async()=>{const G=GAME.G;for(let i=0;i<40&&G.phase==='fight';i++){G.me.x=G.foe.x-G.foe.dir*-1*0-1.0*(G.foe.x>=0?1:-1);G.me.y=0;G.foe.hp=Math.min(G.foe.hp,3);G.foe.think=1e9;G.foe.react='';G.foe.inv=0;if(G.me.st==='free')G.me.dir=G.foe.x>G.me.x?1:-1;GAME.pressed.light=1;await run(.1);}};
window.die=async()=>{const G=GAME.G;for(let i=0;i<200&&G.phase==='fight';i++){G.me.hp=Math.min(G.me.hp,1);G.me.inv=0;if(G.foe.st==='free'){G.foe.x=G.me.x+1*(G.me.x>0?-1:1);G.foe.dir=G.me.x>G.foe.x?1:-1;G.foe.start('light');}await run(.1);}};
