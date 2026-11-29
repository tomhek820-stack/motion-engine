"""Core drawing / easing / text utilities (numpy + OpenCV + Pillow/raqm only)."""
import os, glob, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

AA = cv2.LINE_AA
W, H = 1080, 1920          # frame
SH, SY = 1120, 220          # scene canvas height / top offset
WH = (255, 255, 255)
THEME = {}

def hex2rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def set_theme(t):
    THEME.clear()
    for k, v in t.items():
        THEME[k] = hex2rgb(v) if isinstance(v, str) and v.startswith('#') else v

def C(k): return THEME[k]

# ---------- math / easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else 1.0
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eback(x, c1=1.70158):
    x = clamp(x); c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def spring(x): x = clamp(x); return 1 - math.exp(-6 * x) * math.cos(12 * x)
def mix(c1, c2, k): k = clamp(k); return tuple(int(c1[i] + (c2[i] - c1[i]) * k) for i in range(3))
def dim(c, k): return tuple(int(v * k) for v in c)

# ---------- fonts / text ----------
CACHE = os.path.join(os.path.expanduser("~"), ".cache", "motion_engine")
_FONTS = {}
_WEIGHT_FILES = {'black': ['Tajawal-ExtraBold.ttf', 'Almarai-ExtraBold.ttf', 'Tajawal-Bold.ttf'],
                 'bold': ['Tajawal-Bold.ttf', 'Almarai-Bold.ttf'], 'medium': ['Tajawal-Medium.ttf', 'Tajawal-Bold.ttf']}
def set_font(path):
    for k in ('black', 'bold', 'medium'): _FONTS[k] = path

def find_font(weight='bold'):
    if weight in _FONTS: return _FONTS[weight]
    if weight == 'mono':
        for p in [os.environ.get('MOTION_MONO', ''), '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', '/usr/share/fonts/dejavu/DejaVuSansMono-Bold.ttf',
                  '/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf', '/data/data/com.termux/files/usr/share/fonts/dejavu/DejaVuSansMono-Bold.ttf',
                  '/system/fonts/DroidSansMono.ttf', '/system/fonts/RobotoMono-Regular.ttf'] + sorted(glob.glob('/usr/share/fonts/**/*Mono*Bold*.ttf', recursive=True)) + sorted(glob.glob('/data/data/com.termux/files/usr/share/fonts/**/*Mono*.ttf', recursive=True)):
            if p and os.path.exists(p): _FONTS['mono'] = p; return p
        return find_font('bold')
    cands = [os.environ.get('MOTION_FONT', '')] if os.environ.get('MOTION_FONT') else []
    for fn in _WEIGHT_FILES.get(weight, []): cands.append(os.path.join(CACHE, 'fonts', fn))
    cands += ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf',
              '/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf', '/data/data/com.termux/files/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf']
    for pat in ('/system/fonts/*Arabic*Bold*.ttf', '/system/fonts/*Arabic*.ttf', '/usr/share/fonts/**/*Arabic*.ttf', '/data/data/com.termux/files/usr/share/fonts/**/*.ttf'):
        cands += sorted(glob.glob(pat, recursive=True))
    for p in cands:
        if p and os.path.exists(p): _FONTS[weight] = p; return p
    raise RuntimeError("No Arabic-capable font found. Run `python -m motion_engine assets` or set MOTION_FONT=/path/font.ttf")

def is_ar(s): return any('\u0600' <= ch <= '\u06FF' for ch in s)
_sc = {}
def sprite(txt, size, color=WH, stroke=0, weight='bold'):
    key = (txt, size, color, stroke, weight)
    if key in _sc: return _sc[key]
    if len(_sc) > 3000: _sc.clear()
    f = ImageFont.truetype(find_font(weight), size, layout_engine=ImageFont.Layout.RAQM)
    ar = is_ar(txt); kw = dict(direction='rtl', language='ar') if ar else dict(direction='ltr', language='en')
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    bb = d.textbbox((0, 0), txt, font=f, stroke_width=stroke, **kw)
    w, h = bb[2] - bb[0] + 8 + 2 * stroke, bb[3] - bb[1] + 8 + 2 * stroke
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((4 + stroke - bb[0], 4 + stroke - bb[1]), txt, font=f, fill=tuple(color) + (255,),
           stroke_width=stroke, stroke_fill=(0, 0, 0, 255), **kw)
    a = np.array(im); _sc[key] = a; return a

