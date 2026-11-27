"""Word-level timing from speech recognition + alignment to the reference script.
Backends: faster-whisper (if installed) or a JSON file of word timings from any ASR tool."""
import re, json, difflib

_DIAC = re.compile(r'[\u064B-\u0652\u0670\u0640]')
def nw(w):
    """Normalise an Arabic/Latin word for comparison."""
    w = _DIAC.sub('', w); w = re.sub(r'[أإآٱ]', 'ا', w)
    w = w.replace('ى', 'ي').replace('ة', 'ه').replace('ؤ', 'و').replace('ئ', 'ي')
    w = re.sub(r'[^\w]', '', w).lower()
    return w[2:] if w.startswith('ال') and len(w) > 3 else w

def sim(a, b):
    if a == b: return 1.0
    if not a or not b: return 0.0
    return difflib.SequenceMatcher(None, a, b).ratio()

def load_json(path):
    d = json.load(open(path, encoding='utf-8'))
    if isinstance(d, dict): d = d.get('words') or [w for s in d.get('segments', []) for w in s.get('words', [])]
    out = []
    for x in d:
        w = x.get('w', x.get('word', x.get('text', ''))).strip(); s = x.get('s', x.get('start')); e = x.get('e', x.get('end'))
        if w and s is not None and e is not None: out.append(dict(w=w, s=float(s), e=float(e)))
    return out

def transcribe_faster_whisper(audio, model='small', lang='ar'):
    try: from faster_whisper import WhisperModel
    except ImportError: raise SystemExit("faster-whisper is not installed (pip install faster-whisper). On Termux use --asr-json instead.")
    m = WhisperModel(model, device='cpu', compute_type='int8')
    segs, _ = m.transcribe(audio, language=lang, word_timestamps=True, beam_size=5)
    return [dict(w=w.word.strip(), s=float(w.start), e=float(w.end)) for s in segs for w in (s.words or []) if w.word.strip()]

def get_words(backend, audio, model='small', lang='ar', json_path=None):
    if json_path: return load_json(json_path)
    if backend == 'faster-whisper': return transcribe_faster_whisper(audio, model, lang)
    return None

def align(ref, hyp, dur, min_ratio=0.55, gap=-0.7):
    """Global alignment of reference words to ASR words. Returns (list of dict(w,s,e,matched,heard), coverage)."""
    R = [nw(w) for w in ref]; H = [nw(h['w']) for h in hyp]; n, m = len(R), len(H)
    S = [[0.0] * (m + 1) for _ in range(n + 1)]; B = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1): S[i][0] = i * gap; B[i][0] = 1
    for j in range(1, m + 1): S[0][j] = j * gap; B[0][j] = 2
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            r = sim(R[i - 1], H[j - 1]); d = S[i - 1][j - 1] + (2 * r - 1 if r >= min_ratio else -1.0)
            u = S[i - 1][j] + gap; l = S[i][j - 1] + gap
            S[i][j], B[i][j] = max((d, 0), (u, 1), (l, 2))
    i, j, match = n, m, {}
    while i > 0 or j > 0:
        b = B[i][j]
        if i > 0 and j > 0 and b == 0:
            if sim(R[i - 1], H[j - 1]) >= min_ratio: match[i - 1] = j - 1
            i -= 1; j -= 1
        elif i > 0 and (j == 0 or b == 1): i -= 1
        else: j -= 1
    out = [dict(w=ref[k], s=None, e=None, matched=k in match, heard=hyp[match[k]]['w'] if k in match else None) for k in range(n)]
    for k, jj in match.items(): out[k]['s'], out[k]['e'] = hyp[jj]['s'], hyp[jj]['e']
    wt = lambda w: max(1, len(nw(w)))
    k = 0
    while k < n:
        if out[k]['s'] is not None: k += 1; continue
        a = k
        while k < n and out[k]['s'] is None: k += 1
        run = out[a:k]; lo = out[a - 1]['e'] if a > 0 else None; hi = out[k]['s'] if k < n else None
        tot = sum(wt(x['w']) for x in run)
        if lo is None and hi is None: lo, hi = 0.0, dur
        elif lo is None: lo = max(0.0, hi - 0.35 * tot)
        elif hi is None: hi = min(dur, lo + 0.35 * tot)
        if hi - lo < 0.03 * len(run): hi = lo + 0.03 * len(run)
        t = lo
        for x in run: dd = (hi - lo) * wt(x['w']) / tot; x['s'], x['e'] = t, t + dd; t += dd
    prev = 0.0
    for x in out:   # monotonic, positive duration, inside the audio
        x['s'] = max(prev, min(x['s'], dur)); x['e'] = min(dur, max(x['e'], x['s'] + 0.03)); prev = x['s']
        x['s'], x['e'] = round(x['s'], 3), round(x['e'], 3)
    return out, (len(match) / n if n else 0.0)

def diff_report(aligned):
    lines = []
    for x in aligned:
        if not x['matched']: lines.append(f"{x['w']}  ->  (not heard)")
        elif nw(x['w']) != nw(x['heard']): lines.append(f"{x['w']}  ->  heard: {x['heard']}")
    return lines
