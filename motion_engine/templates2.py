"""Scene templates v2 (glass UI, gradients, SVG icons, kinetic typography). Signature: fn(c, t, d, x); c = view of the frame (1080 x SH)."""
import math, numpy as np, cv2
from .core import *
from . import fx, svgicons, textfx

def _p(t, i, step=.16, dur=.55, base=.12): return eo(seg(t, base + i * step, base + i * step + dur))
def _s(t, i, step=.16, dur=.8, base=.12): return spring(seg(t, base + i * step, base + i * step + dur))
def _ic(x, i): L = x['icons'] or ['star']; return L[i % len(L)]
def _cl(x, i): L = x['clauses'] or [x.get('text', '')]; return L[i] if i < len(L) else ''
def icon(c, name, cx, cy, size, color=WH, alpha=1.0, stroke=2.0):
    s = max(8, int(size) // 4 * 4); blit(c, svgicons.sprite(name, s, color, stroke), cx, cy, alpha)
def badge(c, name, cx, cy, d, c1, c2, glow=34, k=1.0, icol=WH):
    d = int(d * k)
    if d < 8: return
    fx.disc(c, cx, cy, d, c1, c2, alpha=min(1, k), glow=glow); icon(c, name, cx, cy, d * .5, icol, min(1, k), 2.1)
def arc(c, cx, cy, d, width, a0, a1, c1, c2):
    d = int(d); S = 2; m = np.zeros((d * S, d * S), np.uint8)
    cv2.ellipse(m, (d * S // 2, d * S // 2), (d * S // 2 - width * S // 2, d * S // 2 - width * S // 2), 0, a0, a1, 255, width * S, cv2.LINE_AA)
    m = cv2.resize(m, (d, d), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    fx.paste(c, fx.lin_grad(d, d, c1, c2, 45), m, int(cx - d / 2), int(cy - d / 2))
def pill(c, x0, y0, w, h, c1, c2, alpha=1.0, glow=0): fx.gradient_rr(c, x0, y0, w, h, h // 2, c1, c2, 0, alpha, glow)

def hook(c, t, d, x):
    a, a2 = C('accent'), C('accent2'); k = _s(t, 0, dur=.9, base=0)
    badge(c, _ic(x, 0), 540, 215, 230, a, a2, 60, clamp(k, 0, 1.12))
    for j, (px, py) in enumerate(((140, 300), (940, 280))):
        kk = _s(t, j + 1, .2, .8, .5); fy = math.sin(t * 1.6 + j * 2) * 12
        if kk > 0: fx.glass(c, px - 60, int(py - 60 + fy), 120, 120, 60, accent=a2, alpha=.5, shade=False); icon(c, _ic(x, j + 1), px, py + fy, 56, mix(a, WH, .5), min(1, kk))
    h = textfx.text_block(c, x['text'], 540, 640, 88, 900, t, start=.35, hi_words=x.get('hl', []))
    w = int(380 * eo(seg(t, .9, 1.5))); 
    if w > 4: pill(c, 540 - w // 2, 640 + int(h / 2) + 46, w, 12, a, a2, 1, 24)

def grid(c, t, d, x):
    a, a2 = C('accent'), C('accent2'); n = max(2, min(4, len(x['clauses'])))
    pos = [(50, 90), (590, 90), (50, 530), (590, 530)]
    if n == 3: pos[2] = (320, 530)
    for i in range(n):
        x0, y0 = pos[i]; k = _s(t, i, .18); off = int((1 - clamp(k, 0, 1)) * 140)
        if k <= 0: continue
        fx.glass(c, x0, y0 + off, 440, 400, 44, accent=a if i % 2 == 0 else a2, alpha=.5)
        badge(c, _ic(x, i), x0 + 220, y0 + off + 135, 150, a if i % 2 == 0 else a2, a2 if i % 2 == 0 else a, 40, clamp(k, 0, 1.1))
        fit_wrap(c, _cl(x, i), x0 + 220, y0 + off + 320, 46, 390, WH, min(1, k * 1.5), 'black')

def steps(c, t, d, x):
    a, a2 = C('accent'), C('accent2'); n = max(2, min(3, len(x['clauses'])))
    for i in range(n):
        y0 = 40 + i * 350; k = _s(t, i, .35, .9); off = int((1 - clamp(k, 0, 1)) * 1100)
        if k <= 0: continue
        fx.glass(c, 70 + off, y0, 940, 300, 48, accent=a if i % 2 == 0 else a2, alpha=.5)
        fx.disc(c, 890 + off, y0 + 150, 130, a, a2, glow=34); blit(c, sprite(str(i + 1), 80, (255, 255, 255), 0, 'black'), 890 + off, y0 + 150)
        icon(c, _ic(x, i), 170 + off, y0 + 150, 96, a if i % 2 == 0 else a2, 1, 2.0)
        fit_wrap(c, _cl(x, i), 510 + off, y0 + 150, 58, 520, WH, 1, 'black', 40)
        if i < n - 1:
            ln = eo(seg(t, .75 + i * .35, 1.2 + i * .35)); y1 = y0 + 300; yy = int(y1 + 50 * ln)
            if ln > 0: pill(c, 886 + off * 0, y1 - 4, 8, max(2, int(50 * ln)), a, a2, 1, 16)

def stat(c, t, d, x):
    a, a2 = C('accent'), C('accent2'); n = x.get('num') or 0; v = eo(seg(t, .25, 1.9)); cx, cy = 540, 380
    fx.disc(c, cx, cy, 560, mix(C('panel'), (0, 0, 0), .2), None, alpha=.55)
    fx.ring(c, cx, cy, 560, 16, mix(C('panel'), WH, .12), 1)
    arc(c, cx, cy, 560, 20, -90, -90 + int(360 * .78 * v), a, a2)
    txt = f"{n * v:,.0f}" if float(n).is_integer() else f"{n * v:,.1f}"
    blit(c, sprite(txt, 220 if len(txt) < 5 else 150, WH, 0, 'black'), cx, cy - 10, _p(t, 0, dur=.4))
    icon(c, _ic(x, 0), cx, cy + 150, 80, a, _p(t, 1))
    fx.glass(c, 70, 740, 940, 330, 44, accent=a2, alpha=.5)
    for i in range(7):
        h = (60 + 200 * abs(math.sin(i * 1.7 + x['seed']))) * _p(t, i, .09, .8, .6); xx = 130 + i * 118
        if h > 2: fx.gradient_rr(c, xx, int(1030 - h), 72, int(h), 20, a2, a, 90, 1, 0)

def compare(c, t, d, x):
    a, a2, wn = C('accent'), C('accent2'), C('warn')
    k1, k2 = _s(t, 0, dur=.8), _s(t, 1, .3, .8)
    if k1 > 0: fx.glass(c, 40, 120, 480, 820, 48, tint=mix(C('panel'), wn, .22), accent=wn, alpha=.55)
    if k2 > 0: fx.glass(c, 560, 120, 480, 820, 48, tint=mix(C('panel'), a, .16), accent=a, alpha=.55)
    badge(c, 'x', 280, 330, 190, wn, mix(wn, (0, 0, 0), .35), 36, clamp(k1, 0, 1.1)); badge(c, 'circle-check', 800, 330, 190, a, a2, 40, clamp(k2, 0, 1.1))
    fit_wrap(c, _cl(x, 0), 280, 580, 50, 400, WH, eo(seg(t, .5, 1.0)), 'black'); fit_wrap(c, _cl(x, 1) if len(x['clauses']) > 1 else '', 800, 580, 50, 400, WH, eo(seg(t, .8, 1.3)), 'black')
    for i, (w, col) in enumerate(((.35, wn), (.9, a))):
        for j in range(2):
            ww = int(380 * (w if j == 0 else w * .7) * eo(seg(t, .9 + j * .2, 2.0))); xx = 90 if i == 0 else 610
            if ww > 6: pill(c, xx, 700 + j * 70, ww, 26, col, mix(col, WH, .2), .9, 0)
    fx.disc(c, 540, 540, 120, C('panel'), mix(C('panel'), WH, .15), glow=0); blit(c, sprite("VS", 46, WH, 0, 'black'), 540, 540, _p(t, 2))

def listing(c, t, d, x):
    a, a2 = C('accent'), C('accent2'); n = max(2, min(4, len(x['clauses'])))
    for i in range(n):
        y0 = 30 + i * 265; k = _p(t, i, .3, .6); off = int((1 - k) * 760)
        if k <= 0: continue
        fx.glass(c, 70 - off, y0, 940, 220, 44, accent=a if i % 2 == 0 else a2, alpha=.5)
        badge(c, _ic(x, i), 890 - off, y0 + 110, 130, a if i % 2 == 0 else a2, a2 if i % 2 == 0 else a, 30)
        fit_wrap(c, _cl(x, i), 470 - off, y0 + 110, 54, 600, WH, 1, 'black', 40)
        ck = _s(t, i, .3, .6, .75)
        if ck > 0: icon(c, 'circle-check', 160 - off, y0 + 110, 76 * clamp(ck, 0, 1.1), a, min(1, ck), 2.2)

def flow(c, t, d, x):
    a, a2 = C('accent'), C('accent2'); labels = x.get('nodes') or []; n = len(labels) if labels else max(3, min(4, len(x['icons'])))
    n = max(2, min(5, n)); pts = [(330 if i % 2 == 0 else 750, int(150 + i * (830 / (n - 1)))) for i in range(n)]; r = 105 if n <= 3 else (88 if n == 4 else 76)
    icons = [ (__import__('motion_engine.planner', fromlist=['x']).icons_for(labels[i], [x['icons'][i % len(x['icons'])]])[0] if labels else _ic(x, i)) for i in range(n) ]
    for i in range(n - 1):
        k = eo(seg(t, .4 + i * .45, .95 + i * .45)); p0, p1 = pts[i], pts[i + 1]; L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); m = int(L / 26 * k)
        for j in range(m): u = j / max(1, L / 26); cv2.circle(c, (int(p0[0] + (p1[0] - p0[0]) * u), int(p0[1] + (p1[1] - p0[1]) * u)), 5, mix(a2, a, u), -1, AA)
        if k >= 1:
            u = (t * .7 * C('motion') + i * .3) % 1; px, py = int(p0[0] + (p1[0] - p0[0]) * u), int(p0[1] + (p1[1] - p0[1]) * u); fx.disc(c, px, py, 26, a, a2, glow=26)
    for i, p in enumerate(pts):
        k = _s(t, i, .45, .8, .2)
        if k > 0:
            fx.glass(c, p[0] - r, p[1] - r, 2 * r, 2 * r, r, accent=a if i % 2 == 0 else a2, alpha=.45); icon(c, icons[i], p[0], p[1], r * .95 * clamp(k, 0, 1.1), a if i % 2 == 0 else WH, 1, 2.0)
            if labels:
                lx = p[0] + (r + 190 if p[0] < 540 else -(r + 190)); kk = eo(seg(t, .6 + i * .45, 1.1 + i * .45))
                if kk > 0: fx.glass(c, lx - 180, p[1] - 38 + int((1 - kk) * 20), 360, 76, 38, accent=a2, alpha=.5, shade=False, blur=12); fit_label(c, labels[i], lx, p[1] + int((1 - kk) * 20), 38, 330, WH, kk, 'black')

def chart(c, t, d, x):
    a, a2 = C('accent'), C('accent2'); k = _p(t, 0, dur=.6); fx.glass(c, 60, 100 + int((1 - k) * 80), 960, 840, 50, accent=a2, alpha=.5)
    data = x.get('bars') or []; labeled = bool(data); vals = [v for _, v in data] if data else [.35, .52, .44, .7, .62, .9, 1.0]; mx = max(vals) or 1
    nb = len(vals); gap = 960 // (nb + 1); bw = min(96, int(gap * .62)); base = 840 if labeled else 860; H0 = 520 if labeled else 560
    for i, v in enumerate(vals):
        h = H0 * (v / mx) * _p(t, i, .1, .85, .3) * (1 + .02 * math.sin(t * 2 + i)); xx = 60 + gap * (i + 1) - bw // 2
        if h > 2: fx.gradient_rr(c, xx, int(base - h), bw, int(h), 24, a2, a, 90, 1, 0)
        if labeled and h > 20:
            val = v * _p(t, i, .1, .85, .3); txt = f"{val:,.0f}" if float(v).is_integer() else f"{val:,.1f}"; blit(c, sprite(txt, 38, WH, 0, 'black'), xx + bw / 2, base - h - 34)
            fit_label(c, data[i][0], xx + bw / 2, base + 46, 30, gap - 6, mix(C('panel'), WH, .8), 1, 'bold')
    cv2.line(c, (100, base + 6), (980, base + 6), mix(C('panel'), WH, .3), 3, AA)
    if not labeled:
        pts = [(int(60 + gap * (i + 1)), int(base - H0 * (v / mx) - 60)) for i, v in enumerate(vals)]; up = eo(seg(t, .9, 2.2)); m = 1 + up * (len(pts) - 1); mi = int(m)
        for i in range(min(mi, len(pts) - 1)): cv2.line(c, pts[i], pts[i + 1], WH, 6, AA)
        if mi < len(pts) - 1:
            f = m - mi; p0, p1 = pts[mi], pts[mi + 1]; cv2.line(c, p0, (int(p0[0] + (p1[0] - p0[0]) * f), int(p0[1] + (p1[1] - p0[1]) * f)), WH, 6, AA)
        for p in pts[:min(len(pts), mi + 1)]: fx.disc(c, p[0], p[1], 26, WH, None)
        chip = _s(t, 0, base=1.2, dur=.8)
        if chip > 0: fx.glass(c, 640, 120, 330, 110, 55, accent=a, alpha=.5); icon(c, 'trending-up', 710, 175, 60 * clamp(chip, 0, 1.1), a, 1, 2.3); pill(c, 770, 163, int(150 * eo(seg(t, 1.4, 2.0))), 22, a, a2)

def quote(c, t, d, x):
    a, a2 = C('accent'), C('accent2'); k = _p(t, 0, dur=.7); fx.glass(c, 60, 140 + int((1 - k) * 60), 960, 760, 56, accent=a, alpha=.5)
    badge(c, _ic(x, 0), 540, 150, 170, a, a2, 44, clamp(_s(t, 0, base=.1), 0, 1.1))
    textfx.text_block(c, x['text'], 540, 540, 70, 800, t, start=.5, hi_words=x.get('hl', []), weight='bold')
    pill(c, 120, 300, 10, int(420 * eo(seg(t, .6, 1.6))), a, a2, 1, 20)

def offer(c, t, d, x):
    a, a2 = C('accent'), C('accent2'); n = x.get('num') or 0; k = _s(t, 0, dur=1.0, base=0); cx, cy = 540, 430
    fx.disc(c, cx, cy, int(520 * clamp(k, 0, 1.08)), a, a2, glow=90)
    for i in range(24):
        ang = math.radians(i * 15 + t * 30); r1, r2 = 300, 330
        cv2.line(c, (int(cx + r1 * math.cos(ang)), int(cy + r1 * math.sin(ang))), (int(cx + r2 * math.cos(ang)), int(cy + r2 * math.sin(ang))), mix(C('bg'), a, .8), 5, AA)
    txt = f"{n * eo(seg(t, .3, 1.4)):,.0f}"; blit(c, sprite(txt, 240, (5, 10, 20), 0, 'black'), cx - 30, cy - 10, _p(t, 0, dur=.3))
    icon(c, 'percent', cx + 140, cy + 70, 110, (5, 10, 20), _p(t, 1), 3.0)
    fx.glass(c, 120, 800, 840, 160, 80, accent=a, alpha=.5); icon(c, _ic(x, 1), 840, 880, 80, a, _p(t, 2)); fit_wrap(c, _cl(x, 0), 460, 880, 54, 600, WH, _p(t, 2), 'black', 40)

def cta(c, t, d, x):
    a, a2 = C('accent'), C('accent2'); k = _s(t, 0, dur=.9, base=.05); pulse = 1 + .035 * math.sin(t * 4)
    for i in range(3):
        r = ((t * .55 + i / 3) % 1); fx.ring(c, 540, 400, int(300 + r * 520), 5, a, (1 - r) * .55 * clamp(k, 0, 1))
    w, h = int(780 * pulse * clamp(k, 0, 1.08)), int(210 * pulse * clamp(k, 0, 1.08))
    if w > 40: pill(c, 540 - w // 2, 400 - h // 2, w, h, a, a2, 1, 70); label = x.get('cta_text') or _cl(x, 0) or x['text']; fit_label(c, label, 540, 392, 70, 600, (6, 12, 24), clamp(k, 0, 1), 'black')
    icon(c, 'arrow-right', 540 - 280 * 0, 400 + 90 + 40 * 0, 0, WH, 0)
    bounce = math.sin(t * 5) * 10; icon(c, 'arrow-right', 540, 640 + bounce, 90, a, _p(t, 3, .2, .5, .8), 2.6)
    if x.get('brand'):
        kb = _p(t, 4, .2, .6, .9); fit_label(c, x['brand'], 540, 800, 84, 900, WH, kb, 'black'); pill(c, 540 - int(240 * kb), 868, int(480 * kb), 8, a, a2, 1, 20)
    rng = np.random.default_rng(int(x['seed'] * 100) + 1)
    for i in range(26):
        sx, ph, sp, sz = rng.random() * 1080, rng.random(), .25 + rng.random() * .4, 6 + rng.random() * 9; yy = ((t * sp + ph) % 1) * (SH + 40) - 20; xx = sx + math.sin(t * 2 + i) * 20
        col = mix(a, a2, (i % 4) / 3); ang = t * 3 + i; P = np.array([[xx + sz * math.cos(ang + q * math.pi / 2), yy + sz * math.sin(ang + q * math.pi / 2)] for q in range(4)], np.int32); cv2.fillConvexPoly(c, P, col, AA)

REGISTRY = dict(hook=hook, hero_icon=hook, grid=grid, steps=steps, stat=stat, compare=compare, list=listing, flow=flow, chart=chart,
                data_bars=chart, quote=quote, offer=offer, cta=cta)
