"""Scene templates. Signature: fn(c, t, d, x) -> draws on canvas c (1080 x SH), t = local seconds, d = scene length,
x = context dict (icons, clauses, num, seed, brand, ...)."""
import math, numpy as np, cv2
from .core import *
from . import icons as I

def _p(t, i, step=.18, dur=.55, base=.15): return eo(seg(t, base + i * step, base + i * step + dur))
def _b(t, i, step=.18, dur=.7, base=.15): return eback(seg(t, base + i * step, base + i * step + dur))
def _ic(x, i): L = x['icons'] or ['star']; return L[i % len(L)]
def _cl(x, i): L = x['clauses'] or ['']; return L[i] if i < len(L) else ''

def hero_icon(c, t, d, x):
    a, a2, bg = C('accent'), C('accent2'), C('bg'); cx, cy = 540, 440; k = _p(t, 0, dur=.6)
    for i in range(5):
        r = int(80 + i * 58 + ((t * 55) % 58)); col = mix(bg, a, k * (1 - (r - 80) / 300))
        if r < 370: cv2.circle(c, (cx, cy), r, col, 3, AA)
    cv2.circle(c, (cx, cy), int(104 * clamp(_b(t, 0, dur=.6), 0, 1.15)), mix(bg, C('panel'), 1), -1, AA)
    I.draw(c, _ic(x, 0), cx, cy, 2.2 * _b(t, 0, base=.1, dur=.8), mix(bg, WH, k), 7)
    for j in range(3):
        ang = math.radians(t * 38 * C('motion') + j * 120); ox = cx + 330 * math.cos(ang); oy = cy + 210 * math.sin(ang); dp = .75 + .25 * math.sin(ang)
        kk = _p(t, j + 1, .25, .5, .5)
        cv2.circle(c, (int(ox), int(oy)), int(56 * dp * kk), C('panel'), -1, AA); cv2.circle(c, (int(ox), int(oy)), int(56 * dp * kk), a2, 3, AA)
        I.draw(c, _ic(x, j + 1), ox, oy, .8 * dp * kk, mix(bg, a2, kk), 5)
    wave(c, 120, 960, 900, 70, t, x['seed'], a, 7, upto=eo(seg(t, .6, 1.8)), speed=2.4 * C('motion'))
    wave(c, 120, 960, 1040, 26, t, x['seed'] + 3, dim(a2, .8), 5, upto=eo(seg(t, 1.0, 2.2)), speed=1.6)

def stat(c, t, d, x):
    a, a2, bg = C('accent'), C('accent2'), C('bg'); cx, cy = 540, 400; v = eo(seg(t, .2, 1.8)); n = x.get('num') or 0
    cv2.ellipse(c, (cx, cy), (250, 250), -90, 0, 360, mix(bg, C('panel'), 1) if False else dim(a2, .25), 18, AA)
    cv2.ellipse(c, (cx, cy), (250, 250), -90, 0, int(360 * .78 * v), a, 18, AA)
    ang = math.radians(-90 + 360 * .78 * v); cv2.circle(c, (int(cx + 250 * math.cos(ang)), int(cy + 250 * math.sin(ang))), 16, WH, -1, AA)
    txt = f"{n * v:,.0f}" if float(n).is_integer() else f"{n * v:,.1f}"
    blit(c, sprite(txt, 190 if len(txt) < 6 else 140, WH, 3), cx, cy, _p(t, 0, dur=.4))
    for i in range(7):
        h = (90 + 150 * abs(math.sin(i * 1.7 + x['seed']))) * _p(t, i, .1, .8, .4); xx = 150 + i * 130
        rr(c, xx, 1000 - h, xx + 70, 1000, 14, mix(a2, a, i / 6)); 
    cv2.line(c, (110, 1004), (970, 1004), dim(a2, .6), 3, AA)

