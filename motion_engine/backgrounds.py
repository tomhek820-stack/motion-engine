"""Animated procedural backgrounds, themed. bg(t, style) -> HxWx3 uint8 (full frame). Computed at low-res then upscaled."""
import math, numpy as np, cv2
from .core import C, W, H, mix, dim
from . import fx

LW, LH = 270, 480
_cache = {}
def _blob(img, cx, cy, r, col, a):
    yy, xx = np.ogrid[0:LH, 0:LW]; d = ((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r); g = np.exp(-d * 1.6)[..., None] * a
    img += g * np.array(col, np.float32)[None, None]

def aurora(t):
    base = np.zeros((LH, LW, 3), np.float32); base[:] = C('bg'); a, b = C('accent'), C('accent2'); sp = C('motion')
    for i, (col, ph, rr_) in enumerate(((a, 0, 170), (b, 2.1, 210), (mix(a, b, .5), 4.2, 150), (b, 5.3, 190))):
        cx = LW / 2 + math.sin(t * .35 * sp + ph) * LW * .42; cy = LH / 2 + math.cos(t * .27 * sp + ph * 1.3) * LH * .38
        _blob(base, cx, cy, rr_, col, .30 if i != 2 else .20)
    return base

def mesh(t):
    base = np.zeros((LH, LW, 3), np.float32); a, b, bg = C('accent'), C('accent2'), C('bg'); sp = C('motion')
    yy, xx = np.mgrid[0:LH, 0:LW].astype(np.float32); u = xx / LW; v = yy / LH
    w1 = (np.sin(u * 3 + t * .5 * sp) * .5 + .5) * (1 - v); w2 = (np.cos(v * 3 - t * .4 * sp) * .5 + .5) * v
    base[:] = bg; base += w1[..., None] * np.array(a, np.float32) * .35 + w2[..., None] * np.array(b, np.float32) * .40
    return base

def rays(t):
    base = np.zeros((LH, LW, 3), np.float32); base[:] = C('bg'); yy, xx = np.mgrid[0:LH, 0:LW].astype(np.float32)
    ang = np.arctan2(yy - LH * .15, xx - LW * .5); s = np.sin(ang * 9 + t * .25 * C('motion')) * .5 + .5
    fall = np.clip(1 - np.hypot(xx - LW * .5, yy - LH * .15) / (LH * .95), 0, 1)
    base += (s * fall * .32)[..., None] * np.array(C('accent'), np.float32) + (fall ** 2 * .35)[..., None] * np.array(C('accent2'), np.float32) * .6
    return base

def waves(t):
    base = np.zeros((LH, LW, 3), np.float32); base[:] = C('bg'); yy, xx = np.mgrid[0:LH, 0:LW].astype(np.float32); sp = C('motion')
    for i, col in enumerate((C('accent2'), C('accent'), mix(C('accent'), C('accent2'), .5))):
        y0 = LH * (.62 + .1 * i) + np.sin(xx / LW * (5 + i) + t * (.6 + .2 * i) * sp + i) * (18 + 8 * i)
        m = np.clip((yy - y0) / 3, 0, 1) * (.32 - .06 * i); base += m[..., None] * np.array(col, np.float32)
    base += (np.clip(1 - yy / LH, 0, 1) ** 2 * .10)[..., None] * np.array(C('accent2'), np.float32)
    return base

def bokeh(t):
    base = np.zeros((LH, LW, 3), np.float32); base[:] = C('bg'); rng = np.random.default_rng(11); sp = C('motion')
    for i in range(22):
        x0, y0, r, ph, dep = rng.random() * LW, rng.random() * LH, 8 + rng.random() * 26, rng.random() * 6, .3 + rng.random() * .7
        x = (x0 + math.sin(t * .3 * sp + ph) * 14 * dep) % LW; y = (y0 - t * 8 * dep * sp) % LH
        _blob(base, x, y, r, mix(C('accent'), C('accent2'), (i % 5) / 4), .20 * dep)
    return base

STYLES = dict(aurora=aurora, mesh=mesh, rays=rays, waves=waves, bokeh=bokeh)
_grid = {}
def _grid_overlay(style):
    if style == 'none': return None
    key = (style, tuple(C('grid')))
    if key in _grid: return _grid[key]
    g = np.zeros((H, W, 3), np.uint8)
    if style == 'grid':
        for x in range(0, W, 90): cv2.line(g, (x, 0), (x, H), C('grid'), 1)
        for y in range(0, H, 90): cv2.line(g, (0, y), (W, y), C('grid'), 1)
    elif style == 'dots':
        for y in range(45, H, 90):
            for x in range(45, W, 90): cv2.circle(g, (x, y), 2, C('grid'), -1, cv2.LINE_AA)
    elif style == 'diag':
        for k in range(-H, W, 110): cv2.line(g, (k, 0), (k + H, H), C('grid'), 1, cv2.LINE_AA)
    _grid[key] = g; return g

def frame(t, frame_no=0, style=None):
    style = style or C('bg_style'); low = STYLES.get(style, aurora)(t)
    img = cv2.resize(np.clip(low, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    g = _grid_overlay(C('grid_style'))
    if g is not None: img = cv2.add(img, g)
    fx.vignette(img, .38); fx.grain(img, frame_no % 24, 3); return img
