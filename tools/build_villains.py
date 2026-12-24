import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_heroes import *

def limbs(pos, S, hand=None, r=1., hr=.078):
    P, H = [], []
    for s, n in ((1, 'L'), (-1, 'R')):
        sh, el, ha = pos['arm' + n], pos['fore' + n], pos['hand' + n]; d = (ha - sh) / np.linalg.norm(ha - sh)
        P += [E(sh, .095 * r, S, 'arm' + n), C(sh, el, .08 * r, .06 * r, S, 'arm' + n), E(el + d * .06, (.072 * r,) * 3, S, 'fore' + n), C(el, ha, .062 * r, .05 * r, S, 'fore' + n)]
        H += fist(ha, s, hand or S, 'hand' + n, hr)
        lg, kn, ft = pos['leg' + n], pos['shin' + n], pos['foot' + n]
        P += [C(lg, kn, .10 * r, .078 * r, S, 'leg' + n), C(kn, ft, .075 * r, .055 * r, S, 'shin' + n)]
    return P, H
def P_(J): return {b[0]: A(b[2], float) for b in J}

# =============================================================== CHIMICHANGA PELUDO (battle 1)
def chimichanga():
    J = humanoid(w=.33, sh=1.02, neck=1.08, hip=.52, hipw=.15); m = Model('chimichanga', J); pos = P_(J); FU = hexc('7a451d'); CR = hexc('c98432'); furs = [hexc(h) for h in ('8a5226', 'a2652f', '6a3a18', 'b87a3c')]
    L, H = limbs(pos, FU, hexc('8a5530'), 1.15, .092)
    body = [E((0, .02, .92), (.31, .22, .22), FU, 'chest'), E((0, -.04, .70), (.31, .26, .21), FU, 'spine'), E((0, 0, .55), (.23, .18, .13), FU, 'hips')] + L
    m.blob(body, h=.017, k=.06, gloss=.1); m.blob(H, h=.0115, k=.03, gloss=.2)
    p = m.parts[0]; V, N, W = p['V'], vnormals(p['V'], p['F']), p['w']; i = rng.choice(len(V), 5600)
    furs = [hexc(h) for h in ('9a5a28', 'b8742f', '7a431c', 'cf8d46', 'd9a767')]
    m.clumps(V[i] - N[i] * .01, N[i] * .55 + A([0, 0, -.75]) + rng.uniform(-.3, .3, (len(i), 3)), rng.uniform(.07, .16, len(i)), rng.uniform(.0045, .008, len(i)), furs, w=W[i], gloss=.15, wave=.22)
    for s, n in ((1, 'L'), (-1, 'R')):
        c = pos['hand' + n]; d = A([s * .7071, 0, -.7071])
        for k in range(4): q = c + d * .115 + A([0, -(k - 1.5) * .046, 0]) + A([s, 0, 1]) * .02; m.tube([q, q + d * .03, q + d * .055 - A([s * .015, 0, .015])], [.016, .012, .002], hexc('2a1c12'), 'hand' + n, 7, gloss=.7)
        f = pos['foot' + n]; m.blob([E(f + [0, -.06, -.02], (.10, .16, .06), hexc('8a5530'), 'foot' + n)] + [E(f + [(k - 1) * .062, -.20, -.035], (.038, .05, .04), hexc('9a6238'), 'foot' + n) for k in range(3)], h=.014, k=.03)
        for k in range(3): m.tube([f + [(k - 1) * .062, -.235, -.03], f + [(k - 1) * .066, -.285, -.055]], [.016, .002], hexc('2a1c12'), 'foot' + n, 7, gloss=.7)
    # head: the face from the picture on a fat fried-tortilla head
    hc = A([0, -.05, 1.60]); K = .385; H = HeadPt(hs.CHIMI, hc, K); head_mesh(m, hs.CHIMI, TEX('head_chimichanga'), K, hc)
    blond = [hexc(h) for h in ('e2ba80', 'cf9f60', 'f0d6a8', 'bb8748', 'f6e6c4')]
    ids = H.region(lambda x, y, z: ((y < np.where(z > -.3, .22, .0)) & (z > -.95) & (z < .95)).astype(float), 3000); O, D_, L_ = [], [], []
    for i in ids: p, n = H.out(i, .01); O.append(p); D_.append(n * .9 + A([0, .15, -.55]) + rng.uniform(-.35, .35, 3)); L_.append(rng.uniform(.07, .15))
    m.clumps(O, D_, L_, .0052, blond, 'head', bend=(0, .05, -.45), gloss=.2, wave=.30)
    # drooping moustache and brows
    O, D_, L_ = [], [], []
    for s in (1, -1):
        for k in range(330):
            t = rng.uniform(0, 1); x = .04 + .50 * t; z = -.27 - .10 * t - .42 * max(0, t - .55) ** 1.0 + rng.uniform(-.05, .05); p, n = H.front(s * x, z, .02); O.append(p); D_.append(A([s * (.8 - .5 * t), -.30, -.35 - .7 * t]) + rng.uniform(-.12, .12, 3)); L_.append(.055 + .03 * t)
        for k in range(110):
            t = rng.uniform(0, 1); p, n = H.front(s * (.18 + .55 * t), .70 + .06 * math.sin(t * 3) + rng.uniform(-.035, .035), .01); O.append(p); D_.append(A([s * .8, -.4, .25]) + rng.uniform(-.25, .25, 3)); L_.append(.045)
    m.clumps(O, D_, L_, .0042, [hexc(h) for h in ('b79a6e', '9c7f55', 'd8c6a2', '86683f', 'ece0c6')], 'head', bend=(0, 0, -.35), gloss=.25, wave=.16)
    # black shades
    BK = hexc('0b0b10'); fy = min(H.front(x, z)[0][1] for x in (.2, .44, .6) for z in (.25, .45, .6)) - .018
    for s in (1, -1):
        c = hc + [s * .162, 0, .132]; c[1] = fy; R = (0, s * -4, s * 9)
        m.blob([B(c, (.140, .012, .090), .035, BK, 'head', rot=R), B(c + [0, -.014, 0], (.120, .012, .071), .028, None, 'head', rot=R, op='-', k=.003)], h=.0085, k=.004, gloss=.95)
        m.blob([B(c + [0, .001, 0], (.124, .007, .075), .028, hexc('15161d'), 'head', rot=R)], h=.009, k=0, gloss=1.)
        e = H.front(s * .97, .36)[0]; m.tube([c + [s * .118, .012, .040], [c[0] + s * .175, c[1] + .06, c[2] + .040], [e[0] + s * .035, e[1] - .02, c[2] + .035], [e[0] + s * .035, e[1] + .14, c[2] + .02]], .0125, BK, 'head', 8, gloss=.9, flat=1.5)
    m.box((0, fy - .004, hc[2] + .158), (.09, .026, .026), BK, 'head', .008, gloss=.95)
    santa(m, hc + [0, .0, .42], .335, hexc('b81d24'), hexc('efeae2'), -1)
    # the name plank
    R = rotm((-10, -9, 0)); c = A([.0, -.335, .90]); m.box(c, (.50, .03, .25), hexc('a87443'), 'chest', .006, rot=(-10, -9, 0)); m.sign(c + R.dot(A([0, -.0165, 0])), .50, .25, TEX('plank'), 'chest', R=R)
    m.tube([c + R.dot(A([-.22, -.01, .11])), (-.17, -.18, 1.12), (0, .12, 1.17), (.17, -.18, 1.12), c + R.dot(A([.22, -.01, .11]))], .008, hexc('4a3520'), 'chest', 6)
    m.ao(.55, .3); m.finish()

