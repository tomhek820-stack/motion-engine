"""`python -m motion_engine cloud ...`: one command for CI / unattended runs. Works from a project folder OR from raw text only.
Priority for every choice: explicit option > projects/NAME/project.json > automatic."""
import os, re, sys, json, subprocess
from . import speech, scaffold

def _clean(s, default):
    s = re.sub(r'[^\w\-\u0600-\u06FF]+', '_', s or '').strip('_')[:40]; return s or default

def prepare(a):
    """Returns (script_path, settings dict). Creates projects/_cloud_<title>/ when only text is given."""
    st = dict(kind='', theme='', voice=0, speed=1.0, music='', sfx=True, source='tts', audio_file='')
    if a.text and a.text.strip():
        name = '_cloud_' + _clean(a.title, 'video'); d = os.path.join('projects', name); os.makedirs(d, exist_ok=True)
        raw = [l.strip() for l in a.text.replace('\\n', '\n').splitlines() if l.strip()]; lines = speech.split_sentences(raw[0]) if len(raw) == 1 else speech.auto_lines(raw)[0]
        open(os.path.join(d, 'script.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
        if a.brand: json.dump({"name": a.brand, "sting": False}, open(os.path.join(d, 'brand.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    else:
        name = _clean(a.project, ''); d = os.path.join('projects', name)
        if not name or not os.path.exists(os.path.join(d, 'script.txt')): raise SystemExit(f"project not found: projects/{name}/script.txt (or pass --text)")
        jp = os.path.join(d, 'project.json')
        if os.path.exists(jp):
            try: saved = json.load(open(jp, encoding='utf-8')); saved.pop('brand', None); st.update(saved)
            except Exception: pass
    return os.path.join(d, 'script.txt'), st

def build(a):
    script, st = prepare(a)
    lines = [l.strip() for l in open(script, encoding='utf-8') if l.strip() and not l.startswith('#')]
    kind = a.kind or st.get('kind') or 'auto'
    if kind == 'auto': kind = speech.infer_kind(lines)
    theme = a.theme or st.get('theme') or 'auto'; music = a.music or st.get('music') or 'auto'
    cmd = [sys.executable, '-u', '-m', 'motion_engine', 'run', '--script', script, '--theme', theme, '--kind', kind, '--out', a.out, '--jobs', str(max(1, os.cpu_count() or 1)), '--music', music]
    if st.get('sfx', True): cmd.append('--sfx')
    audio = a.audio or (os.path.join(os.path.dirname(script), st['audio_file']) if st.get('source') == 'file' and st.get('audio_file') and os.path.exists(os.path.join(os.path.dirname(script), st['audio_file'])) else '')
    if audio: cmd += ['--audio', audio]
    else:
        voice = a.voice if a.voice not in (None, '') else st.get('voice', 0); cmd += ['--tts', 'supertonic', '--voice', str(int(voice)), '--speed', str(float(st.get('speed', 1.0)))]
        if a.tts_model_dir: cmd += ['--tts-model-dir', a.tts_model_dir]
    if a.quality == 'preview': cmd.append('--preview')
    return cmd, kind, theme, music

def run(a):
    cmd, kind, theme, music = build(a)
    print(f"cloud: kind={kind} theme={theme} music={music} quality={a.quality}\n$ {' '.join(cmd[3:])}", flush=True)
    return subprocess.call(cmd, stdin=subprocess.DEVNULL)
