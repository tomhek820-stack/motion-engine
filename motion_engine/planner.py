"""Audio timing + script -> storyboard. No LLM, no network."""
import re, json, os, subprocess, hashlib
from .themes import pick

AR_DIAC = re.compile(r'[\u064B-\u0652\u0670\u0640]')
def norm(s): return AR_DIAC.sub('', s)
def wt(w): return max(1, len(re.sub(r'[^\w]', '', norm(w))))

def probe_duration(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', path])
    return float(out.decode().strip())

def silences(path, noise=-35, d=0.18):
    p = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', path, '-af', f'silencedetect=noise={noise}dB:d={d}', '-f', 'null', '-'],
                       stderr=subprocess.PIPE, text=True)
    st, res = None, []
    for ln in p.stderr.splitlines():
        m = re.search(r'silence_start: (-?[\d.]+)', ln)
        if m: st = max(0.0, float(m.group(1)))
        m = re.search(r'silence_end: ([\d.]+)', ln)
        if m and st is not None: res.append((st, float(m.group(1)))); st = None
    if st is not None: res.append((st, 1e9))
    return res

def speech_intervals(sils, dur, min_len=0.10):
    out, cur = [], 0.0
    for s, e in sorted(sils):
        if s - cur >= min_len: out.append((cur, min(s, dur)))
        cur = max(cur, e)
        if cur >= dur: break
    if dur - cur >= min_len: out.append((cur, dur))
    return out

def segment_sentences(speech, n):
    """Split speech chunks into n sentences using the n-1 longest gaps."""
    if n <= 1 or len(speech) <= 1: return [speech]
    if len(speech) < n: n = len(speech)
    gaps = sorted(range(len(speech) - 1), key=lambda j: speech[j + 1][0] - speech[j][1], reverse=True)[:n - 1]
    cuts = sorted(g + 1 for g in gaps); idx = [0] + cuts + [len(speech)]
    return [speech[idx[i]:idx[i + 1]] for i in range(len(idx) - 1)]

def merge_chunks(chunks, k):
    chunks = list(chunks)
    while len(chunks) > k:
        j = min(range(len(chunks)), key=lambda i: chunks[i][1] - chunks[i][0])
        if j == 0: nb = 1
        elif j == len(chunks) - 1: nb = j - 1
        else: nb = j - 1 if chunks[j][0] - chunks[j - 1][1] < chunks[j + 1][0] - chunks[j][1] else j + 1
        a, b = sorted((j, nb)); chunks[a:b + 1] = [(chunks[a][0], chunks[b][1])]
    return chunks

def assign_words(words, chunks):
    """Contiguous assignment of words to speech chunks minimising speaking-rate deviation (DP). Returns cut indices."""
    n, k = len(words), len(chunks); Wt = [wt(w) for w in words]; pre = [0]
    for w in Wt: pre.append(pre[-1] + w)
    durs = [max(1e-3, e - s) for s, e in chunks]; rate = pre[-1] / sum(durs); INF = 1e18
    dp = [[INF] * (n + 1) for _ in range(k + 1)]; bk = [[0] * (n + 1) for _ in range(k + 1)]; dp[0][0] = 0
    for i in range(1, k + 1):
        for j in range(i, n + 1):
            for a in range(i - 1, j):
                if dp[i - 1][a] >= INF: continue
                cost = dp[i - 1][a] + ((pre[j] - pre[a]) / durs[i - 1] - rate) ** 2
                if j < n and not words[j - 1].endswith(('،', ',', ':', '؟', '?', '.', '!', '؛')): cost += 0.6
                if cost < dp[i][j]: dp[i][j] = cost; bk[i][j] = a
    cuts, j = [n], n
    for i in range(k, 0, -1): j = bk[i][j]; cuts.append(j)
    return cuts[::-1]

def words_timing(words, chunks):
    k = min(len(chunks), len(words)); chunks = merge_chunks(chunks, k); cuts = assign_words(words, chunks); out = []
    for i, (s, e) in enumerate(chunks):
        ws = words[cuts[i]:cuts[i + 1]]; W = [wt(w) for w in ws]; tot = sum(W) or 1; t = s
        for w, x in zip(ws, W):
            dd = (e - s) * x / tot; out.append(dict(w=w, s=round(t, 3), e=round(t + dd, 3))); t += dd
    return out

