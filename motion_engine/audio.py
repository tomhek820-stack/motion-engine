"""Procedural audio: background music (numpy synth), sidechain ducking under the voice, SFX at transitions, loudness normalisation.
Everything is generated offline - no samples, no licences. The voice track is never altered except for overall gain."""
import math, os, subprocess, wave, tempfile
import numpy as np

SR = 44100
STYLE_BY_THEME = dict(tech='tech', finance='calm', health='calm', edu='calm', food='upbeat', sport='upbeat', travel='upbeat', calm='calm')
STYLES = dict(calm=dict(bpm=78, prog=[(57, 'min'), (53, 'maj'), (48, 'maj'), (55, 'maj')], arp=False, drums=False),
              tech=dict(bpm=100, prog=[(50, 'min'), (46, 'maj'), (53, 'maj'), (48, 'maj')], arp=True, drums=True),
              upbeat=dict(bpm=112, prog=[(48, 'maj'), (55, 'maj'), (57, 'min'), (53, 'maj')], arp=True, drums=True))
CH = dict(maj=(0, 4, 7, 12), min=(0, 3, 7, 12))
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def load_stereo(path, sr=SR):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(sr), '-']); return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def _env(n, a, r, sr=SR):
    e = np.ones(n, np.float32); na, nr = int(a * sr), int(r * sr)
    if na: e[:na] = np.linspace(0, 1, na) ** 1.5
    if nr: e[-nr:] *= np.linspace(1, 0, nr) ** 1.5
    return e

