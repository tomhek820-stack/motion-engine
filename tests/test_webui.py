import os, re, json, threading, tempfile, http.client, secrets
from http.server import ThreadingHTTPServer
from urllib.parse import quote
from motion_engine import webui
def _start():
    root = tempfile.mkdtemp(); webui.STATE.update(root=root, token=secrets.token_urlsafe(8), host='127.0.0.1', port=0); os.makedirs(os.path.join(root, 'projects'))
    srv = ThreadingHTTPServer(('127.0.0.1', 0), webui.Handler); srv.daemon_threads = True; threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv, root
def _req(srv, method, path, body=None, headers=None, token=True):
    c = http.client.HTTPConnection('127.0.0.1', srv.server_address[1], timeout=10); h = dict(headers or {})
    if token: h['X-Token'] = webui.STATE['token']
    if isinstance(body, (dict, list)): body = json.dumps(body).encode(); h['Content-Type'] = 'application/json'
    c.request(method, path, body, h); r = c.getresponse(); data = r.read(); c.close()
    try: return r.status, json.loads(data), r
    except Exception: return r.status, data, r
def test_security_and_projects():
    srv, root = _start()
    try:
        s, html, _ = _req(srv, 'GET', '/', token=False); assert s == 200 and webui.STATE['token'].encode() in html
        assert _req(srv, 'GET', '/api/info', token=False)[0] == 403
        assert _req(srv, 'GET', '/api/info', headers={'Host': 'evil.example'})[0] == 403
        s, p, _ = _req(srv, 'POST', '/api/project', {'name': 'مشروع تجريبي!', 'settings': {'kind': 'ad'}}); assert s == 200 and p['name'] == 'مشروع_تجريبي' and 'script' in p and p['settings']['kind'] == 'ad'
        n = quote(p['name'])
        s, _, _ = _req(srv, 'POST', f'/api/upload?name={n}&file=a.png', b'\x89PNG' + b'0' * 5000); assert s == 200
        assert _req(srv, 'POST', f'/api/upload?name={n}&file=evil.sh', b'x')[0] == 415
        _req(srv, 'POST', f'/api/upload?name={n}&file=..%2F..%2Fescape.png', b'\x89PNG' + b'0' * 50); assert not os.path.exists(os.path.join(root, 'escape.png')) and not os.path.exists(os.path.join(os.path.dirname(root), 'escape.png'))
        s, body, r = _req(srv, 'GET', f'/files/{n}/a.png', headers={'Range': 'bytes=0-9'}); assert s == 206 and len(body) == 10 and r.getheader('Content-Range').startswith('bytes 0-9/')
        assert _req(srv, 'GET', f'/files/{n}/..%2F..%2Fx')[0] in (400, 404)
        _req(srv, 'POST', '/api/project', {'name': p['name'], 'script': 'سطر أول 80% GitHub\nسطر ثان || سَطْرٌ ثَانٍ @@ template=cta', 'settings': dict(p['settings'], brand=dict(p['settings']['brand'], name='قناة', accent='#112233', logo='a.png'))})
        kit = json.load(open(os.path.join(root, 'projects', p['name'], 'brand.json'), encoding='utf-8')); assert kit['name'] == 'قناة' and kit['colors']['accent'] == '#112233' and kit['logo'] == 'a.png'
        lint = _req(srv, 'GET', f'/api/lint?name={n}')[1]; assert 'ثمانين بالمئة' in lint[0]['speech'] and lint[1]['speech'] == 'سَطْرٌ ثَانٍ' and lint[1]['opts'] == ['template=cta']
        cmd = webui.build_cmd(p['name'], webui.load_project(p['name'])['settings'], False); assert '--preview' in cmd and '--tts' in cmd and cmd[cmd.index('--kind') + 1] == 'ad'
    finally: srv.shutdown()