ICON_KEYS = {
 'mic': ['صوت', 'ميكروفون', 'تسجيل', 'تعليق', 'voice', 'audio', 'mic', 'record', 'podcast', 'بودكاست'],
 'video': ['فيديو', 'مقطع', 'مونتاج', 'تصوير', 'video', 'clip', 'film', 'reel'], 'lock': ['اشتراك', 'كلمة مرور', 'قفل', 'password', 'lock', 'subscription', 'خصوصي'],
 'circle-check': ['جاهز', 'نجاح', 'تحقق', 'done', 'ready', 'success', 'مضمون'], 'zap': ['سرعة', 'سريع', 'بسرعة', 'فور', 'طاقة', 'fast', 'speed', 'instant'],
 'settings': ['أتمتة', 'اتمتة', 'أداة', 'اداة', 'إعداد', 'اعداد', 'تحكم', 'tool', 'automat', 'settings'], 'lightbulb': ['فكرة', 'أفكار', 'افكار', 'ابتكار', 'idea', 'tip', 'نصيحة'],
 'chart-column': ['نمو', 'أرباح', 'ارباح', 'مبيعات', 'إحصائ', 'احصائ', 'بيانات', 'تحليل', 'growth', 'data', 'sales', 'analytics'], 'trending-up': ['زيادة', 'ارتفاع', 'تحسين', 'تطور', 'increase', 'boost'],
 'shield-check': ['أمان', 'امان', 'حماية', 'حماي', 'أمن', 'security', 'safe', 'protect'], 'globe': ['إنترنت', 'انترنت', 'موقع', 'عالم', 'web', 'online', 'global'],
 'cloud': ['سحابة', 'سحابي', 'cloud'], 'heart': ['صحة', 'حب', 'علاج', 'سعادة', 'health', 'love'], 'search': ['بحث', 'اكتشف', 'ابحث', 'search', 'find', 'discover'],
 'users': ['مستخدم', 'عملاء', 'جمهور', 'متابع', 'فريق', 'users', 'people', 'team', 'audience'], 'user': ['شخص', 'صانع', 'عميل', 'مبرمج', 'creator', 'person'],
 'star': ['أفضل', 'افضل', 'مميز', 'تقييم', 'best', 'top', 'premium'], 'rocket': ['إطلاق', 'اطلاق', 'ابدأ', 'انطلق', 'launch', 'start'], 'smartphone': ['هاتف', 'جوال', 'موبايل', 'تطبيق', 'phone', 'mobile', 'app'],
 'clock': ['وقت', 'ساعة', 'ساعات', 'دقيقة', 'time', 'hour', 'minute'], 'target': ['هدف', 'أهداف', 'استهداف', 'target', 'goal'], 'circle-dollar-sign': ['مال', 'دولار', 'سعر', 'ربح', 'دخل', 'money', 'price', 'income'],
 'shopping-cart': ['شراء', 'متجر', 'سلة', 'buy', 'shop', 'store'], 'gift': ['هدية', 'هدايا', 'عرض', 'مجان', 'gift', 'free', 'offer'], 'megaphone': ['إعلان', 'اعلان', 'تسويق', 'ترويج', 'ad ', 'marketing', 'promo'],
 'sparkles': ['سحر', 'ذكاء', 'احترافي', 'احترافية', 'ai ', 'magic', 'smart'], 'code': ['برمجة', 'كود', 'مبرمج', 'code', 'developer'], 'wifi': ['واي فاي', 'شبكة', 'اتصال', 'wifi', 'network'],
 'bell': ['تنبيه', 'إشعار', 'اشعار', 'alert', 'notification'], 'calendar': ['موعد', 'يوم', 'تاريخ', 'جدول', 'calendar', 'schedule'], 'mail': ['بريد', 'رسالة', 'email', 'mail'],
 'map-pin': ['موقع جغرافي', 'مكان', 'عنوان', 'location', 'place'], 'download': ['تحميل', 'نزّل', 'نزل', 'download'], 'upload': ['رفع', 'ارفع', 'upload'],
 'award': ['جائزة', 'إنجاز', 'انجاز', 'شهادة', 'award', 'achievement'], 'book-open': ['تعلم', 'دورة', 'شرح', 'كتاب', 'learn', 'course', 'guide'], 'graduation-cap': ['تعليم', 'طالب', 'جامعة', 'education', 'student'],
 'camera': ['صورة', 'كاميرا', 'photo', 'camera'], 'music': ['موسيقى', 'أغنية', 'music', 'song'], 'flame': ['ساخن', 'رائج', 'ترند', 'hot', 'trend'], 'leaf': ['طبيعة', 'طبيعي', 'عضوي', 'natural', 'eco'],
 'bot': ['روبوت', 'بوت', 'bot', 'robot'], 'database': ['قاعدة بيانات', 'تخزين', 'database', 'storage'], 'terminal': ['أمر', 'امر', 'طرفية', 'command', 'terminal'], 'percent': ['خصم', 'نسبة', 'بالمئة', 'discount', 'percent'],
 'pencil': ['اكتب', 'كتابة', 'نص', 'write', 'text'], 'file-text': ['ملف', 'تقرير', 'مستند', 'file', 'report', 'document'], 'image': ['صور', 'تصميم', 'design', 'image'],
 'repeat': ['تكرار', 'كل مرة', 'repeat', 'loop'], 'volume-2': ['نطق', 'سماع', 'يقرأ', 'speak', 'listen'], 'audio-lines': ['موجة', 'نبرة', 'wave', 'tone'], 'plane': ['سفر', 'رحلة', 'طيران', 'travel', 'flight'],
 'briefcase': ['عمل', 'شركة', 'وظيفة', 'business', 'work', 'job'], 'credit-card': ['دفع', 'بطاقة', 'اشتراكات', 'payment', 'card'], 'phone': ['اتصل', 'مكالمة', 'call'], 'share-2': ['مشاركة', 'شارك', 'انشر', 'share', 'publish'],
 'house': ['منزل', 'بيت', 'home', 'house'],
}
DEFAULT_ICONS = ['sparkles', 'zap', 'target', 'rocket', 'lightbulb', 'star', 'settings', 'chart-column']
STEP_W = ['أولا', 'أولاً', 'ثانيا', 'ثم', 'بعدها', 'خطوة', 'خطوات', 'first', 'then', 'step', 'next']
CMP_W = ['بدل', 'مقابل', 'بدلا', 'بدلاً', 'قبل', 'بعد', 'أفضل من', 'instead', 'versus', ' vs ', 'unlike', 'without']
OFFER_W = ['خصم', 'عرض', 'مجان', 'تخفيض', 'discount', 'sale', 'off', 'free']
def icons_for(text, extra=()):
    t = norm(text).lower(); found = [k for k, ks in ICON_KEYS.items() if any(norm(w) in t for w in ks)]
    for d in list(extra) + DEFAULT_ICONS:
        if d not in found: found.append(d)
    return found[:4]