def steps(c, t, d, x):
    a, a2, bg = C('accent'), C('accent2'), C('bg'); n = max(2, min(3, len(x['clauses'])))
    for i in range(n):
        y0 = 90 + i * 330; k = _b(t, i, .35, .8); off = int((1 - clamp(k, 0, 1)) * 1100)
        card(c, 70 + off, y0, 1010 + off, y0 + 270, a if i % 2 == 0 else a2, .6)
        cv2.circle(c, (900 + off, y0 + 135), 62, C('panel'), -1, AA); cv2.circle(c, (900 + off, y0 + 135), 62, a, 4, AA)
        blit(c, sprite(str(i + 1), 78, WH, 2), 900 + off, y0 + 135)
        I.draw(c, _ic(x, i), 190 + off, y0 + 135, 1.1, a2 if i % 2 == 0 else a, 6)
        fit_label(c, _cl(x, i), 545 + off, y0 + 135, 52, 520, WH)
        if i < n - 1:
            ln = eo(seg(t, .5 + i * .35, 1.0 + i * .35)); cv2.line(c, (900, y0 + 270), (900, int(y0 + 270 + 60 * ln)), a, 5, AA)

def compare(c, t, d, x):
    a, a2, wn, bg = C('accent'), C('accent2'), C('warn'), C('bg')
    k1, k2 = _b(t, 0, dur=.7), _b(t, 1, .3, .7)
    card(c, 50, 130, 520, 880, wn, .35 * clamp(k1, 0, 1)); card(c, 560, 130, 1030, 880, a, .75 * clamp(k2, 0, 1))
    I.draw(c, 'user', 285, 300, 1.2 * clamp(k1, 0, 1.1), dim(wn, .9), 6); I.draw(c, 'check', 795, 300, 1.4 * clamp(k2, 0, 1.1), a, 7)
    fit_label(c, _cl(x, 0), 285, 540, 44, 400, WH, eo(seg(t, .6, 1.0)))
    fit_label(c, _cl(x, 1) if len(x['clauses']) > 1 else '', 795, 540, 44, 400, WH, eo(seg(t, .9, 1.3)))
    rr(c, 90, 700, 90 + int(150 * eo(seg(t, .8, 1.8))), 730, 15, wn); rr(c, 600, 700, 600 + int(380 * eo(seg(t, 1.0, 2.2))), 730, 15, a)
    rr(c, 90, 780, 90 + int(250 * eo(seg(t, .9, 1.9))), 810, 15, dim(wn, .6)); rr(c, 600, 780, 600 + int(300 * eo(seg(t, 1.1, 2.3))), 810, 15, dim(a, .7))
    sx = int(540 + 0 * t); cv2.line(c, (sx, 150), (sx, 860), dim(a2, .8), 3, AA)

def listing(c, t, d, x):
    a, a2, bg = C('accent'), C('accent2'), C('bg'); n = max(2, min(4, len(x['clauses'])))
    for i in range(n):
        y0 = 70 + i * 250; k = _p(t, i, .3, .6); off = int((1 - k) * 700)
        card(c, 70 - off, y0, 1010 - off, y0 + 200, a if i % 2 == 0 else a2, .5)
        cv2.circle(c, (900 - off, y0 + 100), 58, C('panel'), -1, AA); cv2.circle(c, (900 - off, y0 + 100), 58, a, 3, AA)
        I.draw(c, _ic(x, i), 900 - off, y0 + 100, .8, WH, 5)
        fit_label(c, _cl(x, i), 480 - off, y0 + 100, 50, 640, WH)
        ck = _b(t, i, .3, .5, .75)
        if ck > 0: I.draw(c, 'check', 160 - off, y0 + 100, .6 * clamp(ck, 0, 1.1), a, 6)

def flow(c, t, d, x):
    a, a2, bg = C('accent'), C('accent2'), C('bg'); n = max(3, min(4, len(x['icons'])))
    pts = [(340 if i % 2 == 0 else 740, int(130 + i * (840 / (n - 1)))) for i in range(n)]
    for i in range(n - 1):
        k = eo(seg(t, .4 + i * .45, .9 + i * .45)); p0, p1 = pts[i], pts[i + 1]; q = (int(p0[0] + (p1[0] - p0[0]) * k), int(p0[1] + (p1[1] - p0[1]) * k))
        cv2.line(c, p0, q, dim(a2, .8), 5, AA)
        if k >= 1:
            for j in range(3):
                u = ((t * .8 * C('motion') + j / 3) % 1); cv2.circle(c, (int(p0[0] + (p1[0] - p0[0]) * u), int(p0[1] + (p1[1] - p0[1]) * u)), 8, mix(a2, a, u), -1, AA)
    for i, p in enumerate(pts):
        k = _b(t, i, .45, .7, .2); r = int(84 * clamp(k, 0, 1.15)); pulse = 1 + .05 * math.sin(t * 4 + i)
        cv2.circle(c, p, int(r * pulse), C('panel'), -1, AA); cv2.circle(c, p, int(r * pulse), a if i % 2 == 0 else a2, 4, AA)
        I.draw(c, _ic(x, i), p[0], p[1], 1.0 * clamp(k, 0, 1.1), WH, 6)

