"""Quality gates. Returns (ok, report_lines)."""
import json, subprocess, re, numpy as np
def _probe(path):
    o = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,duration', '-of', 'json', path])
    return json.loads(o)['streams']
def _pcm(path, sr=24000):
    return np.frombuffer(subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-']), np.float32)
def _lufs(video):
    o = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', video, '-af', 'ebur128=peak=true', '-f', 'null', '-'], stderr=subprocess.PIPE, text=True).stderr
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', o); p = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)
    return (float(m[-1]) if m else None), (float(p[-1]) if p else None)

def verify(video, audio, scale=1.0, fps=30, mixed=False):
    rep, ok = [], True
    def chk(name, cond, detail=''):
        nonlocal ok; ok &= bool(cond); rep.append(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")
    st = _probe(video); v = next(s for s in st if s['codec_type'] == 'video'); a = next((s for s in st if s['codec_type'] == 'audio'), None)
    w, h = int(1080 * scale) // 2 * 2, int(1920 * scale) // 2 * 2
    chk('dimensions', (v['width'], v['height']) == (w, h), f"{v['width']}x{v['height']} expected {w}x{h}")
    num, den = map(int, v['r_frame_rate'].split('/')); chk('fps', abs(num / den - fps) < .01, f"{num / den:.2f}")
    chk('codec', v['codec_name'] == 'h264', v['codec_name']); chk('has audio', a is not None)
    ad = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', audio]))
    vd = float(v['duration']); chk('duration vs audio', abs(vd - ad) <= 1.5 / fps + .03, f"video {vd:.3f}s audio {ad:.3f}s")
    x, y = _pcm(audio), _pcm(video); n = min(len(x), len(y)); x, y = x[:n], y[:n]
    if n > 0 and x.std() > 0 and y.std() > 0:
        c = float(np.corrcoef(x, y)[0, 1]); thr = .85 if mixed else .99; chk(f'voice preserved (correlation >= {thr})', c >= thr, f"{c:.5f}")
    if mixed:
        li, pk = _lufs(video); chk('loudness -18..-14 LUFS', li is not None and -18 <= li <= -14, f"{li} LUFS, peak {pk} dBFS")
    bl = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', video, '-vf', 'blackdetect=d=0.3:pix_th=0.04', '-an', '-f', 'null', '-'], stderr=subprocess.PIPE, text=True).stderr
    chk('no black frames', 'black_start' not in bl)
    fz = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', video, '-vf', 'freezedetect=n=-60dB:d=0.6', '-an', '-f', 'null', '-'], stderr=subprocess.PIPE, text=True).stderr
    chk('no frozen segments > 0.6s', 'freeze_start' not in fz)
    return ok, rep
