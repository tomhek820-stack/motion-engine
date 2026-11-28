import numpy as np
from motion_engine import core, themes, backgrounds, svgicons, builtin_icons, templates2, speech, fx
def _theme(name='tech'):
    th = themes.pick(name); core.set_theme(th)
def test_speech_numbers():
    assert speech.ar_number(80) == 'ثمانين' and speech.ar_number(125) == 'مئة وخمسة وعشرين' and speech.ar_number(2000) == 'ألفين' and speech.ar_number(3000) == 'ثلاثة آلاف'
def test_speech_prepare():
    s, notes = speech.prepare('وفر 80% مع GitHub وملف MP4 بدقة 4K'); assert 'ثمانين بالمئة' in s and 'جِيت هَبْ' in s and 'إم بي فور' in s and 'فور كيه' in s and not notes
    assert speech.parse_script(['نص || نَصّ'])[0]['speech'] == 'نَصّ' and not speech.parse_script(['نص || نَصّ'])[0]['auto']
def test_svg_arc_and_curves():
    shapes = svgicons.parse('<svg><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><circle cx="12" cy="12" r="5"/><rect x="3" y="3" width="8" height="8" rx="2"/></svg>')
    assert len(shapes) == 3 and all(len(p) > 4 for p, _, _ in shapes)
def test_all_builtin_icons_render():
    for n in builtin_icons.ICONS:
        s = svgicons.sprite(n, 64, (255, 255, 255), 2.0); assert s.shape == (64, 64, 4) and s[..., 3].max() > 200 and (s[..., 3] > 0).mean() < .6, n
def test_backgrounds():
    _theme()
    for st in backgrounds.STYLES: f = backgrounds.frame(1.0, 1, st); assert f.shape == (1920, 1080, 3) and f.mean() > 3
def test_templates_draw_without_error():
    _theme(); bg = backgrounds.frame(1.0, 1, 'aurora')
    x = dict(text='اختبار القوالب الجديدة في المحرك', icons=['video', 'zap', 'clock', 'sparkles'], clauses=['اكتب النص', 'اختر الصوت', 'شغّل الأمر', 'انشر'], num=80, seed=1.2, brand='اختبار', hl=['القوالب'], cta_text='ابدأ الآن')
    for name, fn in templates2.REGISTRY.items():
        for tt in (0.0, 0.04, 0.5, 1.3, 2.0, 5.0):
            full = bg.copy(); before = full.copy(); fn(full[core.SY:core.SY + core.SH], tt, 6.0, x)
            if tt >= 2.0: assert (full != before).any(), name
def test_fx_masks():
    m = fx.rr_mask(200, 100, 30); assert m.shape == (100, 200) and m[50, 100] == 1.0 and m[0, 0] < .2
