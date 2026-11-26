"""Deterministic frame renderer: frame_at(n) is a pure function of the storyboard."""
import math, random, subprocess, multiprocessing as mp, bisect
import numpy as np, cv2
from . import core as K
from .core import *
from .templates import REGISTRY

_E = {}
def setup(sb, scale=1.0):
    th = dict(sb['meta']['theme']); K.set_theme(th)
    E = _E; E['sb'] = sb; E['scale'] = scale; E['fps'] = sb['meta']['fps']; E['dur'] = sb['meta']['duration']
    E['nf'] = int(math.ceil(E['dur'] * E['fps'])); E['bg'] = make_bg()
    rng = random.Random(7); E['part'] = [(rng.random() * W, rng.random() * H, rng.random() * .6 + .2, rng.random() * 3 + 1) for _ in range(int(C('particles')))]
    E['starts'] = [s['start'] for s in sb['scenes']]
    sents = sb['sentences']; E['lay'] = []
    for s in sents:
        words = s['words']; sp = [(sprite(w['w'], 56, WH, 3), sprite(w['w'], 56, C('accent'), 3), sprite(w['w'], 56, (150, 160, 175), 3)) for w in words]
        rtl = any(is_ar(w['w']) for w in words); lines, cur, cw = [], [], 0
        for i, q in enumerate(sp):
            wd = q[0].shape[1] - 6
            if cur and cw + wd + 18 > 880: lines.append((cur, cw)); cur, cw = [], 0
            cur.append(i); cw += wd + (18 if len(cur) > 1 else 0)
        if cur: lines.append((cur, cw))
        pos = {}; nl = len(lines)
        for li, (idx, cw) in enumerate(lines):
            y = 1495 + (li - (nl - 1) / 2) * 84; x = 540 + cw / 2 if rtl else 540 - cw / 2
            for i in idx:
                wd = sp[i][0].shape[1] - 6
                if rtl: pos[i] = (x - wd / 2, y); x -= wd + 18
                else: pos[i] = (x + wd / 2, y); x += wd + 18
        E['lay'].append((words, sp, pos))
    E['tagfont'] = 40

def _sub(f, T):
    for s, (words, sp, pos) in zip(_E['sb']['sentences'], _E['lay']):
        st, en = words[0]['s'], words[-1]['e']
        if st - .05 <= T <= en + .3:
            fade = clamp((T - (st - .05)) / .15) * clamp(((en + .3) - T) / .2); ys = [pos[i][1] for i in pos]
            y0, y1 = int(min(ys) - 62), int(max(ys) + 62); roi = f[y0:y1, 60:1020]; blk = np.zeros_like(roi)
            f[y0:y1, 60:1020] = cv2.addWeighted(roi, 1 - .5 * fade, blk, .5 * fade, 0)
            for i, w in enumerate(words):
                x, y = pos[i]; spr = sp[i][0] if T >= w['e'] else (sp[i][1] if T >= w['s'] else sp[i][2]); blit(f, spr, x, y, fade)
            return

def _canvas(i, T):
    sc = _E['sb']['scenes'][i]; c = _E['bg'][SY:SY + SH].copy()
    x = dict(sc); x['brand'] = _E['sb']['meta'].get('brand', '')
    REGISTRY[sc['template']](c, max(0.0, T - sc['start']), sc['end'] - sc['start'], x); glowfx(c); return c

def _xf(img, s=1.0, tx=0, ty=0, rot=0.0):
    M = cv2.getRotationMatrix2D((540, SH / 2), rot, s); M[0, 2] += tx; M[1, 2] += ty
    return cv2.warpAffine(img, M, (W, SH), flags=cv2.INTER_LINEAR, borderValue=C('bg'))

