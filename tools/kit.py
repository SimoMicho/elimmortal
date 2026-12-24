"""Mesh toolkit used inside Blender: signed-distance "clay" sculpting (surface nets), hard-surface
primitives, hair clumps, skin weights, AO bake, .blend + .glb output.   Blender axes: +X = character's
left, -Y = forward, +Z up."""
import bpy, os, sys, math, base64
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import headshape as hs
from headshape import ss
rng = np.random.RandomState(7); DETAIL = 1.22
A = np.array

def lin(c):
    c = A(c, float)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def hexc(h):
    return tuple(int(h[i:i + 2], 16) / 255. for i in (0, 2, 4))
def rotm(e):
    x, y, z = [math.radians(v) for v in e]
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return A([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]).dot(A([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])).dot(A([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))
def basis(d, up=(0, 0, 1)):
    """matrix with columns (side, other, d)"""
    d = A(d, float); d /= np.linalg.norm(d); u = A(up, float)
    if abs(d.dot(u)) > .95: u = A([0, 1., 0])
    s = np.cross(u, d); s /= np.linalg.norm(s)
    return np.stack([s, np.cross(d, s), d], 1)
def vnoise(p, f=1., seed=0):
    q = p * f; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                n = (i[..., 0] + a) * 374761 + (i[..., 1] + b) * 668265 + (i[..., 2] + c) * 974711 + seed * 1013
                n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffff
                h = ((n ^ (n >> 16)) & 0xffff) / 65535.
                out = out + h * (t[..., 0] if a else 1 - t[..., 0]) * (t[..., 1] if b else 1 - t[..., 1]) * (t[..., 2] if c else 1 - t[..., 2])
    return out * 2 - 1

# ---------- SDF primitives ----------
def E(c, r, col=None, bone=None, rot=(0, 0, 0), k=None, op='+'):
    r = A(r if np.ndim(r) else (r, r, r), float)
    return dict(t='e', c=A(c, float), r=r, R=rotm(rot) if not isinstance(rot, np.ndarray) else rot, col=col, bone=bone, k=k, op=op)
def C(a, b, ra, rb=None, col=None, bone=None, k=None, op='+'):
    return dict(t='c', a=A(a, float), b=A(b, float), ra=ra, rb=ra if rb is None else rb, col=col, bone=bone, k=k, op=op)
def B(c, h, rd=.01, col=None, bone=None, rot=(0, 0, 0), k=None, op='+'):
    return dict(t='b', c=A(c, float), h=A(h, float), rd=rd, R=rotm(rot), col=col, bone=bone, k=k, op=op)
def F(fn, col=None, bone=None, k=None, op='+', bb=None):
    return dict(t='f', fn=fn, col=col, bone=bone, k=k, op=op, bb=bb)
def dist(q, p):
    if q['t'] == 'e':
        l = (p - q['c']).dot(q['R']); k0 = np.linalg.norm(l / q['r'], axis=-1); k1 = np.linalg.norm(l / q['r'] ** 2, axis=-1)
        return k0 * (k0 - 1) / (k1 + 1e-9)
    if q['t'] == 'c':
        ab = q['b'] - q['a']; t = np.clip((p - q['a']).dot(ab) / ab.dot(ab), 0, 1)
        return np.linalg.norm(p - q['a'] - t[..., None] * ab, axis=-1) - (q['ra'] + (q['rb'] - q['ra']) * t)
    if q['t'] == 'b':
        l = np.abs((p - q['c']).dot(q['R'])) - q['h'] + q['rd']
        return np.linalg.norm(np.maximum(l, 0), axis=-1) + np.minimum(l.max(-1), 0) - q['rd']
    return q['fn'](p)
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25
def field(prims, k):
    def f(p):
        d = None
        for q in prims:
            e = dist(q, p); kk = k if q['k'] is None else q['k']
            if d is None: d = e
            elif q['op'] == '+': d = smin(d, e, kk)
            elif q['op'] == '-': d = -smin(-d, e, kk)
            else: d = -smin(-d, -e, kk)
        return d
    return f
def bounds(prims):
    lo, hi = [], []
    for q in prims:
        if q['op'] != '+': continue
        if q['t'] == 'e': m = q['r'].max(); lo.append(q['c'] - m); hi.append(q['c'] + m)
        elif q['t'] == 'c': m = max(q['ra'], q['rb']); lo.append(np.minimum(q['a'], q['b']) - m); hi.append(np.maximum(q['a'], q['b']) + m)
        elif q['t'] == 'b': m = np.linalg.norm(q['h']); lo.append(q['c'] - m); hi.append(q['c'] + m)
        elif q['bb']: lo.append(A(q['bb'][0], float)); hi.append(A(q['bb'][1], float))
    return np.min(lo, 0), np.max(hi, 0)
def surfnet(f, lo, hi, h):
    lo = lo - 2.5 * h; n = np.ceil((hi + 2.5 * h - lo) / h).astype(int) + 1
    ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    v = np.concatenate([f(G[i:i + 16].reshape(-1, 3)).reshape(G[i:i + 16].shape[:3]) for i in range(0, n[0], 16)], 0)
    s = v < 0; cs = n - 1; num = np.zeros(tuple(cs) + (3,)); cnt = np.zeros(tuple(cs))
    sl = lambda o, e: tuple(slice(o[i], n[i] - 1 + o[i]) for i in range(3))
    for a in range(3):
        for p in range(4):
            o = [0, 0, 0]; b, c = [i for i in range(3) if i != a]; o[b] = p & 1; o[c] = p >> 1
            o2 = list(o); o2[a] = 1
            va, vb = v[sl(o, 0)], v[sl(o2, 0)]; x = (va < 0) != (vb < 0)
            t = np.where(x, va / np.where(x, va - vb, 1), 0)
            q = np.zeros(tuple(cs) + (3,)); q[..., b] = o[b]; q[..., c] = o[c]; q[..., a] = t
            num += q * x[..., None]; cnt += x
    act = cnt > 0; idx = -np.ones(tuple(cs), int); idx[act] = np.arange(act.sum())
    I = np.stack(np.nonzero(act), -1); V = lo + (I + num[act] / cnt[act][:, None]) * h
    F_ = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[a] = slice(0, -1); s1[a] = slice(1, None)
        ch = s[tuple(s0)] != s[tuple(s1)]; e = np.stack(np.nonzero(ch), -1)
        e = e[(e[:, b] > 0) & (e[:, c] > 0) & (e[:, b] < cs[b]) & (e[:, c] < cs[c])]
        if not len(e): continue
        ins = s[tuple(e.T)]
        def ce(db, dc):
            g = e.copy(); g[:, b] -= db; g[:, c] -= dc; return idx[tuple(g.T)]
        Q = np.stack([ce(1, 1), ce(0, 1), ce(0, 0), ce(1, 0)], 1)
        Q[~ins] = Q[~ins][:, ::-1]; F_.append(Q)
    V = V.copy(); eps = h * .4
    for _ in range(2):
        d = f(V); g = np.stack([f(V + np.eye(3)[i] * eps) - f(V - np.eye(3)[i] * eps) for i in range(3)], -1)
        gn = np.linalg.norm(g, axis=-1, keepdims=True); st = d[:, None] * g / (gn + 1e-9) * np.minimum(1, gn / (2 * eps) + .2)
        V -= np.clip(st, -.5 * h, .5 * h)
    return V, np.concatenate(F_)

# ---------- model accumulator ----------
class Model:
    def __init__(s, name, joints=None):
        """joints: ordered dict-like list [(bone, parent, (x,y,z))]"""
        s.name = name; s.j = joints or []; s.bi = {b[0]: i for i, b in enumerate(s.j)}; s.parts = []; s.tex = []
    def W(s, bone, n):
        w = np.zeros((n, max(1, len(s.j))))
        if s.j: w[:, s.bi[bone]] = 1
        else: w[:, 0] = 1
        return w
    def add(s, V, Fs, col, bone=None, gloss=.2, metal=0., emis=0., w=None, noise=0., sharp=35):
        V = A(V, float); n = len(V); col = A(col, float)
        c = lin(np.broadcast_to(col, (n, 3)).copy())
        if noise: c = c * (1 + noise * vnoise(V, 23)[:, None])
        em = np.broadcast_to(A(emis, float), (n,)); g = np.broadcast_to(A(gloss, float), (n,)); m = np.broadcast_to(A(metal, float), (n,))
        s.parts.append(dict(V=V, F=[tuple(int(i) for i in f) for f in Fs], c=np.clip(c, 0, 1), e=em, g=g, m=m, w=w if w is not None else s.W(bone, n), sharp=sharp))
        return s.parts[-1]
    def blob(s, prims, h=.014, k=.04, bone=None, paint=None, disp=None, clip=None, kc=.006, kw=.035, **kw_):
        f0 = field(prims, k)
        f = f0 if disp is None else (lambda p: f0(p) - disp(p))
        lo, hi = bounds(prims)
        if clip: lo, hi = np.maximum(lo, clip[0]), np.minimum(hi, clip[1])
        h *= DETAIL; V, Q = surfnet(f, lo, hi, h)
        pos = [q for q in prims if q['op'] == '+' or q['col'] is not None]
        D = np.stack([np.abs(dist(q, V)) if q['op'] == '-' else dist(q, V) for q in pos], -1)
        wc = np.exp(-(D - D.min(-1, keepdims=True)) / kc); wc /= wc.sum(-1, keepdims=True)
        col = sum(wc[:, i:i + 1] * A(q['col'] if q['col'] is not None else (1, 1, 1), float) for i, q in enumerate(pos))
        if paint is not None: col = paint(V, col)
        w = np.zeros((len(V), max(1, len(s.j))))
        if s.j:
            ww = np.exp(-(D - D.min(-1, keepdims=True)) / kw)
            for i, q in enumerate(pos):
                if q['op'] == '+': w[:, s.bi[q['bone'] or bone]] += ww[:, i]
            w[w < w.max(-1, keepdims=True) * .03] = 0; w /= w.sum(-1, keepdims=True)
        else: w[:, 0] = 1
        return s.add(V, Q, np.clip(col, 0, 1), w=w, sharp=180, **kw_)
    # hard surface
    def box(s, c, size, col, bone=None, bev=.01, rot=(0, 0, 0), taper=1., **k):
        c = A(c, float); hx = A(size, float) / 2; b = min(bev, hx.min() * .9); V = []; idx = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    sg = A([sx, sy, sz])
                    for a in range(3):
                        p = sg * (hx - b); p[a] = sg[a] * hx[a]; 
                        if sz > 0: p[:2] *= taper
                        idx[(sx, sy, sz, a)] = len(V); V.append(p)
        Fs = []
        for a in range(3):
            u, v = [(1, 2), (2, 0), (0, 1)][a]
            for sg in (-1, 1):
                q = []
                for (i, j) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    t = [0, 0, 0]; t[a] = sg; t[u] = i; t[v] = j; q.append(idx[tuple(t) + (a,)])
                Fs.append(q if sg > 0 else q[::-1])
            for i in (-1, 1):
                for j in (-1, 1):
                    t0 = [0, 0, 0]; t0[a] = -1; t0[u] = i; t0[v] = j; t1 = list(t0); t1[a] = 1
                    q = [idx[tuple(t0) + (u,)], idx[tuple(t1) + (u,)], idx[tuple(t1) + (v,)], idx[tuple(t0) + (v,)]]
                    Fs.append(q if i * j < 0 else q[::-1])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    q = [idx[(sx, sy, sz, a)] for a in range(3)]; Fs.append(q if sx * sy * sz > 0 else q[::-1])
        return s.add(A(V).dot(rotm(rot).T) + c, Fs, col, bone, **k)
    def tube(s, pts, r, col, bone=None, seg=10, closed=False, cap=True, flat=1., up=(0, 0, 1), **k):
        P = A(pts, float); n = len(P); r = np.broadcast_to(A(r, float), (n,)); V = []; Fs = []
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0)
        fr = None
        for i in range(n):
            t = T[i] / (np.linalg.norm(T[i]) + 1e-9)
            if fr is None: b = basis(t, up); fr = b[:, 0]
            fr = fr - t * fr.dot(t); fr /= np.linalg.norm(fr); o = np.cross(t, fr)
            for j in range(seg):
                a = 2 * math.pi * j / seg; V.append(P[i] + r[i] * (math.cos(a) * fr + math.sin(a) * o * flat))
        for i in range(n if closed else n - 1):
            for j in range(seg):
                i2 = (i + 1) % n; j2 = (j + 1) % seg; Fs.append((i * seg + j, i * seg + j2, i2 * seg + j2, i2 * seg + j))
        if cap and not closed:
            Fs.append(tuple(range(seg))[::-1]); Fs.append(tuple((n - 1) * seg + j for j in range(seg)))
        return s.add(V, Fs, col, bone, **k)
    def cyl(s, a, b, r1, r2, col, bone=None, seg=20, **k):
        a, b = A(a, float), A(b, float); d = (b - a) / np.linalg.norm(b - a); bv = min(r1, r2, np.linalg.norm(b - a)) * .08
        return s.tube([a, a + d * bv, b - d * bv, b], [r1 - bv, r1, r2, max(r2 - bv, 1e-4)], col, bone, seg, **k)
    def ball(s, c, r, col, bone=None, seg=14, rot=(0, 0, 0), **k):
        r = A(r if np.ndim(r) else (r, r, r), float); V = []; Fs = []; nv = seg // 2 + 1
        for i in range(nv):
            t = math.pi * i / (nv - 1)
            for j in range(seg): a = 2 * math.pi * j / seg; V.append((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), -math.cos(t)))
        for i in range(nv - 1):
            for j in range(seg): Fs.append((i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j))
        k.setdefault('sharp', 180)
        return s.add((A(V) * r).dot(rotm(rot).T) + A(c, float), Fs, col, bone, **k)
    def torus(s, c, R, r, col, bone=None, axis=(0, 0, 1), n=28, seg=8, sq=(1, 1), **k):
        b = basis(axis); t = np.linspace(0, 2 * math.pi, n, endpoint=False)
        return s.tube([A(c, float) + R * (math.cos(a) * sq[0] * b[:, 0] + math.sin(a) * sq[1] * b[:, 1]) for a in t], r, col, bone, seg, closed=True, up=axis, **k)
    def prism(s, poly, c, depth, col, bone=None, R=None, **k):
        """2D polygon (ccw in local x,z) extruded along y; R optional 3x3"""
        n = len(poly); V = [(p[0], -depth / 2, p[1]) for p in poly] + [(p[0], depth / 2, p[1]) for p in poly]
        V = A(V, float); V = V.dot(R.T) if R is not None else V
        Fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)]
        k.setdefault('sharp', 25)
        return s.add(V + A(c, float), Fs, col, bone, **k)
    def clumps(s, O, D, L, W, cols, bone=None, bend=(0, 0, -.5), flat=.55, w=None, seg=3, rows=4, up=None, wave=0., **k):
        """hair / fur locks. O origins, D directions, L lengths, W widths"""
        O = A(O, float); D = A(D, float); D /= np.linalg.norm(D, axis=-1, keepdims=True); n = len(O)
        L = np.broadcast_to(A(L, float), (n,)); W = np.broadcast_to(A(W, float), (n,)); cols = A(cols, float); V = []; Fs = []; cc = []; ww = []
        for i in range(n):
            b = basis(D[i], up[i] if up is not None else (0, 0, 1)); ph, fq = rng.uniform(0, 6.3), rng.uniform(3, 6); base = len(V); c = cols[rng.randint(len(cols))] * (1 + .18 * rng.uniform(-1, 1))
            for r in range(rows):
                t = r / (rows - 1.); p = O[i] + D[i] * L[i] * t + A(bend) * L[i] * t * t + (b[:, 0] * math.sin(ph + fq * t) + b[:, 1] * math.cos(ph + fq * t)) * wave * L[i] * t
                rad = W[i] * (1 - t) ** .7 * (1 + .5 * math.sin(t * math.pi)) + .0008
                for j in range(seg):
                    a = 2 * math.pi * j / seg; V.append(p + rad * (math.cos(a) * b[:, 0] + math.sin(a) * flat * b[:, 1])); cc.append(c * (.72 + .5 * t))
                    if w is not None: ww.append(w[i])
            for r in range(rows - 1):
                for j in range(seg): Fs.append((base + r * seg + j, base + r * seg + (j + 1) % seg, base + (r + 1) * seg + (j + 1) % seg, base + (r + 1) * seg + j))
        k.setdefault('sharp', 180); k.setdefault('metal', .03)  # .03 tells the shader this is hair
        r_ = s.add(V, Fs, np.clip(cc, 0, 1), bone, w=A(ww) if w is not None else None, **k); s.parts[-1]['ao'] = .45; return r_
    def textured(s, V, Fs, UV, image, bone=None, w=None, tint=(1, 1, 1), emis=0.):
        n = len(V); s.tex.append(dict(V=A(V, float), F=[tuple(int(i) for i in f) for f in Fs], uv=A(UV, float), img=image, w=w if w is not None else s.W(bone, n), c=np.broadcast_to(A(tint, float), (n, 3)), e=np.full(n, float(emis))))
    def sign(s, c, w, h, image, bone=None, R=None, uv=(0, 0, 1, 1), bulge=0., n=1, **k):
        """textured panel facing -Y"""
        V, U, Fs = [], [], []
        for j in (0, 1):
            for i in range(n + 1):
                t = i / float(n); V.append(((t - .5) * w, bulge * (2 * t - 1) ** 2, (j - .5) * h)); U.append((uv[0] + (uv[2] - uv[0]) * t, uv[1] + (uv[3] - uv[1]) * j))
        for i in range(n): Fs.append((i, i + 1, n + 2 + i, n + 1 + i))
        V = A(V, float); V = V.dot(R.T) if R is not None else V
        s.textured(V + A(c, float), Fs, U, image, bone, **k)

    def ao(s, amount=.75, dist_=.45, rays=20, ground=True, parts=None):
        Vs, Fs, o = [], [], 0
        for p in s.parts + s.tex:
            Vs.append(p['V']); Fs += [tuple(i + o for i in f) for f in p['F']]; o += len(p['V'])
        V = np.concatenate(Vs)
        bvh = BVHTree.FromPolygons([tuple(v) for v in V], Fs)
        r = np.random.RandomState(3).randn(rays, 3); r /= np.linalg.norm(r, axis=1, keepdims=True)
        for p in s.parts + s.tex:
            N = vnormals(p['V'], p['F']); occ = np.zeros(len(N))
            for i in range(len(N)):
                nn = Vector(N[i]); o_ = Vector(p['V'][i]) + nn * .006; h = 0.
                for d in r:
                    d = Vector(d) + nn * 1.05; hit = bvh.ray_cast(o_, d.normalized(), dist_)
                    if hit[0] is not None: h += 1 - hit[3] / dist_ * .6
                occ[i] = h / rays
            f = 1 - amount * p.get('ao', 1.) * np.clip(occ * 1.25, 0, 1)
            p['c'] = p['c'] * f[:, None]

    def finish(s, blend=True):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        col = bpy.context.scene.collection; arm = None
        if s.j:
            ad = bpy.data.armatures.new(s.name + '_rig'); arm = bpy.data.objects.new(s.name + '_rig', ad); col.objects.link(arm)
            bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
            for b, par, p in s.j:
                e = ad.edit_bones.new(b); e.head = p; e.tail = (p[0], p[1], p[2] + .08)
                if par: e.parent = ad.edit_bones[par]
            bpy.ops.object.mode_set(mode='OBJECT')
        groups = []
        if s.parts:
            o = 0; V, F_, c, e, uv, w, sh = [], [], [], [], [], [], []
            for p in s.parts:
                V.append(p['V']); F_ += [tuple(i + o for i in f) for f in p['F']]; c.append(p['c']); e.append(p['e']); uv.append(np.stack([p['g'], p['m']], -1)); w.append(p['w']); sh += [p['sharp']] * len(p['F']); o += len(p['V'])
            groups.append((s.name + '_body', np.concatenate(V), F_, np.concatenate(c), np.concatenate(e), np.concatenate(uv), np.concatenate(w), None, sh))
        for i, p in enumerate(s.tex): groups.append(('%s_tex%d' % (s.name, i), p['V'], p['F'], p['c'], p['e'], p['uv'], p['w'], p['img'], [180] * len(p['F'])))
        for name, V, Fs, c, e, uv, w, img, sh in groups:
            me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], Fs)
            ul = me.uv_layers.new(name='UVMap'); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
            ul.data.foreach_set('uv', uv[li].astype(np.float32).ravel())
            ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[c, 1 - e].astype(np.float32).ravel())
            me.color_attributes.active_color = ca
            me.polygons.foreach_set('use_smooth', [True] * len(Fs))
            # crease edges by per-part angle
            fn = np.zeros(len(Fs) * 3); me.polygons.foreach_get('normal', fn); fn = fn.reshape(-1, 3); seen = {}
            sharp = np.zeros(len(me.edges), bool); ek = {k: i for i, k in enumerate(me.edge_keys)}
            for fi, f in enumerate(Fs):
                if sh[fi] >= 180: continue
                for a, b in zip(f, f[1:] + f[:1]):
                    k = (a, b) if a < b else (b, a)
                    if k in seen: 
                        if fn[seen[k]].dot(fn[fi]) < math.cos(math.radians(sh[fi])): sharp[ek[k]] = True
                    else: seen[k] = fi
            if sharp.any(): me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE').data.foreach_set('value', sharp)
            mt = bpy.data.materials.new(name); mt.use_nodes = True; nt = mt.node_tree
            bs = [x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'][0]; bs.inputs['Roughness'].default_value = .6
            va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = 'Col'
            if img:
                t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); nt.links.new(t.outputs[0], bs.inputs['Base Color'])
            else: nt.links.new(va.outputs[0], bs.inputs['Base Color'])
            me.materials.append(mt); ob = bpy.data.objects.new(name, me); col.objects.link(ob)
            if arm:
                ob.parent = arm; vg = [ob.vertex_groups.new(name=b[0]) for b in s.j]
                for bi in range(len(s.j)):
                    ws = w[:, bi]
                    for i in np.nonzero(ws > .01)[0]: vg[bi].add([int(i)], float(ws[i]), 'REPLACE')
                ob.modifiers.new('Armature', 'ARMATURE').object = arm
        for im in bpy.data.images:
            if im.filepath: im.pack()
        if blend: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'source', s.name + '.blend'), compress=True)
        export(s.name)
        print(s.name, 'verts', sum(len(g[1]) for g in groups))

