"""Minimal SVG (Lucide-style, 24x24, stroke icons) parser + anti-aliased rasteriser. No external dependencies.
Supports path (M L H V C S Q T A Z, abs+rel), circle, ellipse, rect(rx), line, polyline, polygon."""
import re, math, os, glob
import numpy as np, cv2
from .core import AA
from . import builtin_icons

_NUM = re.compile(r'[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?')
_TOK = re.compile(r'([MmLlHhVvCcSsQqTtAaZz])|([-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?)')

def _arc(p0, rx, ry, phi, fa, fs, p1, n=18):
    x1, y1 = p0; x2, y2 = p1
    if rx == 0 or ry == 0 or p0 == p1: return [p1]
    rx, ry = abs(rx), abs(ry); ph = math.radians(phi); c, s = math.cos(ph), math.sin(ph)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2; x1p, y1p = c * dx + s * dy, -s * dx + c * dy
    lam = (x1p ** 2) / rx ** 2 + (y1p ** 2) / ry ** 2
    if lam > 1: rx *= math.sqrt(lam); ry *= math.sqrt(lam)
    num = rx ** 2 * ry ** 2 - rx ** 2 * y1p ** 2 - ry ** 2 * x1p ** 2; den = rx ** 2 * y1p ** 2 + ry ** 2 * x1p ** 2
    co = math.sqrt(max(0, num / den)) * (-1 if fa == fs else 1) if den else 0
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx
    cx, cy = c * cxp - s * cyp + (x1 + x2) / 2, s * cxp + c * cyp + (y1 + y2) / 2
    ang = lambda ux, uy, vx, vy: math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
    t1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry); dt = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not fs and dt > 0: dt -= 2 * math.pi
    elif fs and dt < 0: dt += 2 * math.pi
    pts = []
    for i in range(1, n + 1):
        a = t1 + dt * i / n; xx, yy = rx * math.cos(a), ry * math.sin(a); pts.append((c * xx - s * yy + cx, s * xx + c * yy + cy))
    pts[-1] = p1; return pts

def _bez(p0, c1, c2, p1, n=14):
    out = []
    for i in range(1, n + 1):
        t = i / n; u = 1 - t
        out.append((u**3 * p0[0] + 3*u*u*t * c1[0] + 3*u*t*t * c2[0] + t**3 * p1[0], u**3 * p0[1] + 3*u*u*t * c1[1] + 3*u*t*t * c2[1] + t**3 * p1[1]))
    return out

def path_polylines(d):
    toks = [(m.group(1), m.group(2)) for m in _TOK.finditer(d)]; i = 0; subs = []; cur = []; pos = (0.0, 0.0); start = pos; cmd = None; lastc = None; lastq = None
    def num():
        nonlocal i
        v = float(toks[i][1]); i += 1; return v
    def flag():   # SVG arc flags are single characters ('0'/'1') and may be glued to following digits, e.g. "0 011 1" or "01.5.5"
        nonlocal i
        t = toks[i][1]; f = int(t[0])
        if len(t) > 1: toks[i] = (None, t[1:])
        else: i += 1
        return f
    while i < len(toks):
        if toks[i][0]: cmd = toks[i][0]; i += 1
        if cmd in 'Zz':
            if cur: cur.append(start); subs.append((cur, True)); cur = []
            pos = start; lastc = lastq = None; continue
        rel = cmd.islower(); C_ = cmd.upper(); ox, oy = pos if rel else (0.0, 0.0)
        if C_ == 'M':
            x, y = num() + ox, num() + oy
            if cur: subs.append((cur, False))
            cur = [(x, y)]; pos = start = (x, y); cmd = 'l' if rel else 'L'; lastc = lastq = None
        elif C_ == 'L': x, y = num() + ox, num() + oy; cur.append((x, y)); pos = (x, y); lastc = lastq = None
        elif C_ == 'H': x = num() + (pos[0] if rel else 0); cur.append((x, pos[1])); pos = (x, pos[1]); lastc = lastq = None
        elif C_ == 'V': y = num() + (pos[1] if rel else 0); cur.append((pos[0], y)); pos = (pos[0], y); lastc = lastq = None
        elif C_ == 'C':
            c1 = (num() + ox, num() + oy); c2 = (num() + ox, num() + oy); p = (num() + ox, num() + oy)
            cur += _bez(pos, c1, c2, p); pos = p; lastc = c2; lastq = None
        elif C_ == 'S':
            c1 = (2 * pos[0] - lastc[0], 2 * pos[1] - lastc[1]) if lastc else pos; c2 = (num() + ox, num() + oy); p = (num() + ox, num() + oy)
            cur += _bez(pos, c1, c2, p); pos = p; lastc = c2; lastq = None
        elif C_ in 'QT':
            if C_ == 'Q': q = (num() + ox, num() + oy)
            else: q = (2 * pos[0] - lastq[0], 2 * pos[1] - lastq[1]) if lastq else pos
            p = (num() + ox, num() + oy)
            c1 = (pos[0] + 2 / 3 * (q[0] - pos[0]), pos[1] + 2 / 3 * (q[1] - pos[1])); c2 = (p[0] + 2 / 3 * (q[0] - p[0]), p[1] + 2 / 3 * (q[1] - p[1]))
            cur += _bez(pos, c1, c2, p); pos = p; lastq = q; lastc = None
        elif C_ == 'A':
            rx, ry, ph = num(), num(), num(); fa = flag(); fs = flag(); p = (num() + ox, num() + oy)
            cur += _arc(pos, rx, ry, ph, fa, fs, p); pos = p; lastc = lastq = None
        else: i += 1
    if cur: subs.append((cur, False))
    return subs

