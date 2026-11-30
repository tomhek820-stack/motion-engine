"""Deterministic frame renderer v2: frame_at(n) is a pure function of the storyboard (procedural background + glass UI templates)."""
import math, subprocess, multiprocessing as mp, bisect, os
import numpy as np, cv2
from . import core as K
from .core import *
from . import backgrounds, fx, svgicons, assets
from .templates import REGISTRY as LEGACY
from .templates2 import REGISTRY as T2
from .templates3 import REGISTRY as T3

REG = dict(LEGACY); REG.update(T2); REG.update(T3)
_E = {}
_WARNED = set()

def setup(sb, scale=1.0):
    th = dict(sb['meta']['theme']); th.setdefault('bg_style', 'aurora'); K.set_theme(th); assets.setup_icons()
    E = _E; E.update(sb=sb, scale=scale, fps=sb['meta']['fps'], dur=sb['meta']['duration']); E['nf'] = int(math.ceil(E['dur'] * E['fps'])); E['starts'] = [s['start'] for s in sb['scenes']]
    bk = sb['meta'].get('brand_kit') or {}; E['logo'] = None; E['handle'] = bk.get('handle')
    if bk.get('font'): K.set_font(bk['font'])
    if bk.get('logo'):
        try:
            lg = cv2.imread(bk['logo'], cv2.IMREAD_UNCHANGED); lg = cv2.cvtColor(lg, cv2.COLOR_BGRA2RGBA) if lg.shape[2] == 4 else cv2.cvtColor(np.dstack([lg, np.full(lg.shape[:2], 255, np.uint8)]), cv2.COLOR_BGRA2RGBA)
            k = 52 / lg.shape[0]; E['logo'] = cv2.resize(lg, (max(2, int(lg.shape[1] * k)), 52), interpolation=cv2.INTER_AREA)
        except Exception as e: print("WARNING: logo could not be loaded:", e)
    E['sting'] = bool(bk.get('sting', E['logo'] is not None)); E['name'] = sb['meta'].get('brand', '')
    if E['logo'] is not None:
        lg = cv2.imread(bk['logo'], cv2.IMREAD_UNCHANGED); lg = cv2.cvtColor(lg, cv2.COLOR_BGRA2RGBA) if lg.shape[2] == 4 else cv2.cvtColor(np.dstack([lg, np.full(lg.shape[:2], 255, np.uint8)]), cv2.COLOR_BGRA2RGBA)
        k = 210 / lg.shape[0]; E['logo_big'] = cv2.resize(lg, (max(2, int(lg.shape[1] * k)), 210), interpolation=cv2.INTER_AREA)
    E['lay'] = []
    for s in sb['sentences']:
        words = s['words']; sp = [(sprite(w['w'], 58, WH, 3, 'bold'), sprite(w['w'], 58, C('accent'), 3, 'black'), sprite(w['w'], 58, (170, 180, 196), 3, 'bold')) for w in words]
        rtl = any(is_ar(w['w']) for w in words); lines, cur, cw = [], [], 0
        for i, q in enumerate(sp):
            wd = q[0].shape[1] - 6
            if cur and cw + wd + 18 > 880: lines.append((cur, cw)); cur, cw = [], 0
            cur.append(i); cw += wd + (18 if len(cur) > 1 else 0)
        if cur: lines.append((cur, cw))
        pos = {}; nl = len(lines)
        for li, (idx, cw) in enumerate(lines):
            y = 1500 + (li - (nl - 1) / 2) * 86; x = 540 + cw / 2 if rtl else 540 - cw / 2
            for i in idx:
                wd = sp[i][0].shape[1] - 6
                if rtl: pos[i] = (x - wd / 2, y); x -= wd + 18
                else: pos[i] = (x + wd / 2, y); x += wd + 18
        E['lay'].append((words, sp, pos))

