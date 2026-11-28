"""Compositing helpers: anti-aliased masks, gradients, shadows, glass cards, grain (numpy + OpenCV only)."""
import numpy as np, cv2
from .core import C, clamp, mix

SS = 2   # mask supersampling

def _rr_mask(w, h, r, inset=0):
    """Anti-aliased rounded-rect mask (float 0..1) of size h x w."""
    W2, H2, R2, I2 = w * SS, h * SS, int(r * SS), int(inset * SS)
    m = np.zeros((H2, W2), np.uint8); x0, y0, x1, y1 = I2, I2, W2 - 1 - I2, H2 - 1 - I2
    R2 = max(0, min(R2 - I2, (x1 - x0) // 2, (y1 - y0) // 2))
    if x1 <= x0 or y1 <= y0: return np.zeros((h, w), np.float32)
    cv2.rectangle(m, (x0 + R2, y0), (x1 - R2, y1), 255, -1); cv2.rectangle(m, (x0, y0 + R2), (x1, y1 - R2), 255, -1)
    for cx, cy in ((x0 + R2, y0 + R2), (x1 - R2, y0 + R2), (x0 + R2, y1 - R2), (x1 - R2, y1 - R2)): cv2.circle(m, (cx, cy), R2, 255, -1, cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

_mc = {}
def rr_mask(w, h, r, inset=0):
    k = (w, h, r, inset)
    if k not in _mc:
        if len(_mc) > 200: _mc.clear()
        _mc[k] = _rr_mask(w, h, r, inset)
    return _mc[k]

def circle_mask(d):
    return rr_mask(d, d, d // 2)

_gc = {}
def lin_grad(h, w, c1, c2, angle=90.0):
    """Linear gradient (cached; callers must not modify the result). angle 90 = top->bottom, 0 = left->right."""
    k = (h, w, tuple(c1), tuple(c2), round(angle, 1))
    if k not in _gc:
        if len(_gc) > 400: _gc.clear()
        _gc[k] = _lin_grad(h, w, c1, c2, angle)
    return _gc[k]
def _lin_grad(h, w, c1, c2, angle=90.0):
    a = np.deg2rad(angle); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = (xx / max(1, w - 1) * np.cos(a) + yy / max(1, h - 1) * np.sin(a)); t = (t - t.min()) / max(1e-6, t.max() - t.min())
    return (np.array(c1, np.float32)[None, None] * (1 - t[..., None]) + np.array(c2, np.float32)[None, None] * t[..., None]).astype(np.uint8)

_BL = getattr(cv2, 'blendLinear', None)
def paste(dst, src, mask, x, y, alpha=1.0):
    """Blend `src` (HxWx3 uint8 or colour tuple) onto dst at (x,y) through float mask (HxW)."""
    h, w = mask.shape; X0, Y0 = max(0, x), max(0, y); X1, Y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if X0 >= X1 or Y0 >= Y1 or alpha <= 0: return
    m = mask[Y0 - y:Y1 - y, X0 - x:X1 - x]
    if alpha != 1.0: m = m * np.float32(alpha)
    roi = dst[Y0:Y1, X0:X1]
    if isinstance(src, np.ndarray): sv = np.ascontiguousarray(src[Y0 - y:Y1 - y, X0 - x:X1 - x])
    else: sv = np.empty(roi.shape, np.uint8); sv[:] = np.array(src, np.uint8)
    if _BL is not None:
        m = np.ascontiguousarray(m, dtype=np.float32); dst[Y0:Y1, X0:X1] = _BL(np.ascontiguousarray(roi), sv, 1.0 - m, m)
    else:
        mm = m[..., None]; dst[Y0:Y1, X0:X1] = (roi.astype(np.float32) * (1 - mm) + sv.astype(np.float32) * mm).astype(np.uint8)

_shc = {}
def shadow(dst, x, y, w, h, r, blur=26, dy=14, alpha=.55, color=(0, 0, 0), grow=0):
    if w < 2 or h < 2: return
    k = (w, h, r, blur, grow); pad = blur * 3
    if k not in _shc:
        if len(_shc) > 60: _shc.clear()
        m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32); m[pad:pad + h, pad:pad + w] = rr_mask(w, h, r)
        if grow: m = cv2.dilate(m, np.ones((grow, grow), np.uint8))
        sm = cv2.resize(m, (m.shape[1] // 4 + 1, m.shape[0] // 4 + 1), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), blur / 8); m = cv2.resize(sm, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_LINEAR)
        ys, xs = np.where(m > .012); y0, y1, x0, x1 = (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1) if len(ys) else (0, 1, 0, 1)
        _shc[k] = (np.ascontiguousarray(m[y0:y1, x0:x1]), x0, y0)
    m, ox, oy = _shc[k]; paste(dst, color, m, x - pad + ox, y - pad + oy + dy, alpha)

def fill_rr(dst, x, y, w, h, r, src, alpha=1.0):
    if w < 2 or h < 2: return
    paste(dst, src, rr_mask(w, h, r), int(x), int(y), alpha)

def stroke_rr(dst, x, y, w, h, r, color, width=3, alpha=1.0):
    if w < 2 or h < 2: return
    m = np.clip(rr_mask(w, h, r) - rr_mask(w, h, r, inset=width), 0, 1); paste(dst, color, m, int(x), int(y), alpha)

def glass(dst, x, y, w, h, r=36, tint=None, accent=None, alpha=.62, blur=22, border=2, shade=True):
    """Frosted-glass card: blurred backdrop + tint + top highlight + gradient border + soft shadow."""
    x, y, w, h = int(x), int(y), int(w), int(h)
    if w < 4 or h < 4: return
    tint = tint or C('panel'); accent = accent or C('accent2')
    if shade: shadow(dst, x, y, w, h, r, blur=34, dy=18, alpha=.5)
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if X0 >= X1 or Y0 >= Y1: return
    roi = dst[Y0:Y1, X0:X1]; sm = cv2.resize(roi, (max(2, roi.shape[1] // 4), max(2, roi.shape[0] // 4)), interpolation=cv2.INTER_AREA)
    bl = cv2.resize(cv2.GaussianBlur(sm, (0, 0), blur / 8), (roi.shape[1], roi.shape[0]), interpolation=cv2.INTER_LINEAR)
    body = np.zeros((h, w, 3), np.uint8); body[:] = tint
    hl = lin_grad(h, w, mix(tint, (255, 255, 255), .16), mix(tint, accent, .10), 90)
    full = np.zeros((h, w, 3), np.uint8); full[Y0 - y:Y1 - y, X0 - x:X1 - x] = bl
    src = (full.astype(np.float32) * (1 - alpha) + hl.astype(np.float32) * alpha).astype(np.uint8)
    paste(dst, src, rr_mask(w, h, r), x, y, 1.0)
    bd = lin_grad(h, w, mix(accent, (255, 255, 255), .55), mix(accent, (0, 0, 0), .2), 70)
    paste(dst, bd, np.clip(rr_mask(w, h, r) - rr_mask(w, h, r, inset=border), 0, 1), x, y, .85)

def gradient_rr(dst, x, y, w, h, r, c1, c2, angle=0, alpha=1.0, glow=0):
    x, y, w, h = int(x), int(y), int(w), int(h)
    if w < 2 or h < 2: return
    if glow: shadow(dst, x, y, w, h, r, blur=glow, dy=0, alpha=.7, color=c1)
    paste(dst, lin_grad(h, w, c1, c2, angle), rr_mask(w, h, r), x, y, alpha)

def disc(dst, cx, cy, d, c1, c2=None, alpha=1.0, glow=0):
    d = int(d)
    if d < 3: return
    x, y = int(cx - d / 2), int(cy - d / 2)
    if glow: shadow(dst, x, y, d, d, d // 2, blur=glow, dy=0, alpha=.75, color=c1)
    paste(dst, lin_grad(d, d, c1, c2 or c1, 60) if c2 else c1, circle_mask(d), x, y, alpha)

def ring(dst, cx, cy, d, width, color, alpha=1.0):
    d = int(d)
    if d < 3: return
    x, y = int(cx - d / 2), int(cy - d / 2)
    paste(dst, color, np.clip(circle_mask(d) - rr_mask(d, d, d // 2, inset=width), 0, 1), x, y, alpha)

_gbank = {}
def grain(img, frame, amt=3):
    k = img.shape
    if k not in _gbank:
        rng = np.random.default_rng(7); bank = []
        for _ in range(4):
            g = rng.integers(-amt, amt + 1, (k[0] // 2, k[1] // 2)).astype(np.int16); g = cv2.resize(g.astype(np.float32), (k[1], k[0]), interpolation=cv2.INTER_NEAREST)
            pos = np.repeat(np.clip(g, 0, 255).astype(np.uint8)[..., None], 3, 2); neg = np.repeat(np.clip(-g, 0, 255).astype(np.uint8)[..., None], 3, 2); bank.append((pos, neg))
        _gbank[k] = bank
    pos, neg = _gbank[k][frame % 4]; cv2.add(img, pos, img); cv2.subtract(img, neg, img)

_vig = {}
def vignette(img, strength=.35):
    k = img.shape
    if k not in _vig:
        yy, xx = np.mgrid[0:k[0], 0:k[1]].astype(np.float32); d = np.sqrt(((xx - k[1] / 2) / (k[1] * .75)) ** 2 + ((yy - k[0] / 2) / (k[0] * .62)) ** 2)
        _vig[k] = np.repeat((255 * (1 - strength * np.clip(d, 0, 1.2) ** 2)).clip(0, 255).astype(np.uint8)[..., None], 3, 2)
    cv2.multiply(img, _vig[k], img, scale=1 / 255.0)
