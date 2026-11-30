import os, sys, tempfile, json, numpy as np
from motion_engine import scaffold, speech, render, core
def test_scaffold_creates_parsable_project():
    d = tempfile.mkdtemp()
    for kind in ('explainer', 'ad', 'tutorial'):
        p = scaffold.create('p_' + kind, kind, d); lines = [l.strip() for l in open(os.path.join(p, 'script.txt'), encoding='utf-8') if l.strip() and not l.startswith('#')]
        items = speech.parse_script(lines); assert len(items) >= 4 and all(it['display'] for it in items)
        assert os.path.exists(os.path.join(p, 'run.sh')) and json.load(open(os.path.join(p, 'brand.json'), encoding='utf-8'))['handle'] == '@your_handle'
def test_logo_sting_changes_first_frames():
    import cv2
    d = tempfile.mkdtemp(); lg = np.zeros((100, 100, 4), np.uint8); cv2.circle(lg, (50, 50), 45, (255, 200, 0, 255), -1); lp = os.path.join(d, 'l.png'); cv2.imwrite(lp, lg)
    sb = dict(meta=dict(duration=5.0, fps=30, theme={'bg': '#05070C', 'accent': '#00E5FF', 'accent2': '#1E90FF', 'warn': '#FF5050', 'panel': '#0A1222', 'grid': '#0B101C', 'grid_style': 'grid', 'glow': .6, 'particles': 10, 'motion': 1.0, 'bg_style': 'aurora'}, brand='قناة', brand_kit=dict(logo=lp, name='قناة', sting=True)),
              scenes=[dict(start=0, end=5, template='hook', tag='t', icons=['star'], clauses=['a'], text='نص تجريبي', hl=[], seed=1.0, transition='slide', camera='in')],
              sentences=[dict(text='نص تجريبي', start=.3, end=3, words=[dict(w='نص', s=.3, e=1), dict(w='تجريبي', s=1, e=2)])])
    render.setup(sb, 1.0); a = render.frame_at(12); b = render.frame_at(90)      # t=0.4s (sting) vs t=3s
    render._E['sting'] = False; c = render.frame_at(12)
    assert np.abs(a.astype(int) - c.astype(int)).mean() > 2.0          # sting visibly alters the early frame
