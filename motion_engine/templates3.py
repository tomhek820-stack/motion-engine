"""Scene templates v3: media (screenshots / screen recordings in device frames) and animated terminal."""
import math, numpy as np, cv2
from .core import *
from . import fx, media as M
from .templates2 import _p, _s, _ic, _cl, icon, badge, pill

def media_scene(c, t, d, x):
    a, a2 = C('accent'), C('accent2'); src = M.get(x['media'], t); mh, mw = src.shape[:2]
    kind = x.get('frame') or ('phone' if mh / mw > 1.3 else 'laptop')
    w, h, cx, cy = {'phone': (440, 900, 540, 540), 'laptop': (900, 560, 540, 440), 'glass': (900, 700, 540, 480)}.get(kind, (900, 640, 540, 480))
    k = spring(seg(t, 0, .9)); off = int((1 - clamp(k, 0, 1.05)) * 900); bob = math.sin(t * 1.3) * 6
    zx, zy, zs = x.get('zoom') or (.5, .5, 1.0); u = ease(seg(t, .7, max(1.5, d - .5))); cam = (.5 + (zx - .5) * u, .5 + (zy - .5) * u, 1.0 + (zs - 1.0) * u)
    co = x.get('callout') if t > d * .3 else None
    if k <= 0.01: return
    M.device(c, kind, cx, cy + off + bob, w, h, src, cam, t, a, a2, co, t)
    cap = x.get('caption')
    if cap:
        kc = _p(t, 0, base=.9, dur=.5); yy = int(cy + h / 2 + (86 if kind == 'phone' else 140))
        if kc > 0:
            sp = sprite(cap, 40, WH, 0, 'bold'); bw, bh = min(960, sp.shape[1] + 80), 84; fx.glass(c, 540 - bw // 2, yy - bh // 2 + int((1 - kc) * 30), bw, bh, 42, accent=a, alpha=.5, blur=14); fit_label(c, cap, 540, yy + int((1 - kc) * 30), 40, 900, WH, kc, 'bold')

def _tok_color(tok, first):
    if first: return C('accent')
    if tok.startswith('-'): return (255, 206, 90)
    if tok[:1] in '\'"' or '/' in tok or '.' in tok: return mix(C('accent2'), WH, .55)
    return WH

def terminal(c, t, d, x):
    a, a2 = C('accent'), C('accent2'); items = x.get('term') or [('cmd', x.get('text', ''))]
    size = 34; cw = max(1, sprite('M' * 10, size, WH, 0, 'mono').shape[1] - 8) / 10.0; lh = 52; maxc0 = int((960 - 90) / cw)
    total = sum(max(1, -(-(len(tx) + (2 if kd == 'cmd' else 0)) // maxc0)) if kd == 'cmd' else sum(max(1, -(-len(r) // maxc0)) for r in tx.split('\\n')) for kd, tx in items)
    Hd = int(clamp(210 + lh * total, 560, 940)); X0, Wd = 60, 960; Y0 = max(60, (SH - Hd) // 2 - 60)
    k = _p(t, 0, dur=.6); fx.glass(c, X0, Y0 + int((1 - k) * 60), Wd, Hd, 36, tint=mix(C('panel'), (0, 0, 0), .5), accent=a2, alpha=.8)
    for i, col in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))): cv2.circle(c, (X0 + 46 + i * 36, Y0 + 44 + int((1 - k) * 60)), 10, col, -1, AA)
    fit_label(c, 'termux', X0 + Wd // 2, Y0 + 44 + int((1 - k) * 60), 32, 300, mix(C('panel'), WH, .6), k, 'bold')
    maxc = int((Wd - 90) / cw); lines = []; tt = .6; cps = 26.0; cursor = None
    for kind, text in items:
        if kind == 'cmd':
            n = len(text); typed = int(clamp((t - tt) * cps, 0, n)) if t >= tt else -1
            if typed >= 0:
                full = '$ ' + text[:typed]; rows = [full[i:i + maxc] for i in range(0, max(1, len(full)), maxc)]
                for ri, rw in enumerate(rows): lines.append(('cmd', rw, ri == 0, text[:typed] if ri == 0 else ''))
                cursor = (len(lines) - 1, len(rows[-1]))
            tt += n / cps + .45
        else:
            if t >= tt:
                for rw in text.split('\\n'):
                    for i in range(0, max(1, len(rw)), maxc): lines.append(('out', rw[i:i + maxc], False, ''))
                cursor = (len(lines) - 1, len(lines[-1][1])) if False else cursor
            tt += .35
    vis = int((Hd - 150) / lh); lines = lines[-vis:]; y = Y0 + 120 + int((1 - k) * 60)
    for li, (kind, text, first, _) in enumerate(lines):
        xx = X0 + 46
        if kind == 'cmd':
            pos = 0; toks = text.split(' ')
            for ti, tk in enumerate(toks):
                if not tk and ti: pos += 1; continue
                col = a if (first and ti == 0) else _tok_color(tk, first and ti == 1)
                if tk:
                    spr = sprite(tk, size, col, 0, 'mono'); blit(c, spr, xx + pos * cw + (spr.shape[1] - 8) / 2, y + li * lh)
                pos += len(tk) + 1
        else:
            col = (92, 224, 140) if text.strip().startswith(('✓', 'OK', 'Done', 'تم')) else (170, 182, 198)
            spr = sprite(text, size, col, 0, 'mono' if not is_ar(text) else 'bold'); blit(c, spr, xx + (spr.shape[1] - 8) / 2, y + li * lh)
    if cursor and int(t * 2.4) % 2 == 0 and lines:
        ci = min(len(lines) - 1, len(lines) - 1) if cursor[0] >= len(lines) else cursor[0] - (cursor[0] + 1 - len(lines)) if cursor[0] + 1 > len(lines) else cursor[0]
        cxp = X0 + 46 + cursor[1] * cw; cyp = y + (len(lines) - 1) * lh
        fx.fill_rr(c, int(cxp), int(cyp - 20), 16, 40, 3, a, 1.0)

REGISTRY = dict(media=media_scene, terminal=terminal)