def santa(m, c, r, RD, WH, side=1, bone='head', dirty=0.):
    c = A(c, float); fur = lambda p: .014 * vnoise(p, 40) + .008 * vnoise(p, 80)
    m.blob([F(lambda p: np.hypot(np.hypot(p[:, 0] - c[0], p[:, 1] - c[1]) - r * .92, (p[:, 2] - c[2]) * .75) - r * .20, WH, bone, bb=(c - r * 1.3, c + r * 1.3))], h=.0145, k=0, disp=fur, gloss=.05, paint=lambda p, q: q * (1 - dirty * (.5 + .5 * vnoise(p, 18)))[:, None])
    q = [c + A([side * x, y, z]) * r for x, y, z in ((0, 0, 0), (.15, .1, .55), (.6, .2, .95), (1.1, .15, .85), (1.42, .05, .40))]; w = [r * v for v in (.93, .78, .50, .28, .13)]
    m.blob([C(q[i], q[i + 1], w[i], w[i + 1], RD, bone) for i in range(4)], h=.015, k=.07, disp=lambda p: .008 * vnoise(p, 12), gloss=.12, paint=lambda p, q_: q_ * (1 + .12 * vnoise(p, 50))[:, None])
    m.blob([E(q[4] + [0, 0, -.03], r * .24, WH, bone)], h=.0135, disp=fur, gloss=.05)