def _sub(f, T):
    for s, (words, sp, pos) in zip(_E['sb']['sentences'], _E['lay']):
        st, en = words[0]['s'], words[-1]['e']
        if st - .05 <= T <= en + .3:
            fade = clamp((T - (st - .05)) / .15) * clamp(((en + .3) - T) / .2); ys = [pos[i][1] for i in pos]; xs = [pos[i][0] for i in pos]
            y0, y1 = int(min(ys) - 64), int(max(ys) + 64); x0, x1 = int(max(30, min(xs) - 90)), int(min(1050, max(xs) + 90)); x0 = min(x0, 140); x1 = max(x1, 940)
            w, h = x1 - x0, y1 - y0; fx.shadow(f, x0, y0, w, h, 40, blur=30, dy=10, alpha=.45 * fade)
            fx.paste(f, (6, 10, 20), fx.rr_mask(w, h, 40), x0, y0, .66 * fade); fx.stroke_rr(f, x0, y0, w, h, 40, mix(C('panel'), WH, .25), 2, .8 * fade)
            for i, wd in enumerate(words):
                x, y = pos[i]; cur = wd['s'] <= T < wd['e']; spr = sp[i][0] if T >= wd['e'] else (sp[i][1] if cur else sp[i][2])
                if cur:
                    k = 1 + .07 * math.sin(math.pi * clamp((T - wd['s']) / max(.05, wd['e'] - wd['s']))); h2, w2 = spr.shape[:2]
                    spr = cv2.resize(spr, (int(w2 * k), int(h2 * k)), interpolation=cv2.INTER_LINEAR)
                blit(f, spr, x, y, fade)
            return

def _scene(i, T, n, bgf):
    sc = _E['sb']['scenes'][i]; full = bgf.copy(); view = full[SY:SY + SH]
    x = dict(sc); x['brand'] = _E['sb']['meta'].get('brand', ''); x.setdefault('text', ''); x.setdefault('hl', [])
    try: REG[sc['template']](view, max(0.0, T - sc['start']), sc['end'] - sc['start'], x)
    except Exception as e:      # a template bug must not destroy a multi-minute render
        k = (sc['template'], type(e).__name__)
        if k not in _WARNED: _WARNED.add(k); print(f"WARNING: template '{sc['template']}' failed at t={T:.2f}s: {type(e).__name__}: {e}", flush=True)
    glowfx(view); return full