def keywords(text):
    t = norm(text); words = [w.strip('،,.:؟?!') for w in text.split()]; hits = []
    for k, ks in ICON_KEYS.items():
        for w in words:
            if any(norm(x) in norm(w) for x in ks) and w not in hits: hits.append(w)
    for w in words:
        if re.search(r'\d', w) and w not in hits: hits.insert(0, w)
    if not hits: hits = [max(words, key=len)] if words else []
    return hits[:2]
def num_in(text):
    t = text.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬', '0123456789.,')); m = re.search(r'\d+(?:[.,]\d+)?', t)
    if not m: return None
    v = float(m.group(0).replace(',', '')); return v
def clauses(text):
    cs = [c.strip() for c in re.split(r'[،,:؛;؟?!.]+', text) if c.strip()]
    return [' '.join(c.split()[:5]) for c in cs]

def pick_template(i, n, text, prev, cl, kind='explainer', used=()):
    t = text.lower(); has_num = num_in(text) is not None
    if i == n - 1 and n > 1: return 'cta'
    if i == 0: return 'hook'
    if has_num and any(w in t for w in OFFER_W) and kind == 'ad': return 'offer'
    if has_num and prev != 'stat': return 'stat'
    if any(w in t for w in STEP_W) and len(cl) >= 2 and prev != 'steps': return 'steps'
    if any(w in t for w in CMP_W) and len(cl) >= 2 and prev != 'compare': return 'compare'
    if len(cl) >= 3 and prev not in ('grid', 'list'): return 'grid' if len(cl) in (3, 4) and kind != 'tutorial' else 'list'
    pools = dict(explainer=['flow', 'chart', 'quote', 'grid', 'list'], ad=['quote', 'grid', 'chart', 'flow'], tutorial=['flow', 'list', 'chart', 'quote'])
    cyc = [c for c in pools.get(kind, pools['explainer']) if c != prev and c not in used[-2:]] or ['flow']
    return cyc[i % len(cyc)]

