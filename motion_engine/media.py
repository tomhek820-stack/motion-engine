"""Media layer: images / screen recordings shown inside device frames with camera moves and callouts."""
import os, cv2, numpy as np
from .core import *
from . import fx

_img = {}; _caps = {}
VIDEO_EXT = ('.mp4', '.mov', '.mkv', '.webm', '.avi', '.m4v')
def is_video(p): return p.lower().endswith(VIDEO_EXT)

def load_image(path, maxside=1800):
    if path not in _img:
        im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        if im is None: raise FileNotFoundError(path)
        if im.ndim == 2: im = cv2.cvtColor(im, cv2.COLOR_GRAY2RGB)
        elif im.shape[2] == 4:
            a = im[..., 3:4] / 255.0; im = (im[..., :3] * a + 255 * (1 - a)).astype(np.uint8); im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
        else: im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
        m = max(im.shape[:2])
        if m > maxside: k = maxside / m; im = cv2.resize(im, (int(im.shape[1] * k), int(im.shape[0] * k)), interpolation=cv2.INTER_AREA)
        _img[path] = im
    return _img[path]

class Clip:
    def __init__(self, path):
        self.cap = cv2.VideoCapture(path)
        if not self.cap.isOpened(): raise FileNotFoundError(path)
        self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1; self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30.0; self.last = -1; self.frame = None
    def at(self, t, loop=True):
        idx = int(t * self.fps); idx = idx % self.n if loop else min(idx, self.n - 1)
        if idx == self.last and self.frame is not None: return self.frame
        if not (self.last < idx <= self.last + 8):
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx); self.last = idx - 1
        while self.last < idx:
            ok, f = self.cap.read()
            if not ok: self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0); self.last = -1; ok, f = self.cap.read(); idx = 0
            self.last += 1
            if not ok: raise RuntimeError("cannot read video")
        m = max(f.shape[:2])
        if m > 1280: k = 1280 / m; f = cv2.resize(f, (int(f.shape[1] * k), int(f.shape[0] * k)), interpolation=cv2.INTER_AREA)
        self.frame = cv2.cvtColor(f, cv2.COLOR_BGR2RGB); return self.frame

def get(path, t):
    if is_video(path):
        if path not in _caps: _caps[path] = Clip(path)
        return _caps[path].at(t)
    return load_image(path)

def crop_to(media, w, h, cx, cy, scale):
    """Camera: crop of `media` shown in a w x h screen, centred at normalised (cx,cy), zoom `scale`. Returns (img, (x0, y0, sx))."""
    mh, mw = media.shape[:2]; sa = w / h
    cw, ch = (mh * sa, mh) if mw / mh > sa else (mw, mw / sa)
    cw, ch = cw / scale, ch / scale
    x0 = min(max(cx * mw - cw / 2, 0), mw - cw); y0 = min(max(cy * mh - ch / 2, 0), mh - ch); sx = w / cw
    M = np.float32([[sx, 0, -x0 * sx], [0, sx, -y0 * sx]])
    return cv2.warpAffine(media, M, (w, h), flags=cv2.INTER_AREA if sx < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), (x0, y0, sx)

def device(c, kind, cx, cy, w, h, media, cam, t, accent, accent2, callout=None, glow_t=0.0):
    """Draw a device frame with media on `c`. kind: phone|laptop|glass. (w,h) = SCREEN size. cam=(cx,cy,scale)."""
    if kind == 'phone': pad, top, r, rs = 18, 18, 64, 48
    elif kind == 'laptop': pad, top, r, rs = 14, 64, 30, 14
    else: pad, top, r, rs = 12, 12, 40, 30
    X, Y = int(cx - w / 2 - pad), int(cy - h / 2 - top); Wf, Hf = w + 2 * pad, h + top + pad
    fx.shadow(c, X, Y, Wf, Hf, r, blur=60, dy=30, alpha=.65)
    fx.paste(c, mix(C('panel'), (0, 0, 0), .55), fx.rr_mask(Wf, Hf, r), X, Y, 1.0)
    fx.stroke_rr(c, X, Y, Wf, Hf, r, mix(accent, WH, .35), 3, .85)
    img, (x0, y0, sx) = crop_to(media, w, h, *cam); sxp, syp = X + pad, Y + top
    fx.paste(c, img, fx.rr_mask(w, h, rs), sxp, syp, 1.0)
    if kind == 'phone': fx.paste(c, (4, 6, 12), fx.rr_mask(150, 34, 17), int(cx - 75), Y + 22, 1.0)
    if kind == 'laptop':
        for i, col in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))): cv2.circle(c, (X + 40 + i * 34, Y + 32), 9, col, -1, AA)
        fx.paste(c, mix(C('panel'), WH, .12), fx.rr_mask(int(Wf * .55), 34, 17), int(cx - Wf * .275), Y + 15, 1.0)
    if callout is not None:
        mh, mw = media.shape[:2]; rx, ry, rw, rh = callout
        px, py = sxp + (rx * mw - x0) * sx, syp + (ry * mh - y0) * sx; pw, ph = rw * mw * sx, rh * mh * sx
        a = .6 + .4 * (.5 + .5 * np.sin(glow_t * 5))
        L, T_, R, B = max(sxp, int(px)), max(syp, int(py)), min(sxp + w, int(px + pw)), min(syp + h, int(py + ph))
        if R - L > 6 and B - T_ > 6:
            fx.shadow(c, L, T_, R - L, B - T_, 18, blur=34, dy=0, alpha=.8 * a, color=accent)
            fx.stroke_rr(c, L, T_, R - L, B - T_, 18, accent, 5, 1.0)
    return (sxp, syp)
