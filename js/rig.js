/* Pose solver: poses are hand / foot targets plus body rotations; arms and legs are solved with two-bone IK. */
(function () {
'use strict';
const { V, M } = ENG;
// h hips offset, H hips rot, s spine rot, c chest rot, n head rot, L/R hand targets from the chest, l/r feet, lp/rp foot pitch, w weapon direction, y extra yaw, el/er elbow hints, t whole-body tilt, T truck [lift, pitch]
const BASE = { h: [0, -.05, 0], H: [0, 0, 0], s: [.06, 0, 0], c: [.05, 0, 0], n: [-.05, 0, 0], L: [.24, .16, .36], R: [-.26, .10, .30], l: [.16, 0, .13], r: [-.17, 0, -.13], lp: [0, 0, 0], rp: [0, 0, 0], w: [-.15, 1, .35], y: [0, 0, 0], el: [.5, -.6, -.5], er: [-.5, -.6, -.5], t: [0, 0, 0], T: [0, 0, 0] };
const KEYS = Object.keys(BASE);
const pose = (o, from) => { const p = {}; for (const k of KEYS) p[k] = ((o && o[k]) || (from || BASE)[k]).slice(); return p; };
const mix = (a, b, k) => { for (const q of KEYS) { const x = a[q], y = b[q]; for (let i = 0; i < 3; i++) x[i] += (y[i] - x[i]) * k; } };
const rot3 = (R, v) => M.dir(R, v);
const orth = (p, d) => { let q = V.sub(p, V.mul(d, V.dot(p, d))); if (V.len(q) < 1e-3) q = Math.abs(d[1]) < .9 ? V.sub([0, 1, 0], V.mul(d, d[1])) : V.sub([0, 0, 1], V.mul(d, d[2])); return V.norm(q); };
function align(d0, p0, d1, p1) { const a = orth(p0, d0), b = orth(p1, d1); return M.mul(M.basis(d1, b, V.cross(d1, b)), M.tr(M.basis(d0, a, V.cross(d0, a)))); }
function ik(S, T, a, b, pole, st) { let d = V.sub(T, S), l = V.len(d); const mx = (a + b) * st; if (l > mx) { d = V.mul(d, mx / l); l = mx; } if (l > (a + b) * .999) { const k = l / ((a + b) * .999); a *= k; b *= k; } l = Math.max(l, Math.abs(a - b) + .02); const n = V.norm(d), c = Math.max(-1, Math.min(1, (a * a + l * l - b * b) / (2 * a * l))), q = orth(pole, n), e = V.add(S, V.add(V.mul(n, a * c), V.mul(q, a * Math.sqrt(1 - c * c)))); return [e, V.add(S, V.mul(n, l)), V.norm(V.sub(e, S)), V.norm(V.sub(V.add(S, V.mul(n, l)), e)), q]; }
class Rig {
  constructor(model) { this.model = model; this.j = {}; model.joints.forEach(([n, p, r], i) => this.j[n] = { i, p, r }); this.skin = new Float32Array(320); this.pos = {}; this.rot = {}; }
  put(n, R, p) { const j = this.j[n], r = j.r, o = j.i * 16, m = this.skin; m.set(R, o); m[o + 12] = p[0] - (R[0] * r[0] + R[4] * r[1] + R[8] * r[2]); m[o + 13] = p[1] - (R[1] * r[0] + R[5] * r[1] + R[9] * r[2]); m[o + 14] = p[2] - (R[2] * r[0] + R[6] * r[1] + R[10] * r[2]); this.pos[n] = p; this.rot[n] = R; }
  off(a, b) { return V.sub(this.j[b].r, this.j[a].r); }
  solve(p) {
    const I = M.id(); this.put('root', I, [0, 0, 0]); let R = M.euler(p.H), q = V.add(this.j.hips.r, p.h); this.put('hips', R, q);
    let prev = 'hips'; for (const [n, k] of [['spine', p.s], ['chest', p.c], ['head', p.n]]) { q = V.add(q, rot3(R, this.off(prev, n))); R = M.mul(R, M.euler(k)); this.put(n, R, q); prev = n; }
    const RC = this.rot.chest, pc = this.pos.chest;
    for (const [s, t, pole] of [['L', p.L, p.el], ['R', p.R, p.er]]) {
      const S = V.add(pc, rot3(RC, this.off('chest', 'arm' + s))), a = this.off('arm' + s, 'fore' + s), b = this.off('fore' + s, 'hand' + s), k = ik(S, V.add(pc, t), V.len(a), V.len(b), pole, 1.3), d0 = V.norm(a), p0 = [0, 0, -1];
      this.put('arm' + s, align(d0, p0, k[2], k[4]), S); const F = align(d0, p0, k[3], k[4]); this.put('fore' + s, F, k[0]); this.put('hand' + s, F, k[1]);
    }
    for (const [s, t, fp] of [['L', p.l, p.lp], ['R', p.r, p.rp]]) {
      const S = V.add(this.pos.hips, rot3(this.rot.hips, this.off('hips', 'leg' + s))), a = this.off('leg' + s, 'shin' + s), b = this.off('shin' + s, 'foot' + s), fy = this.j['foot' + s].r[1], k = ik(S, [t[0], t[1] + fy, t[2]], V.len(a), V.len(b), [t[0] * .8, .1, 1], 1.25);
      this.put('leg' + s, align([0, -1, 0], [0, 0, 1], k[2], k[4]), S); this.put('shin' + s, align([0, -1, 0], [0, 0, 1], k[3], k[4]), k[0]); this.put('foot' + s, M.euler([fp[0], fp[1] + (s === 'L' ? .15 : -.15), fp[2]]), k[1]);
    }
    if (this.j.weapon) { const d = V.norm(p.w); this.put('weapon', align([0, 1, 0], [1, 0, 0], d, V.cross(d, [1, 0, 0])), this.pos.handR); }
    return this.skin;
  }
}
window.RIG = { BASE, KEYS, pose, mix, Rig };
})();
