"""Themes (design tokens) + automatic theme from topic."""
import colorsys, hashlib
THEMES = {
 "tech":    dict(bg_style="aurora", bg="#05070C", accent="#00E5FF", accent2="#1E90FF", warn="#FF5050", panel="#0A1222", grid="#0B101C", grid_style="grid", glow=0.75, particles=46, motion=1.0),
 "finance": dict(bg_style="mesh", bg="#06100B", accent="#FFD24A", accent2="#22C55E", warn="#FF5A5A", panel="#0A1A12", grid="#0C1A12", grid_style="dots", glow=0.6, particles=30, motion=0.9),
 "health":  dict(bg_style="bokeh", bg="#04100F", accent="#5EEAD4", accent2="#14B8A6", warn="#FB7185", panel="#08201E", grid="#0A1F1D", grid_style="dots", glow=0.55, particles=36, motion=0.8),
 "edu":     dict(bg_style="aurora", bg="#07091A", accent="#FFA94D", accent2="#6C7BFF", warn="#FF6B6B", panel="#0E1230", grid="#0E1230", grid_style="grid", glow=0.6, particles=40, motion=0.95),
 "food":    dict(bg_style="waves", bg="#120804", accent="#FF8A3D", accent2="#F43F5E", warn="#FFD24A", panel="#241008", grid="#26140C", grid_style="diag", glow=0.55, particles=34, motion=1.0),
 "sport":   dict(bg_style="rays", bg="#060A06", accent="#B6FF3B", accent2="#22D3EE", warn="#FF4D4D", panel="#0E1A0E", grid="#101C10", grid_style="diag", glow=0.8, particles=50, motion=1.25),
 "travel":  dict(bg_style="waves", bg="#06101C", accent="#FF9E80", accent2="#38BDF8", warn="#FF5A5A", panel="#0C2036", grid="#0C2036", grid_style="dots", glow=0.6, particles=38, motion=0.9),
 "calm":    dict(bg_style="bokeh", bg="#0B0D12", accent="#E8C27A", accent2="#8FA3BF", warn="#E26D6D", panel="#151922", grid="#12151C", grid_style="dots", glow=0.4, particles=26, motion=0.7),
}
KEYS = {
 "finance": ["مال","استثمار","أرباح","ارباح","بنك","تداول","اقتصاد","finance","money","invest","trading","crypto"],
 "health":  ["صحة","طب","علاج","رياضة بدنية","تغذية","health","medical","fitness"],
 "edu":     ["تعليم","دورة","شرح","تعلم","مدرسة","education","learn","course"],
 "food":    ["طعام","وصفة","مطبخ","أكل","food","recipe","cooking"],
 "sport":   ["كرة","رياضة","مباراة","sport","football","match"],
 "travel":  ["سفر","رحلة","سياحة","travel","trip","tourism"],
 "calm":    ["دين","قرآن","دعاء","تأمل","هدوء","faith","meditation"],
 "tech":    ["ذكاء","تقنية","برمجة","تطبيق","صوت","ai","tech","code","app"],
}
def _hex(r, g, b): return "#%02X%02X%02X" % (int(r*255), int(g*255), int(b*255))
def generate(topic):
    h = int(hashlib.md5(topic.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    a = colorsys.hsv_to_rgb(h, 0.80, 1.0); b = colorsys.hsv_to_rgb((h + 0.08) % 1, 0.85, 0.95)
    bg = colorsys.hsv_to_rgb(h, 0.55, 0.06); pn = colorsys.hsv_to_rgb(h, 0.5, 0.14); gr = colorsys.hsv_to_rgb(h, 0.5, 0.10)
    return dict(bg=_hex(*bg), accent=_hex(*a), accent2=_hex(*b), warn="#FF5050", panel=_hex(*pn), grid=_hex(*gr),
                bg_style=["aurora", "mesh", "waves", "rays", "bokeh"][int(h * 5) % 5], grid_style=["grid", "dots", "diag"][int(h * 3) % 3], glow=0.65, particles=38, motion=1.0)
def pick(name, topic=""):
    if name in THEMES: return dict(THEMES[name])
    if name == "auto":
        t = (topic or "").lower()
        for th, ks in KEYS.items():
            if any(k in t for k in ks): return dict(THEMES[th])
        return generate(topic or "default")
    raise SystemExit(f"unknown theme {name}; choose from {list(THEMES)} or auto")
