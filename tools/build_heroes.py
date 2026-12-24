import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
TEX = lambda n: os.path.join(HERE, 'tex', n + '.png')
HS = .36

class HeadPt:
    """lookup of points on a photo head, in Blender space"""
    def __init__(s, p, c, sc=HS):
        s.P, _, _ = hs.grid(257, 193, p); s.N = hs.normals(s.P); s.c = A(c); s.sc = sc
    def front(s, x, z, off=0.):
        m = (s.P[..., 0] - x) ** 2 + (s.P[..., 2] - z) ** 2 + (s.P[..., 1] < -.02) * 10; i = m.argmin()
        return s.out(i, off)
    def out(s, i, off=0.):
        p = s.P.reshape(-1, 3)[i]; n = s.N.reshape(-1, 3)[i]
        return (p + n * off) * [1, -1, 1] * s.sc + s.c, n * [1, -1, 1]
    def region(s, fn, n):
        P, N = s.P.reshape(-1, 3), s.N.reshape(-1, 3); a = np.sqrt(np.maximum(1 - (np.repeat(np.linspace(-1, 1, 193), 257)) ** 2, 0))
        m = fn(P[:, 0], P[:, 1], P[:, 2]) * a; return rng.choice(len(P), n, p=m / m.sum())
    def shell(s, fn, off, nz=.02):
        """sdf of a cap hugging the skull where fn(p)>0 (head units)"""
        P = s.P.reshape(-1, 3)[::3]
        def f(p):
            q = (p - s.c) / s.sc * [1, -1, 1]; u = q / [1.0, 1.15, 1.42]
            r = np.linalg.norm(u, axis=-1); lo = np.clip(-q[:, 2] / 1.36, 0, 1)
            d = (r - 1) * 1.05 + lo * .1
            return np.maximum(d - off - nz * vnoise(q, 7), -fn(q) * .5) * s.sc
        return f

def ear(m, c, s, col, sc=.075):
    c = A(c, float)
    m.blob([E(c, (sc * .38, sc * .72, sc), col, 'head', rot=(12, 0, s * 28)), E(c + [s * sc * .42, -sc * .12, sc * .05], (sc * .3, sc * .40, sc * .62), A(col) * .72, 'head', op='-', k=.02),
            E(c + [s * sc * .1, -sc * .2, -sc * .75], sc * .32, col, 'head')], h=.008, k=.03, kc=.01)

def eyeglint(m, p, r): m.ball(p, r, (1, 1, 1), 'head', 8, emis=.6)

