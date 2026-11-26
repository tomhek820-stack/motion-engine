"""Vector icons drawn with OpenCV primitives. draw(img, name, cx, cy, s, col, th)."""
import math, numpy as np, cv2
from .core import AA, rr
def _L(img, a, b, col, th): cv2.line(img, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), col, th, AA)
def _poly(img, pts, col, th, closed=False): cv2.polylines(img, [np.array(pts, np.int32)], closed, col, th, AA)
def mic(i, x, y, s, c, t):
    rr(i, x-26*s, y-62*s, x+26*s, y+14*s, 26*s, c, t); cv2.ellipse(i, (int(x), int(y-4*s)), (int(46*s), int(46*s)), 0, 0, 180, c, t, AA)
    _L(i, (x, y+42*s), (x, y+76*s), c, t); _L(i, (x-28*s, y+76*s), (x+28*s, y+76*s), c, t)
def play(i, x, y, s, c, t):
    cv2.circle(i, (int(x), int(y)), int(62*s), c, t, AA); cv2.fillPoly(i, [np.array([(x-18*s, y-30*s), (x-18*s, y+30*s), (x+32*s, y)], np.int32)], c, AA)
def check(i, x, y, s, c, t): _poly(i, [(x-40*s, y+2*s), (x-12*s, y+32*s), (x+42*s, y-34*s)], c, t+2)
def lock(i, x, y, s, c, t):
    rr(i, x-46*s, y-8*s, x+46*s, y+60*s, 14*s, c, t); cv2.ellipse(i, (int(x), int(y-8*s)), (int(30*s), int(38*s)), 0, 180, 360, c, t, AA)
    cv2.circle(i, (int(x), int(y+26*s)), max(2, int(7*s)), c, -1, AA)
def bolt(i, x, y, s, c, t): _poly(i, [(x+14*s, y-66*s), (x-38*s, y+6*s), (x-4*s, y+6*s), (x-16*s, y+66*s), (x+40*s, y-14*s), (x+6*s, y-14*s)], c, t, True)
def gear(i, x, y, s, c, t):
    cv2.circle(i, (int(x), int(y)), int(34*s), c, t, AA); cv2.circle(i, (int(x), int(y)), int(13*s), c, t, AA)
    for k in range(8):
        a = k*math.pi/4; _L(i, (x+44*s*math.cos(a), y+44*s*math.sin(a)), (x+60*s*math.cos(a), y+60*s*math.sin(a)), c, t+2)
def bulb(i, x, y, s, c, t):
    cv2.ellipse(i, (int(x), int(y-12*s)), (int(38*s), int(38*s)), 0, 135, 405, c, t, AA)
    _L(i, (x-20*s, y+36*s), (x+20*s, y+36*s), c, t); _L(i, (x-14*s, y+52*s), (x+14*s, y+52*s), c, t)
    for a in (-90, -45, -135): _L(i, (x+52*s*math.cos(math.radians(a)), y-12*s+52*s*math.sin(math.radians(a))), (x+68*s*math.cos(math.radians(a)), y-12*s+68*s*math.sin(math.radians(a))), c, t)
def chart(i, x, y, s, c, t):
    _poly(i, [(x-56*s, y-56*s), (x-56*s, y+52*s), (x+58*s, y+52*s)], c, t)
    for k, h in enumerate((30, 58, 88)): rr(i, x-34*s+k*34*s, y+46*s-h*s, x-14*s+k*34*s, y+46*s, 4*s, c, -1)
def shield(i, x, y, s, c, t):
    _poly(i, [(x, y-64*s), (x+50*s, y-44*s), (x+46*s, y+10*s), (x, y+66*s), (x-46*s, y+10*s), (x-50*s, y-44*s)], c, t, True); check(i, x, y, s*0.55, c, t)
def globe(i, x, y, s, c, t):
    cv2.circle(i, (int(x), int(y)), int(58*s), c, t, AA); cv2.ellipse(i, (int(x), int(y)), (int(24*s), int(58*s)), 0, 0, 360, c, max(2, t-2), AA)
    _L(i, (x-58*s, y), (x+58*s, y), c, max(2, t-2)); cv2.ellipse(i, (int(x), int(y-28*s)), (int(50*s), int(14*s)), 0, 0, 360, c, max(2, t-3), AA)
def heart(i, x, y, s, c, t):
    pts = [(x+4.2*s*16*math.sin(a)**3, y-4.2*s*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))+8*s) for a in np.linspace(0, 2*math.pi, 60)]; _poly(i, pts, c, t, True)
def search(i, x, y, s, c, t): cv2.circle(i, (int(x-8*s), int(y-8*s)), int(40*s), c, t, AA); _L(i, (x+22*s, y+22*s), (x+58*s, y+58*s), c, t+2)
def wavei(i, x, y, s, c, t):
    for k, h in enumerate((14, 34, 58, 30, 48, 20, 36)): _L(i, (x-54*s+k*18*s, y-h*s), (x-54*s+k*18*s, y+h*s), c, t)
def user(i, x, y, s, c, t): cv2.circle(i, (int(x), int(y-28*s)), int(26*s), c, t, AA); cv2.ellipse(i, (int(x), int(y+62*s)), (int(52*s), int(48*s)), 0, 180, 360, c, t, AA)
def star(i, x, y, s, c, t): _poly(i, [(x+(62 if k % 2 == 0 else 26)*s*math.cos(-math.pi/2+k*math.pi/5), y+(62 if k % 2 == 0 else 26)*s*math.sin(-math.pi/2+k*math.pi/5)) for k in range(10)], c, t, True)
ICONS = dict(mic=mic, play=play, check=check, lock=lock, bolt=bolt, gear=gear, bulb=bulb, chart=chart, shield=shield,
             globe=globe, heart=heart, search=search, wave=wavei, user=user, star=star)
def draw(img, name, cx, cy, s=1.0, col=(255, 255, 255), th=6): ICONS.get(name, star)(img, cx, cy, s, col, max(2, int(th*min(1.4, max(.6, s)))))