# =============================================================== OMAN (battle 2) - hooded sorcerer
def skullface(m, hc, r, BO, eye, h=.0125, teeth=True, paint=None):
    hc = A(hc, float); u = lambda x, y, z: hc + A([x, y, z]) * r
    P = [E(u(0, .1, .18), A([.86, .95, .92]) * r, BO, 'head'), E(u(0, -.28, -.42), A([.60, .52, .56]) * r, BO, 'head'), E(u(0, -.55, -.80), A([.36, .28, .22]) * r, BO, 'head')]
    for s in (1, -1): P += [E(u(s * .56, -.50, -.14), A([.26, .24, .16]) * r, BO, 'head', rot=(0, s * -20, 0)), E(u(s * .36, -.72, .40), A([.34, .17, .12]) * r, BO, 'head', rot=(0, s * -24, 0), k=.03)]
    P += [E(u(0, -.86, -.10), A([.08, .10, .22]) * r, BO, 'head', k=.03)]
    for s in (1, -1): P += [E(u(s * .37, -.90, .13), A([.25, .30, .19]) * r, A(BO) * .16, 'head', rot=(0, s * 20, 0), op='-', k=.02), E(u(s * .075, -.98, -.24), A([.06, .16, .10]) * r, A(BO) * .16, 'head', rot=(0, s * -20, 0), op='-', k=.01)]
    P += [E(u(0, -.92, -.60), A([.40, .26, .13]) * r, A(hexc('2a0a10')), 'head', op='-', k=.02)]
    m.blob(P, h=h, k=.06, kc=.012, paint=paint, gloss=.35)
    for s in (1, -1): m.ball(u(s * .36, -.70, .12), r * .105, eye, 'head', 12, emis=1.); m.ball(u(s * .355, -.80, .12), r * .035, (1, 1, .9), 'head', 8, emis=1.)
    if teeth:
        for k in range(8):
            x = (k - 3.5) * .092; y = -.76 + x * x * .9
            for z, zz in ((-.52, .11), (-.665, .10)): m.box(u(x, y, z), (.082 * r, .10 * r, zz * r * 1.2), hexc('e8dcae'), 'head', .006, gloss=.6)

def oman():
    J = humanoid(w=.24, sh=.98, neck=1.08, hip=.52); m = Model('oman', J); pos = P_(J); RB = hexc('7c1620'); IN = hexc('3a0a12'); SK = hexc('8f9f8c'); G = hexc('d09a28')
    P = [E((0, .03, .92), (.23, .17, .17), RB, 'chest'), E((0, .06, 1.02), (.22, .16, .13), RB, 'chest'), C((0, .02, .85), (0, .02, .55), .19, .22, RB, 'spine'), C((0, .02, .55), (0, .02, .20), .23, .30, RB, 'hips'), C((.13, 0, .36), (.16, 0, .12), .18, .20, RB, 'legL'), C((-.13, 0, .36), (-.16, 0, .12), .18, .20, RB, 'legR')]
    for s, n in ((1, 'L'), (-1, 'R')):
        sh, el, ha = pos['arm' + n], pos['fore' + n], pos['hand' + n]; d = (ha - sh) / np.linalg.norm(ha - sh); P += [E(sh, .09, RB, 'arm' + n), C(sh, el, .085, .085, RB, 'arm' + n), C(el, ha - d * .05, .085, .125, RB, 'fore' + n), E(ha + d * .02, .10, IN, 'fore' + n, op='-', k=.01)]
    fo = lambda p: .016 * np.sin(np.arctan2(p[:, 0], p[:, 1]) * 15 + 2 * vnoise(p, 5)) * ss(.9, .3, p[:, 2]) * (np.abs(p[:, 0]) < .42) + .006 * vnoise(p, 18)
    m.blob(P + [B((0, 0, -.15), (.6, .6, .19), .01, None, 'hips', op='-', k=.01)], h=.015, k=.06, disp=fo, gloss=.12, paint=lambda p, c: np.where((p[:, 2] < .10)[:, None], A(G) * (.8 + .2 * np.sign(np.sin(np.arctan2(p[:, 0], p[:, 1]) * 40)))[:, None], c * (1 + .14 * vnoise(p, 40))[:, None]))
    for s, n in ((1, 'L'), (-1, 'R')):
        ha = pos['hand' + n]; d = A([s * .7071, 0, -.7071]); q = [C(pos['fore' + n], ha, .035, .032, SK, 'fore' + n), E(ha + d * .03, (.045, .05, .05), SK, 'hand' + n)]
        for k in range(4): y = -(k - 1.5) * .027; a = ha + d * .06 + [0, y, 0]; b = a + d * .055 + A([s, 0, 1]) * .012; q += [C(a, b, .014, .012, SK, 'hand' + n, k=.008), C(b, b + d * .04 - A([s, 0, 1]) * .022, .012, .005, SK, 'hand' + n, k=.008)]
        m.blob(q, h=.009, k=.02, gloss=.3); m.blob([E(pos['foot' + n] + [0, -.06, -.04], (.06, .11, .045), hexc('4a3222'), 'foot' + n)], h=.014)
    hc = A([0, -.06, 1.48]); wr = lambda p, c: c * (1 - .3 * (vnoise(p * [1, 1, 3], 22) > .3))[:, None]
    skullface(m, hc, .30, hexc('93a28a'), hexc('ff2a18'), paint=wr)
    # beard wisps and hood
    m.clumps([hc + A([rng.uniform(-.09, .09), -.20 + rng.uniform(-.02, .02), -.28]) for _ in range(520)], [(rng.uniform(-.2, .2), -.15 + rng.uniform(-.1, .1), -1) for _ in range(520)], rng.uniform(.16, .28, 520), .0036, [hexc('c9c7bb'), hexc('a9a79c'), hexc('8d8b80')], 'head', wave=.12)
    m.blob([E(hc + [0, .05, .06], (.40, .40, .47), RB, 'head'), C(hc + [0, .15, .30], hc + [0, .42, .42], .20, .05, RB, 'head', k=.12), C(hc + [0, .10, -.35], (0, .05, 1.0), .26, .24, RB, 'chest', k=.1),
            E(hc + [0, -.12, .02], (.315, .44, .40), IN, 'head', op='-', k=.03), C(hc + [0, -.25, -.25], hc + [0, -.3, -.7], .22, .20, IN, 'head', op='-', k=.05)], h=.0155, k=.05, disp=lambda p: .007 * vnoise(p, 15), gloss=.12, paint=lambda p, c: c * (1 + .14 * vnoise(p, 40))[:, None])
    a = np.linspace(-.3, math.pi + .3, 26); m.tube([hc + [.325 * math.cos(t), -.165 + .03 * abs(math.cos(t)), .02 + .41 * math.sin(t)] for t in a], .018, G, 'head', 8, gloss=.8, metal=.9)
    # amulet + crooked staff
    m.torus((0, -.02, .97), .20, .013, G, 'chest', (0, .5, 1), gloss=.8, metal=.9); m.ball((0, -.215, .87), (.05, .03, .05), hexc('28e070'), 'chest', emis=.6)
    c = pos['weapon']; m.tube([c + A(v) for v in ((0, 0, -.55), (.015, 0, -.2), (-.012, 0, .2), (.012, 0, .55), (0, 0, .72))], [.018, .022, .02, .024, .03], hexc('3c2a1c'), 'weapon', 9)
    for s in (1, -1): m.tube([c + A([s * x, 0, z]) for x, z in ((0, .70), (.09, .76), (.12, .87), (.05, .97), (.0, .93))], [.022, .022, .018, .014, .004], G, 'weapon', 8, gloss=.8, metal=.9)
    m.ball(c + [0, 0, .85], .06, hexc('ff3a20'), 'weapon', emis=.9)
    m.ao(.6, .3); m.finish()

