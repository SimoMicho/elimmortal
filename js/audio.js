/* Music (the two songs) + synthesised sound effects. */
(function () {
'use strict';
let ac, out, noise, muted = false; const mus = {}; let cur = null;
for (const [k, f] of [['intro', 'mokina-el-inmortal'], ['fight', 'muchachos-de-evergreen']]) { const a = new Audio('assets/music/' + f + '.mp3'); a.loop = true; a.preload = 'auto'; a.volume = 0; mus[k] = a; }
// iPhone and iPad ignore <audio>.volume, so there the songs go through gain nodes. (Not elsewhere: browsers silence that route on file://.)
const probe = new Audio(); probe.volume = .5; const fixedVol = Math.abs(probe.volume - .5) > .01, gains = {}, level = {}; let primed = 0;
const setVol = (k, v) => { level[k] = v; if (gains[k]) gains[k].gain.value = v; else mus[k].volume = v; };
function unlock() { if (!ac) { try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch (e) { } ac = new (window.AudioContext || window.webkitAudioContext)(); out = ac.createGain(); out.gain.value = CONFIG.sfxVolume; const cp = ac.createDynamicsCompressor(); out.connect(cp); cp.connect(ac.destination); noise = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; } if (fixedVol && !gains.intro) for (const k in mus) { const g = gains[k] = ac.createGain(); g.gain.value = 0; ac.createMediaElementSource(mus[k]).connect(g); g.connect(ac.destination); } wake(); }
function wake() { if (ac && ac.state !== 'running' && ac.state !== 'closed') { const p = ac.resume(); if (p) p.catch(() => { }); } }
// called from a real tap: mobile browsers only let a song start later if it was started by a tap once
function prime() { unlock(); if (primed++) return; for (const k in mus) { const p = mus[k].play(); if (p) p.then(() => { if (k !== cur) mus[k].pause(); }).catch(() => { }); } }
function music(k, restart) { if (cur === k && !restart) return; cur = k; const a = mus[k]; if (a) { if (restart || a.paused) try { a.currentTime = 0; } catch (e) { } const p = a.play(); if (p) p.catch(() => { }); } }
let duck = 1; function tick(dt) { for (const k in mus) { const a = mus[k], t = (k === cur && !muted) ? CONFIG.musicVolume * duck : 0, v = level[k] || 0; setVol(k, Math.max(0, Math.min(1, v + Math.max(-dt * .9, Math.min(dt * .9, t - v))))); if (k !== cur && cur && level[k] < .005 && !a.paused) a.pause(); } }
const env = (g, t, a, d, v) => { g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(.0001, t + a + d); };
function N(f0, f1, d, v, q, type, at) { const t = ac.currentTime + (at || 0), s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = noise; f.type = type || 'bandpass'; f.Q.value = q || 1; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + d); env(g, t, .004, d, v); s.connect(f); f.connect(g); g.connect(out); s.start(t, Math.random()); s.stop(t + d + .1); }
function T(f0, f1, d, v, type, at, vib) { const t = ac.currentTime + (at || 0), o = ac.createOscillator(), g = ac.createGain(); o.type = type || 'sine'; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + d); env(g, t, .005, d, v); if (vib) { const l = ac.createOscillator(), lg = ac.createGain(); l.frequency.value = vib; lg.gain.value = f0 * .12; l.connect(lg); lg.connect(o.frequency); l.start(t); l.stop(t + d); } o.connect(g); g.connect(out); o.start(t); o.stop(t + d + .1); }
const S = {
  whoosh: () => N(500, 1800, .14, .25, 1.2), swing: () => { N(700, 3200, .18, .3, 2); T(900, 300, .12, .03, 'triangle'); },
  hit: () => { N(900, 150, .12, .9, .7, 'lowpass'); T(170, 50, .13, .8); }, heavy: () => { N(1600, 90, .25, 1.1, .6, 'lowpass'); T(130, 32, .3, 1.1); T(75, 30, .35, .7, 'square'); },
  slash: () => { N(5000, 1500, .16, .5, 3); T(2300, 1500, .28, .12, 'triangle'); N(800, 120, .14, .8, .7, 'lowpass'); }, block: () => { T(520, 340, .1, .3, 'square'); N(2600, 900, .09, .4, 2); },
  jump: () => T(190, 380, .13, .18, 'triangle'), land: () => N(300, 70, .12, .5, .7, 'lowpass'), zap: () => { for (let i = 0; i < 5; i++) N(6000 - i * 700, 900, .07, .35, 4, 'bandpass', i * .035); T(1500, 90, .35, .18, 'sawtooth'); },
  thunder: () => { N(3500, 200, .18, 1, .4, 'lowpass'); N(260, 40, 1.6, 1.1, .4, 'lowpass', .06); }, roar: () => { T(120, 62, .9, .5, 'sawtooth', 0, 23); T(180, 80, .8, .3, 'square', .02, 31); N(700, 250, .9, .5, .8); },
  laugh: () => { for (let i = 0; i < 6; i++) T(300 - i * 18, 190 - i * 14, .12, .28, 'sawtooth', i * .15, 28); }, horn: () => { T(392, 390, .28, .22, 'sawtooth'); T(494, 492, .28, .22, 'sawtooth'); T(392, 390, .5, .22, 'sawtooth', .36); T(494, 492, .5, .22, 'sawtooth', .36); },
  engine: () => { T(60, 150, .6, .5, 'sawtooth', 0, 18); N(220, 520, .6, .3, 1); }, splat: () => { N(1300, 160, .22, .9, 1.4, 'lowpass'); T(240, 70, .16, .35, 'triangle'); for (let i = 0; i < 3; i++) T(1800 + i * 500, 1500, .07, .07, 'square', .04 + i * .05); },
  charge: () => { T(120, 900, .7, .25, 'sawtooth', 0, 12); N(300, 5000, .7, .3, 3); }, ko: () => { N(2500, 60, .8, 1.3, .5, 'lowpass'); T(110, 24, 1, 1.2); T(220, 40, .8, .4, 'square'); },
  bell: () => [0, .09, .18].forEach((t, i) => { T(2100 + i * 280, 2090 + i * 280, .5, .12, 'sine', t); T(5300 + i * 500, 5290, .25, .05, 'sine', t); }), ui: () => { T(660, 660, .07, .16, 'square'); T(990, 990, .1, .14, 'square', .06); }, start: () => [262, 330, 392, 523, 659, 784].forEach((f, i) => T(f, f, .2, .18, 'square', i * .06)),
  gong: () => { T(98, 94, 1.6, .7, 'triangle'); T(147, 141, 1.2, .3); N(1500, 200, .5, .3, 1); }, lose: () => [392, 370, 349, 262].forEach((f, i) => T(f, f * .97, .42, .25, 'sawtooth', i * .32, 6)), win: () => [523, 523, 523, 659, 784, 659, 784, 1047].forEach((f, i) => T(f, f, .18, .2, 'square', i * .11))
};
window.SND = { unlock, prime, level, music, tick, sfx: n => { if (ac && !muted && S[n]) S[n](); }, setDuck: v => duck = v, toggle: () => (muted = !muted), get muted() { return muted; }, tracks: mus };
document.addEventListener('visibilitychange', () => { if (document.hidden) { for (const k in mus) mus[k].pause(); } else if (cur && ac) { wake(); const p = mus[cur].play(); if (p) p.catch(() => { }); } });
})();