# =============================================================== MOKINA
def mokina():
    J = humanoid(w=.30, sh=1.03, neck=1.13, hip=.52); m = Model('mokina', J); S = hexc('e2853f'); D = A(S) * .86; pos = {b[0]: A(b[2], float) for b in J}
    torso = [E((0, .02, .95), (.255, .155, .165), S, 'chest'), E((0, .01, .74), (.18, .12, .17), S, 'spine'), E((0, 0, .60), (.185, .13, .12), S, 'hips')]
    for s in (1, -1):
        torso += [E((s * .105, -.115, .985), (.128, .076, .086), S, 'chest', rot=(0, s * 12, 0), k=.007), E((s * .17, .03, .87), (.10, .11, .16), S, 'chest', rot=(0, s * -14, 0)),
                  E((s * .12, .04, 1.09), (.13, .07, .06), S, 'chest', rot=(0, s * 24, 0)), E((s * .17, -.055, .80), (.045, .05, .10), S, 'spine', k=.02, rot=(0, s * -12, 0))]
        for z, r in ((.855, .040), (.785, .038), (.715, .038)): torso.append(E((s * .052, -.112 - (.785 - z) * -.12, z), (.052, .040, r), S, 'spine', k=.004))
    body = torso + [C((0, 0, 1.02), (0, -.02, 1.2), .115, .11, S, 'head')]
    for s, n in ((1, 'L'), (-1, 'R')):
        sh, el, ha = pos['arm' + n], pos['fore' + n], pos['hand' + n]; d = (ha - sh) / np.linalg.norm(ha - sh); o = A([s * .7071, 0, .7071]); R = basis(d, (0, 1, 0))
        body += [E(sh + [s * .01, 0, .0], (.125, .12, .125), S, 'arm' + n, k=.02), C(sh, el, .072, .058, S, 'arm' + n),
                 E(sh + d * .135 + A([0, -.045, 0]), (.074, .070, .092), S, 'arm' + n, rot=R, k=.012), E(sh + d * .13 + A([0, .045, 0]) + o * .01, (.062, .062, .10), S, 'arm' + n, rot=R, k=.012),
                 E(el + d * .065, (.076, .072, .095), S, 'fore' + n, rot=R, k=.015), C(el, ha, .062, .05, S, 'fore' + n)] + fist(ha, s, S, 'hand' + n, .078)
        lg, kn, ft = pos['leg' + n], pos['shin' + n], pos['foot' + n]
        body += [C(lg, kn, .105, .078, S, 'leg' + n), E(lg + [s * .02, -.04, -.08], (.075, .075, .11), S, 'leg' + n, k=.015), E(kn + [0, -.02, 0], .072, S, 'shin' + n), E(kn + [0, .03, -.07], (.07, .07, .09), S, 'shin' + n, k=.015), C(kn, ft, .068, .05, S, 'shin' + n)]
    def paint(p, c):
        ln = np.exp(-(p[:, 0] / .012) ** 2) * (p[:, 1] < -.05) * (p[:, 2] < 1.02) * (p[:, 2] > .6)
        nip = np.exp(-(((np.abs(p[:, 0]) - .135) / .017) ** 2 + ((p[:, 2] - .955) / .014) ** 2)) * (p[:, 1] < -.1)
        c = np.where(((p[:, 2] < .60) & (p[:, 2] > .37) & (np.abs(p[:, 0]) < .30))[:, None], A(hexc('4a2612')), c)  # hidden behind the kilt
        return c * (1 - .28 * ln - .35 * nip + .04 * vnoise(p, 30))[:, None]
    m.blob(body, h=.0115, k=.035, paint=paint, gloss=.38)
    # harness hugging the torso
    ft = field(torso, .035); BL = hexc('6c94d2')
    def strap(p):
        ax = np.abs(p[:, 0]); z = p[:, 2]
        def seg(a, b, w):
            a, b = A(a), A(b); q = np.stack([ax, z], -1); t = np.clip((q - a).dot(b - a) / (b - a).dot(b - a), 0, 1); return np.linalg.norm(q - a - t[:, None] * (b - a), axis=-1) - w
        s_ = np.minimum(seg((0, .945), (.15, 1.16), .040), seg((0, .945), (.27, .76), .038)); s_ = np.minimum(s_, seg((0, .95), (0, .94), .085))
        d = ft(p); strap.s = s_; return np.maximum(np.maximum(d - .024, -(d - .004)), s_)
    def trim(p, c): strap(p); return c * (1 - .42 * ss(-.016, -.006, strap.s) + .05 * vnoise(p, 25))[:, None]
    m.blob([F(strap, BL, 'chest', bb=((-.33, -.25, .70), (.33, .25, 1.19)))], h=.0085, k=0, gloss=.45, paint=trim)
    star = []  # flared red cross from the picture
    for i in range(4):
        a = math.pi / 2 * i; ca, sa = math.cos(a), math.sin(a)
        for x, z in ((-.022, .024), (-.030, .058), (-.060, .098), (.060, .098), (.030, .058)): star.append((x * ca + z * sa, z * ca - x * sa))
    m.prism(star[::-1], (0, -.212, .945), .03, hexc('d8221c'), 'chest', R=rotm((8, 0, 0)), gloss=.6); m.ball((0, -.232, .945), (.026, .016, .026), hexc('ff5a40'), 'chest', gloss=.8)
    # belt
    G = hexc('e0a020')
    m.tube([(.183 * math.cos(a), .133 * math.sin(a) , .615) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .016, G, 'hips', 8, closed=True, flat=2.7, up=(0, 0, 1), gloss=.8, metal=.9)
    m.box((0, -.158, .615), (.225, .04, .105), G, 'hips', .014, gloss=.8, metal=.9); m.sign((0, -.1795, .615), .20, .078, TEX('belt'), 'hips')
    for s in (1, -1): m.ball((s * .15, -.115, .615), .022, hexc('ffcf50'), 'hips', gloss=.9, metal=.8)
    # fur kilt
    O, D_, L, W, w = [], [], [], [], []
    for row in np.linspace(0, 3.6, 13):
        for i in range(120):
            a = 2 * math.pi * (i + rng.uniform(-.6, .6)) / 120; x, y = math.cos(a), math.sin(a); r = 1 + .05 * row
            O.append((x * .212 * r, y * .165 * r, .60 - row * .032)); D_.append((x * .34, y * .34, -1)); L.append(.12 + rng.uniform(-.03, .05)); W.append(rng.uniform(.006, .0105)); q = np.zeros(len(J)); t = max(0, min(.55, row * .13))
            q[m.bi['hips']] = 1 - t; q[m.bi['legL' if x > 0 else 'legR']] = t; w.append(q)
    m.blob([E((0, 0, .52), (.205, .165, .12), hexc('5c2f16'), 'hips')], h=.016)
    m.clumps(O, D_, L, W, [hexc(h) for h in ('8a4420', '743516', 'a2562a', '5c2810', 'b56a38')], w=w, gloss=.15, wave=.10)
    for s, n in ((1, 'L'), (-1, 'R')):
        el, ha = pos['fore' + n], pos['hand' + n]; d = (ha - el) / np.linalg.norm(ha - el); a, b = el + d * .115, el + d * .215
        m.tube([a, a + d * .012, a + d * .02, b - d * .02, b - d * .012, b], [.074, .080, .070, .064, .074, .068], G, 'fore' + n, 20, gloss=.85, metal=.9)
        ft_ = pos['foot' + n]; kn = pos['shin' + n]; BR = hexc('6b3a1c')
        m.blob([C(ft_ + [0, 0, .10], ft_ + [0, 0, .0], .078, .07, BR, 'shin' + n), E(ft_ + [0, -.055, -.03], (.078, .13, .055), BR, 'foot' + n), B(ft_ + [0, -.05, -.072], (.074, .135, .016), .012, hexc('2c1a10'), 'foot' + n, k=.005)], h=.0115, gloss=.25)
        O = [(ft_[0] + math.cos(a) * .072, math.sin(a) * .072, ft_[2] + .125) for a in np.linspace(0, 2 * math.pi, 130, endpoint=False)]
        m.clumps(O, [(o[0] - ft_[0], o[1], -.10) for o in O], rng.uniform(.06, .10, len(O)), .0075, [hexc('8f5128'), hexc('6a371a')], 'shin' + n, gloss=.1)
    # head
    hc = (0, -.045, 1.575); H = HeadPt(hs.MOKINA, hc); head_mesh(m, hs.MOKINA, TEX('head_mokina'), HS, hc)
    for s in (1, -1): ear(m, H.front(s * .97, .02)[0] + [s * .024, .04, 0], s, S, .108)
    hair = [hexc(h) for h in ('84664a', '977958', '6d5138', 'ab9070', 'bda88c')]
    reg = lambda q: np.minimum(np.minimum((-.02 - q[:, 1]) * 1.0 + .0 * q[:, 2], .92 - q[:, 2] + .10 * np.abs(q[:, 0])), q[:, 2] + 1.0)
    m.blob([F(H.shell(reg, .045, .05), hexc('5f452e'), 'head', bb=(A(hc) - .45, A(hc) + .45))], h=.014, k=0, gloss=.15, paint=lambda p, c: c * (1 + .35 * vnoise(p * [1, 1, .25], 60))[:, None])
    def rg(x, y, z): return ((y < .02) & (z < .86 - .25 * (y > -.3)) & (z > -.75)).astype(float)
    ids = H.region(rg, 3400); O, D_, L = [], [], []
    for i in ids:
        p, n = H.out(i, .05); z = (p[2] - hc[2]) / HS; low = ss(-.1, -.7, z); O.append(p); D_.append(n * [.45, .45, 0] + A([0, .28, -.75 + .1 * low])); L.append(.10 + .09 * low * (n[1] > 0) + rng.uniform(-.02, .05))
    m.clumps(O, D_, L, .0046, hair, 'head', bend=(0, .12, -.25), gloss=.25, wave=.16)
    # sideburns
    O, D_ = [], []
    for s in (1, -1):
        for _ in range(130): p, n = H.front(s * rng.uniform(.86, .965), rng.uniform(-.05, .55), .012); O.append(p); D_.append(n * .25 + A([0, -.1, -1]))
    m.clumps(O, D_, .055, .0036, hair[2:], 'head', gloss=.2, wave=.15)
    # horseshoe moustache
    O, D_, L, W = [], [], [], []
    for s in (1, -1):
        for i in range(420):
            t = rng.uniform(0, 1)
            if t < .55: u = t / .55; x, z = .03 + .36 * u, -.33 - .10 * u ** 1.6 + rng.uniform(-.05, .05); d = (s * (.55 + .4 * u), -.25, -.55 - .35 * u); l = .062
            else: u = (t - .55) / .45; x, z = .41 + .035 * u + rng.uniform(-.055, .055), -.42 - .55 * u; d = (s * .10, -.12, -1); l = .062
            p, n = H.front(s * x, z, .03); O.append(p); D_.append(A(d) + n * .15); L.append(l + rng.uniform(-.01, .012)); W.append(rng.uniform(.0028, .0046))
    m.clumps(O, D_, L, W, [hexc(h) for h in ('8a6a48', 'a98c68', '6e5236', 'c2ab88', '94764f')], 'head', bend=(0, 0, -.2), gloss=.25, wave=.14)
    # aviators
    GM = hexc('4a3420'); at_ = lambda q, off: hs.uv_point(q[:, 0], 1 - q[:, 1], hs.MOKINA) * [1, -1, 1] * HS + A(hc) + [0, -off, 0]
    rim = at_(hs.RIM, .010); ye = rim[:, 1].min(); rim[:, 1] = rim[:, 1] * .5 + (ye + .012) * .5
    for s in (1, -1):
        f = A([-s, 1, 1]); m.tube(rim * f, .0062, GM, 'head', 7, closed=True, gloss=.95, metal=.9)
        arm = at_(hs.ARM, .012); arm = np.r_[[rim[0]], arm[1:] + [-.012, 0, 0], [arm[-1] + [-.02, .10, -.005]]]; m.tube(arm * f, .0056, GM, 'head', 6, gloss=.95, metal=.9)
    for i, z in ((4, 0.), (6, -.004)):
        e = rim[i]; m.tube([e, (0, e[1] - .006, e[2] + z), e * [-1, 1, 1]], .0054, GM, 'head', 6, gloss=.95, metal=.9)
    # sword (pointing +Z from the right hand; the game aims it)
    c = pos['weapon']; ST = hexc('b9c6d8'); DK = hexc('7f90a8')
    k = dict(gloss=.95, metal=.85)
    m.cyl(c + [0, 0, -.10], c + [0, 0, .10], .021, .021, hexc('5a4a3c'), 'weapon', 12); m.ball(c + [0, 0, -.125], .038, ST, 'weapon', **k)
    for z in np.linspace(-.08, .08, 7): m.torus(c + [0, 0, z], .021, .006, hexc('7a6650'), 'weapon', n=12, seg=5)
    m.prism([(-.17, .085), (.17, .085), (.185, .12), (.13, .135), (.115, .24), (.15, .30), (.075, .335), (-.075, .335), (-.15, .30), (-.115, .24), (-.13, .135), (-.185, .12)], c, .05, DK, 'weapon', **k)
    for s in (1, -1): m.prism([(s * .025, .15), (s * .09, .15), (s * .075, .29), (s * .025, .29)][::s], c, .062, hexc('4c5b72'), 'weapon', gloss=.7, metal=.5)
    V = []; 
    for z, w_ in ((.32, .078), (.42, .066), (.92, .078), (1.12, .0)): V += [(-w_, 0, z), (0, -.017 * (w_ > 0), z), (w_, 0, z), (0, .017 * (w_ > 0), z)]
    Fs = [(r * 4 + j, r * 4 + (j + 1) % 4, r * 4 + 4 + (j + 1) % 4, r * 4 + 4 + j) for r in range(3) for j in range(4)]
    m.add(A(V) + c, Fs, hexc('d8e4f4'), 'weapon', sharp=5, emis=.06, **k)
    m.ao(.85, .26); m.finish(); return m

# =============================================================== CORKY
def corky():
    J = humanoid(w=.25, sh=1.0, neck=1.10, hip=.50); m = Model('corky', J); S = hexc('d9977a'); GR = hexc('167a35'); RD = hexc('c21f1f'); WH = hexc('eceae4'); pos = {b[0]: A(b[2], float) for b in J}
    P = [E((0, 0, .90), (.21, .165, .20), GR, 'chest'), E((0, -.03, .70), (.215, .19, .17), GR, 'spine'), C((0, 0, .60), (0, 0, .45), .20, .27, GR, 'hips')]
    for s, n in ((1, 'L'), (-1, 'R')):
        sh, el, ha = pos['arm' + n], pos['fore' + n], pos['hand' + n]; d = (ha - el) / np.linalg.norm(ha - el)
        P += [E(sh, .098, GR, 'arm' + n), C(sh, el, .088, .078, GR, 'arm' + n), C(el, ha - d * .03, .078, .085, GR, 'fore' + n)]
    wr = lambda p: .006 * vnoise(p * [1, 1, 2.2], 13) + .004 * vnoise(p, 28)
    m.blob(P + [B((0, 0, .26), (.5, .5, .155), .01, None, 'hips', op='-', k=.01)], h=.0125, k=.05, disp=wr, gloss=.12, paint=lambda p, c: c * (1 + .13 * vnoise(p, 60))[:, None])
    fur = lambda p: .012 * vnoise(p, 48) + .008 * vnoise(p, 90)
    ring = lambda c, d, R, r, b, h=.0105: m.blob([F(lambda p, c=A(c, float), d=A(d, float) / np.linalg.norm(d): np.hypot(np.linalg.norm((p - c) - ((p - c).dot(d))[:, None] * d, axis=-1) - R, (p - c).dot(d)) - r, WH, b, bb=(A(c) - R - r, A(c) + R + r))], h=h, k=0, disp=fur, gloss=.05)
    for s, n in ((1, 'L'), (-1, 'R')):
        el, ha = pos['fore' + n], pos['hand' + n]; d = (ha - el) / np.linalg.norm(ha - el); ring(ha - d * .035, d, .072, .042, 'fore' + n)
        m.blob(fist(ha + d * .02, s, S, 'hand' + n, .074), h=.0105, k=.03, gloss=.35)
        lg, kn, ft = pos['leg' + n], pos['shin' + n], pos['foot' + n]
        m.blob([C(lg, kn, .10, .08, RD, 'leg' + n), C(kn, ft, .08, .058, RD, 'shin' + n)], h=.0135, gloss=.1, paint=lambda p, c: np.where((np.sin(p[:, 2] * 95) > 0)[:, None] & (p[:, 2] < .27)[:, None], A(WH), c))
        m.blob([E(ft + [0, -.03, -.025], (.078, .125, .062), GR, 'foot' + n), C(ft + [0, -.13, -.03], ft + [0, -.20, .03], .045, .02, GR, 'foot' + n), C(ft + [0, -.20, .03], ft + [0, -.17, .07], .02, .014, GR, 'foot' + n), B(ft + [0, -.03, -.07], (.07, .12, .012), .01, hexc('3a2414'), 'foot' + n, k=.004)], h=.0115, k=.03)
        ring(ft + [0, 0, .035], (0, 0, 1), .062, .03, 'shin' + n); m.ball(ft + [0, -.165, .085], .022, hexc('f2b52a'), 'foot' + n, 10, gloss=.9, metal=.9)
    BK = hexc('17161a'); G = hexc('e8a91e')
    m.tube([(.226 * math.cos(a), -.018 + .212 * math.sin(a), .655) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .018, BK, 'spine', 8, closed=True, flat=2.6, gloss=.7)
    for x, z, sx, sz in ((0, .055, .155, .022), (0, -.055, .155, .022), (.066, 0, .022, .13), (-.066, 0, .022, .13)): m.box((x, -.256, .655 + z), (sx, .03, sz), G, 'spine', .006, gloss=.9, metal=.9)
    m.box((.02, -.262, .655), (.09, .02, .016), G, 'spine', .005, gloss=.9, metal=.9)
    for z in (.80, .90): m.ball((.0, -.188, z), .02, G, 'chest', 10, gloss=.9, metal=.9)
    # scarf
    st = lambda t: np.where((np.sin(t) > 0)[:, None], A(RD), A(WH))
    m.blob([F(lambda p: np.hypot((np.hypot(p[:, 0], (p[:, 1] + .02) * 1.05) - .135), (p[:, 2] - 1.09 - .10 * p[:, 1]) * .75) - .058, RD, 'chest', bb=((-.25, -.25, .98), (.25, .25, 1.2)))], h=.0125, k=0, disp=lambda p: .006 * vnoise(p, 45), paint=lambda p, c: st(np.arctan2(p[:, 0], p[:, 1]) * 9), gloss=.05)
    for x, y0, n_ in ((.06, 0, .80), (-.05, .012, .87)):
        Y = lambda z: -.175 - .045 * ss(1.05, .75, z)
        m.blob([F(lambda p, x=x, y0=y0, n_=n_: np.maximum(np.maximum(np.abs(p[:, 0] - x - (1.05 - p[:, 2]) * x * .5) - .048, np.abs(p[:, 1] - Y(p[:, 2]) + y0) - .014), np.maximum(n_ - p[:, 2], p[:, 2] - 1.08)), RD, 'chest', bb=((-.2, -.28, n_), (.2, -.12, 1.08)))], h=.01, k=0, paint=lambda p, c: st(p[:, 2] * 85), gloss=.05)
    # head
    hc = (0, -.055, 1.545); H = HeadPt(hs.CORKY, hc); head_mesh(m, hs.CORKY, TEX('head_corky'), HS, hc)
    for s in (1, -1): ear(m, H.front(s * .98, .02)[0] + [s * .045, .03, .0], s, A(S) * [1, .92, .9], .10)
    HR = [hexc(h) for h in ('2e1f17', '3b291e', '241812', '4a3527')]
    reg = lambda q: np.minimum(np.minimum(np.where(q[:, 2] > .02, .34 + .25 * np.clip(q[:, 2] - .4, 0, 1), -.05) - q[:, 1], 1.0 - q[:, 2]), q[:, 2] + .62)
    m.blob([F(H.shell(reg, .13, .04), HR[0], 'head', bb=(A(hc) - .45, A(hc) + .45))], h=.014, k=0, gloss=.25)
    ids = H.region(lambda x, y, z: ((y < np.where(z > .05, .36, .0)) & (z > -.70) & (z < 1.0)).astype(float), 3900); O, D_ = [], []
    for i in ids: p, n = H.out(i, .09 + rng.uniform(0, .05)); O.append(p); D_.append(n * .8 + rng.uniform(-.7, .7, 3))
    m.clumps(O, D_, rng.uniform(.035, .075, len(O)), .0055, HR, 'head', bend=(0, 0, -.25), gloss=.4, wave=.42)
    O, D_ = [], []
    for s in (1, -1):
        for _ in range(170): p, n = H.front(s * rng.uniform(.80, .93), rng.uniform(.25, 1.05), .02); O.append(p); D_.append(n * .5 + A([0, -.1, -.7]) + rng.uniform(-.3, .3, 3))
    m.clumps(O, D_, .055, .0046, HR, 'head', gloss=.4, wave=.35)
    # hat (head units -> world)
    U = lambda x, y, z: A(hc) + A([x, y, z]) * HS
    tilt = lambda p: (p[:, 2] - hc[2]) / HS - 1.17 - .16 * (p[:, 1] - hc[1]) / HS
    band = lambda p: np.hypot(np.hypot(p[:, 0] / 1.0, (p[:, 1] - hc[1]) / 1.10) / HS - .93, tilt(p) * .58) * HS - .15 * HS
    m.blob([F(band, RD, 'head', bb=(U(-1.4, -1.5, .7), U(1.4, 1.4, 1.75)))], h=.0135, k=0, disp=lambda p: .004 * vnoise(p, 40), gloss=.1, paint=lambda p, c: c * (1 + .1 * vnoise(p, 70))[:, None])
    q = [U(0, .05, 1.22), U(-.13, .15, 1.75), U(-.5, .2, 2.12), U(-.98, .15, 2.02), U(-1.36, .05, 1.55), U(-1.5, 0, .98)]; r = [x * HS for x in (.90, .74, .50, .33, .20, .10)]
    m.blob([C(q[i], q[i + 1], r[i], r[i + 1], GR, 'head') for i in range(5)] + [B(U(0, 0, .45), (.7, .7, .62 * HS), .01, None, 'head', op='-', k=.005)] + [C(q[4], q[5], r[4], r[5], GR, 'head')], h=.0135, k=.06, disp=lambda p: .007 * vnoise(p * [1.5, 1, 1.5], 14), gloss=.1, paint=lambda p, c: c * (1 + .12 * vnoise(p, 60))[:, None])
    e = U(-1.52, 0, .80); m.ball(e, .066, G, 'head', 18, gloss=.95, metal=.95); m.torus(e, .066, .008, hexc('9a6c10'), 'head', n=20, seg=5); m.box(e + [0, -.058, -.028], (.014, .02, .05), hexc('241505'), 'head', .003)
    m.ao(.6, .3); m.finish(); return m

# =============================================================== TRUCK
def truck():
    J = [('body', None, (0, 0, .30))] + [(n, 'body', (x, y, .24)) for n, x, y in (('wFL', .47, -.72), ('wFR', -.47, -.72), ('wBL', .47, .62), ('wBR', -.47, .62))]
    m = Model('truck', J); W = hexc('e9ebec'); K = hexc('1b1c20'); GL = hexc('27435c'); CH = hexc('b9bec6'); b = 'body'; w = dict(gloss=.85)
    arch = [E((s * .5, y, .24), (.24, .30, .30), hexc('26272b'), b, op='-', k=.02) for s in (1, -1) for y in (-.72, .62)]
    m.blob([B((0, -.80, .55), (.52, .42, .20), .09, W, b), B((0, -.42, .80), (.47, .30, .36), .10, W, b), B((0, .02, .44), (.50, .95, .13), .05, W, b, k=.02)] + arch, h=.02, k=.09, kc=.004, **w)
    m.blob([B((0, .55, .55), (.52, .52, .24), .03, W, b), B((0, .55, .72), (.455, .455, .30), .02, hexc('8d9196'), b, op='-', k=.01)] + arch, h=.02, k=.01, kc=.004, **w)
    # glass, trim
    m.prism([(-.38, -.13), (.38, -.13), (.34, .14), (-.34, .14)], (0, -.722, .97), .03, GL, b, R=rotm((-8, 0, 0)), gloss=1.)
    for s in (1, -1):
        m.box((s * .468, -.42, .97), (.02, .40, .24), GL, b, .02, gloss=1.); m.box((s * .525, -.10, .62), (.012, .012, .42), hexc('9a9ea4'), b, .003); m.box((s * .53, -.16, .70), (.02, .09, .022), CH, b, .006, gloss=.9, metal=.9)
        m.box((s * .56, -.66, .90), (.12, .05, .10), W, b, .02, **w); m.ball((s * .37, -1.215, .60), (.10, .03, .085), hexc('fff3c4'), b, 16, emis=.85); m.torus((s * .37, -1.21, .60), .10, .016, CH, b, (0, 1, 0), 20, 6, (1, .85), gloss=.9, metal=.9)
        m.box((s * .43, 1.075, .56), (.10, .03, .13), hexc('d01818'), b, .01, emis=.4)
        m.sign((s * .5265, .56, .665), .60, .235, TEX('truck'), b, R=rotm((0, 0, 90 * s)))
        m.tube([(s * .50, .08, .80), (s * .50, .32, .815), (s * .50, .80, .815), (s * .50, 1.05, .80)], .022, CH, b, 8, gloss=.9, metal=.9)
    for i in range(5): m.box((0, -1.215, .50 + i * .042), (.50, .02, .020), CH if i % 2 == 0 else K, b, .004, gloss=.9, metal=.8)
    m.tube([(-.56, -1.12, .33), (-.50, -1.25, .33), (0, -1.28, .33), (.50, -1.25, .33), (.56, -1.12, .33)], .062, CH, b, 10, gloss=.95, metal=.95); m.box((0, 1.10, .33), (1.02, .08, .11), CH, b, .03, gloss=.95, metal=.9)
    m.sign((0, -1.352, .335), .28, .085, TEX('plate'), b)
    # wreath + Christmas lights
    a = np.linspace(0, 2 * math.pi, 60); O = [(.13 * math.cos(t), -1.24, .64 + .13 * math.sin(t)) for t in a]; m.clumps(O, [(math.cos(t) * .8 + rng.uniform(-.6, .6), -.8, math.sin(t) * .8 + rng.uniform(-.6, .6)) for t in a], .06, .016, [hexc('14602a'), hexc('1f7a38')], b)
    for t in a[::8]: m.ball((.13 * math.cos(t), -1.285, .64 + .13 * math.sin(t)), .018, hexc('e02020'), b, 8, emis=.2)
    m.ball((0, -1.29, .51), (.05, .02, .03), hexc('d01818'), b, 10)
    LC = [hexc(c) for c in ('ff3a2a', '3aff5a', '3f8bff', 'ffd23a', 'ff5af0')]; path = [(s * .53, y, .83 + .02 * math.sin(y * 14)) for s in (1, -1) for y in np.linspace(.06, 1.06, 11)] + [(x, -.73, 1.155) for x in np.linspace(-.40, .40, 9)]
    for i, p in enumerate(path): m.ball(p, .026, LC[i % 5], b, 8, emis=.9)
    # garbage bags
    for i, (x, y, z, r) in enumerate([(-.26, .80, .66, .165), (.24, .82, .66, .17), (.0, .84, .84, .14), (.33, .40, .66, .115), (-.33, .40, .66, .115)]):
        bag(m, (x, y, z), r, b, i)
    for n, _, p in J[1:]:
        p = A(p); s = np.sign(p[0]); X = A([s, 0, 0.])
        m.tube([p - X * .09, p - X * .085, p + X * .075, p + X * .09], [.20, .238, .238, .20], K, n, 28, gloss=.25)
        for i in range(16):
            t = 2 * math.pi * i / 16; m.box(p + A([0, math.cos(t) * .236, math.sin(t) * .236]), (.17, .035, .018), hexc('101114'), n, .004, rot=(math.degrees(t) - 90, 0, 0))
        m.cyl(p + X * .06, p + X * .098, .135, .125, CH, n, 20, gloss=.95, metal=.95)
        for i in range(5): t = 2 * math.pi * i / 5; m.cyl(p + X * .09 + A([0, math.cos(t) * .08, math.sin(t) * .08]), p + X * .106 + A([0, math.cos(t) * .08, math.sin(t) * .08]), .022, .022, hexc('30323a'), n, 8)
        m.ball(p + X * .1, .03, CH, n, 10, gloss=.95, metal=.9)
    m.ao(.65, .4); m.finish(); return m

def bag(m, c, r, bone=None, sd=0):
    c = A(c, float)
    m.blob([E(c, (r, r, r * .92), hexc('1d1f26'), bone), C(c + [0, 0, r * .8], c + [0, 0, r * 1.12], r * .30, r * .12, hexc('1d1f26'), bone), C(c + [0, 0, r * 1.12], c + [r * .1, 0, r * 1.45], r * .10, r * .30, hexc('1d1f26'), bone)], h=r * .10, k=r * .35,
           disp=lambda p: r * (.09 * vnoise(p, 1.3 / r, sd) + .05 * np.abs(vnoise(p * [1, 1, .4], 3.2 / r, sd + 3))), gloss=.9)
    m.torus(c + [0, 0, r * 1.12], r * .13, r * .05, hexc('d6281e'), bone, n=12, seg=6)

def items():
    m = Model('bag'); bag(m, (0, 0, 0), .20); m.ao(.4, .2); m.finish(False)
    CU = hexc('3f8a2c'); m = Model('cuke'); m.blob([C((0, -.24, 0), (0, .22, .03), .085, .10, CU)], h=.02, disp=lambda p: .010 * ss(.5, .8, vnoise(p, 26, 3)), gloss=.6, paint=lambda p, c: c * (1 + .5 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 7))[:, None]); m.cyl((0, .30, .035), (0, .38, .06), .02, .015, hexc('6b7a2a'))
    for s in (1, -1): m.ball((s * .045, -.31, .035), .022, hexc('ffe23a'), None, 8, emis=1.)
    m.finish(False)
    CR = hexc('d0903a'); m = Model('chimi'); m.blob([C((-.16, 0, 0), (.16, 0, 0), .10, .10, CR), E((.22, 0, 0), (.05, .09, .09), CR), E((-.22, 0, 0), (.05, .09, .09), CR)], h=.02, disp=lambda p: .010 * vnoise(p, 14), gloss=.5, paint=lambda p, c: c * (1 + .35 * vnoise(p, 17))[:, None]); m.finish(False)

if __name__ == '__main__':
    from preview import preview
    which = sys.argv[sys.argv.index('--') + 1:]
    for n in which:
        dict(mokina=mokina, corky=corky, truck=truck, items=items)[n]()
        if n != 'items': preview(n)