# =============================================================== OMAN, EL ETERNO (transformed)
def oman2():
    J = humanoid(w=.36, sh=1.06, neck=1.16, hip=.54, up=.26, fo=.24); m = Model('oman2', J); pos = P_(J); S = hexc('6f8fb0'); BA = hexc('d8ccaa'); G = hexc('d99e24'); RD = hexc('a8141c')
    T = [E((0, .02, .97), (.28, .17, .18), S, 'chest'), E((0, .01, .74), (.18, .125, .17), S, 'spine'), E((0, 0, .60), (.18, .13, .12), S, 'hips')]
    for s in (1, -1): T += [E((s * .13, -.115, 1.02), (.145, .062, .085), S, 'chest', k=.02, rot=(0, s * 10, 0)), E((s * .15, .04, 1.13), (.15, .08, .07), S, 'chest', rot=(0, s * 24, 0))] + [E((s * .055, -.118, z), (.052, .036, .038), S, 'spine', k=.008) for z in (.86, .79, .72)]
    L, _ = limbs(pos, S, None, 1.32); body = T + L + [C((0, 0, 1.05), (0, -.02, 1.25), .12, .115, S, 'head')]
    def wrap(p, c):  # bandaged forearms, shins and waist
        ax = np.abs(p[:, 0]); al = (ax - p[:, 2]) * .7071; arm = (ax > .30) & (p[:, 2] > .55); on = (arm & (al > -.22)) | (p[:, 2] < .34) | ((p[:, 2] < .70) & (ax < .24) & (p[:, 2] > .5)); t = np.where(arm, al, p[:, 2]) + .12 * p[:, 1] + .008 * vnoise(p, 12)
        ln = np.abs(((t * 23) % 1) - .5) * 2; return np.where(on[:, None], A(BA) * (.62 + .42 * ss(0, .35, ln) + .08 * vnoise(p, 50))[:, None], c * (1 + .06 * vnoise(p, 25))[:, None])
    m.blob(body, h=.0135, k=.035, paint=wrap, gloss=.35)
    for s, n in ((1, 'L'), (-1, 'R')):
        m.blob(fist(pos['hand' + n], s, BA, 'hand' + n, .092), h=.0115, k=.03, paint=lambda p, c: c * (.85 + .2 * np.sign(np.sin(p[:, 2] * 150)))[:, None]); f = pos['foot' + n]
        m.blob([E(f + [0, -.05, -.02], (.085, .145, .06), BA, 'foot' + n)], h=.014, paint=lambda p, c: c * (.85 + .2 * np.sign(np.sin(p[:, 1] * 130)))[:, None])
        sh = pos['arm' + n]; m.blob([E(sh + [s * .02, 0, .05], (.16, .15, .11), G, 'arm' + n, rot=(0, s * 30, 0)), E(sh + [s * .0, 0, -.07], (.17, .17, .10), None, 'arm' + n, op='-', k=.01)], h=.014, k=.01, gloss=.85, metal=.9)
        for k in (-1, 0, 1): q = sh + [s * .08, k * .08, .12]; m.tube([q, q + A([s * .06, k * .03, .10])], [.028, .002], G, 'arm' + n, 8, gloss=.85, metal=.9)
        el, ha = pos['fore' + n], pos['hand' + n]; d = (ha - el) / np.linalg.norm(ha - el); m.tube([el + d * .15, el + d * .165, el + d * .20, el + d * .215], [.072, .084, .084, .072], G, 'fore' + n, 18, gloss=.85, metal=.9)
    m.tube([(.195 * math.cos(a), .145 * math.sin(a), .64) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)], .017, G, 'hips', 8, closed=True, flat=2.4, gloss=.85, metal=.9); m.ball((0, -.165, .64), (.065, .03, .055), hexc('e01c1c'), 'hips', gloss=.95, emis=.25)
    for y, sg in ((-.155, 1), (.155, -1)): m.blob([F(lambda p, y=y: np.maximum(np.maximum(np.abs(p[:, 0]) - .10 - .06 * (.6 - p[:, 2]), np.abs(p[:, 1] - y * (1 + (.6 - p[:, 2]) * .4)) - .012), np.maximum(.24 - p[:, 2] + .03 * np.abs(np.sin(p[:, 0] * 30)), p[:, 2] - .62)), RD, 'hips', bb=((-.2, y * 1.3 - .05, .2), (.2, y * 1.3 + .05, .63)))], h=.0125, k=0)
    cape(m, hexc('9c1018'), hexc('3c060a'), 1.10, .10, .42)
    # head: snarling skull-mummy, nemes headdress with twin cobras
    hc = A([0, -.06, 1.60]); skullface(m, hc, .345, hexc('86a3bd'), hexc('ff2010'), paint=lambda p, c: c * (1 + .1 * vnoise(p, 25))[:, None])
    for s in (1, -1): m.tube([hc + A([s * .11, -.262, -.165]), hc + A([s * .112, -.285, -.215]), hc + A([s * .108, -.28, -.27])], [.02, .015, .002], hexc('fff6d8'), 'head', 8, gloss=.8)
    stripe = lambda p, c: np.where((np.sin((np.abs(p[:, 0]) * .55 + p[:, 2]) * 88) > 0)[:, None], A(hexc('b3131c')), A(hexc('dfa32a')))
    m.blob([E(hc + [0, .07, .16], (.40, .37, .36), G, 'head'), E(hc + [.33, .06, -.16], (.12, .20, .36), G, 'head', rot=(0, -16, 0)), E(hc + [-.33, .06, -.16], (.12, .20, .36), G, 'head', rot=(0, 16, 0)), E(hc + [0, .22, -.15], (.30, .16, .36), G, 'head'),
            E(hc + [0, -.24, -.06], (.305, .36, .37), None, 'head', op='-', k=.03)], h=.0145, k=.08, paint=stripe, gloss=.6, metal=.4)
    a = np.linspace(.12, math.pi - .12, 20); m.tube([hc + [.335 * math.cos(t), -.20 - .06 * math.sin(t), .02 + .33 * math.sin(t)] for t in a], .030, G, 'head', 8, gloss=.9, metal=.9)
    for s in (1, -1):
        m.tube([hc + A([s * x, y, z]) for x, y, z in ((.08, -.22, .34), (.12, -.28, .44), (.17, -.22, .55), (.16, -.28, .66), (.13, -.36, .68))], [.035, .036, .034, .045, .022], hexc('d99e24'), 'head', 9, gloss=.85, metal=.9)
        m.ball(hc + [s * .16, -.265, .635], (.075, .03, .085), hexc('c78c1c'), 'head', gloss=.8, metal=.8)
        for e in (1, -1): m.ball(hc + [s * .14 + e * .022, -.355, .69], .010, hexc('ff2010'), 'head', 6, emis=1.)
    c = pos['weapon']; k = dict(gloss=.9, metal=.85) # khopesh pair fused into one long blade
    m.cyl(c + [0, 0, -.14], c + [0, 0, .16], .022, .022, hexc('5a1a1a'), 'weapon', 10); m.ball(c + [0, 0, -.16], .036, G, 'weapon', **k); m.box(c + [0, 0, .16], (.19, .05, .045), G, 'weapon', .012, **k)
    q = [(-.03, .18), (.03, .18), (.035, .42), (.12, .58), (.15, .76), (.10, .95), (-.02, 1.08), (.06, .92), (.075, .76), (.03, .64), (-.03, .46)]; m.prism(q, c, .03, hexc('d6b35a'), 'weapon', **k)
    m.ao(.6, .3); m.finish()

