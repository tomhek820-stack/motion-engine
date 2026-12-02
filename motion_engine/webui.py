"""Local web UI for Termux: `python -m motion_engine ui` then open http://127.0.0.1:8765 in the phone browser.
Pure standard library. Binds to localhost only by default; every API call needs a per-run random token."""
import os, re, sys, json, time, shutil, secrets, threading, subprocess, mimetypes, shlex
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote, quote
from . import __version__, themes, speech, scaffold

UPLOAD_EXT = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.mp4', '.mov', '.webm', '.mkv', '.m4v', '.mp3', '.wav', '.m4a', '.ogg', '.flac', '.ttf', '.otf'}
MAX_UPLOAD = 500 * 1024 * 1024
DEFAULTS = dict(kind='auto', theme='auto', source='tts', audio_file='', voice=0, speed=1.0, music='auto', sfx=True,
                brand=dict(name='', handle='', accent='', accent2='', logo='', sting=True))
STATE = dict(root='.', token='', host='127.0.0.1', port=8765)
JOB = dict(running=False, name=None, proc=None, log=[], started=0, final=False, stage='', progress=0.0, eta=None, rc=None, checks=[], out=None)
LOCK = threading.Lock()

def clean_name(s):
    s = re.sub(r'[^\w\-\u0600-\u06FF]+', '_', s or '').strip('_')[:40]
    return s if s else None
def clean_file(s):
    s = os.path.basename(s or '').replace(' ', '_'); s = re.sub(r'[^\w.\-\u0600-\u06FF]+', '_', s)
    return s if s and not s.startswith('.') else None
def pdir(name): return os.path.join(STATE['root'], 'projects', name)
def odir(name): return os.path.join(STATE['root'], 'out_' + name)

def kind_of(fn):
    e = os.path.splitext(fn)[1].lower()
    return 'image' if e in ('.png', '.jpg', '.jpeg', '.webp', '.gif') else 'video' if e in ('.mp4', '.mov', '.webm', '.mkv', '.m4v') else 'audio' if e in ('.mp3', '.wav', '.m4a', '.ogg', '.flac') else 'font' if e in ('.ttf', '.otf') else 'other'

def list_files(name):
    d = pdir(name); out = []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if os.path.isfile(p) and os.path.splitext(f)[1].lower() in UPLOAD_EXT: out.append(dict(name=f, kind=kind_of(f), size=os.path.getsize(p)))
    return out

def load_project(name):
    d = pdir(name); sp = os.path.join(d, 'script.txt'); jp = os.path.join(d, 'project.json')
    script = open(sp, encoding='utf-8').read() if os.path.exists(sp) else ''
    st = json.loads(json.dumps(DEFAULTS))
    if os.path.exists(jp):
        try:
            saved = json.load(open(jp, encoding='utf-8')); b = saved.pop('brand', {}); st.update(saved); st['brand'].update(b)
        except Exception: pass
    return dict(name=name, script=script, settings=st, files=list_files(name))

