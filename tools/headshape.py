"""Shared head surface (numpy only). Head space: x = character's left, y = forward, z = up.
Half face width = 1.  Used by bake_faces.py (photo -> texture) and by the Blender build."""
import numpy as np

def ss(a, b, x):
    t = np.clip((x - a) / float(b - a), 0, 1)
    return t * t * (3 - 2 * t)

BASE = dict(jaw=.24, chin=.13, nose=1.0, nosew=1.0, brow=1.0, cheek=1.0, lips=1.0, open=0.0, skull=1.0, jowl=0.0, maw=0.0)
MOKINA = dict(BASE, jaw=.11, chin=.20, nose=1.12, nosew=1.12, brow=1.25, cheek=.9, lips=.7, jowl=.05)
CORKY = dict(BASE, jaw=.09, chin=.10, nose=1.0, nosew=1.05, brow=.9, cheek=1.25, lips=1.5, open=.05, jowl=.09)
CHIMI = dict(BASE, jaw=-.05, chin=.12, nose=.95, nosew=1.35, brow=1.3, cheek=1.35, lips=.5, jowl=.10, maw=.24, skull=.3)

def surf(d, p):
    dx, dy, dz = d[..., 0], d[..., 1], d[..., 2]
    z = np.where(dz > 0, dz * 1.48, dz * 1.36)
    t = np.clip(-z / 1.36, 0, 1)
    x = np.sign(dx) * np.abs(dx) ** (.92 - .22 * ss(0, 1, t))
    x = x * (1 - p['jaw'] * t ** 1.6 * 1.6) + np.sign(dx) * p['jowl'] * np.exp(-((z + .75) / .35) ** 2) * np.abs(dx)
    x = x * (1 + .05 * p['skull'] * np.exp(-((z - .85) / .5) ** 2))
    y = np.where(dy > 0, .98 * np.abs(dy) ** .88, -1.22 * np.abs(dy) ** .95)
    y = np.where(dy > 0, y + .10 * t * ss(0, .6, dy), y * (1 - .42 * t ** 1.2))
    f = ss(.12, .55, dy)
    ax = np.abs(x)
    def g(x0, z0, sx, sz):
        return np.exp(-((ax - x0) / sx) ** 2 - ((z - z0) / sz) ** 2)
    n = p['nose']; w = p['nosew']
    a = 0
    a = a + .17 * n * g(0, .30, .13 * w, .20) + .27 * n * g(0, .08, .15 * w, .18) + .34 * n * g(0, -.10, .18 * w, .13)
    a = a + .13 * n * g(.19 * w, -.17, .10, .10)
    a = a - .15 * g(.43, .36, .21, .14)
    a = a + .075 * g(.43, .35, .15, .085)
    a = a + .10 * p['brow'] * g(.40, .60, .30, .10)
    a = a + .09 * p['cheek'] * g(.58, -.12, .24, .24)
    a = a + .07 * p['lips'] * (g(.10, -.48, .22, .06) + g(.05, -.74, .22, .07))
    a = a - (.05 + p['open']) * g(0, -.61, .26, .05)
    a = a - p['maw'] * g(0, -.62, .34, .19)
    a = a + p['chin'] * g(0, -1.10, .28, .20)
    a = a - .05 * g(0, -.90, .3, .06)
    y = y + a * f
    return np.stack([x, y, z], -1)

def grid(nu, nv, p):
    """nu columns of longitude (0..1, .5 = front), nv rows of latitude (0 = bottom)."""
    u = np.linspace(0, 1, nu); v = np.linspace(0, 1, nv)
    U, V = np.meshgrid(u, v)
    lon = (U - .5) * 2 * np.pi; lat = (V - .5) * np.pi
    d = np.stack([np.sin(lon) * np.cos(lat), np.cos(lon) * np.cos(lat), np.sin(lat)], -1)
    return surf(d, p), U, V

def normals(P):
    du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0)
    du[:, 0] = du[:, -1] = (P[:, 1] - P[:, -2]) / 2
    n = -np.cross(du, dv)  # head space is left-handed
    return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)

def uv_point(u, v, p):
    """surface point at texture coordinate (u, v); v = 0 at the bottom"""
    lon, lat = (np.asarray(u) - .5) * 2 * np.pi, (np.asarray(v) - .5) * np.pi
    return surf(np.stack([np.sin(lon) * np.cos(lat), np.cos(lon) * np.cos(lat), np.sin(lat)], -1), p)

# spectacle rim and temple arm as they sit in head_mokina.png (0..1, y down, left half)
RIM = np.array([(330,350),(338,333),(355,320),(380,311),(408,308),(432,314),(442,335),(442,362),(438,392),(430,420),(415,440),(396,444),(376,430),(358,408),(343,382),(333,365)]) / 900.
ARM = np.array([(328,356),(300,364),(270,376),(238,389)]) / 900.
BAR = np.array([(400,308),(450,307)]) / 900.
NOSEBAR = np.array([(441,352),(450,349)]) / 900.

def at(x, z, P):
    """front surface point nearest to (x,z)"""
    m = (P[..., 0] - x) ** 2 + (P[..., 2] - z) ** 2 + (P[..., 1] < 0) * 10
    return P.reshape(-1, 3)[m.argmin()]
