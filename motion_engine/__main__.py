import argparse, json, os, sys, time
from . import planner, render as R, verify as V, themes
def main():
    ap = argparse.ArgumentParser(prog='motion_engine', description='Free offline motion-graphics video engine')
    sub = ap.add_subparsers(dest='cmd', required=True)
    for name in ('plan', 'run'):
        p = sub.add_parser(name); p.add_argument('--audio', required=True); p.add_argument('--script', required=True)
        p.add_argument('--theme', default='auto'); p.add_argument('--topic', default=''); p.add_argument('--brand', default=''); p.add_argument('--out', default='out')
        p.add_argument('--fps', type=int, default=30)
        p.add_argument('--asr', choices=['none', 'faster-whisper'], default='none'); p.add_argument('--asr-json', default=None, help='word timings from any ASR tool')
        p.add_argument('--asr-model', default='small'); p.add_argument('--lang', default='ar')
        if name == 'run': p.add_argument('--preview', action='store_true', help='half resolution'); p.add_argument('--jobs', type=int, default=1); p.add_argument('--crf', type=int, default=18)
    r = sub.add_parser('render'); r.add_argument('--plan', required=True); r.add_argument('--audio'); r.add_argument('--out', default='out/video.mp4')
    r.add_argument('--preview', action='store_true'); r.add_argument('--jobs', type=int, default=1); r.add_argument('--frames', type=float, nargs='*'); r.add_argument('--crf', type=int, default=18)
    v = sub.add_parser('verify'); v.add_argument('video'); v.add_argument('audio'); v.add_argument('--preview', action='store_true')
    sub.add_parser('themes')
    a = ap.parse_args()
    if a.cmd == 'themes': print('\n'.join(list(themes.THEMES) + ['auto'])); return
    if a.cmd == 'verify':
        ok, rep = V.verify(a.video, a.audio, .5 if a.preview else 1.0); print('\n'.join(rep)); sys.exit(0 if ok else 1)
    if a.cmd in ('plan', 'run'):
        lines = [l.strip() for l in open(a.script, encoding='utf-8') if l.strip() and not l.startswith('#')]
        from . import asr as _asr
        aw = _asr.get_words(a.asr, a.audio, a.asr_model, a.lang, a.asr_json)
        sb = planner.plan(a.audio, lines, a.theme, a.topic, a.brand, a.fps, asr_words=aw); planner.write_side_files(sb, a.out)
        print('timing source:', sb['meta']['timing_source'])
        print(f"planned {len(sb['scenes'])} scenes -> {a.out}/storyboard.json (edit it, then: render --plan ...)")
        for s in sb['scenes']: print(f"  {s['start']:6.2f}-{s['end']:6.2f}  {s['template']:10s} {s['tag']}")
        if a.cmd == 'plan': return
        plan_path, audio, out, scale, jobs, crf = f"{a.out}/storyboard.json", a.audio, f"{a.out}/video.mp4", .5 if a.preview else 1.0, a.jobs, a.crf
    else:
        sb = json.load(open(a.plan, encoding='utf-8')); audio = a.audio or sb['meta']['audio']; out, scale, jobs, crf = a.out, (.5 if a.preview else 1.0), a.jobs, a.crf
    if a.cmd == 'render' and a.frames: R.render(sb, audio, os.path.splitext(a.out)[0], scale, 1, a.frames); return
    t0 = time.time(); R.render(sb, audio, out, scale, jobs, None, crf); print(f"rendered in {time.time() - t0:.0f}s")
    ok, rep = V.verify(out, audio, scale, sb['meta']['fps']); d = os.path.dirname(out) or '.'
    with open(f"{d}/report.md", 'w', encoding='utf-8') as f:
        f.write("# Verification report\n\n" + '\n'.join(f"- {x}" for x in rep) + "\n\nTiming source: " + str(sb['meta'].get('timing_source')) + "\n")
    print('\n'.join(rep)); sys.exit(0 if ok else 1)
if __name__ == '__main__': main()
