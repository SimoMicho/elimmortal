/* Fighter data: poses, moves and enemy brains.  Times are frames at 60 fps.
   reach = distance from the fighter's centre, y = [low, high] of the hit, stun = hitstun, kb = knockback, down = knocks down, launch = pops up */
(function () {
'use strict';
const P = o => o, HP = 100;
const A = { // shared pose library
  guard: { L: [0.12, 0.42, 0.42], R: [-0.12, 0.4, 0.4], c: [.16, 0, 0], h: [0, -.08, -.05], n: [.12, 0, 0], w: [.7, .8, .25] },
  crouch: { h: [0, -.23, 0], s: [.22, 0, 0], c: [.18, 0, 0], n: [-.2, 0, 0], l: [.2, 0, .18], r: [-.2, 0, -.16] },
  hit: { h: [0, -.06, -.12], s: [-.22, .2, 0], c: [-.25, .25, 0], n: [-.38, .2, .12], L: [0.42, 0.28, 0.12], R: [-0.44, 0.18, 0.1], w: [-.8, .5, -.3] },
  air: { h: [0, 0, 0], l: [.15, .20, .12], r: [-.16, .10, -.16], lp: [.5, 0, 0], rp: [.7, 0, 0], L: [0.36, 0.34, 0.22], R: [-0.38, 0.3, 0.2], s: [.12, 0, 0] },
  down: { h: [0, -.36, -.1], H: [-1.45, 0, 0], s: [-.05, 0, 0], c: [-.05, 0, 0], n: [.1, .3, 0], L: [0.5, -0.12, -0.25], R: [-0.5, -0.12, -0.25], l: [.24, .06, .55], r: [-.24, .06, .5], lp: [-1.2, 0, 0], rp: [-1.2, 0, 0], w: [-1, .02, -.4] },
  win: { h: [0, 0, 0], s: [-.08, 0, 0], c: [-.12, 0, 0], n: [-.18, 0, 0], L: [0.34, -0.1, 0.12], R: [-0.47, 0.66, 0.1], w: [.05, 1, .05], l: [.2, 0, .04], r: [-.2, 0, -.04], er: [-1, .1, 0] }
};
const F = {};
/* ---------------------------------------------------------------- MOKINA */
F.mokina = {
  name: 'MOKINA', tag: 'El Inmortal de Evergreen', model: 'mokina', hp: HP, speed: 2.75, jump: 8.6, hw: .36, tall: 1.9, scale: 1, rim: [.55, .42, .75], trail: [.5, .75, 1.6], weaponTip: 1.12, bar: '#e2a21c',
  info: ['Muscles and the Sword of Evergreen', 'Fast, long sword reach, big damage'], quote: '¡Por el poder de Evergreen!',
  stance: { L: [0.25, 0.2, 0.38], R: [-0.33, 0.06, 0.2], w: [-.25, 1, .15], c: [.05, -.12, 0] }, winPose: A.win,
  moves: {
    light: { n: 'Jab', s: 5, a: 4, r: 9, dmg: 4, stun: 16, kb: 2.2, reach: 1.02, y: [.8, 1.7], snd: 'whoosh', fx: 'hit', lunge: 1.2, W: { L: [0.24, 0.15, 0.1], c: [.05, .35, 0], y: [.2, 0, 0] }, S: { L: [0.04, 0.26, 0.74], c: [.16, -.62, 0], h: [0, -.05, .14], l: [.15, 0, .30], y: [.38, 0, 0] } },
    light2: { n: 'Cross', s: 5, a: 4, r: 11, dmg: 5, stun: 18, kb: 3, reach: 1.08, y: [.8, 1.7], snd: 'whoosh', fx: 'hit', lunge: 1.8, W: { R: [-0.3, 0.15, 0.02], c: [.05, -.4, 0] }, S: { R: [-0.04, 0.26, 0.76], w: [-.95, .3, .1], c: [.2, .62, 0], h: [0, -.05, .18], l: [.15, 0, .32], y: [.38, 0, 0] } },
    heavy: { n: 'Bicep Uppercut', s: 10, a: 5, r: 20, dmg: 10, stun: 26, kb: 3, launch: 6.2, reach: 1.0, y: [.6, 2.3], snd: 'whoosh', fx: 'heavy', lunge: 2.6, W: { h: [0, -.24, 0], L: [0.26, -0.22, 0.12], c: [.3, .5, 0], s: [.3, 0, 0], y: [.25, 0, 0] }, S: { h: [0, .10, .16], L: [0.47, 0.8, 0.42], c: [-.2, -.5, 0], s: [-.15, 0, 0], n: [-.3, 0, 0], l: [.14, .04, .24], y: [.4, 0, 0] } },
    weapon: { n: 'Sword Slash', s: 12, a: 6, r: 19, dmg: 11, stun: 24, kb: 5, reach: 1.72, y: [.4, 2.0], snd: 'swing', fx: 'slash', lunge: 1.6, trail: 1, W: { R: [-0.47, 0.62, -0.1], w: [-.2, .5, -1], c: [-.1, -.55, 0], er: [-1, .3, 0], y: [.15, 0, 0] }, S: { R: [0.02, 0.05, 0.62], w: [.25, -.35, 1], c: [.32, .5, 0], h: [0, -.10, .20], l: [.16, 0, .36], y: [.35, 0, 0] } },
    low: { n: 'Sweep', s: 8, a: 5, r: 17, dmg: 7, stun: 20, kb: 2.5, down: 1, reach: 1.25, y: [0, .5], snd: 'swing', fx: 'slash', trail: 1, W: { ...A.crouch, R: [-0.45, -0.15, 0.05], w: [-1, -.1, -.2] }, S: { ...A.crouch, R: [0.05, -0.38, 0.52], w: [.3, -.25, 1], c: [.35, .5, 0], y: [.35, 0, 0] } },
    air: { n: 'Falling Blade', s: 6, a: 14, r: 6, dmg: 9, stun: 22, kb: 3.5, reach: 1.45, y: [-.3, 1.6], air: 1, snd: 'swing', fx: 'slash', trail: 1, W: { ...A.air, R: [-0.47, 0.66, -0.1], w: [0, .4, -1], er: [-1, .3, 0] }, S: { ...A.air, R: [-0.02, -0.02, 0.58], w: [.1, -.75, .8], c: [.4, .3, 0] } },
    special: { n: 'Rayo de Evergreen', s: 17, a: 2, r: 24, spawn: 'wave', snd: 'charge', cost: 0, trail: 1, W: { R: [-0.47, 0.68, 0.05], w: [.05, 1, -.25], c: [-.2, -.2, 0], er: [-1, .2, 0], h: [0, -.02, -.08] }, S: { R: [0, 0.22, 0.68], w: [0, .05, 1], c: [.2, .5, 0], h: [0, -.08, .18], l: [.16, 0, .34], y: [.38, 0, 0] } },
    special2: { n: 'Mustache Charge', s: 13, a: 20, r: 18, dmg: 13, stun: 28, kb: 6.5, down: 1, reach: .85, y: [.2, 2], armor: 1, lunge: 7.5, hold: 1, snd: 'charge', fx: 'heavy', W: { L: [0.47, 0.55, 0.02], R: [-0.47, 0.55, 0.02], el: [1, -.2, 0], er: [-1, -.2, 0], c: [-.2, 0, 0], h: [0, -.08, -.1], w: [-.6, 1, -.4], n: [-.2, 0, 0] }, S: { L: [0.36, 0.1, 0.2], R: [-0.36, 0.02, -0.12], c: [.45, -.55, 0], s: [.35, 0, 0], h: [0, -.12, .16], n: [-.35, .3, 0], w: [-.5, .5, -1], y: [.4, 0, 0] } },
    super: { n: '¡POR EL PODER DE EVERGREEN!', s: 46, a: 40, r: 30, cost: 100, sup: 1, act: 'storm', snd: 'charge', W: { R: [-0.47, 0.72, 0.06], L: [0.38, -0.05, 0.1], w: [0, 1, .02], er: [-1, .1, 0], c: [-.14, 0, 0], n: [-.3, 0, 0], h: [0, .03, 0] }, S: { R: [-0.47, 0.74, 0.08], L: [0.42, 0.3, 0.1], w: [0, 1, .02], er: [-1, .1, 0], c: [-.18, 0, 0], n: [-.35, 0, 0], h: [0, .05, 0] } }
  }
};
/* ---------------------------------------------------------------- CORKY + TRUCK */
F.corky = {
  name: 'CORKY', tag: 'Basura y Navidad', model: 'corky', truck: 1, hp: 115, speed: 2.9, jump: 7.8, hw: .86, tall: 2.3, scale: .92, rim: [.4, .6, .5], trail: [.5, .5, .55], bar: '#23a34a',
  info: ['Fights from the white truck', 'Garbage bags, bumper rams, extra health'], quote: '¡Hoy es día de basura!',
  stance: { L: [0.26, 0.24, 0.36], R: [-0.27, 0.2, 0.34], w: [0, 1, 0] }, winPose: { ...A.win, L: [0.47, 0.66, 0.1], el: [1, .1, 0] },
  moves: {
    light: { n: 'Bag Swat', s: 6, a: 5, r: 9, dmg: 5, stun: 17, kb: 2.6, reach: 1.42, y: [.6, 2.3], snd: 'whoosh', fx: 'hit', lunge: 1.4, bag: 1, W: { R: [-0.4, 0.5, -0.1], c: [0, -.5, 0], er: [-1, .3, 0] }, S: { R: [0.05, 0.05, 0.75], c: [.4, .6, 0], s: [.25, 0, 0], y: [.25, 0, 0], T: [0, .05, 0] } },
    light2: { n: 'Backhand Bag', s: 6, a: 5, r: 11, dmg: 5, stun: 18, kb: 3.2, reach: 1.46, y: [.6, 2.3], snd: 'whoosh', fx: 'hit', lunge: 1.8, bag: 2, W: { L: [0.4, 0.5, -0.1], c: [0, .5, 0], el: [1, .3, 0] }, S: { L: [-0.05, 0.05, 0.75], c: [.4, -.6, 0], s: [.25, 0, 0], y: [.25, 0, 0], T: [0, .05, 0] } },
    heavy: { n: 'Bumper Ram', s: 11, a: 8, r: 20, dmg: 11, stun: 26, kb: 6, reach: 1.38, y: [0, 1.3], snd: 'engine', fx: 'heavy', lunge: 7, W: { c: [-.2, 0, 0], h: [0, 0, -.1], T: [0, -.10, -.25] }, S: { c: [.35, 0, 0], L: [0.2, 0.1, 0.5], R: [-0.2, 0.1, 0.5], T: [0, .08, .15], y: [.3, 0, 0] } },
    weapon: { n: 'Dumpster Slam', s: 14, a: 6, r: 20, dmg: 12, stun: 26, kb: 4, down: 1, reach: 1.62, y: [.2, 2.4], snd: 'whoosh', fx: 'splat', bag: 3, lunge: 1.5, W: { L: [0.47, 0.82, -0.1], R: [-0.47, 0.82, -0.1], el: [1, .3, 0], er: [-1, .3, 0], c: [-.3, 0, 0], T: [0, -.12, 0] }, S: { L: [0.1, -0.08, 0.75], R: [-0.1, -0.08, 0.75], c: [.6, 0, 0], s: [.4, 0, 0], y: [.25, 0, 0], T: [0, .10, .05] } },
    low: { n: 'Hubcap Skid', s: 8, a: 6, r: 16, dmg: 7, stun: 20, kb: 3, down: 1, reach: 1.34, y: [0, .6], snd: 'engine', fx: 'hit', lunge: 4, W: { ...A.crouch, T: [-.04, -.03, 0] }, S: { ...A.crouch, T: [-.05, .05, .1], y: [.45, 0, 0] } },
    air: { n: 'Truck Drop', s: 5, a: 18, r: 6, dmg: 10, stun: 24, kb: 4, down: 1, reach: 1.15, y: [-.6, 1.2], air: 1, snd: 'engine', fx: 'heavy', W: { L: [0.47, 0.6, 0.1], R: [-0.47, 0.6, 0.1], T: [0, -.25, 0] }, S: { L: [0.47, 0.6, 0.2], R: [-0.47, 0.6, 0.2], T: [0, .22, 0] } },
    special: { n: 'Garbage Toss', s: 14, a: 2, r: 20, spawn: 'bag', snd: 'whoosh', bag: 1, W: { R: [-0.47, 0.66, -0.25], c: [-.25, -.4, 0], er: [-1, .3, 0], T: [0, -.03, 0] }, S: { R: [0, 0.35, 0.7], c: [.35, .5, 0], y: [.25, 0, 0], T: [0, .03, 0] } },
    special2: { n: 'Wheelie Crusher', s: 16, a: 8, r: 24, dmg: 14, stun: 28, kb: 4.5, down: 1, reach: 1.42, y: [0, 2.2], armor: 1, lunge: 6, snd: 'engine', fx: 'heavy', W: { c: [-.2, 0, 0], L: [0.2, 0.3, 0.4], R: [-0.2, 0.3, 0.4], T: [.30, -.72, 0] }, S: { c: [.4, 0, 0], L: [0.2, 0.2, 0.5], R: [-0.2, 0.2, 0.5], T: [0, .12, .2], y: [.3, 0, 0] } },
    super: { n: '¡DÍA DE BASURA!', s: 40, a: 70, r: 26, cost: 100, sup: 1, act: 'garbage', snd: 'horn', W: { L: [0.47, 0.72, 0.05], R: [-0.47, 0.72, 0.05], el: [1, .1, 0], er: [-1, .1, 0], c: [-.2, 0, 0], n: [-.3, 0, 0], T: [0, -.1, 0] }, S: { L: [0.47, 0.66, 0.2], R: [-0.3, 0.5, 0.4], c: [.2, 0, 0], T: [0, .02, .05], y: [.3, 0, 0] } }
  }
};
/* ---------------------------------------------------------------- CHIMICHANGA PELUDO */
F.chimichanga = {
  name: 'CHIMICHANGA PELUDO', tag: 'Fried, furry and furious', model: 'chimichanga', hp: 115, speed: 1.9, jump: 7.6, hw: .46, tall: 2.1, scale: 1.12, rim: [.9, .45, .2], trail: [1.3, .6, .2], bar: '#c9742a', quote: '¡RAAAAAH! ¡Te voy a dar SALSA!',
  stance: { L: [0.42, 0.3, 0.34], R: [-0.42, 0.26, 0.3], el: [1, -.1, -.3], er: [-1, -.1, -.3], s: [.2, 0, 0], c: [.12, 0, 0], n: [-.2, 0, 0], l: [.24, 0, .12], r: [-.24, 0, -.12] }, winPose: { L: [0.45, 0.62, 0.15], R: [-0.45, 0.62, 0.15], el: [1, .1, 0], er: [-1, .1, 0], c: [-.25, 0, 0], n: [-.3, 0, 0] },
  moves: {
    light: { n: 'Claw', s: 12, a: 5, r: 18, dmg: 6, stun: 17, kb: 3, reach: 1.22, y: [.4, 2], snd: 'whoosh', fx: 'slash', lunge: 2.2, W: { R: [-0.55, 0.5, -0.05], c: [0, -.6, 0], er: [-1, .3, 0] }, S: { R: [0.15, 0.02, 0.72], c: [.3, .7, 0], h: [0, -.05, .18], l: [.2, 0, .34], y: [.35, 0, 0] } },
    heavy: { n: 'Double Claw', s: 20, a: 7, r: 26, dmg: 11, stun: 26, kb: 6, down: 1, reach: 1.3, y: [.2, 2.2], snd: 'roar', fx: 'heavy', lunge: 3.2, W: { L: [0.47, 0.8, -0.1], R: [-0.47, 0.8, -0.1], el: [1, .3, 0], er: [-1, .3, 0], c: [-.35, 0, 0], n: [-.2, 0, 0] }, S: { L: [0.1, -0.02, 0.72], R: [-0.1, -0.02, 0.72], c: [.5, 0, 0], s: [.35, 0, 0], h: [0, -.12, .22], y: [.35, 0, 0] } },
    leap: { n: 'Belly Flop', s: 16, a: 34, r: 30, dmg: 13, stun: 28, kb: 5, down: 1, reach: .85, y: [-.5, 1.6], leap: [4.6, 8.2], snd: 'roar', fx: 'heavy', W: { ...A.crouch, L: [0.5, 0.1, 0.1], R: [-0.5, 0.1, 0.1] }, S: { L: [0.6, 0.4, 0.3], R: [-0.6, 0.4, 0.3], l: [.25, .25, -.3], r: [-.25, .25, -.3], s: [.6, 0, 0], c: [.3, 0, 0], n: [-.6, 0, 0] } },
    special: { n: 'Mini Chimis', s: 18, a: 2, r: 26, spawn: 'chimi', snd: 'whoosh', W: { R: [-0.47, 0.7, -0.25], c: [-.2, -.5, 0], er: [-1, .3, 0] }, S: { R: [0.05, 0.3, 0.7], c: [.3, .5, 0], y: [.25, 0, 0] } },
    special2: { n: 'Salsa Breath', s: 26, a: 44, r: 26, dmg: 3, every: 11, stun: 14, kb: 2.2, reach: 2.4, y: [.6, 1.9], breath: 1, snd: 'roar', fx: 'fire', W: { c: [-.4, 0, 0], n: [-.4, 0, 0], L: [0.5, 0.1, -0.1], R: [-0.5, 0.1, -0.1] }, S: { c: [.35, 0, 0], n: [.02, 0, 0], L: [0.5, 0.05, -0.2], R: [-0.5, 0.05, -0.2], h: [0, -.08, .1], y: [.42, 0, 0] } }
  },
  ai: { think: 30, block: .24, near: ['light', 'light', 'heavy', 'heavy'], mid: ['leap', 'special2', null, null], far: ['special', 'special', 'leap', null], jump: .06 }
};
/* ---------------------------------------------------------------- OMAN */
F.oman = {
  name: 'OMAN', tag: 'The one under the hood', model: 'oman', hp: 75, speed: 1.6, jump: 7, hw: .36, tall: 1.9, scale: 1, rim: [.9, .15, .25], trail: [1.5, .2, .2], weaponTip: .9, bar: '#b3202e', quote: 'You think this is my real body? Je, je, je…', next: 'oman2', float: 1,
  stance: { L: [0.28, 0.2, 0.34], R: [-0.36, 0.04, 0.26], w: [-.06, 1, .10], s: [.2, 0, 0], c: [.18, 0, 0], n: [-.22, 0, 0] }, winPose: { ...A.win },
  moves: {
    light: { n: 'Staff Poke', s: 12, a: 5, r: 18, dmg: 6, stun: 18, kb: 4, reach: 1.45, y: [.4, 1.8], snd: 'whoosh', fx: 'zap', lunge: 1.5, trail: 1, W: { R: [-0.35, 0.3, -0.05], w: [0, .4, 1], c: [0, -.4, 0] }, S: { R: [0, 0.15, 0.68], w: [.05, .05, 1], c: [.3, .5, 0], y: [.35, 0, 0] } },
    special: { n: 'Curse Orb', s: 22, a: 2, r: 28, spawn: 'orb', snd: 'zap', W: { R: [-0.47, 0.62, 0.05], L: [0.47, 0.55, 0.1], w: [0, 1, .1], c: [-.2, 0, 0] }, S: { R: [-0.15, 0.3, 0.55], L: [0.1, 0.35, 0.6], w: [-.1, .8, .7], c: [.2, 0, 0] } },
    special2: { n: 'Grave Fire', s: 26, a: 2, r: 34, spawn: 'pillars', snd: 'charge', W: { R: [-0.47, 0.75, 0.05], w: [0, 1, 0], c: [-.2, 0, 0], er: [-1, .1, 0] }, S: { R: [-0.15, 0.02, 0.35], w: [0, 1, .05], c: [.4, 0, 0], h: [0, -.1, 0] } },
    blink: { n: 'Vanish', s: 14, a: 2, r: 16, act: 'blink', snd: 'zap', W: { L: [0.1, 0.4, 0.3], R: [-0.1, 0.4, 0.3], c: [.3, 0, 0] }, S: { L: [0.5, 0.4, 0.1], R: [-0.5, 0.4, 0.1] } }
  },
  ai: { think: 30, block: .22, near: ['light', 'blink', 'light', 'special2'], mid: ['special', 'special2', 'light'], far: ['special', 'special', 'special2', 'blink'], jump: .02, keep: 3 }
};
F.oman2 = {
  name: 'OMAN EL ETERNO', tag: 'Awakened', model: 'oman2', hp: 125, speed: 2.6, jump: 8.6, hw: .44, tall: 2.1, scale: 1.16, rim: [1, .3, .2], trail: [1.7, .7, .2], weaponTip: 1.05, bar: '#d8901f', quote: '¡SOY OMAN… EL ETERNO!',
  stance: { L: [0.34, 0.2, 0.38], R: [-0.42, 0.06, 0.2], w: [-.3, 1, .1] }, winPose: { ...A.win, L: [0.5, 0.4, 0.1] },
  moves: {
    light: { n: 'Khopesh', s: 12, a: 5, r: 16, dmg: 7, stun: 19, kb: 3.6, reach: 1.75, y: [.4, 2], snd: 'swing', fx: 'slash', trail: 1, lunge: 2.2, W: { R: [-0.5, 0.5, -0.05], w: [-1, .5, -.4], c: [0, -.6, 0], er: [-1, .3, 0] }, S: { R: [0.12, 0.1, 0.68], w: [.5, 0, 1], c: [.25, .7, 0], y: [.35, 0, 0], l: [.18, 0, .34] } },
    heavy: { n: 'Pharaoh Cleave', s: 22, a: 6, r: 26, dmg: 13, stun: 26, kb: 6, down: 1, reach: 1.85, y: [0, 2.4], snd: 'swing', fx: 'slash', trail: 1, lunge: 3.6, W: { R: [-0.47, 0.82, -0.15], w: [0, .4, -1], er: [-1, .3, 0], c: [-.35, -.2, 0], h: [0, .04, 0] }, S: { R: [0, -0.05, 0.65], w: [.05, -.4, 1], c: [.5, .3, 0], s: [.3, 0, 0], h: [0, -.14, .2], y: [.35, 0, 0] } },
    dash: { n: 'Cobra Rush', s: 16, a: 18, r: 22, dmg: 10, stun: 24, kb: 5, down: 1, reach: 1.2, y: [.3, 2], hold: 1, lunge: 8.5, snd: 'charge', fx: 'heavy', trail: 1, W: { L: [0.4, 0.1, -0.1], R: [-0.45, 0.1, -0.1], c: [.1, 0, 0], h: [0, -.15, -.12] }, S: { L: [0.05, 0.3, 0.75], R: [-0.4, 0.1, -0.3], w: [-.4, .3, -1], c: [.45, -.6, 0], s: [.3, 0, 0], h: [0, -.12, .2], y: [.4, 0, 0] } },
    special: { n: 'Eyes of Doom', s: 20, a: 2, r: 24, spawn: 'eyes', snd: 'zap', W: { L: [0.5, 0.3, -0.05], R: [-0.5, 0.3, -0.05], c: [-.3, 0, 0], n: [-.3, 0, 0] }, S: { L: [0.5, 0.1, -0.2], R: [-0.5, 0.1, -0.2], c: [.3, 0, 0], n: [.1, 0, 0], y: [.35, 0, 0] } },
    special2: { n: 'Tomb Fire', s: 24, a: 2, r: 28, spawn: 'pillars', snd: 'charge', W: { L: [0.5, 0.7, 0.05], R: [-0.5, 0.7, 0.05], el: [1, .1, 0], er: [-1, .1, 0], w: [0, 1, 0], c: [-.25, 0, 0] }, S: { L: [0.4, -0.1, 0.35], R: [-0.4, -0.1, 0.35], w: [0, -.3, 1], c: [.45, 0, 0], h: [0, -.15, 0] } }
  },
  ai: { think: 21, block: .36, near: ['light', 'light', 'heavy', 'light'], mid: ['dash', 'heavy', 'special', 'dash'], far: ['special', 'special2', 'dash', null], jump: .07 }
};
/* ---------------------------------------------------------------- EL SKELEPEPINO */
F.pepino = {
  name: 'EL SKELEPEPINO', tag: 'The cucumber who stole Christmas', model: 'pepino', hp: 155, speed: 2.6, jump: 8.6, hw: .42, tall: 2.3, scale: 1.12, rim: [.45, .9, .25], trail: [.6, 1.6, .3], weaponTip: .8, bar: '#5fae2e', quote: '¡Christmas is PICKLED! ¡Mua-ja-ja-ja!', rage: .4,
  stance: { L: [0.34, 0.24, 0.36], R: [-0.4, 0.06, 0.26], w: [-.1, 1, .12], s: [.12, 0, 0], n: [-.1, 0, 0] }, winPose: { ...A.win, L: [0.5, 0.45, 0.1], c: [-.3, 0, 0], n: [-.35, 0, 0] },
  moves: {
    light: { n: 'Cane Crack', s: 11, a: 5, r: 15, dmg: 7, stun: 18, kb: 3.6, reach: 1.6, y: [.4, 2], snd: 'swing', fx: 'slash', trail: 1, lunge: 2.2, W: { R: [-0.5, 0.5, -0.05], w: [-1, .6, -.3], c: [0, -.6, 0], er: [-1, .3, 0] }, S: { R: [0.1, 0.1, 0.68], w: [.5, .1, 1], c: [.25, .7, 0], y: [.35, 0, 0], l: [.16, 0, .32] } },
    low: { n: 'Hook Sweep', s: 14, a: 5, r: 20, dmg: 8, stun: 20, kb: 2, down: 1, reach: 1.6, y: [0, .5], snd: 'swing', fx: 'hit', trail: 1, W: { ...A.crouch, R: [-0.5, -0.1, 0], w: [-1, -.1, -.3] }, S: { ...A.crouch, R: [0.1, -0.32, 0.55], w: [.4, -.2, 1], c: [.3, .6, 0], y: [.35, 0, 0] } },
    heavy: { n: 'Pickle Smash', s: 21, a: 6, r: 25, dmg: 14, stun: 28, kb: 6, down: 1, reach: 1.7, y: [0, 2.4], snd: 'swing', fx: 'heavy', trail: 1, lunge: 3.8, W: { L: [0.47, 0.78, -0.05], R: [-0.47, 0.82, -0.15], w: [0, .5, -1], el: [1, .3, 0], er: [-1, .3, 0], c: [-.35, 0, 0], h: [0, .04, 0] }, S: { L: [0.05, 0.05, 0.6], R: [-0.03, -0.05, 0.66], w: [0, -.35, 1], c: [.5, 0, 0], s: [.3, 0, 0], h: [0, -.14, .2], y: [.35, 0, 0] } },
    leap: { n: 'Gherkin Drop', s: 13, a: 32, r: 20, dmg: 12, stun: 26, kb: 4, down: 1, reach: .95, y: [-.5, 1.6], leap: [4.6, 9], snd: 'laugh', fx: 'heavy', trail: 1, W: { ...A.crouch }, S: { ...A.air, R: [-0.1, 0, 0.5], w: [0, -1, .3], c: [.4, 0, 0] } },
    special: { n: 'Cucumber Missile', s: 16, a: 2, r: 20, spawn: 'cuke', snd: 'whoosh', W: { L: [0.35, 0.5, -0.2], c: [-.1, .5, 0], el: [1, .2, 0] }, S: { L: [0.02, 0.28, 0.74], c: [.25, -.6, 0], y: [.35, 0, 0] } },
    special2: { n: 'Vines of Evergreen', s: 24, a: 2, r: 26, spawn: 'vines', snd: 'laugh', W: { R: [-0.47, 0.78, 0.02], w: [0, 1, 0], er: [-1, .1, 0], c: [-.25, 0, 0], n: [-.2, 0, 0] }, S: { R: [-0.12, 0, 0.4], w: [0, 1, .05], c: [.4, 0, 0], h: [0, -.12, 0] } },
    super: { n: '¡TORMENTA DE PEPINOS!', s: 46, a: 70, r: 30, sup: 1, act: 'cukerain', snd: 'laugh', W: { R: [-0.47, 0.8, 0.05], L: [0.47, 0.7, 0.05], w: [0, 1, 0], el: [1, .1, 0], er: [-1, .1, 0], c: [-.3, 0, 0], n: [-.4, 0, 0] }, S: { R: [-0.47, 0.75, 0.1], L: [0.45, 0.65, 0.1], w: [0, 1, 0], el: [1, .1, 0], er: [-1, .1, 0], c: [-.35, 0, 0], n: [-.45, 0, 0] } }
  },
  ai: { think: 18, block: .42, near: ['light', 'light', 'low', 'heavy'], mid: ['heavy', 'leap', 'special', 'leap'], far: ['special', 'special2', 'special', 'leap'], jump: .08 }
};
const BATTLES = [
  { enemy: 'chimichanga', stage: 'street', title: 'BATTLE 1', place: '95th Street, Evergreen Parque', lines: [['chimichanga', '¡RAAAAH! No Christmas on my block!'], ['hero', { mokina: 'You need a shave, a napkin, and a beating.', corky: 'Looks like today\'s pickup is extra large.' }]] },
  { enemy: 'oman', stage: 'castle', title: 'BATTLE 2', place: 'The Gates of Evergreen Castle', lines: [['oman', 'Go home, old friend. The gate is closed for Christmas… forever.'], ['hero', { mokina: 'I have a sword and a mustache. Open the gate.', corky: 'I have a truck, viejo. I don\'t need the gate open.' }]] },
  { enemy: 'pepino', stage: 'throne', title: 'FINAL BATTLE', place: 'The Cucumber Throne', lines: [['pepino', 'Every present in Evergreen is MINE! I will pickle Christmas in a jar!'], ['hero', { mokina: 'I am Mokina. I am immortal. And I hate cucumbers.', corky: 'You know what I do with old cucumbers? Tuesday pickup.' }]] }
];
const STAGES = {
  street: { model: 'stage_street', sunDir: [-.45, .8, .75], sun: [1.10, 1.0, 1.15], sky: [.36, .33, .66], gnd: [.18, .15, .24], fog: [.10, .06, .22], fogD: .010, rim: [.5, .4, .9], skyTop: [.05, .035, .20], skyLow: [.52, .20, .50], cloud: [.36, .20, .55], stars: 1, bolt: .25, snow: 1,
    lights: [{ p: [-4.3, 2.4, -4.2], c: [2.6, 1.6, .7], r: 7 }, { p: [2.4, 2.4, -4.6], c: [2.6, 1.6, .7], r: 7 }, { p: [7.9, 4.2, -1.6], c: [2.6, 2.0, 1.2], r: 8 }, { p: [-9.2, 4.2, -1.6], c: [2.6, 2.0, 1.2], r: 8 }, { p: [0, 3.6, -3.4], c: [.9, .3, .7], r: 6 }] },
  castle: { model: 'stage_castle', sunDir: [.5, .85, .7], sun: [1.15, 1.10, 1.5], sky: [.40, .46, .80], gnd: [.13, .28, .20], fog: [.17, .13, .36], fogD: .011, rim: [.35, .9, .5], skyTop: [.06, .03, .22], skyLow: [.40, .12, .52], cloud: [.42, .20, .70], stars: .3, bolt: 1, snow: .7,
    lights: [{ p: [-2.7, 1.9, -4.9], c: [.6, 2.8, .5], r: 6, fl: 1 }, { p: [2.7, 1.9, -4.9], c: [.6, 2.8, .5], r: 6, fl: 1 }, { p: [0, 2.2, -9.0], c: [.7, 4.2, .9], r: 9 }, { p: [-3.6, 6.6, -6.6], c: [.4, 1.8, .6], r: 8 }, { p: [3.6, 6.6, -6.6], c: [.4, 1.8, .6], r: 8 }, { p: [-9.4, 1.8, -3.3], c: [.6, 2.4, .5], r: 5, fl: 1 }, { p: [9.4, 1.8, -3.3], c: [.6, 2.4, .5], r: 5, fl: 1 }] },
  throne: { model: 'stage_throne', sunDir: [-.35, .9, .75], sun: [1.10, .95, 1.25], sky: [.40, .33, .66], gnd: [.16, .24, .16], fog: [.09, .06, .18], fogD: .014, rim: [.5, .95, .4], skyTop: [.05, .02, .16], skyLow: [.3, .1, .4], cloud: [.4, .2, .6], stars: 0, bolt: .4, snow: 0,
    lights: [{ p: [-1.9, 1.9, -4.3], c: [.7, 2.8, .5], r: 6, fl: 1 }, { p: [1.9, 1.9, -4.3], c: [.7, 2.8, .5], r: 6, fl: 1 }, { p: [0, 3.4, -5.6], c: [.6, 2.6, .8], r: 7 }, { p: [-7.8, 4.4, -7.6], c: [1.6, .9, 3.4], r: 9 }, { p: [7.8, 4.4, -7.6], c: [1.6, .9, 3.4], r: 9 }, { p: [-7.8, 1.9, -4.2], c: [.6, 2.4, .5], r: 5, fl: 1 }, { p: [7.8, 1.9, -4.2], c: [.6, 2.4, .5], r: 5, fl: 1 }, { p: [3.8, 1.0, -5.2], c: [.6, 1.9, .3], r: 4 }] }
};
window.DATA = { A, F, BATTLES, STAGES };
})();
