import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_heroes import *
# gloss codes understood by the game's shader: stone blocks .01, snow .03, small brick .05, wood .07
STONE, SNOW, BRICK, WOOD = .01, .03, .05, .07
LC = [hexc(c) for c in ('ff3a2a', '3aff5a', '4f8bff', 'ffd23a', 'ff5af0')]; WH = hexc('e8eef8')

def ground(m, x0, x1, y0, y1, step, h, col, gloss, z=0.):
    xs, ys = np.arange(x0, x1 + step / 2, step), np.arange(y0, y1 + step / 2, step); X, Y = np.meshgrid(xs, ys); P = np.stack([X, Y, 0 * X], -1).reshape(-1, 3); P[:, 2] = z + h(P); n = len(xs)
    Fs = [(r * n + c, r * n + c + 1, (r + 1) * n + c + 1, (r + 1) * n + c) for r in range(len(ys) - 1) for c in range(n - 1)]
    m.add(P, Fs, col(P) if callable(col) else col, gloss=gloss, sharp=180)
def lights(m, a, b, n, sag=.3, r=.055, wire=True):
    a, b = A(a, float), A(b, float); t = np.linspace(0, 1, n); P = a + (b - a) * t[:, None]; P[:, 2] -= sag * 4 * t * (1 - t)
    if wire: m.tube(P, .012, hexc('101510'), seg=4)
    for i, p in enumerate(P): m.ball(p - [0, 0, r], (r * .8, r * .8, r * 1.2), LC[i % 5], None, 6, emis=1.)
