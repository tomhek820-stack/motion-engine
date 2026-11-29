"""Generates placeholder media for projects/pro_demo (fake app screenshots, a logo, a short 'screen recording', brand.json).
Replace these files with your real screenshots / recordings / logo (same names, or edit script.txt)."""
import os, json, sys, subprocess
import numpy as np, cv2
out = sys.argv[1] if len(sys.argv) > 1 else 'projects/pro_demo'; os.makedirs(out, exist_ok=True)
def screen(w, h, seed, title):
    rng = np.random.default_rng(seed); img = np.zeros((h, w, 3), np.uint8)
    for y in range(h): img[y] = (24 + int(30 * y / h), 30 + int(40 * y / h), 60 + int(80 * y / h))
    cv2.rectangle(img, (0, 0), (w, int(h * .08)), (20, 26, 50), -1); cv2.putText(img, title, (24, int(h * .055)), cv2.FONT_HERSHEY_SIMPLEX, h / 900, (255, 255, 255), max(2, h // 400), cv2.LINE_AA)
    for i in range(6):
        y = int(h * (.14 + i * .13)); cv2.rectangle(img, (int(w * .05), y), (int(w * .95), y + int(h * .1)), (40 + int(rng.integers(0, 40)), 70, 120 + int(rng.integers(0, 80))), -1)
        cv2.circle(img, (int(w * .12), y + int(h * .05)), int(h * .03), (0, 200, 255), -1, cv2.LINE_AA); cv2.rectangle(img, (int(w * .2), y + int(h * .03)), (int(w * (.4 + .4 * rng.random())), y + int(h * .045)), (230, 230, 240), -1)
    return img
cv2.imwrite(f'{out}/app.png', screen(540, 1170, 1, 'Motion App')); cv2.imwrite(f'{out}/dash.png', screen(1600, 900, 2, 'Dashboard'))
lg = np.zeros((120, 120, 4), np.uint8); cv2.circle(lg, (60, 60), 52, (255, 200, 0, 255), -1, cv2.LINE_AA); cv2.putText(lg, 'M', (34, 82), cv2.FONT_HERSHEY_SIMPLEX, 2.2, (20, 20, 20, 255), 6, cv2.LINE_AA); cv2.imwrite(f'{out}/logo.png', lg)
subprocess.check_call(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=720x1280:rate=30:duration=4', '-pix_fmt', 'yuv420p', f'{out}/rec.mp4'])
json.dump({"name": "قناة تجريبية", "handle": "@demo_channel", "logo": "logo.png", "colors": {"accent": "#FFB020", "accent2": "#FF5A36"}}, open(f'{out}/brand.json', 'w'), ensure_ascii=False, indent=1)
print('wrote demo media to', out)