def sentences_from_asr(script_lines, asr_words, dur):
    from . import asr
    flat = [w for l in script_lines for w in l.split()]; al, cov = asr.align(flat, asr_words, dur)
    if cov < 0.5: return None, cov, al
    sents, k = [], 0
    for line in script_lines:
        cnt = len(line.split()); ws = [dict(w=x['w'], s=x['s'], e=x['e']) for x in al[k:k + cnt]]; k += cnt
        sents.append(dict(text=line, start=ws[0]['s'], end=ws[-1]['e'], words=ws))
    return sents, cov, al

def plan(audio, script_lines, theme='auto', topic='', brand='', fps=30, lang_hint=None, asr_words=None, sentence_bounds=None, kind='explainer', opts=None, base_dir='.', brand_kit=None):
    dur = probe_duration(audio); n = len(script_lines); timing_source = 'silence-estimated (word timing approximate)'; asr_cov = None; al = None; sents = None
    if asr_words:
        sents, asr_cov, al = sentences_from_asr(script_lines, asr_words, dur)
        if sents: timing_source = f'asr-aligned ({asr_cov:.0%} of script words matched)'
        else: print(f"WARNING: ASR matched only {asr_cov:.0%} of script words; falling back to silence-based timing")
    if sents is None and sentence_bounds:
        sp = speech_intervals(silences(audio), dur); sents = []
        for line, (bs, be) in zip(script_lines, sentence_bounds):
            ch = [(max(s, bs), min(e, be)) for s, e in sp if e > bs and s < be and min(e, be) - max(s, bs) >= 0.1] or [(bs, be)]
            wl = words_timing(line.split(), ch); sents.append(dict(text=line, start=wl[0]['s'], end=wl[-1]['e'], words=wl))
        timing_source = 'tts exact sentence bounds (word timing estimated inside each sentence)'
    if sents is None:
        sp = speech_intervals(silences(audio), dur)
        if not sp: raise SystemExit("No speech detected in audio.")
        groups = segment_sentences(sp, n)
        if len(groups) < n:   # fewer detected chunks than sentences: proportional fallback
            total = sp[-1][1] - sp[0][0]; ch = [wt(s) for s in script_lines]; t = sp[0][0]; groups = []
            for c in ch: dd = total * c / sum(ch); groups.append([(t, t + dd)]); t += dd
        sents = []
        for line, g in zip(script_lines, groups):
            words = line.split(); wl = words_timing(words, g)
            sents.append(dict(text=line, start=g[0][0], end=g[-1][1], words=wl))
    th = pick(theme, topic or ' '.join(script_lines[:2])); scenes = []; prev = ''; used = []
    for i, s in enumerate(sents):
        cl = clauses(s['text'])
        if ':' in s['text'] or '：' in s['text']:
            tail = clauses(re.split(r'[:：]', s['text'], 1)[1])
            if len(tail) >= 2: cl_list = tail
            else: cl_list = cl
        else: cl_list = cl
        tpl = pick_template(i, n, s['text'], prev, cl_list, kind, used); prev = tpl; used.append(tpl)
        if tpl in ('steps', 'list', 'grid'): cl = cl_list
        start = 0.0 if i == 0 else s['start']; end = dur if i == n - 1 else sents[i + 1]['start']
        seed = int(hashlib.md5((s['text'] + str(i)).encode()).hexdigest()[:6], 16) % 997 / 100
        trans = (['whip', 'zoom', 'slide', 'flash'] if kind == 'ad' else ['slide', 'whip', 'zoom'])[i % (4 if kind == 'ad' else 3)]
        scenes.append(dict(start=round(start, 3), end=round(end, 3), template=tpl, tag=' '.join(s['text'].split()[:3]).strip('،,:؟?.!'),
                           icons=icons_for(s['text'], [DEFAULT_ICONS[i % 8]]), clauses=cl, text=s['text'], hl=keywords(s['text']), cta_text=cl[-1] if cl else '',
                           num=num_in(s['text']), seed=seed, transition=trans, camera=['in', 'out', 'drift', 'tilt'][i % 4]))
    for i, sc in enumerate(scenes):
        o = (opts[i] if opts and i < len(opts) else []) or []; term = []
        for k, v in o:
            if k == 'template': sc['template'] = v
            elif k == 'media': sc['media'] = v if os.path.isabs(v) else os.path.abspath(os.path.join(base_dir, v))
            elif k == 'frame': sc['frame'] = v
            elif k == 'zoom': sc['zoom'] = tuple(float(z) for z in v.split(','))
            elif k == 'callout': sc['callout'] = tuple(float(z) for z in v.split(','))
            elif k == 'caption': sc['caption'] = v
            elif k in ('cmd', 'out'): term.append((k, v))
            elif k == 'flow': sc['nodes'] = [z.strip() for z in v.split('>') if z.strip()]
            elif k == 'chart': sc['bars'] = [(z.split(':')[0].strip(), float(z.split(':')[1])) for z in v.split(',') if ':' in z]
            elif k == 'icons': sc['icons'] = [z.strip() for z in v.split(',') if z.strip()]
            elif k in ('tag', 'transition', 'camera'): sc[k] = v
            elif k == 'num': sc['num'] = float(v)
        if term: sc['term'] = term
        if 'template' not in dict(o):
            if sc.get('media'): sc['template'] = 'media'
            elif term: sc['template'] = 'terminal'
            elif sc.get('nodes'): sc['template'] = 'flow'
            elif sc.get('bars'): sc['template'] = 'chart'
    th = dict(th)
    if brand_kit:
        th.update({k: v for k, v in (brand_kit.get('colors') or {}).items()}); brand = brand_kit.get('name') or brand
    return dict(meta=dict(theme_name=theme, brand_kit=brand_kit, duration=dur, fps=fps, theme=th, brand=brand, topic=topic, kind=kind, audio=audio, timing_source=timing_source, asr_coverage=asr_cov), scenes=scenes, sentences=sents, asr_alignment=al)

