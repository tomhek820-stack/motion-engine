"""Spoken-text preparation for correct Arabic pronunciation. Display text and speech text are separate:
   script line format:  display text  ||  optional hand-written speech text (with tashkeel)
Without `||` the speech text is derived automatically: numbers -> Arabic words, % and symbols, Latin terms -> Arabic spelling,
plus a user lexicon (pronounce.json) that can force diacritised forms for ambiguous words."""
import re, json, os

LEX = {  # Latin terms -> Arabic phonetic spelling (extend via pronounce.json)
 "github": "جِيت هَبْ", "api": "إيه بي آي", "ai": "إيه آي", "termux": "تيرمكس", "youtube": "يوتيوب", "tiktok": "تيك توك",
 "instagram": "إنستغرام", "facebook": "فيسبوك", "whatsapp": "واتساب", "telegram": "تيليغرام", "pdf": "بي دي إف", "mp4": "إم بي فور",
 "mp3": "إم بي ثري", "hd": "إتش دي", "4k": "فور كيه", "url": "يو آر إل", "wifi": "واي فاي", "wi-fi": "واي فاي", "ok": "أوكي",
 "app": "آب", "apps": "آبس", "android": "أندرويد", "ios": "آي أو إس", "python": "بايثون", "chatgpt": "تشات جي بي تي", "gpt": "جي بي تي",
 "online": "أونلاين", "offline": "أوف لاين", "pro": "برو", "max": "ماكس", "vip": "في آي بي", "seo": "إس إي أو", "usb": "يو إس بي",
 "google": "قوقل", "email": "إيميل", "link": "لينك", "logo": "لوقو", "design": "ديزاين", "motion": "موشن", "graphic": "جرافيك",
}
ONES = ['', 'واحد', 'اثنين', 'ثلاثة', 'أربعة', 'خمسة', 'ستة', 'سبعة', 'ثمانية', 'تسعة']
TEENS = {10: 'عشرة', 11: 'أحد عشر', 12: 'اثني عشر', 13: 'ثلاثة عشر', 14: 'أربعة عشر', 15: 'خمسة عشر', 16: 'ستة عشر', 17: 'سبعة عشر', 18: 'ثمانية عشر', 19: 'تسعة عشر'}
TENS = {2: 'عشرين', 3: 'ثلاثين', 4: 'أربعين', 5: 'خمسين', 6: 'ستين', 7: 'سبعين', 8: 'ثمانين', 9: 'تسعين'}
HUND = {1: 'مئة', 2: 'مئتين', 3: 'ثلاثمئة', 4: 'أربعمئة', 5: 'خمسمئة', 6: 'ستمئة', 7: 'سبعمئة', 8: 'ثمانمئة', 9: 'تسعمئة'}

