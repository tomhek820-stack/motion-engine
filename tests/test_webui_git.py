import os, json, stat, subprocess, tempfile, threading, secrets, http.client
from http.server import ThreadingHTTPServer
from urllib.parse import quote
from motion_engine import webui
def _git(cwd, *a): return subprocess.run(['git', *a], cwd=cwd, check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
def _setup():
    base = tempfile.mkdtemp(); bare = os.path.join(base, 'origin.git'); work = os.path.join(base, 'work'); bindir = os.path.join(base, 'bin'); os.makedirs(bindir)
    subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', bare], check=True); subprocess.run(['git', 'clone', '-q', bare, work], check=True, stderr=subprocess.DEVNULL)
    _git(work, 'config', 'user.name', 't'); _git(work, 'config', 'user.email', 't@t'); open(os.path.join(work, 'README.md'), 'w').write('x'); _git(work, 'add', '-A'); _git(work, 'commit', '-q', '-m', 'init'); _git(work, 'push', '-q', '-u', 'origin', 'HEAD')
    log = os.path.join(base, 'gh.log'); gh = os.path.join(bindir, 'gh')
    open(gh, 'w').write(f'''#!/usr/bin/env bash
echo "$@" >> {log}
case "$1 $2" in
 "repo view") echo '{{"visibility":"PUBLIC","nameWithOwner":"me/repo","url":"https://github.com/me/repo"}}';;
 "repo edit") echo ok;;
 "workflow run") echo ok;;
 "run list") echo '[{{"databaseId":123456,"status":"completed","conclusion":"success","url":"https://github.com/me/repo/actions/runs/123456","displayTitle":"render-video","createdAt":"2026-12-01T00:00:00Z"}}]';;
 "run download") while [ $# -gt 0 ]; do [ "$1" = "-D" ] && D="$2"; shift; done; mkdir -p "$D"; echo fakevideo > "$D/video.mp4";;
esac
''')
    os.chmod(gh, 0o755); os.environ['PATH'] = bindir + os.pathsep + os.environ['PATH']
    webui.STATE.update(root=work, token=secrets.token_urlsafe(8), host='127.0.0.1', port=0); os.makedirs(os.path.join(work, 'projects'), exist_ok=True)
    srv = ThreadingHTTPServer(('127.0.0.1', 0), webui.Handler); srv.daemon_threads = True; threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv, work, bare, log
def _req(srv, method, path, body=None):
    c = http.client.HTTPConnection('127.0.0.1', srv.server_address[1], timeout=30); h = {'X-Token': webui.STATE['token']}
    if body is not None: body = json.dumps(body).encode(); h['Content-Type'] = 'application/json'
    c.request(method, path, body, h); r = c.getresponse(); d = r.read(); c.close()
    try: return r.status, json.loads(d)
    except Exception: return r.status, d
def test_push_cloud_run_download_flow():
    old = os.environ['PATH']; srv, work, bare, log = _setup()
    try:
        s, p = _req(srv, 'POST', '/api/project', {'name': 'vid1', 'settings': {'kind': 'ad', 'theme': 'tech', 'music': 'auto', 'voice': 4}}); n = p['name']
        s, info = _req(srv, 'GET', f'/api/git/info?name={n}'); assert info['inside'] and info['changed'] >= 1 and info['visibility'] == 'PUBLIC' and info['repo'] == 'me/repo' and info['branch'] in ('main', 'master')
        open(os.path.join(work, 'projects', n, 'huge.mp4'), 'wb').write(b'0' * 2048); webui.BIG_LIMIT = 1024
        s, r = _req(srv, 'POST', '/api/git/push', {'name': n, 'message': 'test push'}); assert s == 200 and r['ok'] and 'huge.mp4' in r['message'], r
        files = _git(bare, 'ls-tree', '-r', '--name-only', 'HEAD').split(); assert f'projects/{n}/script.txt' in files and f'projects/{n}/project.json' in files and f'projects/{n}/huge.mp4' not in files
        s, r = _req(srv, 'POST', '/api/git/push', {'name': n}); assert s == 200 and 'لا توجد تغييرات' in r['message']
        s, r = _req(srv, 'POST', '/api/cloud/run', {'name': n, 'quality': 'preview'}); assert s == 200
        call = [l for l in open(log).read().splitlines() if l.startswith('workflow run')][-1]; assert 'project=' + n in call and 'quality=preview' in call and 'kind=ad' in call and 'voice=4' in call and 'music=auto' in call
        s, r = _req(srv, 'GET', '/api/cloud/status'); assert s == 200 and r['run']['databaseId'] == 123456 and r['run']['conclusion'] == 'success'
        s, r = _req(srv, 'POST', '/api/cloud/download', {'name': n, 'run_id': 123456}); assert s == 200 and r['url'].endswith('/video.mp4') and os.path.exists(os.path.join(work, 'cloud_' + n, 'video.mp4'))
        assert _req(srv, 'POST', '/api/cloud/download', {'name': n, 'run_id': '1; rm -rf /'})[0] == 500
        s, r = _req(srv, 'POST', '/api/git/private'); assert s == 200
        assert any(l.startswith('repo edit --visibility private') for l in open(log).read().splitlines())
    finally: srv.shutdown(); os.environ['PATH'] = old; webui.BIG_LIMIT = 90 * 1024 * 1024