def _xf(img, s=1.0, tx=0, ty=0, rot=0.0):
    M = cv2.getRotationMatrix2D((540, 960), rot, s); M[0, 2] += tx; M[1, 2] += ty
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def frame_at(n):
    E = _E; T = n / E['fps']; sb = E['sb']; scs = sb['scenes']; bgf = backgrounds.frame(T, n)
    i = max(0, bisect.bisect_right(E['starts'], T) - 1); sc = scs[i]; a0, b0 = sc['start'], sc['end']
    p = clamp((T - a0) / max(.01, b0 - a0)); cam = sc.get('camera', 'in')
    z = {'in': 1 + .06 * p, 'out': 1.06 - .06 * p, 'drift': 1.03 + .04 * p, 'tilt': 1.04}[cam]; tx = {'drift': -26 * p}.get(cam, 0); rot = {'tilt': -1.0 + 2.0 * p}.get(cam, 0)
    img = _xf(_scene(i, T, n, bgf), z, tx, 0, rot); tr = seg(T, a0, a0 + .5) if i > 0 else 1.0
    if tr < 1:
        old = _scene(i - 1, scs[i - 1]['end'] - .01, n, bgf); k = ease(tr); kind = sc.get('transition', 'slide')
        if kind in ('push', 'whip'):
            kb = int(70 * math.sin(math.pi * k)) | 1; old = cv2.blur(_xf(old, 1, -int(k * 420)), (kb, 1)); nw = cv2.blur(_xf(img, 1, int((1 - k) * 560)), (kb, 1)); img = cv2.addWeighted(nw, min(1, k * 1.6), old, 1 - min(1, k * 1.6), 0)
        elif kind == 'zoom': img = cv2.addWeighted(_xf(img, .86 + .14 * k), k, _xf(old, 1 + .22 * k), 1 - k, 0)
        elif kind == 'flash':
            img = cv2.addWeighted(img, k, old, 1 - k, 0); fl = math.sin(math.pi * k) * .5; img = cv2.addWeighted(img, 1 - fl, np.full_like(img, C('accent')), fl, 0)
        else: img = cv2.addWeighted(img, k, _xf(old, 1, 0, -int(k * 90)), 1 - k, 0)
    f = img
    if E['sting'] and T < 1.6 and (E['name'] or E.get('logo_big') is not None):
        a_ = 1 - ease(seg(T, .8, 1.5)); kin = clamp(spring(seg(T, 0, .7)), 0, 1.1); f = cv2.addWeighted(f, 1 - .72 * a_, np.full_like(f, C('bg')), .72 * a_, 0)
        for j in range(3): fx.ring(f, 540, 860, int((260 + 340 * ((T * .9 + j / 3) % 1)) * kin), 4, C('accent'), a_ * (1 - ((T * .9 + j / 3) % 1)) * .6)
        lb = E.get('logo_big')
        if lb is not None:
            h2, w2 = lb.shape[:2]; sp_ = cv2.resize(lb, (max(2, int(w2 * kin)), max(2, int(h2 * kin))), interpolation=cv2.INTER_AREA); blit(f, sp_, 540, 830, a_)
        if E['name']: fit_label(f, E['name'], 540, 1010, 70, 900, WH, a_ * clamp(seg(T, .25, .7), 0, 1), 'black')
    ta = ease(seg(T, a0, a0 + .4)); brand = sb['meta'].get('brand', '')
    if brand:
        bs = sprite(brand, 40, WH, 0, 'black'); lg = E['logo']; lw = lg.shape[1] + 14 if lg is not None else 40
        bw, bh = bs.shape[1] + 50 + lw, 78; bx = 540 - bw // 2
        fx.glass(f, bx, 58, bw, bh, 39, accent=C('accent'), alpha=.45, blur=14)
        if lg is not None: blit(f, lg, bx + 28 + lg.shape[1] / 2, 58 + bh // 2)
        else: fx.disc(f, bx + 40, 58 + bh // 2, 20, C('accent'), C('accent2'), glow=18)
        blit(f, bs, bx + 28 + lw + bs.shape[1] / 2, 58 + bh // 2)
    tag = sc.get('tag', '')
    if tag:
        sp = sprite(tag, 38, C('accent'), 0, 'bold'); h, w = sp.shape[:2]; bw, bh = w + 70, h + 26
        fx.paste(f, mix(C('panel'), (0, 0, 0), .25), fx.rr_mask(bw, bh, bh // 2), 540 - bw // 2, 168, .75 * ta); fx.stroke_rr(f, 540 - bw // 2, 168, bw, bh, bh // 2, C('accent'), 2, ta); blit(f, sp, 540, 168 + bh // 2, ta)
    _sub(f, T)
    if E['handle']: blit(f, sprite(E['handle'], 32, (200, 212, 228), 0, 'medium'), 540, 1790, .8)
    bw = 960; fx.paste(f, mix(C('bg'), WH, .12), fx.rr_mask(bw, 8, 4), 60, 1722, 1); w = int(bw * T / E['dur'])
    if w > 8: fx.gradient_rr(f, 60, 1722, w, 8, 4, C('accent2'), C('accent'), 0, 1, 0)
    if T > E['dur'] - .4:
        k = clamp((T - (E['dur'] - .4)) / .4); f = (f * (1 - k * .85) + np.array(C('bg')) * (k * .85)).astype(np.uint8)
    if E['scale'] != 1.0: f = cv2.resize(f, (int(W * E['scale']) // 2 * 2, int(H * E['scale']) // 2 * 2), interpolation=cv2.INTER_AREA)
    return f

def _work(n): return frame_at(n).tobytes()
def _init_worker(): cv2.setNumThreads(1)

def render(sb, audio, out, scale=1.0, jobs=1, frames=None, crf=18, preset='medium'):
    import time
    setup(sb, scale); E = _E; fps = E['fps']
    if frames:
        for t in frames: cv2.imwrite(f"{out}_t{t:06.2f}.png", cv2.cvtColor(frame_at(int(t * fps)), cv2.COLOR_RGB2BGR))
        return
    stride = 2 if scale < 1.0 else 1          # preview: render every 2nd frame (15fps), encoder duplicates to 30fps
    w, h = int(W * scale) // 2 * 2, int(H * scale) // 2 * 2
    cmd = ['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps / stride), '-i', '-', '-i', audio, '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', preset if stride == 1 else 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-r', str(fps), '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f"{E['nf'] / fps:.4f}", out]
    idx = range(0, E['nf'], stride)
    pool = mp.get_context('fork').Pool(jobs, initializer=_init_worker) if jobs > 1 else None
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE); t0 = time.time()
    it = pool.imap(_work, idx, chunksize=2) if pool else (_work(n) for n in idx)
    total = len(idx); print(f"rendering {total} frames with {max(1, jobs)} worker(s) - first progress line appears after the first frames ...", flush=True); last = 0.0
    for k, b in enumerate(it):
        p.stdin.write(b); now = time.time()
        if (k + 1 == 5 or now - last >= 15) and k:
            el = now - t0; last = now; print(f"frame {k + 1}/{total}  elapsed {el:.0f}s  ETA {el / (k + 1) * (total - k - 1):.0f}s", flush=True)
    p.stdin.close(); rc = p.wait()
    if pool: pool.close(); pool.join()
    if rc: raise SystemExit(f"ffmpeg failed rc={rc}")