def ts(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"
def write_side_files(sb, outdir):
    import os; os.makedirs(outdir, exist_ok=True); dur = sb['meta']['duration']
    with open(f"{outdir}/subtitles.srt", 'w', encoding='utf-8') as f:
        for i, s in enumerate(sb['sentences'], 1):
            w = s['text'].split(); mid = (len(w) + 1) // 2; txt = s['text'] if len(s['text']) <= 34 else ' '.join(w[:mid]) + '\n' + ' '.join(w[mid:])
            f.write(f"{i}\n{ts(s['start'])} --> {ts(min(s['end'] + .15, dur))}\n{txt}\n\n")
    with open(f"{outdir}/transcript.txt", 'w', encoding='utf-8') as f:
        f.write(f"# Reference script. Timing source: {sb['meta'].get('timing_source')}\n")
        for s in sb['sentences']: f.write(f"[{s['start']:06.2f} - {s['end']:06.2f}] {s['text']}\n")
    if sb.get('asr_alignment'):
        from . import asr
        open(f"{outdir}/asr_diff.txt", 'w', encoding='utf-8').write("# script word -> what the recognizer heard (review these)\n" + '\n'.join(asr.diff_report(sb['asr_alignment'])) + '\n')
    json.dump(sb, open(f"{outdir}/storyboard.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