def parse(svg):
    shapes = []; g = lambda tag, a: (lambda m: float(m.group(1)) if m else 0.0)(re.search(r'\b' + a + r'="([-\d.]+)"', tag))
    for m in re.finditer(r'<(path|circle|ellipse|rect|line|polyline|polygon)\b([^>]*)/?>', svg):
        k, a = m.group(1), m.group(2); fill = re.search(r'\bfill="([^"]+)"', a); filled = bool(fill and fill.group(1) != 'none')
        if k == 'path':
            d = re.search(r'\bd="([^"]+)"', a); shapes += [(p, c or filled, filled) for p, c in path_polylines(d.group(1))] if d else []
        elif k == 'circle': cx, cy, r = g(a, 'cx'), g(a, 'cy'), g(a, 'r'); shapes.append(([(cx + r * math.cos(t / 24 * 2 * math.pi), cy + r * math.sin(t / 24 * 2 * math.pi)) for t in range(25)], True, filled))
        elif k == 'ellipse': cx, cy, rx, ry = g(a, 'cx'), g(a, 'cy'), g(a, 'rx'), g(a, 'ry'); shapes.append(([(cx + rx * math.cos(t / 24 * 2 * math.pi), cy + ry * math.sin(t / 24 * 2 * math.pi)) for t in range(25)], True, filled))
        elif k == 'rect':
            x, y, w, h, rx = g(a, 'x'), g(a, 'y'), g(a, 'width'), g(a, 'height'), g(a, 'rx'); rx = min(rx, w / 2, h / 2)
            if rx > 0:
                d = f"M{x+rx} {y}H{x+w-rx}A{rx} {rx} 0 0 1 {x+w} {y+rx}V{y+h-rx}A{rx} {rx} 0 0 1 {x+w-rx} {y+h}H{x+rx}A{rx} {rx} 0 0 1 {x} {y+h-rx}V{y+rx}A{rx} {rx} 0 0 1 {x+rx} {y}Z"
                shapes += [(p, True, filled) for p, _ in path_polylines(d)]
            else: shapes.append(([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], True, filled))
        elif k == 'line': shapes.append(([(g(a, 'x1'), g(a, 'y1')), (g(a, 'x2'), g(a, 'y2'))], False, False))
        else:
            pts = re.search(r'\bpoints="([^"]+)"', a); n = [float(v) for v in _NUM.findall(pts.group(1))] if pts else []
            P = list(zip(n[0::2], n[1::2])); shapes.append((P + ([P[0]] if k == 'polygon' and P else []), k == 'polygon', filled))
    return shapes

_icons = {}; _dirs = []
def add_dir(path):
    if path and os.path.isdir(path) and path not in _dirs: _dirs.append(path); _icons.clear()
def available(name):
    return name in builtin_icons.ICONS or any(os.path.exists(os.path.join(d, name + '.svg')) for d in _dirs)
def _load(name):
    for d in _dirs:
        p = os.path.join(d, name + '.svg')
        if os.path.exists(p): return open(p, encoding='utf-8').read()
    return builtin_icons.ICONS.get(name)
_warned = set()
def get(name):
    if name not in _icons:
        try: _icons[name] = parse(_load(name) or builtin_icons.ICONS['star'])
        except Exception as e:      # never let one exotic icon crash a render
            if name not in _warned: _warned.add(name); print(f"WARNING: icon '{name}' could not be parsed ({e}); using fallback")
            _icons[name] = parse(builtin_icons.ICONS['star'])
    return _icons[name]

_spr = {}
def sprite(name, size, color=(255, 255, 255), stroke=2.0):
    """RGBA uint8 sprite (size x size) of icon, anti-aliased via 3x supersampling."""
    size = int(size); key = (name, size, tuple(color), round(stroke, 2))
    if key in _spr: return _spr[key]
    if len(_spr) > 600: _spr.clear()
    ss = 3; S = size * ss; sc = S / 24.0; pad = 0; m = np.zeros((S, S), np.uint8); th = max(1, int(round(stroke * sc)))
    for pts, closed, filled in get(name):
        if len(pts) < 2: continue
        P = np.array([(x * sc, y * sc) for x, y in pts], np.float32).round().astype(np.int32)
        if filled: cv2.fillPoly(m, [P], 255, AA)
        cv2.polylines(m, [P], False, 255, th, AA)
        r = max(1, th // 2)
        for q in (P[0], P[-1]) if not closed else P[::max(1, len(P) // 40)]: cv2.circle(m, (int(q[0]), int(q[1])), r, 255, -1, AA)
    m = cv2.resize(m, (size, size), interpolation=cv2.INTER_AREA)
    a = np.zeros((size, size, 4), np.uint8); a[..., :3] = color; a[..., 3] = m; _spr[key] = a; return a