def data_bars(c, t, d, x):
    a, a2 = C('accent'), C('accent2'); base = 940
    for i in range(6):
        h = (160 + 520 * abs(math.sin(i * 1.3 + x['seed']))) * _p(t, i, .12, .9, .2) * (1 + .03 * math.sin(t * 2 + i)); xx = 90 + i * 150
        rr(c, xx, base - h, xx + 100, base, 22, mix(a2, a, i / 5))
    cv2.line(c, (60, base + 4), (1020, base + 4), dim(a2, .6), 4, AA)
    pts = [(int(140 + i * 150), int(base - 120 - 520 * abs(math.sin(i * 1.3 + x['seed'] + .8)) * .8)) for i in range(6)]
    up = eo(seg(t, .6, 2.0)); m = max(2, int(1 + up * 5))
    if m >= 2: cv2.polylines(c, [np.array(pts[:m], np.int32)], False, WH, 5, AA)
    for p in pts[:m]: cv2.circle(c, p, 11, a, -1, AA)

def cta(c, t, d, x):
    a, a2, bg = C('accent'), C('accent2'), C('bg'); k = eo(seg(t, 0, .7)); y0 = int(1100 - k * (1100 - 70))
    rr(c, 300, y0, 780, y0 + 760, 56, C('panel')); rr(c, 300, y0, 780, y0 + 760, 56, a2, 5)
    rr(c, 322, y0 + 26, 758, y0 + 734, 40, mix(C('panel'), a2, .25 + .1 * math.sin(t * 1.5)))
    r = int(52 * eo(seg(t, .3, .9))); cv2.circle(c, (540, y0 + 290), r, WH, 3, AA)
    if r > 20: cv2.fillPoly(c, [np.array([(527, y0 + 265), (527, y0 + 315), (565, y0 + 290)], np.int32)], WH, AA)
    wave(c, 360, 720, y0 + 520, 44, t, x['seed'], a, 6, upto=eo(seg(t, .7, 2.0)), speed=2.5)
    for i, w in enumerate((300, 230)): cv2.line(c, (720, y0 + 630 + i * 34), (720 - int(w * eo(seg(t, 1.2 + i * .3, 2.0 + i * .3))), y0 + 630 + i * 34), WH, 10, AA)
    bk = eo(seg(t, 1.4, 2.0)); bx, by = 770, y0 + 30
    if bk > 0:
        cv2.circle(c, (bx, by), int(54 * bk), a, -1, AA); cv2.polylines(c, [np.array([(bx - 22, by + 2), (bx - 6, by + 20), (bx + 24, by - 18)], np.int32)], False, bg, 9, AA)
    for i in range(10):
        u = (t * .7 + i * .37) % 1; ang = i * 36 + t * 20; rad = 240 + u * 260
        sx = int(540 + rad * math.cos(math.radians(ang))); sy = int(y0 + 380 + rad * .8 * math.sin(math.radians(ang)))
        if 0 < sx < 1080 and 0 < sy < SH: cv2.circle(c, (sx, sy), int(5 * (1 - u)), mix(bg, a, 1 - u), -1, AA)
    if x.get('brand'):
        kb = eo(seg(t, 1.8, 2.6)); fit_label(c, x['brand'], 540, y0 + 850 if y0 + 850 < SH - 60 else SH - 60, 76, 900, WH, kb)
        cv2.line(c, (540 - int(220 * kb), min(SH - 20, y0 + 910)), (540 + int(220 * kb), min(SH - 20, y0 + 910)), a, 4, AA)

REGISTRY = dict(hero_icon=hero_icon, stat=stat, steps=steps, compare=compare, list=listing, flow=flow, data_bars=data_bars, cta=cta)
