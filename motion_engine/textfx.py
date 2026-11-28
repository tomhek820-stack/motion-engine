"""Animated typography: word-by-word reveal with slide/scale/blur-in, soft shadow, highlighted keywords."""
import numpy as np, cv2
from .core import *
from .core import is_ar

_shadow = {}
def _shadow_sprite(spr):
    k = id(spr)
    if k not in _shadow:
        if len(_shadow) > 2000: _shadow.clear()
        a = spr[..., 3].astype(np.float32); pad = 14; big = np.zeros((a.shape[0] + 2 * pad, a.shape[1] + 2 * pad), np.float32); big[pad:-pad, pad:-pad] = a
        big = cv2.GaussianBlur(big, (0, 0), 6); out = np.zeros(big.shape + (4,), np.uint8); out[..., 3] = np.clip(big * .75, 0, 255).astype(np.uint8)
        _shadow[k] = (out, spr)      # keep spr referenced so id stays valid
    return _shadow[k][0]

def layout(words, size, maxw, weight='black', gap=None, rtl=None):
    """Return lines: list of [(index, x_center_offset, width)], line widths. Positions relative to block centre."""
    gap = gap if gap is not None else int(size * .28); rtl = is_ar(' '.join(words)) if rtl is None else rtl
    spr = [sprite(w, size, WH, 0, weight) for w in words]; lines, cur, cw = [], [], 0
    for i, s in enumerate(spr):
        wd = s.shape[1] - 8
        if cur and cw + gap + wd > maxw: lines.append((cur, cw)); cur, cw = [], 0
        cur.append((i, wd)); cw += wd + (gap if len(cur) > 1 else 0)
    if cur: lines.append((cur, cw))
    out = []
    for li, (items, cw) in enumerate(lines):
        x = cw / 2 if rtl else -cw / 2; row = []
        for i, wd in items:
            if rtl: row.append((i, x - wd / 2, wd)); x -= wd + gap
            else: row.append((i, x + wd / 2, wd)); x += wd + gap
        out.append(row)
    return out

def text_block(c, text, cx, cy, size, maxw, t, start=0.0, step=0.09, color=WH, hi=None, hi_words=(), weight='black', shadow=True, line_h=1.35):
    """Draws the block; returns its height. `hi_words`: words (normalised) drawn in `hi` colour."""
    words = text.split()
    if not words: return 0
    lines = layout(words, size, maxw, weight); lh = int(size * line_h); total = lh * len(lines); y0 = cy - total / 2 + lh / 2; hi = hi or C('accent')
    hw = {w.strip('،,.:؟?!') for w in hi_words}
    for li, row in enumerate(lines):
        for i, x, wd in row:
            p = eo(seg(t, start + (li * 3 + (row.index((i, x, wd)))) * step, start + (li * 3 + row.index((i, x, wd))) * step + .5))
            if p <= 0: continue
            col = hi if words[i].strip('،,.:؟?!') in hw else color
            spr = sprite(words[i], size, col, 0, weight); yy = y0 + li * lh + (1 - p) * size * .45
            if p < 1:
                k = 1.0 - (1 - p) * .12; h, w = spr.shape[:2]; spr = cv2.resize(spr, (max(2, int(w * k)), max(2, int(h * k))), interpolation=cv2.INTER_AREA)
            if shadow:
                sh = _shadow_sprite(sprite(words[i], size, col, 0, weight)); blit(c, sh, cx + x + 3, yy + 8, p * .8)
            blit(c, spr, cx + x, yy, p)
    return total