def blit(dst, spr, cx, cy, alpha=1.0):
    h, w = spr.shape[:2]; x0 = int(cx - w / 2); y0 = int(cy - h / 2)
    X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if X0 >= X1 or Y0 >= Y1 or alpha <= 0: return
    s = spr[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; a = (s[:, :, 3:4].astype(np.float32) / 255) * alpha
    roi = dst[Y0:Y1, X0:X1].astype(np.float32)
    dst[Y0:Y1, X0:X1] = (roi * (1 - a) + s[:, :, :3].astype(np.float32) * a).astype(np.uint8)

def fit_label(dst, text, cx, cy, size, maxw, color=WH, alpha=1.0, weight='bold'):
    while size > 22:
        sp = sprite(text, size, color, 0, weight)
        if sp.shape[1] <= maxw: break
        size -= 4
    sp = sprite(text, size, color, 0, weight); blit(dst, sp, cx, cy, alpha)

# ---------- shapes ----------
def rr(img, x0, y0, x1, y1, r, col, th=-1):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1); r = int(max(0, min(r, (x1 - x0) // 2, (y1 - y0) // 2)))
    if r < 1: cv2.rectangle(img, (x0, y0), (x1, y1), col, th, AA); return
    if th < 0:
        cv2.rectangle(img, (x0 + r, y0), (x1 - r, y1), col, -1); cv2.rectangle(img, (x0, y0 + r), (x1, y1 - r), col, -1)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)): cv2.circle(img, (cx, cy), r, col, -1, AA)
    else:
        cv2.line(img, (x0 + r, y0), (x1 - r, y0), col, th, AA); cv2.line(img, (x0 + r, y1), (x1 - r, y1), col, th, AA)
        cv2.line(img, (x0, y0 + r), (x0, y1 - r), col, th, AA); cv2.line(img, (x1, y0 + r), (x1, y1 - r), col, th, AA)
        for (cx, cy), a in (((x0 + r, y0 + r), 180), ((x1 - r, y0 + r), 270), ((x0 + r, y1 - r), 90), ((x1 - r, y1 - r), 0)):
            cv2.ellipse(img, (cx, cy), (r, r), 0, a, a + 90, col, th, AA)

def alpha_do(img, fn, a):
    if a <= 0: return
    ov = img.copy(); fn(ov); cv2.addWeighted(ov, a, img, 1 - a, 0, img)

def card(img, x0, y0, x1, y1, col=None, a=0.55):
    col = col or C('accent2')
    alpha_do(img, lambda o: rr(o, x0, y0, x1, y1, 28, C('panel')), 0.92 * clamp(a + 0.4))
    rr(img, x0, y0, x1, y1, 28, dim(col, clamp(a + 0.2)), 3)

def wave(img, x0, x1, yc, hmax, T, seed, col, th=6, upto=1.0, speed=3.0, n=None, flat=0.0):
    n = n or int((x1 - x0) / 14)
    for i in range(n):
        if i / n > upto: break
        x = x0 + (x1 - x0) * (i + 0.5) / n
        a = abs(math.sin(i * 0.37 + seed) * math.sin(i * 0.11 + seed * 2.1 + T * speed * 0.3)) * 0.75 + 0.18 * abs(math.sin(i * 0.9 + T * speed + seed))
        a = a * (1 - flat) + 0.05 * flat; h = max(3, a * hmax)
        cv2.line(img, (int(x), int(yc - h)), (int(x), int(yc + h)), col, th, AA)

def arrow(img, p0, p1, col, th=6, tip=18):
    cv2.line(img, p0, p1, col, th, AA); a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for d in (2.6, -2.6): cv2.line(img, p1, (int(p1[0] + tip * math.cos(a + d)), int(p1[1] + tip * math.sin(a + d))), col, th, AA)

def glowfx(img, k=None, thr=165):
    k = C('glow') if k is None else k
    if k <= 0: return
    sm = cv2.resize(img, (img.shape[1] // 3, img.shape[0] // 3), interpolation=cv2.INTER_AREA)
    m = (sm.max(axis=2) > thr)[:, :, None]; b = cv2.GaussianBlur(sm * m, (0, 0), 7)
    b = cv2.resize(b, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
    cv2.add(img, (b * k).astype(np.uint8), img)

def make_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - 540) / 700) ** 2 + ((yy - 800) / 1300) ** 2)
    tint = np.array(C('accent2'), np.float32) * 0.07
    bg = (np.array(C('bg'), np.float32)[None, None, :] + np.clip(1 - d, 0, 1)[:, :, None] * tint).astype(np.uint8)
    g = C('grid'); st = C('grid_style')
    if st == 'grid':
        for x in range(0, W, 90): cv2.line(bg, (x, 0), (x, H), g, 1)
        for y in range(0, H, 90): cv2.line(bg, (0, y), (W, y), g, 1)
    elif st == 'dots':
        for y in range(45, H, 90):
            for x in range(45, W, 90): cv2.circle(bg, (x, y), 2, g, -1, AA)
    elif st == 'diag':
        for k in range(-H, W, 110): cv2.line(bg, (k, 0), (k + H, H), g, 1, AA)
    return bg


def fit_wrap(dst, text, cx, cy, size, maxw, color=WH, alpha=1.0, weight='bold', min_size=34, line_h=1.25):
    """One line if it fits at >= min_size, otherwise two balanced lines (shrinking only if still too wide)."""
    words = text.split(); sz = size
    while sz >= min_size:
        if sprite(text, sz, color, 0, weight).shape[1] <= maxw: blit(dst, sprite(text, sz, color, 0, weight), cx, cy, alpha); return
        sz -= 4
    if len(words) < 2: return fit_label(dst, text, cx, cy, size, maxw, color, alpha, weight)
    best = min(range(1, len(words)), key=lambda i: abs(len(' '.join(words[:i])) - len(' '.join(words[i:])))); l1, l2 = ' '.join(words[:best]), ' '.join(words[best:]); sz = size
    while sz > 26 and max(sprite(l1, sz, color, 0, weight).shape[1], sprite(l2, sz, color, 0, weight).shape[1]) > maxw: sz -= 3
    h = int(sz * line_h); blit(dst, sprite(l1, sz, color, 0, weight), cx, cy - h / 2, alpha); blit(dst, sprite(l2, sz, color, 0, weight), cx, cy + h / 2, alpha)
