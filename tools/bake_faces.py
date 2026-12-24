"""Projects the reference photos onto the head surface -> tools/tex/head_*.png
Run with any Python that has numpy + Pillow:  python tools/bake_faces.py"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import headshape as hs
SRC = os.path.join(H, '..', 'Concept Art and Assets')
S = 1024

def blur(a, r):
    out = []
    for c in range(a.shape[2]):
        out.append(np.asarray(Image.fromarray(a[..., c].astype(np.float32), 'F').filter(ImageFilter.GaussianBlur(r)))if False else fblur(a[..., c], r))
    return np.stack(out, -1)

def fblur(a, r):
    k = np.exp(-.5 * (np.arange(-3 * r, 3 * r + 1) / float(r)) ** 2); k /= k.sum()
    a = np.pad(a, ((3 * r, 3 * r), (3 * r, 3 * r)), 'edge')
    a = np.apply_along_axis(lambda m: np.convolve(m, k, 'valid'), 0, a)
    return np.apply_along_axis(lambda m: np.convolve(m, k, 'valid'), 1, a)

def fit(p3, p2):
    A = np.c_[p3, np.ones(len(p3))]
    M = np.linalg.lstsq(A, p2, rcond=None)[0]
    r = p2 - A.dot(M)
    K = np.linalg.norm(p3[:, None] - p3[None], axis=-1)
    W = np.linalg.solve(K + 1e-3 * np.eye(len(K)), r)
    print('affine residual px', np.abs(r).mean(0))
    view = np.cross(M[:3, 0], M[:3, 1]); view /= np.linalg.norm(view)
    def f(P):
        sh = P.shape[:-1]; Q = P.reshape(-1, 3)
        k = np.linalg.norm(Q[:, None] - p3[None], axis=-1)
        return (np.c_[Q, np.ones(len(Q))].dot(M) + k.dot(W)).reshape(sh + (2,))
    return f, view

def sample(im, uv):
    h, w = im.shape[:2]
    x = np.clip(uv[..., 0], 0, w - 1.001); y = np.clip(uv[..., 1], 0, h - 1.001)
    x0 = x.astype(int); y0 = y.astype(int); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    return (im[y0, x0] * (1 - fx) + im[y0, x0 + 1] * fx) * (1 - fy) + (im[y0 + 1, x0] * (1 - fx) + im[y0 + 1, x0 + 1] * fx) * fy

def bake(name, params, photo, box, marks, mirror, skin, extra=None, flat=.45):
    P, U, V = hs.grid(S, S, params)
    Pg, _, _ = hs.grid(257, 257, params)
    im = np.asarray(Image.open(os.path.join(SRC, photo)).convert('RGB').crop(box).resize(((box[2] - box[0]) * 2, (box[3] - box[1]) * 2), Image.LANCZOS)).astype(np.float32) / 255
    p3 = np.array([hs.at(m[0], m[1], Pg) if len(m) == 4 else m[:3] for m in marks], float)
    p2 = np.array([m[-2:] for m in marks], float)
    f, view = fit(p3, p2)
    print(name, 'view dir', view)
    Q = P.copy()
    if mirror: Q[..., 0] = np.abs(Q[..., 0])
    N = hs.normals(P)
    if mirror: N[..., 0] = np.where(P[..., 0] < 0, -N[..., 0], N[..., 0])
    step = 2
    uv = f(Q[::step, ::step])
    uv = np.asarray([np.asarray(Image.fromarray(uv[..., i].astype(np.float32)).resize((S, S), Image.BILINEAR)) for i in (0, 1)]).transpose(1, 2, 0)
    col = sample(im, uv)
    skin = np.array(skin, float)
    m = extra(Q, N, view, uv, im.shape)
    lum = col.mean(-1, keepdims=True)
    low = fblur((lum * m[..., None])[..., 0], 40) / (fblur(m, 40) + 1e-3)
    tgt = skin.mean()
    col = col * ((tgt / np.clip(low, .12, 1)) ** flat)[..., None]
    if name == 'corky':  # calm the very red photo grade
        l2 = col.mean(-1, keepdims=True); col = col * .45 + .55 * (l2 / skin.mean()) * skin * (1 + .35 * (col / (l2 + 1e-3) / (skin / skin.mean()) - 1)); col = np.clip(col * [1.12, 1.0, .90], 0, 1) ** .84
    rng = np.random.RandomState(1)
    noise = fblur(rng.randn(S, S), 3) * .25 + fblur(rng.randn(S, S), 12) * .8
    base = skin * (1 + noise[..., None] * .35)
    m = np.clip(fblur(m, 9), 0, 1)[..., None]
    out = col * m + base * (1 - m)
    if name == 'mokina': out = erase_glasses(out[::-1])[::-1]
    Image.fromarray((np.clip(out, 0, 1)[::-1] * 255).astype(np.uint8)).save(os.path.join(H, 'tex', 'head_%s.png' % name))

def erase_glasses(a):
    """the frames are modelled, so remove the painted ones"""
    from PIL import ImageDraw
    i = Image.new('L', (S, S)); d = ImageDraw.Draw(i)
    for path in (np.r_[hs.RIM, hs.RIM[:2]], hs.ARM, hs.BAR, hs.NOSEBAR):
        for fl in (0, 1):
            q = [((1 - x if fl else x) * S, y * S) for x, y in path]; d.line(q, fill=255, width=17)
            for x, y in q: d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=255)
    m = np.asarray(i) / 255.; k = 1 - m
    f = np.stack([fblur(a[..., c] * k, 7) / (fblur(k, 7) + 1e-4) for c in range(3)], -1); w = np.clip(fblur(m, 2) * 1.6, 0, 1)[..., None]
    return a * (1 - w) + f * w

def mask_chimi(Q, N, view, uv, sh):
    x, z = Q[..., 0], Q[..., 2]
    m = hs.ss(.02, .30, N[..., 1]) * (1 - hs.ss(.80, .97, np.abs(x))) * hs.ss(-1.28, -1.08, z) * (1 - hs.ss(.30, .55, x) * hs.ss(-.72, -.92, z)) * (Q[..., 1] > 0) * (1 - hs.ss(.80, .95, z))
    return m * (1 - (1 - hs.ss(.75, 1.1, np.hypot((np.abs(x) - .44) / .46, (z - .34) / .30))))

def mask_corky(Q, N, view, uv, sh):
    r = Q[..., 0] ** 2 / .80 ** 2
    return hs.ss(.10, .45, N[..., 1]) * (1 - hs.ss(.70, .90, np.abs(Q[..., 0]))) * hs.ss(-1.36, -1.2, Q[..., 2]) * (Q[..., 1] > 0) * (1 - hs.ss(1.1, 1.2, Q[..., 2])) * (1 - hs.ss(.52, .68, np.abs(Q[..., 0])) * hs.ss(-.45, -.75, Q[..., 2]))

def mask_mok(Q, N, view, uv, sh):
    d = (N * view).sum(-1)
    return hs.ss(.02, .22, d) * hs.ss(.0, .16, Q[..., 1]) * hs.ss(-1.33, -1.2, Q[..., 2]) * (1 - hs.ss(.90, 1.02, Q[..., 2]))

if __name__ == '__main__':
    c3 = lambda x, y: ((x / 3. + 980 - 1000) * 2, (y / 3. - 40) * 2)
    bake('chimichanga', hs.CHIMI, '1000026839.png', (1000, 40, 1260, 320), [(a, b) + c3(x, y) for a, b, x, y in (
        (-.44, .36, 258, 442), (.44, .36, 446, 370), (0, .34, 345, 390), (0, -.08, 372, 462), (-.2, -.17, 335, 492), (.2, -.17, 425, 462),
        (0, -.34, 408, 520), (0, -.62, 430, 590), (0, -.86, 452, 640), (-.38, -.66, 330, 610), (.38, -.60, 532, 560), (0, -1.12, 492, 712),
        (0, .85, 345, 285), (-.86, .30, 178, 478), (.86, .30, 600, 345), (-.86, -.55, 222, 660), (.86, -.55, 720, 560), (-.6, -1.05, 330, 810), (.6, -1.05, 690, 700), (-.55, -.25, 262, 560), (.55, -.25, 585, 475))],
        False, (.78, .43, .17), mask_chimi, flat=.35)
    bake('corky', hs.CORKY, '1000026839.png', (340, 320, 680, 760), [
        (-.43, .36, 290, 456), (.43, .36, 478, 441), (0, -.10, 395, 540), (0, -.24, 398, 580), (0, .36, 385, 445),
        (0, -.61, 402, 662), (-.36, -.61, 325, 662), (.36, -.61, 482, 645), (0, -1.28, 425, 828),
        (-.43, .62, 280, 395), (.43, .62, 480, 378), (0, 1.1, 370, 262), (-.86, .2, 182, 500), (.86, .2, 600, 480),
        (-.80, -.55, 200, 670), (.80, -.55, 596, 650), (-.5, -1.05, 300, 795), (.5, -1.05, 545, 780), (-.2, -.17, 345, 560), (.2, -.17, 445, 548)],
        False, (.80, .52, .40), mask_corky)
    bake('mokina', hs.MOKINA, '1000026919.png', (580, 250, 920, 560), [
        (.43, .36, 345, 172), (-.43, .36, 188, 168), (0, .42, 252, 146), (0, -.08, 192, 214), (0, -.26, 212, 256), (.20, -.17, 245, 228),
        (0, -.60, 196, 322), (.36, -.62, 252, 338), (-.36, -.62, 135, 332), (0, -1.10, 105, 455), (0, -1.33, 150, 494),
        (.43, .62, 350, 122), (.80, .45, 412, 152), (0, 1.0, 320, 62), (.62, .95, 430, 70),
        (1.0, -.05, -.02, 548, 390), (1.0, 0, .32, 560, 322), (.95, .05, -.42, 495, 460), (.78, .1, -.85, 440, 492),
        (.96, -.1, .85, 545, 140), (.88, .35, .05, 465, 320), (.44, -.98, 285, 470)],
        True, (.86, .52, .28), mask_mok)
