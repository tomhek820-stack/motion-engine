import argparse, json, os, sys, time
from . import planner, render as R, verify as V, themes
def main():
    ap = argparse.ArgumentParser(prog='motion_engine', description='Free offline motion-graphics video engine')
    sub = ap.add_subparsers(dest='cmd', required=True)
    for name in ('plan', 'run'):
        p = sub.add_parser(name); p.add_argument('--audio', default=None); p.add_argument('--script', required=True)
        p.add_argument('--tts', choices=['none', 'supertonic'], default='none'); p.add_argument('--voice', type=int, default=0, help='speaker id 0-9'); p.add_argument('--speed', type=float, default=1.0); p.add_argument('--tts-steps', type=int, default=8); p.add_argument('--tts-model-dir', default=None)
        p.add_argument('--theme', default='auto'); p.add_argument('--topic', default=''); p.add_argument('--brand', default=''); p.add_argument('--out', default='out')
        p.add_argument('--fps', type=int, default=30); p.add_argument('--kind', choices=['auto', 'explainer', 'ad', 'tutorial'], default='explainer', help='video type: auto = inferred from the text')
        p.add_argument('--brand-kit', default=None, help='brand.json (name, logo, colors, font, handle); auto-detected next to the script'); p.add_argument('--lexicon', default=None, help='pronounce.json: word -> spoken form (diacritised Arabic / Latin terms)')
        p.add_argument('--asr', choices=['none', 'faster-whisper'], default='none'); p.add_argument('--asr-json', default=None, help='word timings from any ASR tool')
        p.add_argument('--asr-model', default='small'); p.add_argument('--lang', default='ar')
        p.add_argument('--music', choices=['none', 'auto', 'calm', 'tech', 'upbeat'], default='none', help='generated background music, ducked under the voice'); p.add_argument('--sfx', action='store_true', help='whoosh/ding sound effects'); p.add_argument('--music-level', type=float, default=-18.0)
        if name == 'run': p.add_argument('--preview', action='store_true', help='half resolution'); p.add_argument('--jobs', type=int, default=1); p.add_argument('--crf', type=int, default=18)
    r = sub.add_parser('render'); r.add_argument('--plan', required=True); r.add_argument('--audio'); r.add_argument('--out', default='out/video.mp4')
    r.add_argument('--music', choices=['none', 'auto', 'calm', 'tech', 'upbeat'], default='none'); r.add_argument('--sfx', action='store_true'); r.add_argument('--music-level', type=float, default=-18.0); r.add_argument('--preview', action='store_true'); r.add_argument('--jobs', type=int, default=1); r.add_argument('--frames', type=float, nargs='*'); r.add_argument('--crf', type=int, default=18)
    v = sub.add_parser('verify'); v.add_argument('video'); v.add_argument('audio'); v.add_argument('--preview', action='store_true')
    sp_ = sub.add_parser('speak'); sp_.add_argument('--script', required=True); sp_.add_argument('--out', default='out_tts'); sp_.add_argument('--voice', type=int, default=0)
    sp_.add_argument('--speed', type=float, default=1.0); sp_.add_argument('--tts-steps', type=int, default=8); sp_.add_argument('--lang', default='ar'); sp_.add_argument('--tts-model-dir', default=None)
    vs = sub.add_parser('voice-samples'); vs.add_argument('--text', default='مرحبا بكم في قناتنا، هذا اختبار للصوت.'); vs.add_argument('--out', default='voice_samples'); vs.add_argument('--lang', default='ar'); vs.add_argument('--tts-model-dir', default=None); vs.add_argument('--ids', type=int, nargs='*', default=None)
    sub.add_parser('themes'); sub.add_parser('assets')
    ui = sub.add_parser('ui'); ui.add_argument('--port', type=int, default=8765); ui.add_argument('--host', default='127.0.0.1'); ui.add_argument('--root', default='.'); ui.add_argument('--no-open', action='store_true')
    cl = sub.add_parser('cloud', help='unattended run from a project folder or raw text (used by the GitHub workflow)')
    cl.add_argument('--project', default=''); cl.add_argument('--text', default=''); cl.add_argument('--title', default='video'); cl.add_argument('--kind', default=''); cl.add_argument('--theme', default=''); cl.add_argument('--voice', default='')
    cl.add_argument('--music', default=''); cl.add_argument('--quality', choices=['final', 'preview'], default='final'); cl.add_argument('--brand', default=''); cl.add_argument('--out', default='out'); cl.add_argument('--audio', default=''); cl.add_argument('--tts-model-dir', default=None)
    sub.add_parser('fetch-model')
    nw = sub.add_parser('new'); nw.add_argument('name'); nw.add_argument('--kind', choices=['explainer', 'ad', 'tutorial'], default='explainer')
    sh = sub.add_parser('speech'); sh.add_argument('--script', required=True); sh.add_argument('--lexicon', default=None)
    a = ap.parse_args()
    if a.cmd == 'themes': print('\n'.join(list(themes.THEMES) + ['auto'])); return
    if a.cmd == 'fetch-model':
        from . import tts; print('model at', tts.ensure_model()); return
    if a.cmd == 'cloud':
        from . import cloud; sys.exit(cloud.run(a))
    if a.cmd == 'ui':
        from . import webui; webui.serve(a.root, a.host, a.port, not a.no_open); return
    if a.cmd == 'new':
        from . import scaffold; d = scaffold.create(a.name, a.kind); print(f'created {d}/  (script.txt, brand.json, run.sh)\nedit script.txt, put screenshots/logo next to it, then:  bash {d}/run.sh'); return
    if a.cmd == 'assets':
        from . import assets; f, n = assets.fetch_all(); print(f'fonts ok: {f}/5, lucide icons: {n}'); return
    if a.cmd == 'speech':
        from . import speech; items = speech.parse_script([l.strip() for l in open(a.script, encoding='utf-8') if l.strip() and not l.startswith('#')], speech.load_lexicon(a.lexicon)); print(speech.report(items)); return
    if a.cmd == 'voice-samples':
        from . import tts; tts.voice_samples(a.text, a.out, a.lang, model_dir=a.tts_model_dir, ids=a.ids); print('Listen to the files and pick the voice id (0-9) you like.'); return
    if a.cmd == 'speak':
        from . import tts
        from . import speech as _sp
        lines = [it['speech'] for it in _sp.parse_script([l.strip() for l in open(a.script, encoding='utf-8') if l.strip() and not l.startswith('#')])]
        mp3, b = tts.speak(lines, a.out, a.voice, a.lang, a.speed, a.tts_steps, model_dir=a.tts_model_dir); print('audio:', mp3); return
    if a.cmd == 'verify':
        ok, rep = V.verify(a.video, a.audio, .5 if a.preview else 1.0); print('\n'.join(rep)); sys.exit(0 if ok else 1)
    if a.cmd in ('plan', 'run'):
        from . import speech as _sp, asr as _asr
        raw = [l.strip() for l in open(a.script, encoding='utf-8') if l.strip() and not l.startswith('#')]
        bk = None
        kp = a.brand_kit or os.path.join(os.path.dirname(os.path.abspath(a.script)), 'brand.json')
        if os.path.exists(kp):
            from . import brand as _br; bk = _br.load(kp)
        raw, _split = _sp.auto_lines(raw)
        if _split: print(f'auto-split the text into {len(raw)} scenes')
        if a.kind == 'auto': a.kind = _sp.infer_kind(raw); print('kind inferred from text:', a.kind)
        items = _sp.parse_script(raw, _sp.load_lexicon(a.lexicon)); lines = [it['display'] for it in items]; speech_lines = [it['speech'] for it in items]
        os.makedirs(a.out, exist_ok=True); open(f"{a.out}/speech_report.txt", 'w', encoding='utf-8').write(_sp.report(items) + '\n')
        bounds = None
        if getattr(a, 'tts', 'none') == 'supertonic':
            from . import tts
            os.makedirs(a.out, exist_ok=True); a.audio, bounds = tts.speak(speech_lines, a.out, a.voice, a.lang if hasattr(a, 'lang') else 'ar', a.speed, a.tts_steps, model_dir=a.tts_model_dir)
        if not a.audio: sys.exit('provide --audio or --tts supertonic')
        aw = _asr.get_words(a.asr, a.audio, a.asr_model, a.lang, a.asr_json)
        sb = planner.plan(a.audio, lines, a.theme, a.topic, a.brand, a.fps, asr_words=aw, sentence_bounds=bounds, kind=a.kind, opts=[it['opts'] for it in items], base_dir=os.path.dirname(os.path.abspath(a.script)), brand_kit=bk); planner.write_side_files(sb, a.out)
        print('timing source:', sb['meta']['timing_source'])
        print(f"planned {len(sb['scenes'])} scenes -> {a.out}/storyboard.json (edit it, then: render --plan ...)")
        for s in sb['scenes']: print(f"  {s['start']:6.2f}-{s['end']:6.2f}  {s['template']:10s} {s['tag']}")
        if a.cmd == 'plan': return
        plan_path, audio, out, scale, jobs, crf = f"{a.out}/storyboard.json", a.audio, f"{a.out}/video.mp4", .5 if a.preview else 1.0, a.jobs, a.crf
    else:
        sb = json.load(open(a.plan, encoding='utf-8')); audio = a.audio or sb['meta']['audio']; out, scale, jobs, crf = a.out, (.5 if a.preview else 1.0), a.jobs, a.crf
    if a.cmd == 'render' and a.frames: R.render(sb, audio, os.path.splitext(a.out)[0], scale, 1, a.frames); return
    mixed = False; voice = audio
    if getattr(a, 'music', 'none') != 'none' or getattr(a, 'sfx', False):
        from . import audio as _au
        mixp = os.path.join(os.path.dirname(out) or '.', 'mix.wav'); print('mixing audio (music=%s, sfx=%s) ...' % (a.music, a.sfx), flush=True)
        _au.build_mix(audio, mixp, sb['scenes'], a.music, sb['meta'].get('theme_name', 'tech'), a.sfx, a.music_level); audio = mixp; mixed = True
    t0 = time.time(); R.render(sb, audio, out, scale, jobs, None, crf); print(f"rendered in {time.time() - t0:.0f}s")
    ok, rep = V.verify(out, voice, scale, sb['meta']['fps'], mixed); d = os.path.dirname(out) or '.'
    with open(f"{d}/report.md", 'w', encoding='utf-8') as f:
        f.write("# Verification report\n\n" + '\n'.join(f"- {x}" for x in rep) + "\n\nTiming source: " + str(sb['meta'].get('timing_source')) + "\n")
    print('\n'.join(rep)); sys.exit(0 if ok else 1)
if __name__ == '__main__': main()