def cape(m, out, inn, top, bot, w, fur=None):
    J = m.j; nx, nz = 23, 17; V, cc, W = [], [], []
    for side in (0, 1):
        for k in range(nz):
            t = k / (nz - 1.)
            for i in range(nx):
                u = i / (nx - 1.) * 2 - 1; ww = w * (.62 + .55 * t); x = u * ww; z = top + (bot - top) * t; 
                if k == nz - 1: z += .07 * abs(math.sin(i * 2.3))
                y = .17 + .16 * t - .10 * u * u + .028 * math.sin(u * 13 + t * 2) * (.3 + t) + side * .018; V.append((x, y, z)); cc.append(inn if side == 0 else out)
                q = np.zeros(len(J)); a = min(1, t * 1.5); q[m.bi['chest']] = 1 - a; q[m.bi['spine']] = a * (1 - t); q[m.bi['hips']] = a * t; W.append(q)
    Fs = []; n = nx * nz
    for k in range(nz - 1):
        for i in range(nx - 1): a = k * nx + i; Fs.append((a, a + nx, a + nx + 1, a + 1)[::-1]); Fs.append((n + a, n + a + nx, n + a + nx + 1, n + a + 1))
    ed = [(k * nx, (k + 1) * nx) for k in range(nz - 1)] + [((nz - 1) * nx + i, (nz - 1) * nx + i + 1) for i in range(nx - 1)] + [((k + 1) * nx + nx - 1, k * nx + nx - 1) for k in range(nz - 1)]
    Fs += [(a, b, b + n, a + n) for a, b in ed]
    m.add(V, Fs, cc, w=A(W), sharp=180, gloss=.15)