def pine(m, c, h, lit=True, seed=0, col='1d5a30'):
    c = A(c, float); m.cyl(c, c + [0, 0, h * .2], h * .045, h * .04, hexc('4a3020'), seg=8); O, D_, L, W = [], [], [], []
    for k in range(9):
        t = k / 9.; R = h * .30 * (1 - t) ** .9; z = h * (.15 + .80 * t); n = max(7, int(20 * (1 - t)))
        for i in range(n): a = 2 * math.pi * (i + .5 * (k % 2)) / n; O.append(c + [0, 0, z + h * .08]); D_.append((math.cos(a), math.sin(a), -.55)); L.append(R * rng.uniform(1.02, 1.25) + h * .02); W.append(h * .034)
    m.clumps(O, D_, L, W, [hexc(col), hexc('2a7340'), hexc('184a28')], flat=.35, rows=3)
    i = rng.choice(len(O), len(O) // 2, False); m.clumps(A(O)[i] + [0, 0, h * .018], A(D_)[i], A(L)[i] * .86, A(W)[i] * .8, [WH], flat=.3, rows=3)
    if lit:
        for k in range(46): t = rng.uniform(0, .92); a = k * 2.4; R = h * .31 * (1 - t) ** .9; m.ball(c + [math.cos(a) * R, math.sin(a) * R, h * (.14 + .8 * t)], h * .012 + .012, LC[k % 5], None, 6, emis=1.)
        q = []; 
        for i in range(10): a = math.pi / 5 * i; r = h * (.075 if i % 2 == 0 else .032); q.append((math.sin(a) * r, math.cos(a) * r))
        m.prism(q[::-1], c + [0, 0, h * 1.03], h * .03, hexc('ffd84a'), emis=.9)
def deadtree(m, c, h, col='2a2230'):
    def br(p, d, l, r, n):
        q = [A(p)]; 
        for i in range(4): d = d + rng.uniform(-.22, .22, 3); d /= np.linalg.norm(d); q.append(q[-1] + d * l / 4)
        m.tube(q, np.linspace(r, r * .55, 5), hexc(col), seg=6, gloss=WOOD)
        if n:
            for i in range(3): br(q[rng.randint(2, 5)], d * .7 + rng.uniform(-1, 1, 3) * [1, .6, .6] + [0, 0, .25], l * .68, r * .52, n - 1)
    br(c, A([0, 0, 1.]), h * .45, h * .045, 3)
def sign(m, c, w, tex='evergreen', posts=True, h=None, hat=False, yaw=0):
    c = A(c, float); h = h or w * .547; R = rotm((0, 0, yaw)); fr = hexc('dfe5df') if tex != 'woodsign' else hexc('5a3a20')
    m.box(c + [0, .06, 0], (w + .10, .08, h + .10), fr, bev=.03, rot=(0, 0, yaw)); m.sign(c - R.dot(A([0, .0, 0])) , w, h, TEX(tex), R=R, emis=.10)
    if posts:
        for s in (1, -1): p = c + R.dot(A([s * w * .36, .16, 0])); m.cyl((p[0], p[1], 0), (p[0], p[1], p[2] + h * .5), .07, .07, hexc('6a7078'), seg=10, gloss=.6)
    m.blob([C(c + R.dot(A([-w * .5, .05, h * .54])), c + R.dot(A([w * .5, .05, h * .54])), .10, .13, WH)], h=.05, disp=lambda p: .05 * vnoise(p, 4), gloss=SNOW)
def snowpile(m, c, r, col=WH): m.blob([E(c, r, col)], h=max(.06, max(r) * .07), disp=lambda p: .10 * min(r) * vnoise(p, 2.2), gloss=SNOW, clip=(A([-99, -99, -.1]), A([99, 99, 99.])))
def present(m, c, s, i=0, rot=0):
    c = A(c, float); a, b = [('c42026', 'f1c232'), ('1f7a3a', 'e8e8e8'), ('3558c0', 'f1c232'), ('8a2fb0', '9cf05a'), ('e8e4d8', 'c42026')][i % 5]
    m.box(c + [0, 0, s * .4], (s, s, s * .8), hexc(a), bev=.02, rot=(0, 0, rot), gloss=.4); m.box(c + [0, 0, s * .4], (s * 1.02, s * .18, s * .82), hexc(b), bev=.01, rot=(0, 0, rot), gloss=.6); m.box(c + [0, 0, s * .4], (s * .18, s * 1.02, s * .82), hexc(b), bev=.01, rot=(0, 0, rot), gloss=.6)
    for k in (1, -1): m.torus(c + [k * s * .14, 0, s * .90], s * .12, s * .035, hexc(b), axis=(0, 1, 0), n=12, seg=5, gloss=.6)
def snowman(m, c, s, evil=False):
    c = A(c, float); m.blob([E(c + [0, 0, .42 * s], .48 * s, WH), E(c + [0, 0, 1.08 * s], .36 * s, WH), E(c + [0, 0, 1.62 * s], .29 * s, WH)], h=.045 * s, k=.08 * s, disp=lambda p: .015 * s * vnoise(p, 9), gloss=SNOW)
    h = c + [0, 0, 1.64 * s]; m.tube([h + [0, -.26 * s, -.02 * s], h + [0, -.55 * s, -.06 * s]], [.05 * s, .005], hexc('f08a24'), seg=8); K = hexc('101014')
    for k in (1, -1): m.box(h + [k * .11 * s, -.27 * s, .07 * s], (.17 * s, .05 * s, .10 * s), K, bev=.02 * s, gloss=1.); m.tube([c + [k * .30 * s, 0, 1.15 * s], c + [k * .62 * s, -.05, 1.35 * s], c + [k * .85 * s, -.05, 1.65 * s]], [.03 * s, .025 * s, .015 * s], hexc('4a3020'), seg=6)
    m.box(h + [0, -.28 * s, .09 * s], (.12 * s, .04 * s, .03 * s), K, bev=.005); m.cyl(h + [0, 0, .24 * s], h + [0, 0, .28 * s], .33 * s, .33 * s, K); m.cyl(h + [0, 0, .27 * s], h + [0, 0, .62 * s], .21 * s, .23 * s, K); m.cyl(h + [0, 0, .29 * s], h + [0, 0, .37 * s], .222 * s, .225 * s, hexc('b01c20'))
    m.torus(c + [0, 0, 1.36 * s], .26 * s, .07 * s, hexc('b81e24'), n=20, seg=8); m.torus(c + [0, -.03 * s, 1.24 * s], .31 * s, .022 * s, hexc('e8b030'), axis=(0, .35, 1), n=22, seg=5, gloss=.9, metal=.9)
    for z in (.95, 1.12): m.ball(c + [0, -.35 * s, z * s], .035 * s, K, seg=8)

def bungalow(m, x, y, col, k=0):
    """Chicago-style brick bungalow facing -Y"""
    W, D_, H = 5.0, 6.5, 2.7; B_ = hexc(col); TR = hexc('e6dfcc'); c = A([x, y, 0.])
    m.box(c + [0, D_ / 2, H / 2 + .3], (W, D_, H), B_, bev=.03, gloss=BRICK); m.box(c + [0, D_ / 2, .25], (W + .12, D_ + .12, .5), hexc('8f8a80'), bev=.03, gloss=STONE)
    bx = c + [-.95, 0, 0]; m.prism([(-1.35, 0), (-.95, -.75), (.95, -.75), (1.35, 0)], bx + [0, 0, 1.55], 2.6, B_, R=A([[1, 0, 0], [0, 0, 1.], [0, 1, 0]]).dot(np.diag([1, -1, 1.])) if 0 else A([[1., 0, 0], [0, 0, 1.], [0, -1., 0]]), gloss=BRICK)
    # hipped roof with snow
    def roof(z, o, col, g, hh):
        a, b, y0, y1 = -W / 2 - o, W / 2 + o, -o - .55, D_ + o; V = [(a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z), (0, 1.6, z + hh), (0, D_ - 1.8, z + hh), (a, y0, z - .14), (b, y0, z - .14), (b, y1, z - .14), (a, y1, z - .14)]
        m.add(A(V) + c, [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (6, 7, 1, 0), (7, 8, 2, 1), (8, 9, 3, 2), (9, 6, 0, 3), (9, 8, 7, 6)], col, gloss=g, sharp=20)
    roof(H + .32, .35, hexc('4a3a34'), WOOD, 1.65); roof(H + .44, .30, WH, SNOW, 1.68)
    m.box(c + [0, .55, H + 1.0], (1.7, 1.3, .8), B_, bev=.02, gloss=BRICK); m.box(c + [0, -.12, H + 1.05], (1.2, .05, .5), hexc('ffd07a'), bev=.01, emis=.85); m.prism([(-1.05, 0), (1.05, 0), (0, .62)], c + [0, .5, H + 1.42], 1.6, WH, gloss=SNOW)
    m.box(c + [1.7, 3.6, H + 1.7], (.55, .55, 1.8), B_, gloss=BRICK); m.box(c + [1.7, 3.6, H + 2.65], (.66, .66, .16), WH, gloss=SNOW)
    WN = hexc('ffc968')
    for dx, w_ in ((0, .95), ): m.box(bx + [dx, -.76, 1.85], (w_ + .16, .05, 1.36), TR, bev=.01); m.box(bx + [dx, -.79, 1.85], (w_, .04, 1.2), WN, bev=.01, emis=.85); m.box(bx + [dx, -.815, 1.85], (.045, .03, 1.2), TR, bev=.005); m.box(bx + [dx, -.815, 2.0], (w_, .03, .045), TR, bev=.005)
    for s in (1, -1): m.box(bx + [s * 1.17, -.40, 1.85], (.62, .05, 1.2), WN, bev=.01, rot=(0, 0, s * 62), emis=.8)
    m.box(bx + [0, -.40, 1.05], (2.5, .92, .12), TR, bev=.03)
    dx = 1.55; m.box(c + [dx, -.02, 1.65], (1.02, .08, 2.1), TR, bev=.02); m.box(c + [dx, -.06, 1.60], (.84, .06, 1.92), hexc(['a02020', '1f6a3a', '27407a', '6a2a7a'][k % 4]), bev=.02, gloss=.5); m.box(c + [dx, -.10, 2.2], (.5, .03, .4), WN, bev=.01, emis=.8)
    a = np.linspace(0, 2 * math.pi, 34); m.clumps([c + [dx + .20 * math.cos(t), -.12, 1.72 + .20 * math.sin(t)] for t in a], [(math.cos(t) + rng.uniform(-.7, .7), -.8, math.sin(t) + rng.uniform(-.7, .7)) for t in a], .11, .028, [hexc('1c6a34'), hexc('155028')], rows=3); m.box(c + [dx, -.17, 1.52], (.14, .04, .09), hexc('d01c1c'))
    for i in range(4): m.box(c + [dx, -.35 - .3 * i, .54 - .14 * i], (1.3, .32, .16), hexc('9a958c'), bev=.02, gloss=STONE); m.box(c + [dx, -.35 - .3 * i, .63 - .14 * i], (1.24, .28, .04), WH, bev=.02, gloss=SNOW)
    for s in (1, -1): m.box(c + [dx + s * .75, -.85, .40], (.2, 1.4, .8), B_, bev=.03, gloss=BRICK); m.box(c + [dx + s * .75, -.85, .83], (.28, 1.46, .10), WH, bev=.04, gloss=SNOW)
    z = H + .20; lights(m, c + [-W / 2 - .3, -.88, z], c + [W / 2 + .3, -.88, z], 24, .10, .05); lights(m, c + [-.95, -.2, H + 1.45], c + [0, -.36, H + 2.05], 7, 0, .045, False); lights(m, c + [.95, -.2, H + 1.45], c + [0, -.36, H + 2.05], 7, 0, .045, False)
    for q in range(4): snowpile(m, c + [-2.3 + q * .75, -1.15, .12], (.5, .34, .34))

def castle(m, o, s, res=.13, lit=True):
    o = A(o, float); G = hexc('4f8a62'); T = lambda x, y, z: o + A([x, y, z]) * s; sc = lambda *a: A(a) * s; c = lambda a, b, r0, r1: C(T(*a), T(*b), r0 * s, r1 * s, G)
    P = [c((0, 3.4, -1), (0, 3.4, 8.8), 4.7, 3.3), c((-5.3, 2.6, -1), (-5.3, 2.6, 7.4), 2.0, 1.45), c((5.3, 2.6, -1), (5.3, 2.6, 6.6), 2.0, 1.5), c((-2.9, 4.8, 0), (-2.9, 4.8, 11.2), 1.7, 1.15), c((3.1, 4.8, 0), (3.1, 4.8, 10.2), 1.7, 1.2), c((.3, 4.6, 6), (.3, 4.6, 13.2), 2.4, 1.6), c((-8.6, 4.5, -1), (-8.6, 4.5, 4.6), 1.7, 1.2), c((8.6, 4.5, -1), (8.6, 4.5, 5.2), 1.7, 1.2),
         B(T(0, 4.6, 1.6), sc(9, .9, 2.0), .1, G)]
    P += [E(T(0, -.1, 6.2), sc(3.1, 2.3, 2.7), G, k=.6 * s), E(T(0, -1.0, 4.4), sc(1.9, 1.5, 1.2), G, k=.5 * s)]
    for q in (1, -1):
        P += [E(T(q * 1.45, -1.9, 7.15), sc(1.35, .60, .42), G, rot=(0, q * -20, 0), k=.25 * s), E(T(q * 2.2, -1.2, 4.95), sc(.95, .85, .65), G, rot=(0, q * 25, 0), k=.4 * s), c((q * 2.0, -1.5, 4.6), (q * 2.1, -1.9, -1), .62, .95)]
    P += [E(T(0, -2.0, 5.55), sc(.35, .42, .85), G, k=.3 * s)]
    for q in (1, -1): P += [E(T(q * 1.28, -2.0, 6.15), sc(.88, 1.35, .66), hexc('0d2417'), rot=(0, q * -14, 0), op='-', k=.15 * s), E(T(q * .24, -2.3, 5.15), sc(.17, .8, .34), hexc('0d2417'), rot=(0, q * -16, 0), op='-', k=.06 * s)]
    P += [B(T(0, -1.2, 1.2), sc(1.30, 3.4, 2.25), .3 * s, hexc('12301f'), op='-', k=.2 * s), E(T(.3, 3.0, 11.3), sc(.6, 1.3, .8), hexc('0d2417'), op='-', k=.05 * s)]
    m.blob(P, h=res * s, k=.35 * s, kc=.04 * s, disp=lambda p: s * (.10 * vnoise(p / s, 1.4) + .05 * vnoise(p / s, 4.5)), gloss=STONE, paint=lambda p, c_: c_ * (1 + .28 * vnoise(p / s, .8) + .12 * vnoise(p / s, 5))[:, None], clip=(A([-999, -999, -.3]), A([999, 999, 999.])))
    for (x, y, z, r) in ((-5.3, 2.6, 7.4, 1.6), (5.3, 2.6, 6.6, 1.65), (-2.9, 4.8, 11.2, 1.3), (3.1, 4.8, 10.2, 1.35), (.3, 4.6, 13.2, 1.8), (-8.6, 4.5, 4.6, 1.35), (8.6, 4.5, 5.2, 1.35), (0, 3.4, 8.8, 3.4)):
        m.cyl(T(x, y, z - .2), T(x, y, z + .5), r * s, r * 1.12 * s, G, seg=18, gloss=STONE); n = int(6 + r * 2.4)
        for i in range(n):
            a = 2 * math.pi * i / n + .2; m.box(T(x + math.cos(a) * r, y + math.sin(a) * r, z + .85), (.5 * s, .5 * s, .8 * s), A(G) * rng.uniform(.85, 1.1), bev=.06 * s, rot=(rng.uniform(-4, 4), rng.uniform(-4, 4), math.degrees(a)), gloss=STONE); m.box(T(x + math.cos(a) * r, y + math.sin(a) * r, z + 1.27), (.52 * s, .52 * s, .10 * s), WH, bev=.04 * s, rot=(0, 0, math.degrees(a)), gloss=SNOW)
    for i in range(6): x = (i - 2.5) * .42; m.tube([T(x, -2.35 + x * x * .15, 3.75), T(x, -2.45 + x * x * .15, 3.2), T(x, -2.42 + x * x * .15, 2.75 - (.35 if i in (1, 4) else 0))], [.23 * s, .19 * s, .03 * s], hexc('a9c4a0'), seg=8, gloss=STONE)
    if lit:
        for q in (1, -1): m.ball(T(q * 1.28, -1.25, 6.1), .36 * s, hexc('5cff6a'), None, 12, emis=1.)
        m.box(T(0, 2.0, 1.4), (2.4 * s, .1, 3.4 * s), hexc('2fae4a'), emis=.55)
        for x, z in ((-5.3, 5.2), (5.3, 4.6), (-2.9, 9.4), (3.1, 8.6), (-8.6, 3.2), (8.6, 3.4)): m.box(T(x, 2.6 - 1.55 if abs(x) > 5 and abs(x) < 6 else 3.3, z), (.35 * s, .3 * s, .8 * s), hexc('b7ff5a'), bev=.05 * s, emis=.95)

def brazier(m, c, s=1.):
    c = A(c, float); I = hexc('2b2a30'); m.cyl(c, c + [0, 0, .1 * s], .32 * s, .26 * s, I, gloss=.6); m.cyl(c + [0, 0, .1 * s], c + [0, 0, 1.0 * s], .06 * s, .05 * s, I, gloss=.6); m.tube([c + [0, 0, 1.0 * s], c + [0, 0, 1.12 * s], c + [0, 0, 1.32 * s]], [.08 * s, .28 * s, .36 * s], I, seg=14, gloss=.6)
    m.clumps([c + [rng.uniform(-.2, .2) * s, rng.uniform(-.2, .2) * s, 1.2 * s] for _ in range(16)], [(rng.uniform(-.25, .25), rng.uniform(-.25, .25), 1) for _ in range(16)], [rng.uniform(.3, .75) * s for _ in range(16)], .09 * s, [hexc('6dff4a'), hexc('c8ff6a'), hexc('2ff06a')], bend=(0, 0, 0), emis=1.)

def street():
    m = Model('stage_street')
    ground(m, -26, 26, -7, 17, .5, lambda p: .05 * vnoise(p, .8) + .12 * ss(2.2, 5, p[:, 1]) + .18 * ss(1.2, 4., p[:, 1]) * vnoise(p, .45), lambda p: np.where(((p[:, 1] < 2.1) & (p[:, 1] > -5))[:, None], A(hexc('8f98b4')) * (1 - .30 * ss(-.1, .5, vnoise(p * [.35, 1.6, 1], 1.1)))[:, None], A(WH)), SNOW)
    m.box((0, 2.55, .04), (52, .5, .22), hexc('a7adba'), bev=.05, gloss=STONE); m.box((0, 2.62, .15), (52, .42, .10), WH, bev=.05, gloss=SNOW)
    for i, (x, col) in enumerate(((-16.6, '8a4a34'), (-10.0, 'a8703c'), (-3.4, '7c3a30'), (3.4, 'a35a3c'), (10.2, '90603a'), (17, '7a4038'))): bungalow(m, x, 7.4, col, i)
    for x, h, y in ((-6.7, 3.4, 5.0), (6.9, 3.9, 5.2), (13.6, 3.2, 5.0), (-13.3, 3.6, 5.2)): pine(m, (x, y, .1), h)
    for x in (-19.5, 0.0, 20): deadtree(m, (x, 6.2, 0), 6)
    sign(m, (-4.0, 3.5, 2.65), 2.7); m.blob([C((-5.2, 3.5, 3.5), (-5.45, 3.5, 3.95), .28, .16, hexc('b81d24')), C((-5.45, 3.5, 3.95), (-5.8, 3.45, 3.75), .15, .06, hexc('b81d24')), E((-5.85, 3.42, 3.62), .12, WH)], h=.035)
    for x in (7.9, -9.2): # street lamps
        m.cyl((x, 3.1, 0), (x, 3.1, 4.6), .09, .06, hexc('3a4048'), seg=10, gloss=.6); m.tube([(x, 3.1, 4.5), (x, 2.8, 4.85), (x, 2.0, 4.9)], .05, hexc('3a4048'), seg=8, gloss=.6); m.box((x, 1.9, 4.86), (.26, .6, .12), hexc('3a4048')); m.box((x, 1.9, 4.78), (.2, .5, .05), hexc('ffdf9a'), emis=1.)
        for i in range(12): m.torus((x, 3.1, .3 + i * .32), .10, .03, hexc('c42026') if i % 2 else WH, axis=(.4, 0, 1), n=12, seg=5)
    m.sign((7.9, 2.98, 3.5), 1.3, .33, TEX('street95'), emis=.12)
    lights(m, (-9.2, 3.0, 4.4), (-1, 5.6, 4.2), 26, .7); lights(m, (7.9, 3.0, 4.4), (0, 5.6, 4.2), 26, .7)
    m.sign((-10.0, 6.38, 3.02), 2.9, 1.05, TEX('banner'), emis=.12)
    snowman(m, (2.6, 4.3, .05), 1.0); snowman(m, (10.6, 4.0, .05), .85)
    for i, (x, y, s) in enumerate(((4.4, 4.2, .5), (4.95, 4.5, .4), (-7.7, 4.1, .55), (-7.1, 4.4, .4), (.7, 4.6, .45), (12, 4.1, .5))): present(m, (x, y, .15), s, i, i * 25)
    for x in np.arange(-24, 25, 2.9): snowpile(m, (x + rng.uniform(-.5, .5), 3.3 + rng.uniform(-.1, .3), .05), (rng.uniform(.6, 1.3), .4, rng.uniform(.18, .4)))
    # Chicago skyline far behind
    SK = hexc('241c46')
    for i in range(46):
        x = -62 + i * 2.75 + rng.uniform(-.6, .6); h = rng.uniform(5, 11) + 7 * math.exp(-((x + 24) / 14) ** 2); w = rng.uniform(1.6, 2.7); m.box((x, 62, h / 2), (w, 2, h), SK, gloss=.2)
        for k in range(9): m.box((x + rng.uniform(-.4, .4) * w, 60.95, rng.uniform(.35, .95) * h), (.16, .05, .22), hexc('ffd27a'), bev=.01, emis=.9)
    for x, h, w in ((-25, 24, 3.0), (-26.0, 19, 3.0), (-24.0, 15.5, 3.0)): m.box((x, 60.5, h / 2), (w * .62, 2.4, h), SK)
    for s in (.45, -.45): m.cyl((-25 + s, 60.5, 24), (-25 + s, 60.5, 29), .10, .05, SK, seg=6); m.ball((-25 + s, 60.5, 29), .16, hexc('ff3030'), None, 6, emis=1.)
    m.prism([(-1.7, 0), (1.7, 0), (.8, 20), (-.8, 20)], (-15, 60.5, 0), 2.2, SK); m.cyl((-15.4, 60.5, 20), (-15.4, 60.5, 24), .08, .04, SK, seg=6); m.cyl((-14.6, 60.5, 20), (-14.6, 60.5, 24), .08, .04, SK, seg=6)
    castle(m, (15, 40, 1.5), 1.35, .34); m.blob([E((15, 48, -3), (26, 13, 7), hexc('9aa6cc'))], h=1.1, disp=lambda p: .7 * vnoise(p, .25), gloss=SNOW, clip=(A([-99, 20, -.5]), A([99, 99, 20.])))
    m.ao(.6, .8, 14); m.finish()

def gate():
    m = Model('stage_castle')
    ground(m, -26, 26, -7, 20, .5, lambda p: .04 * vnoise(p, .9) + .5 * ss(3.4, 9, p[:, 1]) * (np.abs(p[:, 0]) > 2.4) + .3 * ss(3, 6, p[:, 1]) * vnoise(p, .4), lambda p: np.where((p[:, 1] < 2.6)[:, None], A(hexc('7f8fa6')) * (1 - .25 * ss(-.2, .5, vnoise(p, .9)))[:, None], A(hexc('c8dbe0'))), SNOW)
    r = np.random.RandomState(5)
    for x in np.arange(-15, 15.1, 1.0):
        for y in np.arange(-3.0, 2.4, .9):
            if r.rand() < .66: m.box((x + .5 * (int(round(y / .9)) % 2) + r.uniform(-.03, .03), y, .0), (.94, .84, .16 + r.uniform(0, .04)), A(hexc('5a7a72')) * r.uniform(.75, 1.1), bev=.04, rot=(r.uniform(-1.2, 1.2), r.uniform(-1.2, 1.2), r.uniform(-1.5, 1.5)), gloss=STONE)
    castle(m, (0, 11.5, .1), 1.0, .155)
    for i in range(7): m.box((0, 8.6 - i * .7, .42 - i * .06), (3.4 + i * .15, .74, .24), A(hexc('5f8a72')) * (.9 + .03 * i), bev=.05, gloss=STONE)
    sign(m, (6.3, 6.5, 4.5), 4.4, yaw=-10); sign(m, (-5.6, 3.9, 1.45), 2.0, 'woodsign', yaw=10, h=1.0)
    for x, y, s in ((-2.7, 5.2, 1.2), (2.7, 5.2, 1.2), (-9.4, 3.6, 1.1), (9.4, 3.6, 1.1)): brazier(m, (x, y, .05), s)
    for x, y, h in ((-11.5, 6.5, 6.5), (11.8, 6.8, 7), (-15.5, 5, 6), (16, 5.2, 6.5), (-7.6, 7.0, 5)): deadtree(m, (x, y, .2), h, '241c2c')
    for x in (-20, -17.5, 18.5, 21): pine(m, (x, 9, .3), 5, False, col='163a2a')
    # cucumber vines with fruit crawling on the ground
    for i in range(16):
        x = rng.choice([-1, 1]) * rng.uniform(3.2, 13); y = rng.uniform(3.4, 5.4); pts = [(x + math.sin(k * .9 + i) * .35 + k * .22, y + math.cos(k * .7 + i) * .22, .12 + .16 * abs(math.sin(k * 1.1))) for k in range(9)]; m.tube(pts, .035, hexc('2f7a2a'), seg=6)
        for k in (2, 5, 7): m.blob([C(A(pts[k]) + [0, -.08, .10], A(pts[k]) + [.34, -.12, .13], .10, .085, hexc('3f8a2c'))], h=.035, disp=lambda p: .012 * vnoise(p, 16), gloss=.6, paint=lambda p, c: c * (1 + .5 * vnoise(p, 14))[:, None])
        m.clumps([pts[k] for k in range(9)], [(rng.uniform(-1, 1), -.6, .8) for _ in range(9)], .30, .085, [hexc('3c8f34'), hexc('2a6b26')], flat=.15, rows=3)
    for i in range(9): present(m, (-3.6 - i * .42 if i % 2 else 3.7 + i * .4, 4.0 + .3 * (i % 3), .1), .36 + .05 * (i % 3), i, i * 31)
    snowman(m, (4.6, 4.3, .1), .95)
    for x in np.arange(-24, 25, 2.6): snowpile(m, (x + rng.uniform(-.5, .5), 3.2 + rng.uniform(-.1, .4), .02), (rng.uniform(.6, 1.2), .4, rng.uniform(.16, .34)), hexc('c4dce0'))
    m.ao(.6, .8, 14); m.finish()

def throne():
    m = Model('stage_throne'); G = hexc('4c6a62'); r = np.random.RandomState(9)
    for x in np.arange(-15, 15.1, 1.5):
        for y in np.arange(-4.5, 8.0, 1.5): m.box((x, y, -.06), (1.47, 1.47, .16), A(hexc('54506e') if (int(round(x / 1.5)) + int(round(y / 1.5))) % 2 else hexc('3b5a4c')) * r.uniform(.85, 1.1), bev=.03, gloss=.55)
    m.box((0, 9.2, 4.5), (34, .8, 10), G, gloss=STONE)
    for i in range(4): m.box((0, 7.2 + i * .32, .1 + i * .2), (7.4 - i * .7, 3.6 - i * .5, .22), hexc('5b4a7a'), bev=.04, gloss=STONE)
    m.box((0, 4.9, .012), (2.0, 4.6, .03), hexc('7a1424'), bev=.01); 
    for s in (1, -1): m.box((s * .93, 4.9, .016), (.10, 4.6, .032), hexc('d9a02a'), bev=.005, metal=.6, gloss=.7)
    # skull throne: giant cucumber skull
    c = A([0, 7.9, 2.6]); GR = hexc('4b8f5a'); P = [E(c + [0, .1, .9], (1.75, .9, 1.55), GR), E(c + [0, -.2, -.6], (1.2, .75, .8), GR)]
    for s in (1, -1): P += [E(c + [s * .78, -.62, 1.25], (.72, .28, .22), GR, rot=(0, s * -22, 0), k=.15), E(c + [s * 1.15, -.4, .0], (.5, .42, .36), GR)]
    for s in (1, -1): P += [E(c + [s * .66, -.85, .72], (.48, .7, .36), hexc('0c1f14'), rot=(0, s * -16, 0), op='-', k=.08), E(c + [s * .13, -.95, .10], (.09, .5, .2), hexc('0c1f14'), rot=(0, s * -16, 0), op='-', k=.04)]
    m.blob(P, h=.075, k=.25, disp=lambda p: .03 * vnoise(p, 3), gloss=STONE)
    for s in (1, -1): m.ball(c + [s * .66, -.42, .70], .2, hexc('6dff5a'), None, 12, emis=1.)
    for i in range(7): x = (i - 3) * .27; m.tube([c + [x, -.86 + x * x * .2, -.45], c + [x, -.92 + x * x * .2, -1.0]], [.13, .02], hexc('d8dcb0'), seg=8)
    m.box((0, 7.35, 1.05), (1.5, .8, .35), hexc('4a1f7a'), bev=.1); 
    for s in (1, -1): m.box((s * 1.0, 7.3, 1.25), (.3, .9, .8), G, bev=.05, gloss=STONE)
    # candy-cane pillars strangled by vines
    for x in (-10.5, -5.2, 5.2, 10.5):
        a = A([x, 5.6, 0.]); pts = [a + [0, 0, z] for z in np.linspace(.4, 8.4, 60)]; m.tube(pts, .48, (1, 1, 1), seg=20, gloss=.5); p = m.parts[-1]; i, j = np.divmod(np.arange(1200), 20); p['c'][:1200] = np.where((((i / 11. + j / 20.) % 1) < .5)[:, None], lin(hexc('8f1d2a')), lin(hexc('b9b6a8')))
        m.box(a + [0, 0, .2], (1.4, 1.4, .45), G, bev=.06, gloss=STONE); m.box(a + [0, 0, 8.4], (1.4, 1.4, .5), G, bev=.06, gloss=STONE)
        v = [a + [math.cos(t) * .56, math.sin(t) * .56, .4 + t * .33] for t in np.linspace(0, 21, 80)]; m.tube(v, .06, hexc('2f7a2a'), seg=6); q = v[4::5]; m.clumps(q, [(rng.uniform(-1, 1), -1, rng.uniform(-.4, .7)) for _ in q], .36, .10, [hexc('3c8f34'), hexc('2a6b26')], flat=.15, rows=3)
        for e in v[7::14]: m.blob([C(e, e - A([0, .1, .45]), .10, .12, hexc('3f8a2c'))], h=.04, disp=lambda p: .012 * vnoise(p, 16), gloss=.6, paint=lambda p, c_: c_ * (1 + .5 * vnoise(p, 14))[:, None])
    for x in (-7.8, 7.8): # tall windows onto the storm
        m.box((x, 8.78, 4.4), (2.5, .1, 4.6), hexc('8a5af0'), bev=.02, emis=.55); m.box((x, 8.7, 4.4), (.12, .1, 4.6), G); 
        for z in (3.2, 4.6, 6.0): m.box((x, 8.7, z), (2.5, .1, .12), G)
        m.box((x, 8.65, 2.0), (3.0, .4, .3), G, bev=.05, gloss=STONE); m.prism([(-1.4, 0), (1.4, 0), (0, 1.5)], (x, 8.72, 6.6), .3, G, gloss=STONE)
    for x in (-2.9, 2.9): # banners
        m.box((x, 8.6, 5.4), (1.3, .06, 3.6), hexc('4a1f7a'), bev=.02); m.prism([(-.65, 0), (.65, 0), (0, -.7)][::-1], (x, 8.6, 3.62), .06, hexc('4a1f7a')); m.blob([C((x, 8.5, 4.9), (x, 8.5, 6.0), .26, .24, hexc('6fd04a'))], h=.05); 
        for s in (1, -1): m.ball((x + s * .1, 8.27, 5.7), .055, hexc('ffe23a'), None, 8, emis=1.)
    # stolen Christmas: heaps of presents, caged tree, pickle jars
    for side in (-1, 1):
        for i in range(26):
            t = rng.uniform(0, 1); s = rng.uniform(.35, .75); x = side * (7.8 + rng.normal(0, 1.1)); y = 6.3 + rng.uniform(-.7, 1.2); present(m, (x, y, max(0, 1.6 - abs(x - side * 7.8) * .8) * t), s, i, rng.uniform(0, 90))
    pine(m, (-3.55, 6.6, 0), 3.0); pine(m, (13, 6.5, 0), 3.8)
    for a in np.linspace(0, 2 * math.pi, 14, endpoint=False): x, y = -3.55 + 1.02 * math.cos(a), 6.6 + 1.02 * math.sin(a); m.tube([(x, y, 0), (x, y, 2.9), (-3.55 + .5 * math.cos(a), 6.6 + .5 * math.sin(a), 3.6)], .032, hexc('22222a'), seg=6, gloss=.7)
    for x, y in ((3.3, 6.2), (3.95, 6.6), (4.1, 5.9)): m.cyl((x, y, 0), (x, y, .95), .3, .3, hexc('7dff5a'), seg=18, gloss=1., emis=.5); m.cyl((x, y, .95), (x, y, 1.1), .31, .31, hexc('d9a02a'), seg=18, gloss=.8, metal=.8); m.blob([C((x - .08, y - .22, .3), (x + .05, y - .22, .7), .10, .10, hexc('2f6e22'))], h=.04)
    for x in (-1.9, 1.9, -7.8, 7.8, -13, 13): brazier(m, (x, 4.6, 0), 1.15)
    for x in np.arange(-12, 12.1, 4.0): m.torus((x, 3.8, 6.4), .75, .06, hexc('26262e'), n=24, seg=6, gloss=.7); m.cyl((x, 3.8, 6.5), (x, 3.8, 10), .025, .025, hexc('26262e'), seg=6); [m.ball((x + .75 * math.cos(a), 3.8 + .75 * math.sin(a), 6.52), (.05, .05, .11), hexc('9cff5a'), None, 6, emis=1.) for a in np.linspace(0, 6.28, 8, endpoint=False)]
    lights(m, (-10.5, 5.0, 6.6), (-5.2, 5.0, 6.6), 18, .9, .06); lights(m, (-5.2, 5.0, 6.6), (5.2, 5.0, 6.6), 30, 1.1, .06); lights(m, (5.2, 5.0, 6.6), (10.5, 5.0, 6.6), 18, .9, .06)
    m.ao(.65, .8, 14); m.finish()

if __name__ == '__main__':
    import build_heroes, kit; kit.DETAIL = 1.0
    for n in sys.argv[sys.argv.index('--') + 1:]:
        globals()[n]()
        import bpy
        s = bpy.context.scene; s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True
        for q in s.world.node_tree.nodes:
            if q.type == 'BACKGROUND': q.inputs[0].default_value = (.25, .22, .45, 1)
        c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); s.collection.objects.link(co); s.camera = co; c.lens = 30; co.location = (0, -7.5, 1.9); co.rotation_euler = (math.radians(92), 0, 0)
        l = bpy.data.lights.new('l', 'SUN'); l.energy = 2; lo = bpy.data.objects.new('l', l); s.collection.objects.link(lo); lo.rotation_euler = (.8, 0, .5)
        s.render.engine = 'CYCLES'; s.cycles.samples = 12; s.cycles.use_denoising = True; s.view_settings.view_transform = 'Standard'; s.render.resolution_x = 1100; s.render.resolution_y = 620; s.render.filepath = os.environ['IMM_PREV'] + '/st_%s.png' % n; bpy.ops.render.render(write_still=True)
