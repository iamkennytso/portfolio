"""The croc's shapes, as blended distance fields turned into meshes. x right, y away from the viewer, z up."""
import os, numpy as np
from skimage import measure

WIDE = 1.52
HINGE = (0.0, 0.80, 0.60)

def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)

def disc(x, y, cy, r): return np.sqrt((x / WIDE) ** 2 + (y - cy) ** 2) - r
def plan(x, y):
    """Outline of the head from above: broad cheeks, a slight waist, a broad round nose."""
    return smin(smin(disc(x, y, 0.12, 1.02), disc(x, y, -0.62, 0.86), 0.25), disc(x, y, -1.22, 0.86), 0.18)

def slab(d, z, lo, hi, r):
    a, b = d + r, np.abs(z - (lo + hi) / 2) - (hi - lo) / 2 + r
    return np.minimum(np.maximum(a, b), 0) + np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) - r
def ell(x, y, z, c, r):
    p = np.sqrt(((x - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2)
    return (p - 1) * min(r)
def capsule(x, y, z, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float); d = b - a
    t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / (d @ d), 0, 1)
    return np.sqrt((x - a[0] - t * d[0]) ** 2 + (y - a[1] - t * d[1]) ** 2 + (z - a[2] - t * d[2]) ** 2) - (ra + (rb - ra) * t)

def lower(x, y, z):
    s = slab(plan(x, y), z, 0.0, 0.95, 0.30)
    s = smax(s, z - 0.60, 0.07)
    return smax(s, -np.maximum(plan(x, y) + 0.12, 0.22 - z), 0.05)
def gum(x, y, z):
    d = plan(x, y)
    s = slab(d + 0.09, z, 0.1, 0.52, 0.10)
    s = smax(s, -slab(d + 0.56, z, 0.28, 1.2, 0.12), 0.12)
    return smax(s, y - 0.75, 0.05)
def tongue(x, y, z):
    s = ell(x, y, z, (0, -0.42, 0.33), (0.58, 0.98, 0.20))
    s = smin(s, ell(x, y, z, (0, -1.0, 0.38), (0.50, 0.42, 0.16)), 0.15)
    return smax(s, -capsule(x, y, z, (0, 0.6, 0.60), (0, -1.15, 0.585), 0.055, 0.03), 0.09)

def upper(x, y, z):
    d = plan(x, y) - 0.07
    snout = slab(d, z, 0.2, 1.10, 0.36)
    s = smin(snout, ell(x, y, z, (0, 0.30, 0.95), (1.40, 0.78, 0.66)), 0.30)
    # A bony line down each side of the snout, then the brow and eye mounds.
    ax = np.abs(x)
    s = smin(s, capsule(ax, y, z, (0.42, -1.25, 1.05), (0.62, -0.1, 1.38), 0.11, 0.20), 0.22)
    s = smin(s, ell(ax, y, z, (0.66, 0.14, 1.64), (0.54, 0.52, 0.53)), 0.16)
    s = smin(s, ell(ax, y, z, (0.42, -1.62, 1.09), (0.27, 0.27, 0.21)), 0.16)
    hole = capsule(ax, y, z, (0.41, -1.80, 1.37), (0.50, -1.50, 1.08), 0.105, 0.07)
    s = smax(s, -hole, 0.05)
    # Room for the eyeballs.
    s = smax(s, -ell(ax, y, z, (0.66, -0.08, 1.70), (0.465, 0.465, 0.465)), 0.03)
    s = smax(s, 0.62 - z, 0.06)
    return smax(s, -np.maximum(plan(x, y) + 0.10, z - 0.86), 0.05)
def palate(x, y, z):
    d = plan(x, y)
    wave = 0.022 * np.cos(y * 17 + np.abs(x) * 3.5) * np.clip(1.2 - np.abs(x), 0, 1)
    s = slab(d + 0.05, z, 0.68, 1.0, 0.08)
    s = smax(s, -(ell(x, y, z, (0, -0.5, 0.60), (0.80, 1.35, 0.27)) + wave), 0.10)
    return smax(s, y - 0.72, 0.05)

def body(x, y, z):
    ax = np.abs(x)
    s = ell(x, y, z, (0, 1.75, 0.62), (1.18, 1.25, 0.80))
    s = smin(s, ell(x, y, z, (0, 0.85, 0.50), (1.02, 0.6, 0.52)), 0.3)
    # Front legs, elbows out, feet beside the jaw.
    s = smin(s, capsule(ax, y, z, (0.95, 1.15, 0.55), (1.80, 0.75, 0.42), 0.36, 0.29), 0.16)
    s = smin(s, capsule(ax, y, z, (1.80, 0.75, 0.42), (1.92, 0.12, 0.18), 0.28, 0.23), 0.12)
    for tx, ty in ((1.66, -0.26), (1.95, -0.34), (2.24, -0.20)):
        s = smin(s, capsule(ax, y, z, (1.92, 0.14, 0.16), (tx, ty, 0.13), 0.19, 0.15), 0.07)
    # The tail curls round into view on one side.
    pts = [(0.3, 2.5, .60), (1.0, 2.85, .52), (1.7, 2.7, .52), (2.13, 2.3, .72), (2.30, 2.0, 1.10), (2.27, 1.85, 1.52), (2.12, 1.80, 1.88)]
    rs = [.75, .58, .43, .31, .21, .13, .05]
    for i in range(6): s = smin(s, capsule(x, y, z, pts[i], pts[i + 1], rs[i], rs[i + 1]), 0.12)
    # Nothing of the body may show inside the mouth.
    s = smax(s, -ell(x, y, z, (0, 0.35, 1.05), (1.32, 0.96, 0.99)), 0.05)
    return smax(s, -z, 0.05)
def throat(x, y, z):
    """The back of the mouth: a cup from one jaw to the other, narrowing to the gullet."""
    out = ell(x, y, z, (0, 0.55, 1.02), (1.36, 0.86, 1.02))
    s = smax(out, -ell(x, y, z, (0, 0.30, 1.05), (1.26, 0.84, 0.95)), 0.04)
    return smax(s, 0.42 - y, 0.03)

BOXES = {
    'lower': (lower, (-1.8, -2.3, -0.1), (1.8, 1.35, 0.75)), 'gum': (gum, (-1.7, -2.2, 0.0), (1.7, 1.0, 0.7)), 'throat': (throat, (-1.5, 0.3, -0.1), (1.5, 1.6, 2.2)),
    'tongue': (tongue, (-0.7, -1.7, 0.0), (0.7, 0.8, 0.7)), 'upper': (upper, (-2.0, -2.4, 0.5), (2.0, 1.45, 2.4)),
    'palate': (palate, (-1.7, -2.2, 0.55), (1.7, 1.0, 1.1)), 'body': (body, (-2.6, -0.7, -0.1), (3.4, 4.0, 2.2)),
}

def mesh(name, step=0.016):
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache')
    os.makedirs(here, exist_ok=True)
    f = os.path.join(here, name + '.npz')
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(__file__):
        d = np.load(f); return d['v'], d['f']
    fn, lo, hi = BOXES[name]
    ax = [np.arange(l, h, step, dtype=np.float32) for l, h in zip(lo, hi)]
    v, faces, _, _ = measure.marching_cubes(fn(*np.meshgrid(*ax, indexing='ij', copy=False)), 0, spacing=(step,) * 3)
    v = v + np.array(lo)
    faces = faces[:, ::-1]
    np.savez(f, v=v, f=faces)
    return v, faces

def rail(inset, n, back):
    """n even points along the jaw line, `inset` in from the edge, from the left back corner round the nose."""
    xs, ys = np.linspace(-1.9, 1.9, 700), np.linspace(-2.4, 1.4, 800)
    c = max(measure.find_contours(plan(*np.meshgrid(xs, ys, indexing='ij')), -inset), key=len)
    p = np.c_[np.interp(c[:, 0], range(700), xs), np.interp(c[:, 1], range(800), ys)]
    k = np.argmax(p[:, 1]); p = np.r_[p[k:], p[:k]]
    if p[len(p) // 4, 0] > 0: p = p[::-1]
    p = p[p[:, 1] < back]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    t = np.linspace(0, s[-1], n)
    return np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]

if __name__ == '__main__':
    import sys
    mesh(sys.argv[1]); print(sys.argv[1], len(mesh(sys.argv[1])[0]))