def _lp_fft(x, cutoff, sr=SR, order=2):
    """Zero-phase low-pass via FFT (smooth Butterworth-shaped magnitude)."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1.0 / sr); X *= 1.0 / np.sqrt(1.0 + (f / cutoff) ** (2 * order)); return np.fft.irfft(X, len(x)).astype(np.float32)

def music(dur, style='tech', seed=1, sr=SR):
    st = STYLES.get(style, STYLES['tech']); rng = np.random.default_rng(seed); n = int(dur * sr); L = np.zeros(n, np.float32); R = np.zeros(n, np.float32)
    beat = 60.0 / st['bpm']; bar = beat * 4; nbars = int(dur / bar) + 2
    def add(buf, sig, t0, gain=1.0):
        i0 = int(t0 * sr); i1 = min(n, i0 + len(sig))
        if i0 < n and i1 > i0: buf[i0:i1] += sig[:i1 - i0] * gain
    for b in range(nbars):
        root, kind = st['prog'][b % 4]; notes = [root + o for o in CH[kind]]; t0 = b * bar
        # pad: detuned sine stack, slow attack
        nn = int(bar * 1.05 * sr); tt = np.arange(nn) / sr; e = _env(nn, .5, .6)
        for k, m in enumerate(notes[:3] + [notes[3] + 0]):
            f = hz(m + 12)
            for det, pan in ((-.003, 0), (.003, 1)):
                sig = (np.sin(2 * np.pi * f * (1 + det) * tt) + .35 * np.sin(2 * np.pi * 2 * f * (1 + det) * tt)) * e * .11
                add(L if pan == 0 else R, sig.astype(np.float32), t0); add(R if pan == 0 else L, (sig * .55).astype(np.float32), t0)
        # bass: root, two pulses per bar
        for q in (0, 2):
            nb = int(beat * 1.9 * sr); tb = np.arange(nb) / sr; sb = np.sin(2 * np.pi * hz(root - 12) * tb) * np.exp(-tb * 1.6) * .30; sb *= _env(nb, .01, .05)
            add(L, sb.astype(np.float32), t0 + q * beat); add(R, sb.astype(np.float32), t0 + q * beat)
        if st['arp']:
            order = [0, 1, 2, 3, 2, 1, 2, 1] if kind == 'maj' else [0, 2, 1, 3, 1, 2, 3, 2]
            for k, idx in enumerate(order):
                ta = t0 + k * beat / 2; na_ = int(.35 * sr); tt2 = np.arange(na_) / sr; f = hz(notes[idx] + 24)
                sg = (np.sin(2 * np.pi * f * tt2) + .3 * np.sin(2 * np.pi * 2 * f * tt2)) * np.exp(-tt2 * 9) * .13
                pan = .35 + .3 * (k % 2); add(L, sg.astype(np.float32), ta, 1 - pan); add(R, sg.astype(np.float32), ta, pan + .3)
        if st['drums']:
            for k in range(4):
                tk = t0 + k * beat; nk = int(.28 * sr); tt3 = np.arange(nk) / sr; fr = 45 + 90 * np.exp(-tt3 * 30)
                kick = np.sin(2 * np.pi * np.cumsum(fr) / sr) * np.exp(-tt3 * 9) * .42 * (1 if k % 2 == 0 else .0)
                add(L, kick.astype(np.float32), tk); add(R, kick.astype(np.float32), tk)
            for k in range(8):
                th = t0 + k * beat / 2 + beat / 4 * 0; nh = int(.05 * sr); noise = rng.standard_normal(nh).astype(np.float32); noise = np.diff(noise, prepend=0) * np.exp(-np.arange(nh) / sr * 90) * .05
                add(L, noise, th + beat / 4); add(R, noise, th + beat / 4)
    L = _lp_fft(L, 5200, sr); R = _lp_fft(R, 5200, sr)
    m = np.stack([L, R], 1); m *= _env(n, 1.2, 2.2)[:, None]; rms = np.sqrt((m ** 2).mean() + 1e-12); return (m / rms * 10 ** (-20 / 20)).astype(np.float32)

def _sweep(dur, f0, f1, vol=1.0, seed=3, sr=SR):
    rng = np.random.default_rng(seed); n = int(dur * sr); x = rng.standard_normal(n).astype(np.float32); out = np.zeros(n, np.float32); N = 1024; hop = N // 2; win = np.hanning(N)
    for s in range(0, n - N, hop):
        u = s / n; fc = f0 * (f1 / f0) ** u; X = np.fft.rfft(x[s:s + N] * win); fr = np.fft.rfftfreq(N, 1 / sr); mask = np.exp(-((np.log(fr + 1) - math.log(fc)) ** 2) / .5); out[s:s + N] += np.fft.irfft(X * mask) * win
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2; out *= e; return out / (np.abs(out).max() + 1e-9) * vol

def sfx(kind, sr=SR):
    if kind == 'whoosh': return _sweep(.55, 400, 5000, .5)
    if kind == 'whoosh_up': return _sweep(.6, 300, 7000, .6, 5)
    if kind == 'riser': r = _sweep(1.1, 300, 6500, .5, 7); return r * np.linspace(.2, 1, len(r)) ** 2
    if kind == 'ding':
        n = int(.9 * sr); t = np.arange(n) / sr; return ((np.sin(2 * np.pi * 1318.5 * t) + .5 * np.sin(2 * np.pi * 1975.5 * t) + .25 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 4.5) * .35).astype(np.float32)
    if kind == 'pop':
        n = int(.12 * sr); t = np.arange(n) / sr; return (np.sin(2 * np.pi * np.cumsum(900 - 500 * t / .12) / sr) * np.exp(-t * 28) * .4).astype(np.float32)
    raise ValueError(kind)

def sfx_events(scenes):
    ev = []
    for i, sc in enumerate(scenes):
        t0 = sc['start']
        if i > 0: ev.append((max(0, t0 - .08), 'whoosh_up' if sc.get('transition') in ('whip', 'flash', 'zoom') else 'whoosh', .55))
        if sc['template'] == 'stat': ev.append((t0 + 1.9, 'ding', .5))
        if sc['template'] == 'cta': ev.append((max(0, t0 - 1.0), 'riser', .6)); ev.append((t0 + .9, 'ding', .6))
        if sc['template'] in ('hook', 'offer') and i == 0: ev.append((.35, 'pop', .5))
    return ev

def duck_gain(voice, depth=.72, sr=SR, rate=100):
    mono = np.abs(voice).mean(1); hop = sr // rate; n = len(mono) // hop; env = np.sqrt((mono[:n * hop].reshape(n, hop) ** 2).mean(1)); ref = np.percentile(env, 95) + 1e-9
    gate = np.clip(env / (ref * .18), 0, 1); g = np.empty(n); cur = 0.0
    att, rel = 1 - math.exp(-1 / (rate * .04)), 1 - math.exp(-1 / (rate * .45))
    for i in range(n): cur += (gate[i] - cur) * (att if gate[i] > cur else rel); g[i] = 1 - depth * cur
    return np.interp(np.arange(len(voice)) / sr * rate, np.arange(n) + .5, g).astype(np.float32)

def build_mix(voice_path, out_wav, scenes, style='auto', theme_name='tech', use_sfx=True, music_db=-18.0, seed=1):
    v = load_stereo(voice_path); n = len(v); dur = n / SR; vrms = np.sqrt((v ** 2).mean() + 1e-12); mix = v.copy()
    if style != 'none':
        st = STYLE_BY_THEME.get(theme_name, 'tech') if style == 'auto' else style; m = music(dur + .5, st, seed)[:n]
        if len(m) < n: m = np.pad(m, ((0, n - len(m)), (0, 0)))
        m = m / (np.sqrt((m ** 2).mean() + 1e-12)) * vrms * 10 ** (music_db / 20); mix += m * duck_gain(v)[:, None]
    if use_sfx:
        for t0, kind, vol in sfx_events(scenes):
            s = sfx(kind) * vol * vrms * 3.2; i0 = int(t0 * SR); i1 = min(n, i0 + len(s))
            if i0 < n: mix[i0:i1] += s[:i1 - i0, None]
    mix = np.tanh(mix * .9) / np.tanh(.9)
    tmp = out_wav + '.pre.wav'; w = wave.open(tmp, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', str(SR), out_wav]); os.remove(tmp)
    return out_wav