def save_project(name, script, st):
    d = pdir(name); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'script.txt'), 'w', encoding='utf-8').write(script or '')
    merged = json.loads(json.dumps(DEFAULTS)); b = (st or {}).get('brand', {}); merged.update({k: v for k, v in (st or {}).items() if k != 'brand'}); merged['brand'].update(b)
    json.dump(merged, open(os.path.join(d, 'project.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    bk = merged['brand']; kit = dict(sting=bool(bk.get('sting', True)))
    if bk.get('name'): kit['name'] = bk['name']
    if bk.get('handle'): kit['handle'] = bk['handle']
    cols = {k: bk[k] for k in ('accent', 'accent2') if re.fullmatch(r'#[0-9a-fA-F]{6}', bk.get(k) or '')}
    if cols: kit['colors'] = cols
    if bk.get('logo') and os.path.exists(os.path.join(d, bk['logo'])): kit['logo'] = bk['logo']
    json.dump(kit, open(os.path.join(d, 'brand.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return merged

def lint(name):
    sp = os.path.join(pdir(name), 'script.txt'); lines = [l.strip() for l in open(sp, encoding='utf-8') if l.strip() and not l.startswith('#')] if os.path.exists(sp) else []
    lexp = os.path.join(pdir(name), 'pronounce.json'); items = speech.parse_script(lines, speech.load_lexicon(lexp))
    return [dict(display=i['display'], speech=i['speech'], auto=i['auto'], notes=i['notes'], opts=[f'{k}={v}' for k, v in i['opts']]) for i in items]

def build_cmd(name, st, final):
    cmd = [sys.executable, '-u', '-m', 'motion_engine', 'run', '--script', os.path.join('projects', name, 'script.txt'), '--theme', st.get('theme') or 'auto', '--kind', st.get('kind') or 'explainer',
           '--out', 'out_' + name, '--jobs', str(max(1, os.cpu_count() or 1))]
    if st.get('source') == 'file' and st.get('audio_file') and os.path.exists(os.path.join(pdir(name), st['audio_file'])): cmd += ['--audio', os.path.join('projects', name, st['audio_file'])]
    else: cmd += ['--tts', 'supertonic', '--voice', str(int(st.get('voice', 0))), '--speed', str(float(st.get('speed', 1.0)))]
    if st.get('music') and st['music'] != 'none': cmd += ['--music', st['music']]
    if st.get('sfx'): cmd.append('--sfx')
    if not final: cmd.append('--preview')
    return cmd

def _reader(proc):
    for line in proc.stdout:
        line = line.rstrip('\n')
        with LOCK:
            JOB['log'].append(line); JOB['log'] = JOB['log'][-500:]
            m = re.search(r'tts (\d+)/(\d+)', line)
            if m: JOB['stage'] = 'توليد الصوت'; JOB['progress'] = .02 + .18 * int(m.group(1)) / int(m.group(2))
            elif line.startswith('planned'): JOB['stage'] = 'تخطيط المشاهد'; JOB['progress'] = .22
            elif 'mixing audio' in line or line.strip().startswith('audio:'): JOB['stage'] = 'مزج الصوت والموسيقى'; JOB['progress'] = .27
            elif line.startswith('rendering'): JOB['stage'] = 'رسم الإطارات'; JOB['progress'] = .30
            m = re.search(r'frame (\d+)/(\d+).*ETA (\d+)s', line)
            if m: JOB['stage'] = 'رسم الإطارات'; JOB['progress'] = .30 + .65 * int(m.group(1)) / max(1, int(m.group(2))); JOB['eta'] = int(m.group(3))
            if line.startswith('rendered in'): JOB['stage'] = 'فحص الفيديو'; JOB['progress'] = .96; JOB['eta'] = 0
            if line.startswith('[PASS]') or line.startswith('[FAIL]'): JOB['checks'].append(line)
    rc = proc.wait()
    with LOCK:
        JOB['rc'] = rc; JOB['running'] = False; JOB['progress'] = 1.0 if rc == 0 else JOB['progress']; JOB['stage'] = 'اكتمل' if rc == 0 else 'فشل (راجع السجل)'
        vp = os.path.join(odir(JOB['name']), 'video.mp4'); JOB['out'] = vp if os.path.exists(vp) and rc == 0 else None

def start_job(name, final):
    with LOCK:
        if JOB['running']: return False, 'يوجد عمل قيد التنفيذ'
    st = load_project(name)['settings']; cmd = build_cmd(name, st, final)
    env = dict(os.environ, PYTHONUNBUFFERED='1')
    proc = subprocess.Popen(cmd, cwd=STATE['root'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, env=env, start_new_session=True)
    with LOCK: JOB.update(running=True, name=name, proc=proc, log=['$ ' + ' '.join(shlex.quote(c) for c in cmd[3:])], started=time.time(), final=final, stage='بدء', progress=.01, eta=None, rc=None, checks=[], out=None)
    threading.Thread(target=_reader, args=(proc,), daemon=True).start(); return True, ''

def stop_job():
    with LOCK: p = JOB.get('proc'); running = JOB['running']
    if running and p:
        try: os.killpg(os.getpgid(p.pid), 15)
        except Exception: p.terminate()
        return True
    return False

def job_view():
    with LOCK:
        return dict(running=JOB['running'], name=JOB['name'], stage=JOB['stage'], progress=round(JOB['progress'], 3), eta=JOB['eta'], rc=JOB['rc'], checks=list(JOB['checks']), final=JOB['final'],
                    elapsed=int(time.time() - JOB['started']) if JOB['started'] else 0, log=JOB['log'][-120:], has_video=bool(JOB['out']))

def export_video(name):
    src = os.path.join(odir(name), 'video.mp4')
    if not os.path.exists(src): return None
    for d in ('/sdcard/Download', os.path.expanduser('~/storage/downloads')):
        if os.path.isdir(d):
            dst = os.path.join(d, name + '.mp4'); shutil.copyfile(src, dst); return dst
    return None


BIG_LIMIT = 90 * 1024 * 1024      # GitHub rejects files > 100MB
def sh(cmd, timeout=120, cwd=None):
    try:
        p = subprocess.run(cmd, cwd=cwd or STATE['root'], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=timeout)
        return p.returncode, p.stdout.strip()
    except FileNotFoundError: return 127, f'{cmd[0]}: not installed'
    except subprocess.TimeoutExpired: return 124, 'timeout'

def git_info(name):
    info = dict(git=bool(shutil.which('git')), gh=bool(shutil.which('gh')), inside=False)
    if not info['git']: return info
    rc, out = sh(['git', 'rev-parse', '--is-inside-work-tree']); info['inside'] = rc == 0 and out.strip() == 'true'
    if not info['inside']: return info
    info['remote'] = sh(['git', 'remote', 'get-url', 'origin'])[1] if sh(['git', 'remote'])[1].strip() else ''
    info['branch'] = sh(['git', 'rev-parse', '--abbrev-ref', 'HEAD'])[1]
    st = sh(['git', 'status', '--porcelain', '--', f'projects/{name}'])[1]; info['changed'] = len([l for l in st.splitlines() if l.strip()])
    info['visibility'] = None
    if info['gh'] and info['remote']:
        rc, out = sh(['gh', 'repo', 'view', '--json', 'visibility,nameWithOwner,url'], 30)
        if rc == 0:
            try: j = json.loads(out); info.update(visibility=j.get('visibility'), repo=j.get('nameWithOwner'), url=j.get('url'))
            except Exception: pass
    return info

def git_push(name, message):
    d = f'projects/{name}'; full = os.path.join(STATE['root'], d)
    if not os.path.isdir(full): return False, 'المشروع غير موجود'
    big = [f for f in os.listdir(full) if os.path.isfile(os.path.join(full, f)) and os.path.getsize(os.path.join(full, f)) > BIG_LIMIT]
    rc, out = sh(['git', 'add', '-A', '--', d] + [f':(exclude){d}/{f}' for f in big])
    if rc: return False, 'git add: ' + out[-300:]
    if sh(['git', 'diff', '--cached', '--quiet', '--', d])[0] == 0: msg = 'لا توجد تغييرات جديدة للرفع'; committed = False
    else:
        ident = [] if sh(['git', 'config', 'user.name'])[1].strip() else ['-c', 'user.name=motion-engine', '-c', 'user.email=motion-engine@users.noreply.github.com']
        rc, out = sh(['git'] + ident + ['commit', '-q', '-m', (message or f'projects/{name}: update')[:120], '--', d])
        if rc: return False, 'git commit: ' + out[-300:]
        committed = True; msg = 'تم الحفظ'
    rc, out = sh(['git', 'push', '-u', 'origin', 'HEAD'], 600)
    if rc: return False, 'git push: ' + out[-400:]
    return True, msg + (' والرفع إلى GitHub ✓' if True else '') + (f' (تم تجاهل ملفات كبيرة: {", ".join(big)})' if big else '')

def make_private():
    rc, out = sh(['gh', 'repo', 'edit', '--visibility', 'private', '--accept-visibility-change-consequences'], 60); return rc == 0, out[-300:]

def cloud_run(name, st, quality):
    args = ['gh', 'workflow', 'run', 'render.yml', '-f', f'project={name}', '-f', f'quality={quality}']
    if st.get('kind') and st['kind'] != 'auto': args += ['-f', f'kind={st["kind"]}']
    if st.get('theme') and st['theme'] != 'auto': args += ['-f', f'theme={st["theme"]}']
    if st.get('music'): args += ['-f', f'music={st["music"]}']
    if st.get('source') != 'file': args += ['-f', f'voice={int(st.get("voice", 0))}']
    return sh(args, 60)

def cloud_status():
    rc, out = sh(['gh', 'run', 'list', '--workflow', 'render.yml', '--limit', '1', '--json', 'databaseId,status,conclusion,url,displayTitle,createdAt'], 40)
    if rc: return None, out
    try: j = json.loads(out); return (j[0] if j else {}), ''
    except Exception: return None, out[-200:]

def cloud_download(name, run_id):
    if not re.fullmatch(r'\d{3,20}', str(run_id)): return False, 'رقم تشغيل غير صالح'
    d = os.path.join(STATE['root'], 'cloud_' + name); shutil.rmtree(d, ignore_errors=True)
    rc, out = sh(['gh', 'run', 'download', str(run_id), '-n', 'video', '-D', d], 600)
    return (rc == 0 and os.path.exists(os.path.join(d, 'video.mp4'))), out[-300:]

class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *a): pass
    def _q(self): u = urlparse(self.path); return u.path, {k: v[0] for k, v in parse_qs(u.query).items()}
    def _host_ok(self):
        if STATE['host'] not in ('127.0.0.1', 'localhost'): return True
        return (self.headers.get('Host') or '').split(':')[0] in ('127.0.0.1', 'localhost')
    def _token_ok(self, q): return secrets.compare_digest(self.headers.get('X-Token') or q.get('t', ''), STATE['token'])
    def _send(self, code, body=b'', ctype='application/json; charset=utf-8', extra=None):
        if isinstance(body, (dict, list)): body = json.dumps(body, ensure_ascii=False).encode('utf-8')
        elif isinstance(body, str): body = body.encode('utf-8')
        self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-store')
        if self.command in ('POST', 'PUT', 'DELETE') and not getattr(self, '_consumed', False) and int(self.headers.get('Content-Length') or 0) > 0:
            self.send_header('Connection', 'close'); self.close_connection = True      # unread request body would corrupt the next request on a keep-alive socket
        for k, v in (extra or {}).items(): self.send_header(k, v)
        self.end_headers()
        if self.command != 'HEAD': self.wfile.write(body)
    def _err(self, code, msg): self._send(code, dict(error=msg))
    def _body_json(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n > 5_000_000: return {}
        self._consumed = True
        try: return json.loads(self.rfile.read(n) or b'{}')
        except Exception: return {}
    def _serve_file(self, path):
        if not os.path.isfile(path): return self._err(404, 'not found')
        size = os.path.getsize(path); start, end, code = 0, size - 1, 200; rng = self.headers.get('Range')
        if rng and rng.startswith('bytes='):
            try:
                a, b = rng[6:].split(',')[0].split('-', 1)
                if a == '': start = max(0, size - int(b))
                else: start = int(a); end = int(b) if b else size - 1
                end = min(end, size - 1); code = 206
                if start > end or start >= size: return self._send(416, b'', extra={'Content-Range': f'bytes */{size}'})
            except ValueError: start, end, code = 0, size - 1, 200
        ctype = mimetypes.guess_type(path)[0] or 'application/octet-stream'
        self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Accept-Ranges', 'bytes'); self.send_header('Content-Length', str(end - start + 1)); self.send_header('Cache-Control', 'no-store')
        if code == 206: self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
        self.end_headers()
        if self.command == 'HEAD': return
        try:
            with open(path, 'rb') as f:
                f.seek(start); left = end - start + 1
                while left > 0:
                    chunk = f.read(min(65536, left))
                    if not chunk: break
                    self.wfile.write(chunk); left -= len(chunk)
        except (BrokenPipeError, ConnectionResetError): pass
    def do_HEAD(self): self.do_GET()
    def do_GET(self):
        if not self._host_ok(): return self._err(403, 'bad host')
        path, q = self._q()
        if path in ('/', '/index.html'):
            from .webui_html import INDEX
            return self._send(200, INDEX.replace('__TOKEN__', STATE['token']).replace('__VERSION__', __version__), 'text/html; charset=utf-8')
        if not self._token_ok(q): return self._err(403, 'bad token')
        if path == '/api/info':
            try: import sherpa_onnx; tts = True
            except Exception: tts = False
            return self._send(200, dict(version=__version__, themes=list(themes.THEMES) + ['auto'], cpus=os.cpu_count() or 1, tts=tts, root=os.path.abspath(STATE['root'])))
        if path == '/api/projects':
            base = os.path.join(STATE['root'], 'projects'); names = sorted([d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))]) if os.path.isdir(base) else []
            return self._send(200, names)
        if path == '/api/project':
            n = clean_name(q.get('name')); return self._send(200, load_project(n)) if n else self._err(400, 'name')
        if path == '/api/lint':
            n = clean_name(q.get('name')); return self._send(200, lint(n)) if n else self._err(400, 'name')
        if path == '/api/job': return self._send(200, job_view())
        if path == '/api/git/info':
            n = clean_name(q.get('name')); return self._send(200, git_info(n or '_'))
        if path == '/api/cloud/status':
            j, err = cloud_status(); return self._send(200, dict(run=j)) if j is not None else self._err(500, err)
        m = re.fullmatch(r'/files/([^/]+)/([^/]+)', path)
        if m:
            n, f = clean_name(unquote(m.group(1))), clean_file(unquote(m.group(2)))
            return self._serve_file(os.path.join(pdir(n), f)) if n and f else self._err(400, 'bad path')
        m = re.fullmatch(r'/out/([^/]+)/(video\.mp4|report\.md|subtitles\.srt)', path)
        if m:
            n = clean_name(unquote(m.group(1))); return self._serve_file(os.path.join(odir(n), m.group(2))) if n else self._err(400, 'bad path')
        m = re.fullmatch(r'/cloud/([^/]+)/(video\.mp4|report\.md|subtitles\.srt)', path)
        if m:
            n = clean_name(unquote(m.group(1))); return self._serve_file(os.path.join(STATE['root'], 'cloud_' + n, m.group(2))) if n else self._err(400, 'bad path')
        m = re.fullmatch(r'/voices/(voice_\d+\.wav)', path)
        if m: return self._serve_file(os.path.join(STATE['root'], 'voices_ui', m.group(1)))
        return self._err(404, 'not found')
    def do_POST(self):
        if not self._host_ok(): return self._err(403, 'bad host')
        path, q = self._q()
        if not self._token_ok(q): return self._err(403, 'bad token')
        if path == '/api/project':
            b = self._body_json(); n = clean_name(b.get('name'))
            if not n: return self._err(400, 'اسم المشروع غير صالح')
            script = b.get('script')
            if script is None: script = scaffold.TEMPLATES.get((b.get('settings') or {}).get('kind', 'explainer')) or scaffold.TEMPLATES['explainer'] if not os.path.exists(os.path.join(pdir(n), 'script.txt')) else open(os.path.join(pdir(n), 'script.txt'), encoding='utf-8').read()
            save_project(n, script, b.get('settings') or {}); return self._send(200, load_project(n))
        if path == '/api/upload':
            n, f = clean_name(q.get('name')), clean_file(q.get('file')); ln = int(self.headers.get('Content-Length') or 0)
            if not n or not f: return self._err(400, 'bad name')
            if os.path.splitext(f)[1].lower() not in UPLOAD_EXT: return self._err(415, 'نوع الملف غير مدعوم')
            if ln <= 0 or ln > MAX_UPLOAD: return self._err(413, 'الحجم غير مسموح')
            os.makedirs(pdir(n), exist_ok=True); dst = os.path.join(pdir(n), f); tmp = dst + '.part'; left = ln; self._consumed = True
            with open(tmp, 'wb') as out:
                while left > 0:
                    chunk = self.rfile.read(min(262144, left))
                    if not chunk: break
                    out.write(chunk); left -= len(chunk)
            if left: os.remove(tmp); return self._err(400, 'انقطع الرفع')
            os.replace(tmp, dst); return self._send(200, dict(file=f, files=list_files(n)))
        if path == '/api/run':
            b = self._body_json(); n = clean_name(b.get('name'))
            if not n or not os.path.exists(os.path.join(pdir(n), 'script.txt')): return self._err(400, 'احفظ المشروع والنص أولًا')
            ok, msg = start_job(n, bool(b.get('final'))); return self._send(200 if ok else 409, dict(ok=ok, error=msg))
        if path == '/api/stop': return self._send(200, dict(ok=stop_job()))
        if path == '/api/git/push':
            b = self._body_json(); n = clean_name(b.get('name'))
            if not n: return self._err(400, 'name')
            ok, msg = git_push(n, str(b.get('message') or '')); return self._send(200 if ok else 500, dict(ok=ok, message=msg)) if ok else self._err(500, msg)
        if path == '/api/git/private':
            ok, msg = make_private(); return self._send(200, dict(ok=True)) if ok else self._err(500, msg)
        if path == '/api/cloud/run':
            b = self._body_json(); n = clean_name(b.get('name'))
            if not n or not os.path.exists(os.path.join(pdir(n), 'script.txt')): return self._err(400, 'احفظ المشروع ثم ارفعه أولًا')
            rc, out = cloud_run(n, load_project(n)['settings'], 'preview' if b.get('quality') == 'preview' else 'final')
            return self._send(200, dict(ok=True)) if rc == 0 else self._err(500, out[-300:] or 'gh فشل')
        if path == '/api/cloud/download':
            b = self._body_json(); n = clean_name(b.get('name')); ok, out = cloud_download(n, b.get('run_id')) if n else (False, 'name')
            return self._send(200, dict(ok=True, url=f'/cloud/{quote(n)}/video.mp4')) if ok else self._err(500, out or 'تعذّر التنزيل')
        if path == '/api/export':
            n = clean_name(self._body_json().get('name')); dst = export_video(n) if n else None
            return self._send(200, dict(ok=bool(dst), path=dst)) if dst else self._err(404, 'لا يوجد فيديو أو مجلد التنزيل غير متاح (شغّل termux-setup-storage)')
        if path == '/api/voice_sample':
            b = self._body_json(); v = int(b.get('voice', 0)); text = (b.get('text') or 'مرحبا بكم في قناتنا، هذا اختبار للصوت.')[:200]
            cmd = [sys.executable, '-u', '-m', 'motion_engine', 'voice-samples', '--out', 'voices_ui', '--ids', str(v), '--text', text]
            r = subprocess.run(cmd, cwd=STATE['root'], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=600)
            return self._send(200, dict(ok=r.returncode == 0, url=f'/voices/voice_{v}.wav', log=r.stdout[-400:])) if r.returncode == 0 else self._err(500, r.stdout[-300:])
        return self._err(404, 'not found')
    def do_DELETE(self):
        if not self._host_ok(): return self._err(403, 'bad host')
        path, q = self._q()
        if not self._token_ok(q): return self._err(403, 'bad token')
        if path == '/api/file':
            n, f = clean_name(q.get('name')), clean_file(q.get('file')); p = os.path.join(pdir(n), f) if n and f else None
            if p and os.path.isfile(p) and f not in ('script.txt', 'project.json', 'brand.json'): os.remove(p); return self._send(200, dict(files=list_files(n)))
            return self._err(404, 'not found')
        return self._err(404, 'not found')

def serve(root='.', host='127.0.0.1', port=8765, open_browser=True):
    STATE.update(root=os.path.abspath(root), token=secrets.token_urlsafe(16), host=host, port=port); os.makedirs(os.path.join(STATE['root'], 'projects'), exist_ok=True)
    srv = ThreadingHTTPServer((host, port), Handler); srv.daemon_threads = True; url = f'http://127.0.0.1:{port}/'
    print(f'Motion Engine UI v{__version__}\n  open in your browser:  {url}\n  project folder: {STATE["root"]}\n  (Ctrl+C to stop)', flush=True)
    if open_browser:
        for opener in (['termux-open-url', url], ['xdg-open', url]):
            if shutil.which(opener[0]):
                try: subprocess.Popen(opener, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); break
                except Exception: pass
    try: srv.serve_forever()
    except KeyboardInterrupt: print('\nstopped')
