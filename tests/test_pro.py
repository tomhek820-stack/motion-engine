import os, sys, tempfile, subprocess, json, numpy as np
from motion_engine import core, themes, backgrounds, media, templates3, templates2, speech, audio
def _theme(): core.set_theme(themes.pick('tech'))
def test_script_options_grammar():
    it = speech.parse_script(['نص || منطوق @@ template=terminal ## cmd=ls -la | wc -l ## out=ok ## flow=a>b>c'])[0]
    assert it['display'] == 'نص' and it['speech'] == 'منطوق' and it['opts'] == [('template', 'terminal'), ('cmd', 'ls -la | wc -l'), ('out', 'ok'), ('flow', 'a>b>c')]
def test_media_crop_and_device():
    _theme(); img = np.random.randint(0, 255, (1170, 540, 3), np.uint8); out, (x0, y0, sx) = media.crop_to(img, 440, 900, .5, .3, 1.8); assert out.shape == (900, 440, 3) and sx > 0
    bg = backgrounds.frame(1.0, 1, 'aurora'); view = bg[core.SY:core.SY + core.SH]; before = view.copy()
    media.device(view, 'phone', 540, 540, 440, 900, img, (.5, .3, 1.5), 1.0, core.C('accent'), core.C('accent2'), (.1, .1, .5, .2), 1.0); assert (view != before).any()
def test_media_video_clip():
    d = tempfile.mkdtemp(); p = os.path.join(d, 'r.mp4')
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=320x240:rate=30:duration=2', '-pix_fmt', 'yuv420p', p])
    f0 = media.get(p, 0.0); f1 = media.get(p, 0.5); f2 = media.get(p, 0.5); assert f0.shape == (240, 320, 3) and (f0 != f1).any() and (f1 == f2).all()
def test_templates3_and_labelled_templates():
    _theme(); bg = backgrounds.frame(1.0, 1, 'aurora'); d = tempfile.mkdtemp(); p = os.path.join(d, 'a.png')
    import cv2; cv2.imwrite(p, np.random.randint(0, 255, (600, 400, 3), np.uint8))
    x = dict(text='t', icons=['video', 'zap', 'clock', 'sparkles'], clauses=['a', 'b'], num=5, seed=1.0, brand='b', hl=[], media=p, frame='phone', zoom=(.5, .3, 1.6), callout=(.1, .1, .5, .2), caption='cap',
             term=[('cmd', 'pkg install ffmpeg'), ('out', '✓ Done'), ('cmd', 'python3 -m motion_engine run --tts supertonic --voice 3')], nodes=['اكتب', 'اختر', 'انشر'], bars=[('a', 10), ('b', 25), ('c', 40)])
    for name, fn in list(templates3.REGISTRY.items()) + [('flow', templates2.flow), ('chart', templates2.chart)]:
        for tt in (0.0, 0.3, 1.5, 4.0):
            full = bg.copy(); fn(full[core.SY:core.SY + core.SH], tt, 6.0, x)
def test_duck_and_mix_loudness():
    d = tempfile.mkdtemp(); sr = 24000; t = np.arange(int(4 * sr)) / sr; v = np.sin(2 * np.pi * 180 * t) * (t < 1.5) * .4 + np.sin(2 * np.pi * 220 * t) * (t > 3.0) * .4
    import wave; vp = os.path.join(d, 'v.wav'); w = wave.open(vp, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((v * 32767).astype('<i2').tobytes()); w.close()
    vs = audio.load_stereo(vp); g = audio.duck_gain(vs); assert g[int(.8 * audio.SR)] < .4 and g[int(2.5 * audio.SR)] > .8
    out = audio.build_mix(vp, os.path.join(d, 'mix.wav'), [dict(start=0, template='hook'), dict(start=2.0, template='cta', transition='whip')], 'tech', 'tech', True)
    m = audio.load_stereo(out); assert abs(len(m) / audio.SR - 4.0) < .1 and np.abs(m).max() <= 1.0 and np.abs(m).max() > .05
def test_planner_applies_options():
    from motion_engine import planner
    d = tempfile.mkdtemp(); import wave; sr = 24000; t = np.arange(int(5 * sr)) / sr; x = (np.sin(2 * np.pi * 200 * t) * ((t % 2.5) < 1.5) * .4)
    p = os.path.join(d, 'a.wav'); w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
    sb = planner.plan(p, ['مرحبا بكم هنا', 'الأمر التالي هو'], 'tech', '', '', 30, opts=[[('media', 'x.png'), ('frame', 'laptop'), ('zoom', '.3,.4,1.5')], [('cmd', 'ls'), ('out', 'ok')]], base_dir=d)
    s0, s1 = sb['scenes']; assert s0['template'] == 'media' and s0['frame'] == 'laptop' and s0['zoom'] == (.3, .4, 1.5) and s0['media'].startswith(d) and s1['template'] == 'terminal' and s1['term'] == [('cmd', 'ls'), ('out', 'ok')]