def vnormals(V, Fs):
    N = np.zeros_like(V)
    T = A([t for f in Fs for t in ((f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1))])
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    for i in range(3): np.add.at(N, T[:, i], n)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)

def export(name):
    """open scene -> source/name.glb (standard model) and assets/models/name.js (packed copy the game loads, also from file://)"""
    import json, struct, gzip
    out = os.path.join(ROOT, 'source', name + '.glb')
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_animations=False, export_skins=True, export_morph=False,
        export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_image_format='JPEG', export_image_quality=88, export_apply=False)
    d = open(out, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20 + n].decode()); bi = d[28 + n:]
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a['componentType']]
        k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        r = np.frombuffer(bi, t, a['count'] * k, o).reshape(-1, k).astype(np.float64)
        return r / np.iinfo(t).max if a.get('normalized') else r
    blob, meta = [], dict(meshes=[], joints=[]); off = [0]
    def put(x):
        x = x.tobytes(); x += b'\0' * (-len(x) % 4); blob.append(x); o = off[0]; off[0] += len(x); return o
    order = None
    if 'skins' in J:
        order = J['skins'][0]['joints']; ibm = acc(J['skins'][0]['inverseBindMatrices']); par = {c: i for i, nd in enumerate(J['nodes']) for c in nd.get('children', [])}
        for k, nd in enumerate(order):
            M = np.linalg.inv(ibm[k].reshape(4, 4).T); meta['joints'].append([J['nodes'][nd]['name'], order.index(par[nd]) if par.get(nd) in order else -1, [round(float(v), 5) for v in M[:3, 3]]])
    for nd in J['nodes']:
        if 'mesh' not in nd: continue
        for pr in J['meshes'][nd['mesh']]['primitives']:
            at = pr['attributes']; P = acc(at['POSITION']); c = P.min(0); e = float((P.max(0) - c).max()) or 1.; n = len(P)
            col = acc(at['COLOR_0']) if 'COLOR_0' in at else np.ones((n, 4)); col[:, :3] = np.sqrt(np.clip(col[:, :3], 0, 1))
            V = np.zeros(n, np.dtype([('p', '<u2', 4), ('n', 'i1', 4), ('u', '<u2', 2), ('c', 'u1', 4), ('j', 'u1', 4), ('w', 'u1', 4)]))
            V['p'][:, :3] = np.round((P - c) / e * 65535); V['n'][:, :3] = np.round(acc(at['NORMAL']) * 127); V['u'] = np.round(np.clip(acc(at['TEXCOORD_0']), 0, 1) * 65535); V['c'] = np.round(np.clip(col, 0, 1) * 255)
            if order and 'JOINTS_0' in at:
                W = acc(at['WEIGHTS_0']); w = np.round(W / W.sum(1, keepdims=True) * 255); w[:, 0] += 255 - w.sum(1); V['j'] = acc(at['JOINTS_0']); V['w'] = np.clip(w, 0, 255)
            ix = acc(pr['indices']).ravel().astype('<u4'); m = dict(n=n, v=put(V), i=put(ix), ni=len(ix), c=[float(x) for x in c], e=e); mt = J['materials'][pr['material']] if 'material' in pr else {}
            t = mt.get('pbrMetallicRoughness', {}).get('baseColorTexture')
            if t:
                im = J['images'][J['textures'][t['index']]['source']]; bv = J['bufferViews'][im['bufferView']]; o = bv.get('byteOffset', 0); raw = np.frombuffer(bi, np.uint8, bv['byteLength'], o); m['img'] = [put(raw), len(raw), im['mimeType']]
            meta['meshes'].append(m)
    raw = b''.join(blob)
    with open(os.path.join(ROOT, 'assets', 'models', name + '.js'), 'w') as f: f.write('(window.MODELS=window.MODELS||{})[%s]={meta:%s,data:"%s"};\n' % (json.dumps(name), json.dumps(meta), base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode()))
    print('exported', name, len(raw) // 1024, 'KB raw')

# ---------- heads ----------
def head_mesh(m, params, image, scale, center, bone='head', nu=97, nv=73):
    P, U, V = hs.grid(nu, nv, params); w = nu
    Q = P.reshape(-1, 3) * [1, -1, 1] * scale + A(center)
    Fs = [(r * w + c, r * w + c + 1, (r + 1) * w + c + 1, (r + 1) * w + c) for r in range(nv - 1) for c in range(nu - 1)]
    m.textured(Q, Fs, np.stack([U.ravel(), V.ravel()], -1), image, bone)
    return P
def humanoid(w=.27, sh=1.02, neck=1.12, hipw=.13, hip=.52, up=.24, fo=.22, leg=.21):
    j = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 0, hip)), ('spine', 'hips', (0, 0, hip + .13)), ('chest', 'spine', (0, 0, hip + .30)), ('head', 'chest', (0, 0, neck))]
    q = .7071
    for s, n in ((1, 'L'), (-1, 'R')):
        j += [('arm' + n, 'chest', (s * w, 0, sh)), ('fore' + n, 'arm' + n, (s * (w + up * q), 0, sh - up * q)), ('hand' + n, 'fore' + n, (s * (w + (up + fo) * q), 0, sh - (up + fo) * q)),
              ('leg' + n, 'hips', (s * hipw, 0, hip - .02)), ('shin' + n, 'leg' + n, (s * hipw, 0, hip - .02 - leg)), ('foot' + n, 'shin' + n, (s * hipw, 0, hip - .02 - 2 * leg))]
    j.append(('weapon', 'handR', (-(w + (up + fo) * q), 0, sh - (up + fo) * q)))
    return j
def fist(c, s, col, bone, r=.075):
    """closed hand, arm direction (s,0,-1)/sqrt2, back of hand facing outward"""
    c = A(c, float); d = A([s * .7071, 0, -.7071]); o = A([s * .7071, 0, .7071]); f = A([0, -1., 0])
    P = [E(c + d * r * .45, (r * .92, r * 1.0, r * .95), col, bone)]
    for i in range(4):
        y = (i - 1.5) * r * .5
        P.append(C(c + d * r * 1.1 + f * y + o * r * .35, c + d * r * 1.2 + f * y - o * r * .45, r * .30, r * .28, col, bone, k=.012))
        P.append(C(c + d * r * 1.2 + f * y - o * r * .45, c + d * r * .55 + f * y - o * r * .85, r * .27, r * .25, col, bone, k=.012))
    P.append(C(c + f * r * .9 - o * r * .1, c + d * r * .95 + f * r * .75 - o * r * .8, r * .32, r * .27, col, bone, k=.015))
    return P