def frame_at(n):
    E = _E; T = n / E['fps']; f = E['bg'].copy(); sb = E['sb']; sc_list = sb['scenes']
    mot = C('motion')
    for (px, py, sp_, r) in E['part']:
        y = (py - T * 40 * sp_ * mot) % H; x = px + math.sin(T * .6 + px) * 10; cv2.circle(f, (int(x), int(y)), int(r), mix(C('bg'), C('accent2'), .28), -1, AA)
    i = max(0, bisect.bisect_right(E['starts'], T) - 1); sc = sc_list[i]; a0, b0 = sc['start'], sc['end']
    p = clamp((T - a0) / max(.01, b0 - a0)); cam = sc.get('camera', 'in')
    z = {'in': 1 + .07 * p, 'out': 1.07 - .07 * p, 'drift': 1.03 + .04 * p, 'tilt': 1.04}[cam]
    tx = {'drift': -30 * p}.get(cam, 0); rot = {'tilt': -1.2 + 2.4 * p}.get(cam, 0)
    img = _xf(_canvas(i, T), z, tx, 0, rot)
    tr = seg(T, a0, a0 + .45) if i > 0 else 1.0
    if tr < 1:
        old = _canvas(i - 1, sc_list[i - 1]['end'] - .01); k = ease(tr); kind = sc.get('transition', 'slide')
        if kind == 'push': old = _xf(old, 1, -int(k * 380)); img = _xf(img, 1, int((1 - k) * W))
        elif kind == 'zoom': old = _xf(old, 1 + .25 * k); img = _xf(img, .85 + .15 * k)
        else: old = _xf(old, 1, 0, -int(k * 80))
        img = cv2.addWeighted(img, k, old, 1 - k, 0) if kind != 'push' else np.where((np.arange(W)[None, :, None] >= (1 - k) * W), img, old).astype(np.uint8) if False else cv2.addWeighted(img, k, old, 1 - k, 0)
    f[SY:SY + SH] = img
    ta = ease(seg(T, a0, a0 + .35)); brand = sb['meta'].get('brand', '')
    if brand: blit(f, sprite(brand, 44, WH, 0), 540, 92, .95); cv2.line(f, (440, 128), (640, 128), C('accent2'), 3, AA)
    tag = sc.get('tag', '')
    if tag:
        sp = sprite(tag, 40, C('accent'), 0); h, w = sp.shape[:2]; box = (540 - w // 2 - 34, 150, 540 + w // 2 + 34, 150 + h + 22)
        alpha_do(f, lambda o: rr(o, *box, 34, C('panel')), .9 * ta); rr(f, *box, 34, dim(C('accent'), ta), 2); blit(f, sp, 540, 150 + (h + 22) // 2, ta)
    _sub(f, T)
    cv2.line(f, (60, 1700), (1020, 1700), mix(C('bg'), C('accent2'), .25), 6, AA); cv2.line(f, (60, 1700), (60 + int(960 * T / E['dur']), 1700), C('accent'), 6, AA)
    if T > E['dur'] - .4:
        k = clamp((T - (E['dur'] - .4)) / .4); f = (f * (1 - k * .85) + np.array(C('bg')) * (k * .85)).astype(np.uint8)
    if E['scale'] != 1.0: f = cv2.resize(f, (int(W * E['scale']) // 2 * 2, int(H * E['scale']) // 2 * 2), interpolation=cv2.INTER_AREA)
    return f

def _work(n): return frame_at(n).tobytes()

def render(sb, audio, out, scale=1.0, jobs=1, frames=None, crf=18, preset='medium'):
    setup(sb, scale); E = _E; fps = E['fps']
    if frames:   # test stills
        for t in frames:
            f = frame_at(int(t * fps)); cv2.imwrite(f"{out}_t{t:06.2f}.png", cv2.cvtColor(f, cv2.COLOR_RGB2BGR))
        return
    w, h = int(W * scale) // 2 * 2, int(H * scale) // 2 * 2
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-i', audio,
           '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', preset, '-crf', str(crf), '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
           '-r', str(fps), '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f"{E['nf'] / fps:.4f}", out]
    pool = mp.get_context('fork').Pool(jobs) if jobs > 1 else None   # create BEFORE ffmpeg so workers don't inherit its stdin pipe
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    it = pool.imap(_work, range(E['nf']), chunksize=3) if pool else (_work(n) for n in range(E['nf']))
    for n, b in enumerate(it):
        p.stdin.write(b)
        if n % 100 == 0: print(f"frame {n}/{E['nf']}", flush=True)
    p.stdin.close(); rc = p.wait()
    if pool: pool.close(); pool.join()
    if rc: raise SystemExit(f"ffmpeg failed rc={rc}")