# =============================================================== EL SKELEPEPINO (final battle)
def pepino():
    J = humanoid(w=.29, sh=1.02, neck=1.10, hip=.52); m = Model('pepino', J); pos = P_(J); CU = hexc('3f8a2c'); LT = hexc('a9d45c'); DK = hexc('1f5a1c'); PU = hexc('5b2a92'); BO = hexc('e6d8a0'); G = hexc('d9a02a')
    def cuc(p, c):  # cucumber skin: pale stripes, warts
        a = np.arctan2(p[:, 0], p[:, 1] + .02); st = ss(.45, .95, np.sin(a * 9 + 1.2 * vnoise(p, 4)) + .35 * vnoise(p * [3, 3, .6], 9)); v = vnoise(p, 9) * .5 + .5; w = ss(.55, .75, vnoise(p, 26, 3))
        r = A(CU) * (1 - .35 * v)[:, None] + A(DK) * (.35 * v)[:, None]; return np.where((np.abs(c - A(CU)).sum(-1) < .05)[:, None], r * (1 - st * .6)[:, None] + A(LT) * (st * .6)[:, None] + w[:, None] * .12, c)
    wart = lambda p: .012 * ss(.5, .8, vnoise(p, 26, 3))
    T = [E((0, .02, .93), (.235, .15, .17), CU, 'chest'), E((0, .01, .73), (.17, .12, .16), CU, 'spine'), E((0, 0, .59), (.175, .125, .11), CU, 'hips')]
    for s in (1, -1): T += [E((s * .105, -.11, .97), (.115, .07, .08), CU, 'chest', k=.012)] + [E((s * .05, -.112, z), (.048, .033, .036), CU, 'spine', k=.008) for z in (.845, .775, .705)]
    L, H = limbs(pos, CU, None, 1.12, .08); m.blob(T + L + [C((0, 0, 1.0), (0, -.02, 1.2), .11, .11, CU, 'head')], h=.0135, k=.035, paint=cuc, disp=wart, gloss=.55); m.blob(H, h=.011, k=.03, paint=cuc, gloss=.5)
    # huge cucumber head with a carved bone face
    hc = A([0, -.04, 1.62])
    r = .335; u = lambda x, y, z: hc + A([x, y - .12, z - .12]) * r
    head = [C(hc + [0, .02, -.22], hc + [0, .0, .16], .31, .335, CU, 'head'), C(hc + [0, .0, .16], hc + [.05, .04, .52], .335, .20, CU, 'head', k=.10), C(hc + [.05, .04, .52], hc + [.12, .06, .66], .19, .10, CU, 'head', k=.1), C(hc + [.12, .06, .70], hc + [.20, .06, .80], .035, .022, hexc('6b7a2a'), 'head', k=.03)]
    m.blob(head, h=.0135, k=.05, paint=cuc, disp=wart, gloss=.6)
    F_ = [E(u(0, -.10, -.02), A([.88, .82, .98]) * r, BO, 'head'), E(u(0, -.42, -.62), A([.66, .50, .42]) * r, BO, 'head')]
    for s in (1, -1): F_ += [E(u(s * .58, -.55, -.18), A([.30, .26, .20]) * r, BO, 'head', rot=(0, s * -20, 0)), E(u(s * .38, -.80, .44), A([.40, .17, .12]) * r, BO, 'head', rot=(0, s * 28, 0), k=.03)]
    for s in (1, -1): F_ += [E(u(s * .38, -.96, .10), A([.29, .30, .22]) * r, hexc('24121c'), 'head', rot=(0, s * 24, 0), op='-', k=.02), E(u(s * .075, -.98, -.25), A([.055, .20, .10]) * r, hexc('24121c'), 'head', rot=(0, s * -22, 0), op='-', k=.01)]
    def grin(p):
        q = (p - u(0, 0, 0)) / r; x = np.abs(q[:, 0]); cz = -.72 + .62 * x ** 2.0; hw = .150 * np.sqrt(np.maximum(1 - (x / .74) ** 4, 0)) - .01
        return np.maximum(np.maximum(np.abs(q[:, 2] - cz) - hw, q[:, 1] + .10), x - .72) * r * .8
    m.blob(F_ + [F(grin, hexc('2a0a14'), 'head', op='-', k=.012)], h=.0118, k=.06, kc=.01, gloss=.4, paint=lambda p, c: c * (1 + .09 * vnoise(p, 20))[:, None])
    for k in range(11):
        x = (k - 5) * .118; z = -.72 + .62 * abs(x) ** 2; y = -.86 + .62 * x * x + .06
        for sg in (1, -1): m.box(u(x, y, z + sg * .062), (.108 * r, .10 * r, .125 * r), hexc('ecdf9c') if (k + sg) % 3 else hexc('d3bb62'), 'head', .006, rot=(0, -math.degrees(math.atan(1.24 * x)) * .8, math.degrees(math.atan(1.24 * x))), gloss=.7)
    for s in (1, -1):
        m.ball(u(s * .37, -.70, .10), (r * .20, r * .14, r * .15), hexc('ffe23a'), 'head', 16, emis=.75); m.ball(u(s * .34, -.835, .09), (r * .06, r * .03, r * .075), hexc('d00c10'), 'head', 10, emis=.5)
    # Grinch brows, cheek tufts, chin tuft
    O, D_, L_ = [], [], []
    for s in (1, -1):
        for k in range(44): t = rng.uniform(0, 1); O.append(u(s * (.08 + .62 * t), -1.00 + .36 * t * t, .36 + .34 * t + rng.uniform(-.05, .05))); D_.append((s * .9, -.25, .15 + .55 * t)); L_.append(.07 + .08 * t)
        for k in range(50): O.append(u(s * rng.uniform(.84, .98), rng.uniform(-.35, .15), rng.uniform(-.72, .05))); D_.append((s, -.2, -.25 + rng.uniform(-.3, .3))); L_.append(.13)
    m.clumps(O, D_, L_, .0145, [hexc(h) for h in ('5da63a', '3f8a2c', '86c34a', '2f6e22')], 'head', bend=(0, 0, .15))
    # purple hood edged with filthy Santa fur
    PUR = lambda p, c: c * (1 + .13 * vnoise(p, 40))[:, None]
    m.blob([E(hc + [0, .10, .0], (.42, .36, .46), PU, 'head'), C(hc + [0, .10, -.32], (0, .05, 1.02), .30, .27, PU, 'chest', k=.1), E(hc + [0, -.25, .02], (.37, .42, .47), None, 'head', op='-', k=.03), C(hc + [0, 0, .3], hc + [.03, .02, .9], .345, .25, None, 'head', op='-', k=.02), C(hc + [0, -.28, -.30], hc + [0, -.30, -.7], .27, .24, None, 'head', op='-', k=.05)], h=.0155, k=.05, disp=lambda p: .007 * vnoise(p, 14), paint=PUR, gloss=.15)
    # harness, bones, belt, loincloth
    ft = field(T, .035)
    def strap(p):
        ax = np.abs(p[:, 0]); z = p[:, 2]; q = np.stack([ax, z], -1)
        def seg(a, b, w): a, b = A(a), A(b); t = np.clip((q - a).dot(b - a) / (b - a).dot(b - a), 0, 1); return np.linalg.norm(q - a - t[:, None] * (b - a), axis=-1) - w
        return np.maximum(np.maximum(ft(p) - .022, -(ft(p) - .004)), np.minimum(seg((0, .93), (.17, 1.15), .036), seg((0, .93), (.27, .78), .034)))
    m.blob([F(strap, PU, 'chest', bb=((-.33, -.25, .70), (.33, .25, 1.18)))], h=.0125, k=0, gloss=.5)
    for a in (45, -45):
        d = A([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); c = A([0, -.215 - (a > 0) * .012, .93]); m.blob([C(c - d * .09, c + d * .09, .015, None, BO, 'chest')] + [E(c + d * .095 * e + A([d[2], 0, -d[0]]) * .016 * f, .021, BO, 'chest') for e in (1, -1) for f in (1, -1)], h=.0085, k=.015, gloss=.4)
    m.tube([(.187 * math.cos(a), .137 * math.sin(a), .62) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)], .017, hexc('2a1440'), 'hips', 8, closed=True, flat=2.5, gloss=.7); m.ball((0, -.155, .62), (.06, .035, .06), BO, 'hips', gloss=.5)
    for s in (1, -1): m.ball((s * .022, -.183, .628), (.014, .012, .017), hexc('20101a'), 'hips', 8)
    m.blob([E((0, 0, .53), (.195, .155, .11), PU, 'hips')], h=.016); O, D_ = [], []
    for a in np.linspace(0, 2 * math.pi, 30, endpoint=False): O.append((.185 * math.cos(a), .148 * math.sin(a), .56)); D_.append((.25 * math.cos(a), .25 * math.sin(a), -1))
    m.clumps(O, D_, .22, .034, [hexc('5b2a92'), hexc('47207a'), hexc('6d38a8')], 'hips', flat=.3)
    fur = lambda p: .012 * vnoise(p, 48) + .008 * vnoise(p, 90); WH = hexc('d9d2bc')
    for s, n in ((1, 'L'), (-1, 'R')):
        el, ha = pos['fore' + n], pos['hand' + n]; d = (ha - el) / np.linalg.norm(ha - el); m.tube([el + d * .05, el + d * .06, ha - d * .06, ha - d * .05], [.075, .086, .08, .07], PU, 'fore' + n, 18, gloss=.6)
        f = pos['foot' + n]
        for c, dd, b in ((ha - d * .045, d, 'fore' + n), (f + [0, 0, .12], A([0, 0, 1.]), 'shin' + n)):
            m.blob([F(lambda p, c=c, dd=dd: np.hypot(np.linalg.norm((p - c) - ((p - c).dot(dd))[:, None] * dd, axis=-1) - .066, (p - c).dot(dd)) - .036, WH, b, bb=(c - .11, c + .11))], h=.0125, k=0, disp=fur)
        m.blob([C(f + [0, 0, .10], f, .076, .07, PU, 'shin' + n), E(f + [0, -.05, -.025], (.078, .13, .055), PU, 'foot' + n), C(f + [0, -.14, -.03], f + [0, -.22, .02], .04, .012, PU, 'foot' + n)], h=.013, k=.03, gloss=.4)
        sh = pos['arm' + n]; m.blob([E(sh + [s * .02, 0, .045], (.14, .13, .10), PU, 'arm' + n, rot=(0, s * 30, 0)), E(sh + [0, 0, -.07], (.15, .15, .10), None, 'arm' + n, op='-', k=.01)], h=.0135, k=.01, gloss=.6)
        for k in (-1, 0, 1): q = sh + [s * .07, k * .07, .11]; m.tube([q, q + A([s * .05, k * .03, .085])], [.024, .002], BO, 'arm' + n, 8, gloss=.5)
    cape(m, hexc('a01820'), hexc('3d0a2a'), 1.10, .10, .40)
    O = [(x, .12 - .3 * x * x, 1.13) for x in np.linspace(-.3, .3, 30)]; m.clumps(O, [(rng.uniform(-.5, .5), .6, .4) for _ in O], .08, .024, [WH, hexc('b8b095')], 'chest')
    # rotten candy-cane staff topped by a cucumber skull
    c = pos['weapon']; q = [(0, z) for z in np.linspace(-.58, .62, 34)] + [(.11 - .11 * math.cos(t), .62 + .11 * math.sin(t)) for t in np.linspace(.15, math.pi * 1.05, 14)]
    pts = [c + A([x, 0, z]) for x, z in q]; m.tube(pts, .030, hexc('ffffff'), 'weapon', 12, gloss=.8); p = m.parts[-1]; n = len(pts); i, j = np.divmod(np.arange(n * 12), 12)
    p['c'][:n * 12] = np.where((((i / 5. + j / 12.) % 1) < .5)[:, None], lin(hexc('5a1f9a')), lin(hexc('b6f05a')))[:len(p['c'])]
    k = c + A([0, -.0, .50]); m.blob([E(k + [0, -.05, 0], (.066, .06, .075), BO, 'weapon'), E(k + [0, -.075, -.065], (.042, .04, .035), BO, 'weapon')] + [E(k + [s * .027, -.105, .005], .019, hexc('200c14'), 'weapon', op='-', k=.004) for s in (1, -1)], h=.0085, k=.02)
    for s in (1, -1): m.ball(k + [s * .026, -.095, .005], .010, hexc('7aff3a'), 'weapon', 8, emis=1.); m.tube([k + A([s * x, -.04, z]) for x, z in ((.05, .04), (.12, .06), (.15, .0), (.11, -.05))], [.022, .02, .015, .003], BO, 'weapon', 8)
    m.ao(.6, .3); m.finish()

if __name__ == '__main__':
    for n in sys.argv[sys.argv.index('--') + 1:]: globals()[n](); preview(n) if 0 else __import__('preview').preview(n, 2.8, 1.12)