def _below_1000(n):
    parts = []; h, r = divmod(n, 100)
    if h: parts.append(HUND[h])
    if r >= 20:
        u = r % 10
        if u: parts.append(ONES[u])
        parts.append(TENS[r // 10])
    elif r >= 10: parts.append(TEENS[r])
    elif r: parts.append(ONES[r])
    return ' و'.join(parts)

def _scale(n, one, two, few, many):
    if n == 1: return one
    if n == 2: return two
    if 3 <= n <= 10: return f"{_below_1000(n)} {few}"
    return f"{_below_1000(n)} {many}"

def ar_number(n):
    n = int(n)
    if n == 0: return 'صفر'
    parts = []
    m, r = divmod(n, 1_000_000_000)
    if m: parts.append(_scale(m, 'مليار', 'ملياري', 'مليارات', 'مليار'))
    n = r; m, r = divmod(n, 1_000_000)
    if m: parts.append(_scale(m, 'مليون', 'مليونين', 'ملايين', 'مليون'))
    n = r; m, r = divmod(n, 1000)
    if m: parts.append(_scale(m, 'ألف', 'ألفين', 'آلاف', 'ألف'))
    if r: parts.append(_below_1000(r))
    return ' و'.join(parts)

_AR_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬', '0123456789.,')
def _num_repl(m):
    s = m.group(0).translate(_AR_DIGITS).replace(',', '')
    if '.' in s:
        a, b = s.split('.', 1); return f"{ar_number(int(a or 0))} فاصل {' '.join(ar_number(int(ch)) for ch in b)}"
    return ar_number(int(s))

def load_lexicon(path=None):
    lex = dict(LEX)
    if path and os.path.exists(path):
        lex.update({k.lower() if k.isascii() else k: v for k, v in json.load(open(path, encoding='utf-8')).items()})
    return lex

def prepare(display, lex=None):
    """Return (speech_text, notes[]) derived automatically from the display line."""
    lex = lex or LEX; notes = []; s = display
    s = re.sub(r'([0-9٠-٩][0-9٠-٩.,٫٬]*)\s*%', lambda m: _num_repl(re.match(r'[0-9٠-٩][0-9٠-٩.,٫٬]*', m.group(1))) + ' بالمئة', s)
    s = re.sub(r'\+', ' زائد ', s); s = re.sub(r'&', ' و ', s); s = s.replace('=', ' يساوي ')
    def latin(m):
        w = m.group(0); k = w.lower()
        if re.fullmatch(r'[0-9.,\-]+', w): return w            # pure number: handled below
        if k in lex: return lex[k]
        notes.append(f"Latin word not in lexicon: {w}"); return w
    s = re.sub(r"[A-Za-z0-9][A-Za-z0-9\-]*", latin, s)
    s = re.sub(r'[0-9٠-٩]+(?:[.٫,٬][0-9٠-٩]+)?', _num_repl, s)
    for k, v in lex.items():                       # whole-word Arabic overrides (diacritised forms)
        if not k.isascii(): s = re.sub(rf'(?<![\u0621-\u064A]){re.escape(k)}(?![\u0621-\u064A])', v, s)
    s = re.sub(r'\s+', ' ', s).strip()
    if s and s[-1] not in '.؟!?،': s += '.'
    return s, notes

def parse_opts(s):
    """'k=v ## k=v' -> ordered list of (key, value)."""
    out = []
    for part in s.split(' ## '):
        if '=' in part: k, v = part.split('=', 1); out.append((k.strip().lower(), v.strip()))
    return out

def parse_script(lines, lex=None):
    """Line grammar:  display [|| speech] [@@ key=value ## key=value ...]  -> list of dict(display, speech, auto, notes, opts)."""
    out = []
    for ln in lines:
        opts = []
        if '@@' in ln: ln, o = ln.split('@@', 1); opts = parse_opts(o.strip())
        if '||' in ln:
            d, sp = [x.strip() for x in ln.split('||', 1)]; out.append(dict(display=d, speech=sp, auto=False, notes=[], opts=opts))
        else:
            sp, notes = prepare(ln.strip(), lex); out.append(dict(display=ln.strip(), speech=sp, auto=True, notes=notes, opts=opts))
    return out

def report(items):
    lines = []
    for i, it in enumerate(items, 1):
        lines.append(f"{i}. display: {it['display']}\n   speech : {it['speech']}   ({'auto' if it['auto'] else 'manual'})")
        lines += [f"   ! {n}" for n in it['notes']]
    return '\n'.join(lines)

# ---------------- automatic decisions (text-only mode) ----------------
_AD_W = ['خصم', 'عرض', 'اطلب', 'اشتر', 'احجز', 'سجّل الآن', 'سجل الآن', 'مجان', 'سعر', 'تخفيض', 'لفترة محدودة', 'discount', 'offer', 'buy', 'sale', 'free', 'order now']
_TUT_W = ['خطوة', 'خطوات', 'أولا', 'أولاً', 'ثانيا', 'ثم ', 'تعلم', 'درس', 'شرح', 'كيف', 'طريقة', 'ثبّت', 'اكتب الأمر', 'step', 'how to', 'tutorial', 'install', 'then ']
def infer_kind(lines):
    t = ' '.join(lines).lower(); ad = sum(t.count(w.lower()) for w in _AD_W); tu = sum(t.count(w.lower()) for w in _TUT_W)
    if ad >= 2 and ad > tu: return 'ad'
    if tu >= 2 and tu >= ad: return 'tutorial'
    return 'explainer'

def split_sentences(text, max_words=16, min_words=4, max_scenes=14):
    """Raw paragraph -> scene lines: split on sentence ends, break long sentences at commas, merge tiny fragments."""
    text = re.sub(r'\s+', ' ', text.replace('\\n', ' ')).strip()
    parts = [p.strip() for p in re.split(r'(?<=[.؟?!。])\s+', text) if p.strip()]; out = []
    for p in parts:
        if len(p.split()) <= max_words: out.append(p); continue
        chunks = [c.strip() for c in re.split(r'(?<=[،,؛;:])\s+', p) if c.strip()]; cur = ''
        for c in chunks:
            if cur and len((cur + ' ' + c).split()) > max_words: out.append(cur); cur = c
            else: cur = (cur + ' ' + c).strip()
        if cur: out.append(cur)
    merged = []
    for k, s in enumerate(out):
        if merged and k < len(out) - 1 and len(s.split()) < min_words and len((merged[-1] + ' ' + s).split()) <= max_words + 4: merged[-1] = merged[-1] + ' ' + s
        else: merged.append(s)
    while len(merged) > max_scenes:        # too many scenes: merge the shortest adjacent pair
        i = min(range(len(merged) - 1), key=lambda k: len(merged[k].split()) + len(merged[k + 1].split())); merged[i:i + 2] = [merged[i] + ' ' + merged[i + 1]]
    return merged

def auto_lines(raw_lines):
    """If the script is one/two long paragraphs, split it into scenes automatically (lines with @@ options are never split)."""
    if len(raw_lines) <= 3 and not any('@@' in l or '||' in l for l in raw_lines) and max((len(l.split()) for l in raw_lines), default=0) > 24:
        return split_sentences(' '.join(raw_lines)), True
    return raw_lines, False
