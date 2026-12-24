"""All scenery: each scene = far (parallax .25), mid (.55) and ground (1.0) layers."""
import math, random, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
import font
VW, VH, FY = 256, 224, 140
BAY = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def c(s): return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))+(255,)
def mix(a, b, t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))+(255,)

class Lay:
    def __init__(s, w, h=VH): s.w, s.h = w, h; s.im = Image.new('RGBA', (w, h)); s.d = ImageDraw.Draw(s.im)
    def r(s, x, y, w, h, col):
        if w > 0 and h > 0: s.d.rectangle((x, y, x+w-1, y+h-1), fill=c(col) if isinstance(col, str) else col)
    def e(s, x, y, rx, ry, col): s.d.ellipse((x-rx, y-ry, x+rx, y+ry), fill=c(col) if isinstance(col, str) else col)
    def p(s, pts, col): s.d.polygon(pts, fill=c(col) if isinstance(col, str) else col)
    def l(s, pts, col, w=1): s.d.line(pts, fill=c(col) if isinstance(col, str) else col, width=w)
    def dot(s, x, y, col):
        if 0 <= x < s.w and 0 <= y < s.h: s.im.putpixel((int(x), int(y)), c(col) if isinstance(col, str) else col)
    def t(s, x, y, st, col, k=1, sh=None, center=False):
        if center: x -= font.width(st, k)//2
        if sh: font.text(lambda a, b: s.dot(a, b, sh), x+1, y+1, st, k)
        font.text(lambda a, b: s.dot(a, b, col), x, y, st, k)
    def grad(s, y0, y1, cols, x0=0, x1=None):
        cols = [c(q) for q in cols]; n = len(cols)-1; px = s.im.load()
        for y in range(y0, y1):
            f = (y-y0)/(y1-y0)*n; i = min(n-1, int(f)); f -= i
            f = round(f*4)/4 if False else f
            for x in range(x0, x1 or s.w):
                # quantise into 4 sub-steps, ordered-dither between them
                g = f*4; b = int(g); g -= b
                k = b+(1 if g > (BAY[y & 3][x & 3]+.5)/16 else 0)
                px[x, y] = mix(cols[i], cols[i+1], k/4)

def cloud(L, x, y, s, a='ffffff', b='d0dcf0', r=None):
    r = r or random
    for k in range(6): L.e(x+(k-2.5)*s*.55, y+s*.12+r.random()*2, s*.42, s*.26, b)
    for k in range(5): L.e(x+(k-2)*s*.5, y-r.random()*s*.18-(2-abs(k-2))*s*.1, s*.36, s*.27, a)
def building(L, x, w, top, base, col, sh, win, lit=None, step=4, r=random, dens=.5):
    L.r(x, top, w, base-top, col); L.r(x+w-max(2, w//5), top, max(2, w//5), base-top, sh)
    for yy in range(top+4, base-3, step+1):
        for xx in range(x+2, x+w-3, step): L.r(xx, yy, 2, 2, (lit if lit and r.random() < dens else win))
def chicago(L, x, base, k, col, sh, win, lit=None, seed=1, dens=.5):
    """Recognisable skyline: Willis, Aon, Crain diamond, Hancock plus filler."""
    r = random.Random(seed); H = lambda v: int(base-v*k)
    for i in range(16): w = int((9+r.random()*9)*k); building(L, int(x+i*15*k), w, H(28+r.random()*34), base, col, sh, win, lit, r=r, dens=dens)
    w = x+int(30*k)                                        # Willis Tower
    for a, b, h in ((0, 20, 70), (3, 14, 92), (6, 9, 108)): building(L, w+int(a*k), int(b*k), H(h), base, sh, sh, win, lit, r=r, dens=dens)
    for a in (8, 12): L.l([(w+int(a*k), H(108)), (w+int(a*k), H(126))], col)
    building(L, x+int(92*k), int(13*k), H(96), base, col, sh, win, lit, r=r, dens=dens)      # Aon
    w = x+int(118*k); building(L, w, int(16*k), H(70), base, col, sh, win, lit, r=r, dens=dens); L.p([(w, H(70)), (w+int(16*k), H(88)), (w+int(16*k), H(66)), (w, H(58))], mix(c(col), (255, 255, 255), .4))  # Crain
    w = x+int(190*k); L.p([(w, base), (w+int(5*k), H(98)), (w+int(17*k), H(98)), (w+int(22*k), base)], sh)     # Hancock
    for q in range(4): y0, y1 = H(q*24), H(q*24+24); L.l([(w+2+q, y0), (w+int(19*k)-q, y1)], win); L.l([(w+int(19*k)-q, y0), (w+2+q, y1)], win)
    for a in (8, 14): L.l([(w+int(a*k), H(98)), (w+int(a*k), H(122))], sh)
def mounts(L, base, hgt, cols, seed, step=34, snow=None, jag=.45):
    r = random.Random(seed); pts = [(-20, base)]; x = -20; pk = []
    up = True
    while x < L.w+40: h = hgt*(.55+r.random()*.45) if up else hgt*(.2+r.random()*.3); pts.append((x, base-h)); pk.append((x, base-h, up)); up = not up; x += step*(.6+r.random()*.7)
    L.p(pts+[(L.w+40, base)], cols[0])
    for i, (x, y, u) in enumerate(pk):
        if not u or i+1 >= len(pk) or i == 0: continue
        nx, ny, _ = pk[i+1]; px, py, _ = pk[i-1]
        L.p([(x, y), (nx, ny), (nx, base), (x+(nx-x)*.35, base), (x-3, (y+base)/2)], cols[1])
        if snow:
            t = .42; L.p([(x, y), (x+(nx-x)*t, y+(ny-y)*t), (x+(nx-x)*t*.6, y+(ny-y)*t*.75), (x+2, y+(base-y)*.3), (x-(x-px)*t*.5, y+(py-y)*t*.6), (x-(x-px)*t, y+(py-y)*t)], snow[0]); L.p([(x, y), (x+(nx-x)*t, y+(ny-y)*t), (x+(nx-x)*t*.6, y+(ny-y)*t*.75), (x+2, y+(base-y)*.3)], snow[1])
def tree(L, x, y, s, cols, trunk='5a3a28', r=random):
    L.r(x-max(1, s//9), y-int(s*.5), max(2, s//5), int(s*.5), trunk)
    for k, col in enumerate(cols):
        for q in range(7-k*2): a = r.random()*6.28; d = r.random()*s*.28; L.e(x+math.cos(a)*d-k*s*.05, y-s*.72+math.sin(a)*d*.8-k*s*.08, s*(.24-.045*k), s*(.21-.04*k), col)
def pine(L, x, y, s, a='1c4a3c', b='2c6a50', snow=None, lights=False, r=random):
    L.r(x-1, y-4, 3, 4, '4a2c20')
    for k in range(4):
        w = s*(.34-.065*k); t = y-3-k*s*.21; L.p([(x-w, t), (x+w, t), (x, t-s*.34)], a); L.p([(x-w, t), (x-w*.1, t), (x, t-s*.34)], b)
        if snow: L.p([(x-w*.55, t-s*.13), (x+w*.35, t-s*.15), (x, t-s*.34)], snow)
    if lights:
        for k in range(int(s/3)): yy = r.random(); L.r(int(x+(r.random()-.5)*s*.55*(1-yy*.8)), int(y-6-yy*s*.8), 2, 2, r.choice(['ff5050', 'ffe060', '60d0ff', '70f080', 'ff90e0']))
        L.e(x, y-s*.98, 2.4, 2.4, 'ffe060')
def bare(L, x, y, s, col, snow=None, r=random):
    def br(x, y, a, l, w):
        x2, y2 = x+math.cos(a)*l, y+math.sin(a)*l; L.l([(x, y), (x2, y2)], col, max(1, int(w)))
        if snow and abs(math.cos(a)) > .3: L.l([(x, y-1), (x2, y2-1)], snow)
        if l > s*.09:
            for q in (-1, 1): br(x2, y2, a+q*(.3+r.random()*.35), l*.68, w*.6)
    br(x, y, -1.57, s*.36, s/14)
def water(L, y0, y1, cols, spark='ffffff', seed=3, n=60):
    L.grad(y0, y1, cols); r = random.Random(seed)
    for _ in range(n*L.w//256): y = y0+int((r.random()**1.4)*(y1-y0)); w = 2+int(r.random()*8*(y-y0+6)/(y1-y0+6)); L.r(int(r.random()*L.w), y, w, 1, spark if r.random() < .4 else cols[0])
def crowd(L, y, x0, x1, n, seed, hats=True, signs=(), s=1.0, coats=None, cheer=.3):
    r = random.Random(seed); coats = coats or ['3a4a6c', '5a3a4c', '2e5a54', '6c4a34', '45455c', '7a3040', '34527c', '50603c']
    sk = ['f3bb92', 'd8946f', 'a8694a', '7c4a34', 'ffdcb8']; hc = ['e04858', '40b0a0', 'f0a030', '6c50c0', 'f0f0f8', '3060b0', 'f070a0']; hr = ['3a2418', '6c442a', 'c89858', '1c1820', '9c4a24']
    ps = sorted([(r.randrange(2), x0+(i+.5)*(x1-x0)/n+r.uniform(-3, 3)) for i in range(n)])
    si = 0
    for row, x in ps:
        x = int(x); yy = y-(1-row)*int(8*s); h = int((30+r.random()*6)*s); w = int(6.5*s); ct = c(r.choice(coats)); dk = mix(ct, (20, 16, 40), .35); k = c(r.choice(sk))
        if row == 0: ct = mix(ct, (60, 60, 90), .25)
        up = r.random() < cheer
        if signs and r.random() < .3:
            t = signs[si % len(signs)]; si += 1; tw = max(font.width(q) for q in t)+6; th = len(t)*9+3; sy = yy-h-th-int(12*s); L.l([(x+2, yy-h), (x+2, sy+th)], 'a87c4c', 2)
            bg = r.choice(['fff8e8', 'c89a68', 'ffffff', 'f8e070']); L.r(x+2-tw//2-1, sy-1, tw+2, th+2, '1c1424'); L.r(x+2-tw//2, sy, tw, th, bg)
            for j, q in enumerate(t): L.t(x+3, sy+2+j*9, q, r.choice(['c02030', '202040', '2040a0']), center=True)
        elif up:
            for q in (-1, 1): L.l([(x+q*w, yy-h+int(14*s)), (x+q*(w+3), yy-h-int(3*s))], dk, 3); L.r(x+q*(w+3)-1, yy-h-int(5*s), 3, 3, k)
        L.e(x, yy-h+int(16*s), w+1, int(7*s), ct); L.r(x-w-1, yy-h+int(16*s), 2*w+3, h-int(16*s), ct); L.r(x+w-1, yy-h+int(16*s), 3, h-int(16*s), dk)
        L.e(x, yy-h+int(5*s), int(4.6*s), int(5.4*s), k)
        if hats: H = r.choice(hc); L.e(x, yy-h+int(1*s), int(5*s), int(4*s), H); L.r(x-int(5*s), yy-h+int(1*s), int(10*s)+1, int(3*s), mix(c(H), (255, 255, 255), .25)); (L.e(x, yy-h-int(4*s), 2, 2, 'ffffff') if r.random() < .5 else None)
        else: H = r.choice(hr); L.e(x, yy-h+int(1.5*s), int(5*s), int(3.6*s), H); (L.r(x-int(5*s), yy-h+1, 3, int(9*s), H) if r.random() < .5 else None)
def lamp(L, x, y, h=52, col='2c3444', glow='fff0b0', snow=False):
    L.r(x-1, y-h, 3, h, col); L.r(x-3, y-5, 7, 5, col); L.r(x-4, y-h-9, 9, 9, col); L.r(x-3, y-h-8, 7, 7, glow); L.r(x-5, y-h-11, 11, 2, 'ffffff' if snow else col)
def flag(L, x, y, h, cols, w=16):
    L.r(x, y-h, 1, h, 'd0d4e0')
    for i, q in enumerate(cols): L.p([(x+1, y-h+i*3), (x+w, y-h+i*3+2), (x+w, y-h+i*3+5), (x+1, y-h+i*3+3)], q)
def usa(L, x, y, h): flag(L, x, y, h, ['d83040', 'ffffff', 'd83040', 'ffffff']); L.r(x+1, y-h, 6, 6, '2848a0')
def floor(L, y0, cols, kind='slab', line=None, seed=5, gap=44):
    """Receding floor with perspective seams."""
    L.grad(y0, VH, cols); r = random.Random(seed); line = line or cols[-1]
    if kind in ('slab', 'tile', 'plank'):
        ys = {'slab': [0, 7, 18, 34, 56], 'tile': [0, 5, 12, 21, 32, 46, 63], 'plank': [0, 4, 9, 16, 25, 36, 50, 67]}[kind]
        for y in ys: L.r(0, y0+y, L.w, 1, line)
        if kind != 'plank':
            for x in range(-120, L.w+120, gap): L.l([(x+20, y0), (x-22, VH)], line)
        else:
            for a, b in zip(ys, ys[1:]+[VH-y0]):
                for x in range(r.randrange(60), L.w, 70): L.r(x+r.randrange(30), y0+a, 1, b-a, line)
    if kind == 'cobble':
        y = y0+1; k = 0
        while y < VH:
            h = 3+k//2; w = 9+k*2
            for x in range(-(k % 2)*w//2, L.w, w): L.d.rectangle((x, y, x+w-2, y+h-2), fill=mix(c(cols[0]), c(cols[-1]), r.random()*.7))
            y += h; k += 1
    if kind in ('sand', 'grass', 'dirt', 'snow'):
        for _ in range(L.w): x, y = r.randrange(L.w), y0+int(r.random()*(VH-y0)); q = line if r.random() < .6 else cols[0]; L.r(x, y, 1+r.randrange(3) if kind != 'grass' else 1, 1 if kind != 'grass' else 1+r.randrange(3), q)
def shadow_edge(L, y, col, h=3): L.r(0, y, L.w, h, col)
def rail(L, x0, x1, y, h, col, hi, n=12):
    for x in range(x0, x1, n): L.r(x, y-h, 2, h, col)
    L.r(x0, y-h, x1-x0, 2, hi); L.r(x0, y-h//2, x1-x0, 1, col)
def coaster(L, pts, base, track, sup, wid=3, every=12, car=None):
    P = []
    for i in range(len(pts)-1):    # Catmull-Rom
        p0, p1, p2, p3 = pts[max(0, i-1)], pts[i], pts[i+1], pts[min(len(pts)-1, i+2)]
        for k in range(24): t = k/24; P.append(tuple(.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t**3) for j in (0, 1)))
    lx = -99
    for x, y in P:
        if abs(x-lx) >= every: L.l([(x, y), (x, base)], sup); L.l([(x, y+4), (x+every*.6, base)], sup); lx = x
    L.l(P, track, wid); L.l([(x, y-2) for x, y in P], mix(c(track), (255, 255, 255), .5), 1)
    if car is not None:
        for k in range(5): x, y = P[min(len(P)-1, int(car*len(P))+k*4)]; L.r(int(x)-3, int(y)-7, 6, 5, ['ffd040', 'e04040'][k % 2]); L.r(int(x)-1, int(y)-9, 3, 3, 'f3bb92')
def bunting(L, x0, x1, y, cols, sag=8, n=9):
    k = (x1-x0)/n
    for i in range(int(k*0)+n): x = x0+i*k; s = lambda u: y+sag*4*(u*(1-u)); a, b = i/n, (i+1)/n; L.l([(x, s(a)), (x+k, s(b))], 'f0f0f8'); L.p([(x+1, s(a)+1), (x+k-1, s(b)+1), (x+k/2, s((a+b)/2)+k*.7)], cols[i % len(cols)])
def xlights(L, x0, x1, y, sag=6, n=12, seed=0):
    cs = ['ff5050', 'ffe060', '60d0ff', '70f080', 'ff90e0']
    for i in range(n+1): u = i/n; X, Y = x0+(x1-x0)*u, y+sag*4*u*(1-u); (L.l([(px, py), (X, Y)], '2c4038') if i else None); px, py = X, Y; L.r(int(X)-1, int(Y)+1, 3, 3, cs[(i+seed) % 5]); L.dot(int(X), int(Y)+1, 'ffffff')
def sign(L, x, y, lines, bg='6c4428', fg='fff0c0', post=True, k=1, hi='9c6840', h=30):
    w = max(font.width(s, k) for s in lines)+10; hh = len(lines)*(8*k+1)+5
    if post: [L.r(x+q, y-h, 3, h, '4a2c20') for q in (-w//2+4, w//2-7)]
    L.r(x-w//2-1, y-h-hh-1, w+2, hh+2, '1c1424'); L.r(x-w//2, y-h-hh, w, hh, bg); L.r(x-w//2, y-h-hh, w, 2, hi)
    for i, s in enumerate(lines): L.t(x, y-h-hh+4+i*(8*k+1), s, fg, k, '1c1424', True)
def table(L, x, y, cloth='ffffff', sh='c4c8d8', items=True):
    L.p([(x-18, y-17), (x+18, y-17), (x+21, y), (x-21, y)], cloth); [L.p([(x+q, y-16), (x+q+3, y-16), (x+q+4, y), (x+q-1, y)], sh) for q in (-12, 0, 11)]; L.e(x, y-17, 19, 4, 'fff8f0')
def tent(L, x, y, w, h, a, b, flagc='ffd040'):
    n = 8
    for i in range(n): x0 = x-w/2+i*w/n; L.p([(x, y-h), (x-w*.62+i*w*1.24/n, y-h*.55), (x-w*.62+(i+1)*w*1.24/n, y-h*.55)], (a, b)[i % 2]); L.r(int(x0), int(y-h*.55), int(w/n)+1, int(h*.55), (a, b)[i % 2]); L.e(x-w*.62+(i+.5)*w*1.24/n, y-h*.55, w*1.24/n/2, 3, (a, b)[i % 2])
    L.r(x-w//9, y-int(h*.42), w*2//9, int(h*.42), '2a1c2c'); L.r(x, y-h-10, 1, 10, '4a3428'); L.p([(x+1, y-h-10), (x+11, y-h-7), (x+1, y-h-4)], flagc)
def arch(L, x, y, w, h, col): L.r(x, y-h+w//2, w, h-w//2, col); L.e(x+w/2-.5, y-h+w//2, w/2-.5, w/2, col)
def dome(L, x, y, r, col, sh, hi): L.d.pieslice((x-r, y-r*.92, x+r, y+r*.92), 180, 360, fill=c(col)); L.d.pieslice((x-r, y-r*.92, x+r, y+r*.92), -65, 0, fill=c(sh)); L.e(x-r*.35, y-r*.45, r*.25, r*.18, hi); L.r(x, int(y-r-7), 1, 8, 'ffd040'); L.e(x, y-r-7, 1.5, 1.5, 'ffd040')

S = {}
def scene(name, W, pf=.25, pm=.55):
    def dec(fn): S[name] = (W, pf, pm, fn); return fn
    return dec

@scene('jan', 800)
def jan(F, M, G, r):
    F.grad(0, 150, ['a8b4cc', 'c4cede', 'e4e8f0']); chicago(F, 20, 150, .95, 'a4b0c8', '909cb8', 'b8c4d8', seed=4); chicago(F, 250, 150, .7, 'b0bcd2', 'a0acc6', 'c0cadc', seed=9)
    x = -6
    for i in range(11):
        w = r.randrange(48, 70); h = r.randrange(70, 104); a, b, d = r.choice([('8c7c74', '6c5e5c', '3c3a48'), ('a89a88', '867868', '444458'), ('9a6c5c', '784e46', '3a3444'), ('7c8498', '5e667c', '343a50')]); top = 146-h
        M.r(x, top, w, h, a); M.r(x+w-7, top, 7, h, b); M.r(x-1, top-3, w+2, 5, b); M.r(x-1, top-5, w+2, 3, 'f4f8ff')
        for yy in range(top+8, 128, 15):
            for xx in range(x+5, x+w-9, 11): arch(M, xx, yy+11, 7, 11, d); M.r(xx-1, yy+11, 9, 1, 'e8eef8'); (M.r(xx+1, yy+4, 5, 6, 'ffe098') if r.random() < .3 else None)
        x += w
    for x in range(20, M.w, 62): bare(M, x, 146, 62, '4a4048', 'f0f4fc', r)
    floor(G, FY, ['d8e0ee', 'e8eef8', 'f8fcff'], 'snow', 'bcc8de'); G.r(0, FY-2, 800, 3, 'b0bcd4')
    sg = [('NO', 'KINGS'), ('NO KINGS', 'SINCE 1776'), ('WE THE', 'PEOPLE'), ('NO', 'THRONES'), ('DEMOCRACY', 'NOT', 'MONARCHY'), ('NO CROWNS',), ('PROTECT', 'EACH OTHER')]
    crowd(G, FY+3, 6, 794, 62, 3, True, sg, 1.05)
    for x in range(60, 800, 150): lamp(G, x, FY+4, 92, '2a3444', 'fff0b8', True)
    for x in range(0, 800, 26): G.e(x+r.randrange(10), FY+4, 17, 3+r.randrange(3), 'ffffff')
    for x in range(0, 800, 40): G.e(x+r.randrange(30), 160+r.randrange(60), 14, 1.5, 'c8d4e8')

def mouse(L, x, y, k, col, hi=None):          # the famous three circles
    L.e(x-k*1.02, y-k*.98, k*.62, k*.62, col); L.e(x+k*1.02, y-k*.98, k*.62, k*.62, col); L.e(x, y, k, k, col)
    if hi: L.e(x-k*.38, y-k*.4, k*.26, k*.2, hi)
def earballoons(L, x, y0, pts):
    for a, b, col in pts: L.l([(x, y0), (x+a, b+7)], 'dfe4f4')
    for a, b, col in pts:
        X, Y, k = int(x+a), int(b), 7
        for g, q in ((1, '1c1424'), (0, col)): [L.e(X+e*k, Y-k, 4+g, 4+g, q) for e in (-1, 1)]; L.e(X, Y, k+g, k+g, q)
        L.e(X-3, Y-3, 2, 1, 'ffffff'); L.r(X-8, Y-9, 2, 1, 'ffffff')
@scene('disney', 440)
def disney(F, M, G, r):
    F.grad(0, 150, ['3c88e0', '78b8f4', 'd0ecfc']); [cloud(F, x, y, s, r=r) for x, y, s in ((36, 52, 30), (118, 40, 22), (292, 46, 26))]
    # the Matterhorn, bobsled holes and all
    F.p([(150, 150), (172, 112), (184, 104), (198, 78), (206, 72), (217, 46), (223, 40), (229, 52), (238, 62), (244, 84), (256, 92), (268, 116), (290, 150)], '8c98b4')
    F.p([(223, 40), (229, 52), (238, 62), (244, 84), (256, 92), (268, 116), (290, 150), (236, 150), (228, 118), (232, 96), (222, 74)], '66708e')
    F.p([(217, 46), (223, 40), (229, 52), (238, 62), (243, 80), (235, 74), (232, 86), (225, 72), (219, 84), (212, 70), (205, 86), (200, 78), (206, 72)], 'f8fcff'); F.p([(223, 40), (229, 52), (238, 62), (243, 80), (235, 74), (232, 86), (225, 72)], 'c8d8f0')
    for a, b in ((190, 112), (246, 108), (212, 104)): F.e(a, b, 5, 4, '3c4460'); F.l([(a-9, b+5), (a+9, b+3)], 'd8dce8')
    F.l([(184, 104), (190, 118), (182, 132)], 'b4bed4', 2); F.l([(258, 100), (252, 120), (262, 134)], '525c78', 2)
    for x in range(-10, F.w, 17): tree(F, x, 152, 34+r.randrange(10), ['34785c', '4a9468', '68b078'], r=r)
    # Main Street shopfronts either side
    def shop(x, w, h, wall, sh, trim, aw, roof, name=None):
        t = 148-h; M.p([(x-1, t), (x+w, t), (x+w-5, t-13), (x+4, t-13)], roof); M.p([(x+w//2+3, t), (x+w, t), (x+w-5, t-13), (x+w//2+3, t-13)], mix(c(roof), (20, 20, 50), .28)); [M.r(q, t-16, 1, 3, 'ffe060') for q in range(x+5, x+w-5, 3)]; M.r(x+4, t-14, w-9, 1, 'ffe060')
        M.r(x, t, w, h, wall); M.r(x+w-5, t, 5, h, sh); M.r(x-2, t-1, w+4, 4, trim); M.r(x-2, t+3, w+4, 1, sh); M.r(x, t+27, w, 3, trim)
        n = max(2, w//15); g = w/n
        for q in range(n): a = int(x+g*q+g/2-4); arch(M, a-1, t+23, 10, 18, trim); arch(M, a, t+22, 8, 15, '44608c'); M.r(a+1, t+11, 2, 6, 'a8d0f4'); M.r(a, t+15, 8, 1, trim)
        q = 0
        for a in range(x-2, x+w+2, 5): M.p([(a, t+31), (a+5, t+31), (a+6, t+40), (a+1, t+40)], (aw, 'fff8f0')[q % 2]); M.e(a+3, t+40, 2.5, 2, (aw, 'fff8f0')[q % 2]); q += 1
        M.r(x+3, t+43, w-6, 30, '5c4460'); M.r(x+5, t+44, w-10, 12, 'ffe6a0')
        if name: tw = font.width(name)+6; M.r(x+w//2-tw//2, t+22, tw, 10, '2c2440'); M.t(x+w//2, t+24, name, 'ffe9a0', center=True)
        M.r(x+w//2, t-27, 1, 12, 'd0d4e0'); M.p([(x+w//2+1, t-27), (x+w//2+9, t-24), (x+w//2+1, t-21)], aw)
    shop(-14, 40, 74, 'f4dca8', 'd0b078', 'ffffff', 'e04858', '6c5c84'); shop(26, 36, 62, 'a8d4c8', '7cac9c', 'ffffff', '3c8c78', '8c5c50', 'EARS')
    shop(246, 38, 64, 'f0b8a0', 'cc8c78', 'ffffff', '4878c0', '5c6484', 'TOYS'); shop(284, 44, 78, 'b8c8ec', '8c9cc8', 'ffffff', 'e04858', '7c5470'); shop(328, 40, 66, 'f8e8b0', 'd4bc7c', 'ffffff', '9058b0', '586c84')
    for x in (74, 88, 226, 238): tree(M, x, 150, 42+r.randrange(8), ['2c6c48', '3c8c54', '58ac64'], r=r)
    # the pink castle
    cx = 156; PK, PL, PD, BL, BD, GO = 'f4b8c8', 'ffdce4', 'cc8ca8', '4878cc', '30549c', 'ffd040'
    def tower(x, w, top, rh, flagc=None, win=True, ov=3):
        M.r(x, top, w, 150-top, PK); M.r(x, top, max(2, w//5), 150-top, PL); M.r(x+w-max(2, w//3), top, max(2, w//3), 150-top, PD); M.r(x-1, top+3, w+2, 2, PL); M.r(x-1, top+5, w+2, 1, PD)
        m = x+w/2; M.p([(x-ov, top+1), (x+w+ov-1, top+1), (m, top-rh)], BL); M.p([(m+1, top+1), (x+w+ov-1, top+1), (m, top-rh)], BD); M.l([(x-1, top-rh*.25), (m-1, top-rh+3)], '88b0f0'); M.r(x-ov, top+1, w+2*ov, 1, GO)
        M.r(int(m), int(top-rh-5), 1, 7, GO); M.e(m, top-rh+1, 1.4, 1.4, GO)
        if flagc: M.p([(m+1, top-rh-6), (m+9, top-rh-4), (m+1, top-rh-1)], flagc)
        if win: arch(M, int(m)-2, top+17, 5, 9, '5c4478'); M.r(int(m)-3, top+17, 7, 1, PL)
    def wall(x, w, top): M.r(x, top, w, 150-top, PK); [M.r(q, top-4, 4, 5, PK) for q in range(x, x+w-2, 7)]; [M.r(q, top-4, 4, 1, PL) for q in range(x, x+w-2, 7)]; M.r(x, top+1, w, 1, PL); [M.r(x+2+(k*13+(k//5)*6) % (w-6), top+6+(k//5)*8, 5, 2, 'e4a0b4') for k in range(w//3)]
    tower(cx+5, 15, 78, 38, 'ff5070'); tower(cx-18, 11, 88, 28); tower(cx+23, 10, 92, 26)
    wall(cx-62, 124, 112); wall(cx-30, 62, 98); arch(M, cx-3, 114, 7, 11, '5c4478'); arch(M, cx-21, 116, 5, 9, '5c4478'); arch(M, cx+18, 116, 5, 9, '5c4478')
    tower(cx-68, 14, 98, 30, '60b0f0'); tower(cx+56, 14, 98, 30, '60b0f0'); tower(cx-42, 11, 100, 24); tower(cx+37, 11, 100, 24)
    arch(M, cx-12, 150, 26, 34, PL); arch(M, cx-10, 150, 22, 31, '3c2850'); [M.r(x, 122, 1, 28, '8c7050') for x in range(cx-8, cx+12, 4)]; [M.r(cx-9, y, 20, 1, '8c7050') for y in (126, 132)]
    mouse(M, cx+1, 109, 3.4, GO)
    # hedge, flower mouse, sign, balloons
    floor(G, FY, ['d49c98', 'e0b4a8', 'eccabc'], 'slab', 'c08884')
    for x in range(-6, 440, 15): G.e(x, FY-1, 11, 8, '2c7c44'); G.e(x-2, FY-4, 8, 5, '48a458')
    for x in range(0, 440, 7): G.r(x+r.randrange(4), FY-7+r.randrange(7), 3, 3, r.choice(['ff70a0', 'ffe060', 'ffffff', 'ff9040', 'c080ff']))
    G.r(0, FY+4, 440, 3, 'fff0e0'); G.r(0, FY+7, 440, 2, 'b07c78')
    def bed(x, k):       # the flower-bed portrait from the front gate
        y = FY-13; G.e(x, FY+4, 37, 44, '2c7c44'); G.e(x-1, FY+4, 35, 41, '5cb868'); G.e(x-2, FY+6, 32, 38, '74cc78'); G.im.paste(under.crop((x-60, FY+4, x+60, VH)), (x-60, FY+4))
        for t in range(26): a = math.pi*(1.04+t/25*.92); X, Y = int(x+math.cos(a)*33), int(FY+4+math.sin(a)*39); G.r(X-1, Y-1, 3, 3, ['ff5070', 'fff4f8'][t % 2])
        q = [(x-13, y-12, 7), (x+13, y-12, 7), (x, y, 12)]
        for a, b, R in q: G.e(a, b, R+1, R+1, 'ffe060')
        for a, b, R in q: G.e(a, b, R-1, R-1, '221a30')
        for a, b, R in q:
            for _ in range(R*R//4): t = r.random()*6.28; d = math.sqrt(r.random())*(R-2.5); G.r(int(a+math.cos(t)*d), int(b+math.sin(t)*d), 1, 1, r.choice(['6c4c98', '8c5cb0', '4c3c70']))
    under = G.im.copy(); bed(150, 13)
    for x in (8, 252, 412): lamp(G, x, FY+4, 84, '2c4c44')
    sign(G, 66, FY+3, ['DISNEYLAND'], '3060b8', 'fff0a0', hi='70a0f0', h=26); mouse(G, 66, FY-50, 8.4, '1c1424'); G.r(66-32, FY-42, 64, 13, '1c1424'); G.r(66-31, FY-41, 62, 12, '3060b8'); G.r(66-31, FY-41, 62, 2, '70a0f0'); G.t(66, FY-37, 'DISNEYLAND', 'fff0a0', 1, '1c1424', True)
    earballoons(G, 206, FY-10, [(-13, 78, 'f04860'), (4, 68, '50a8f0'), (17, 82, 'ffd040'), (-3, 90, '60d080'), (12, 98, 'f080d0')])
    G.r(196, FY-12, 20, 15, 'f8f8ff'); G.r(196, FY-12, 20, 4, 'f04860'); mouse(G, 206, FY-3, 3, 'f04860')
    earballoons(G, 432, FY-10, [(-13, 84, '60d080'), (-2, 70, 'f04860'), (-10, 100, 'ffd040')])

@scene('beach', 420)
def beach(F, M, G, r):
    F.grad(0, 96, ['3c98e8', '80c8f8', 'f0f8ff']); F.e(210, 34, 17, 17, 'fff8d0'); F.e(210, 34, 13, 13, 'ffffff'); [cloud(F, x, y, s, r=r) for x, y, s in ((50, 60, 30), (150, 76, 24), (290, 58, 30))]; water(F, 92, 150, ['2c78b8', '3c98cc', '60c0d8'])
    for x in range(120, M.w, 24): M.r(x, 98, 4, 50, '6c5a4c'); M.l([(x, 104), (x+24, 124)], '5a483c'); M.l([(x+24, 104), (x, 124)], '5a483c')   # the pier
    M.r(110, 92, M.w, 7, '9c846c'); M.r(110, 92, M.w, 2, 'c8b094'); [M.r(x, 84, 1, 8, 'd8c4a8') for x in range(110, M.w, 8)]; M.r(110, 84, M.w, 1, 'd8c4a8')
    M.r(128, 66, 50, 26, 'f4f0e4'); M.p([(122, 67), (184, 67), (172, 52), (134, 52)], 'd84c40'); M.r(134, 74, 38, 9, '58a8d0'); M.t(153, 56, "DINER", 'ffffff', center=True); [M.r(x, 66, 1, 26, '8c7864') for x in range(200, M.w, 40)]
    floor(G, FY, ['f0d8a0', 'f8e4b4', 'fcecc8'], 'sand', 'dcbc80')
    for k, (y, col) in enumerate(((FY-26, '48b0d0'), (FY-17, '78d0e0'), (FY-8, 'b8ecf0'), (FY-2, 'ffffff'), (FY+3, 'e0c48c'))):
        G.p([(0, FY+8 if k > 2 else FY)]+[(x, y+math.sin(x*.07+k*1.7)*2.5) for x in range(0, 428, 8)]+[(420, FY+8 if k > 2 else FY)], col)
        if k < 3: [G.l([(x, y+math.sin(x*.07+k*1.7)*2.5), (x+7, y+math.sin((x+7)*.07+k*1.7)*2.5)], 'ffffff', 2) for x in range(0, 420, 13)]
    for x, col, b in ((36, 'f05860', 'ffe060'), (52, '40b0c0', 'ffffff'), (68, 'f8b030', 'e04858')): G.e(x, FY-22, 7, 32, '1c1424'); G.e(x, FY-22, 6, 31, col); G.r(x-1, FY-52, 2, 60, b)
    x = 210; [G.l([(x+a, FY+10), (x+a*.7, FY-30)], 'e8e4dc', 3) for a in (-24, 24)]; G.r(x-22, FY-62, 44, 34, '58a8d8'); G.r(x-22, FY-62, 44, 4, '90d0f0'); G.r(x-14, FY-52, 28, 14, '2c5a80'); G.p([(x-28, FY-62), (x+28, FY-62), (x+20, FY-72), (x-20, FY-72)], 'f8f8f8'); G.t(x, FY-36, 'LIFEGUARD'[:4], 'ffffff', center=True); G.r(x-26, FY-30, 52, 4, 'c8c0b0')
    for x, a, b in ((318, 'f05070', 'ffffff'), (392, '3890e0', 'ffe060')):
        G.r(x, FY-40, 2, 50, 'e8e0d0')
        for k in range(6): G.p([(x+1, FY-56), (x-27+k*9.4, FY-36), (x-27+(k+1)*9.4, FY-36)], (a, b)[k % 2])
        G.p([(x-22, FY+12), (x+14, FY+12), (x+20, FY+6), (x-14, FY+6)], b); G.p([(x-14, FY+12), (x-6, FY+12), (x+1, FY+6), (x-7, FY+6)], a)
    sign(G, 126, FY+4, ['HUNTINGTON', 'BEACH'], '2878a8', 'fff8d8', hi='60b8e0', h=20)

@scene('c2e2', 800)
def c2e2(F, M, G, r):
    F.grad(0, 150, ['88b8e0', 'b8dcf4', 'e8f8ff'])
    for x in range(-10, F.w, 26): F.r(x, 0, 3, 150, 'd4d0c4')
    for y in range(12, 150, 18): F.r(0, y, F.w, 2, 'd4d0c4')
    for k in range(5):
        x = -20+k*140; M.r(x, 0, 24, 150, 'd8ccb4'); M.r(x+16, 0, 8, 150, 'b4a48c'); M.r(x+3, 0, 2, 150, 'f0e8d8')
        M.d.arc((x+24-10, -40, x+140+10, 90), 180, 360, fill=c('c4b8a0'), width=7)
        [M.r(x+24, yy, 116, 3, 'c8bca4') for yy in (84,)]; rail(M, x+24, x+140, 84, 12, 'a89c88', 'f0e8d8', 8); M.r(x+24, 87, 116, 8, 'b8a88c')
        bx = x+62; M.r(bx, 14, 40, 60, '1c1424'); M.r(bx+1, 15, 38, 58, 'e03430'); M.r(bx+1, 15, 38, 5, 'ff7060'); M.t(bx+20, 24, 'C2E2', 'ffffff', 1, '801820', True); M.t(bx+20, 36, 'COMIC', '1c1424', 1, None, True); M.t(bx+20, 45, 'EXPO', '1c1424', 1, None, True); [M.p([(bx+20+math.cos(a)*(9 if q % 2 else 5), 62+math.sin(a)*(9 if q % 2 else 5)*.9) for q, a in enumerate([i*math.pi/5 for i in range(10)])], 'ffe060')]
    floor(G, FY, ['c8c0b4', 'dcd4c8', 'ece6dc'], 'tile', 'b0a698', gap=40)
    crowd(G, FY, 0, 800, 40, 12, False, (), 1.0, ['7040b0', 'c83c50', '3078c0', '38a070', 'e09030', '404058', 'd060a0'])
    nm = [('COMICS', 'e84050', 'ffd040'), ('ART ALLEY', '3878d8', '80e0ff'), ('DICE', '7c40c0', 'f0a0ff'), ('TOYS', '28a068', 'c0ffb0'), ('CAPES', 'e07820', 'ffe8a0'), ('PLUSHIES', 'd84890', 'ffd0f0')]
    for i, (n, a, b) in enumerate(nm):
        x = 30+i*132; G.r(x, FY-66, 74, 70, '1c1424'); G.r(x+1, FY-65, 72, 50, mix(c(a), (20, 20, 50), .55)); G.r(x-3, FY-76, 80, 14, '1c1424'); G.r(x-2, FY-75, 78, 12, a); G.t(x+37, FY-72, n, 'ffffff', center=True, sh='1c1424')
        for k in range(10): px, py = x+4+(k % 5)*14, FY-59+(k//5)*20; G.r(px, py, 11, 16, r.choice(['ffe060', '60c0f0', 'f07080', '80e090', 'f0f0ff', 'c080f0'])); G.e(px+5.5, py+6, 3, 3, r.choice(['1c1424', 'ffffff', 'e04050', '3060c0'])); G.r(px+3, py+10, 6, 4, r.choice(['1c1424', '7040b0', 'ffffff']))
        G.r(x-2, FY-16, 78, 22, '1c1424'); G.r(x-1, FY-15, 76, 20, a); G.r(x-1, FY-15, 76, 4, b); [G.e(x+6+k*11, FY-18, 4, 4, r.choice(['ffe060', '60c0f0', 'f07080', '80e090', 'f0f0ff'])) for k in range(7)]
    G.r(0, FY+6, 800, 2, 'a89c90')

@scene('istanbul', 420)
def istanbul(F, M, G, r):
    F.grad(0, 112, ['5478c8', 'c088c0', 'f8b088', 'ffe4a8']); F.e(230, 74, 14, 14, 'fff4c0'); water(F, 108, 150, ['c890a8', '8078b0', '6070b0'], 'ffe4b8')
    for x in range(0, F.w, 13): h = r.randrange(5, 16); F.r(x, 108-h, 14, h, '8c6c9c'); (dome(F, x+6, 108-h, 5, '9c7cac', '7c5c8c', 'b090b8') if r.random() < .4 else None)
    A, B, H = 'd8c4b8', 'a88c94', 'f4e8dc'; X = 150
    for x, y, h in ((X-88, 148, 128), (X+88, 148, 128), (X-60, 140, 110), (X+60, 140, 110)):
        M.r(x-3, y-h, 7, h, A); M.r(x+1, y-h, 3, h, B); [M.r(x-5, y-h+q, 11, 3, B) for q in (26, 52)]; M.p([(x-4, y-h), (x+4, y-h), (x, y-h-18)], '5c7494'); M.r(x, y-h-23, 1, 6, 'ffd040')
    R, Q, T = '7c98b4', '5c7494', 'b8d0e0'
    for x, y, q in ((X-44, 112, 17), (X+44, 112, 17), (X-26, 98, 16), (X+26, 98, 16)): dome(M, x, y, q, R, Q, T); M.r(x-q, y, 2*q+1, 50, A); M.r(x+q-5, y, 6, 50, B)
    M.r(X-30, 78, 61, 70, A); M.r(X+18, 78, 13, 70, B); [arch(M, x, 90, 5, 9, '5a4c68') for x in range(X-27, X+27, 8)]; M.r(X-32, 76, 65, 3, H)
    dome(M, X, 77, 30, R, Q, T); M.r(X-30, 77, 61, 1, H); M.r(X-66, 124, 133, 26, A); M.r(X-66, 122, 133, 3, H); [arch(M, x, 148, 10, 20, '6c5870') for x in range(X-62, X+60, 15)]
    for x in list(range(0, X-70, 24))+list(range(X+90, M.w+20, 24)): M.r(x, 122-r.randrange(18), 23, 60, r.choice(['c89080', 'd8b088', 'b88890'])); M.p([(x-2, 108), (x+25, 108), (x+12, 98)], 'b05c48')
    floor(G, FY, ['b8a49c', 'a08c8c'], 'cobble', '7c6c74')
    x = 86; G.p([(x-46, FY-56), (x+46, FY-56), (x+30, FY-70), (x-30, FY-70)], '6c5a4c'); G.r(x-48, FY-57, 97, 4, 'c8a060'); dome(G, x, FY-70, 22, '8ca4b8', '6c849c', 'c0d4e0'); G.r(x-22, FY-70, 45, 1, 'c8a060')
    for q in (-36, -13, 11, 34): G.r(x+q-2, FY-53, 5, 48, 'e8dccc'); G.r(x+q+1, FY-53, 2, 48, 'b8a494')
    for q in (-34, -11, 13): G.d.arc((x+q, FY-54, x+q+20, FY-34), 180, 360, fill=c('c8a060'), width=2)
    G.r(x-30, FY-26, 60, 28, 'd8c8b8'); G.r(x-30, FY-26, 60, 3, 'f4e8dc'); [arch(G, x-26+k*15, FY, 9, 18, '58889c') for k in range(4)]; G.r(x-40, FY, 80, 5, 'c8b8a8')
    x = 250; G.r(x-52, FY-62, 104, 66, '5a3448'); G.r(x-50, FY-60, 100, 62, '3c2438'); [G.p([(x-56+k*14, FY-64), (x-42+k*14, FY-64), (x-40+k*14, FY-52), (x-54+k*14, FY-52)], ['c83c48', 'f8e8c8'][k % 2]) for k in range(8)]
    for k in range(13): X, Y = x-46+k*7.6, FY-42+(k*7) % 18; G.l([(X, FY-52), (X, Y)], '8c6c50'); q = ['ff7048', 'ffd048', '50c8d8', 'c868e0', '70d868'][k % 5]; G.e(X, Y+4, 4, 5, q); G.e(X-1, Y+3, 1.4, 1.6, 'fff8e0'); G.r(int(X)-1, int(Y)-1, 3, 2, 'c8a060')
    for k in range(6): G.p([(x-46+k*16, FY+4), (x-34+k*16, FY+4), (x-36+k*16, FY-8), (x-44+k*16, FY-8)], 'a87848'); G.e(x-40+k*16, FY-9, 6, 4, ['e8b030', 'c83c30', '58903c', 'a05830', 'f0d8a0', '6c3c24'][k])
    G.t(x, FY-72, 'BAZAAR', 'ffd060', 1, '1c1424', True)
    def cat(x, y, a, b): G.e(x, y-5, 6, 5, a); G.e(x+6, y-10, 4, 3.6, a); [G.p([(x+6+q-1.5, y-12), (x+6+q+1.5, y-12), (x+6+q, y-16)], a) for q in (-2, 3)]; G.l([(x-6, y-3), (x-10, y-9), (x-8, y-13)], a, 2); G.e(x+1, y-3, 3, 2, b); G.dot(x+7, y-10, '1c1424'); G.dot(x+9, y-10, '1c1424')
    cat(166, FY+5, 'e09048', 'fff0e0'); cat(330, FY+6, '58586c', 'e8e8f0'); cat(344, FY+4, 'f4f0e8', 'e0b080'); cat(392, FY-60, '3a3444', 'ffffff'); G.r(366, FY-60, 54, 62, 'c89080'); G.r(366, FY-62, 54, 4, 'b05c48'); arch(G, 384, FY+2, 18, 34, '4c3448')
    sign(G, 180, FY+3, ['ISTANBUL'], '28787c', 'fff0c0', hi='58b0b0', h=24)

@scene('croatia', 440)
def croatia(F, M, G, r):
    F.grad(0, 100, ['3078d8', '70b0f0', 'd8f0fc']); [cloud(F, x, y, s, r=r) for x, y, s in ((60, 44, 26), (200, 34, 30), (270, 60, 22))]; mounts(F, 106, 42, ['a8a8b8', '8890a8'], 5, 40, ('d8d4d4', 'b8b8c4')); water(F, 104, 150, ['2878b8', '3c98cc', '58b8d8'])
    F.p([(150, 122), (222, 122), (216, 130), (156, 130)], 'f8f8ff'); F.r(160, 114, 50, 8, 'f8f8ff'); F.r(160, 117, 50, 2, '3868a8'); F.r(190, 107, 8, 7, 'e04848')
    A, B, H, D = 'e0d0b4', 'b89c84', 'f8f0dc', '5c4c58'
    M.r(0, 90, 230, 60, A); M.r(0, 88, 230, 3, H); [arch(M, x, 122, 17, 27, D) for x in range(6, 220, 24)]; [arch(M, x+2, 122, 13, 23, '88b8e0') for x in range(6, 220, 24)]; [M.r(x, 122, 3, 28, B) for x in range(0, 230, 24)]
    x = 148; M.r(x, 22, 34, 128, A); M.r(x+26, 22, 8, 128, B); [M.r(x-2, y, 38, 3, H) for y in (22, 52, 82)]; [arch(M, x+q, y, 9, 19, D) for q in (5, 19) for y in (48, 78)]; M.p([(x-2, 22), (x+36, 22), (x+17, -8)], 'c86848'); M.e(x+17, 98, 9, 9, H); M.e(x+17, 98, 7, 7, '4868a0'); M.l([(x+17, 98), (x+17, 92)], 'ffe060'); M.l([(x+17, 98), (x+21, 100)], 'ffe060')
    for i, (w, col) in enumerate(((40, 'f0c890'), (36, 'f0a888'), (44, 'f8e0b0'))):
        x = 234+sum((40, 36, 44)[:i]); M.r(x, 60+i*8, w, 100, col); M.p([(x-3, 61+i*8), (x+w+3, 61+i*8), (x+w-4, 52+i*8), (x+4, 52+i*8)], 'c86848'); [(M.r(x+q, y, 8, 11, '406858'), M.r(x+q+3, y, 2, 11, D)) for q in range(5, w-8, 13) for y in range(70+i*8, 140, 20)]
    floor(G, FY, ['e4dcd0', 'f0e8dc', 'fcf6ec'], 'tile', 'c4b8ac')
    for x in (24, 196, 408):   # palms
        for k in range(12): G.r(x+int(math.sin(k*.3)*2), FY-8-k*7, 6, 8, '9c7850' if k % 2 else '7c5c40')
        for a in range(9): t = -math.pi*(a/8); G.l([(x+3, FY-88), (x+3+math.cos(t)*16, FY-94+math.sin(t)*10), (x+3+math.cos(t)*28, FY-80+math.sin(t)*6)], '2c7c4c' if a % 2 else '4ca85c', 4)
    x = 300; G.r(x-62, FY-78, 124, 82, 'f0d8a8'); G.r(x+50, FY-78, 12, 82, 'd0b088'); G.r(x-64, FY-81, 128, 4, 'c86848'); G.r(x-50, FY-44, 34, 34, '5a3c34'); G.r(x-47, FY-41, 28, 28, 'ffd890'); arch(G, x+16, FY+3, 22, 42, '6c4434'); [G.r(x-56+k*7, FY-56, 7, 12, ['2c9048', 'ffffff', 'd83c40'][k % 3]) for k in range(8)]; [G.e(x-52.5+k*7, FY-44, 3.4, 3, ['2c9048', 'ffffff', 'd83c40'][k % 3]) for k in range(8)]; G.t(x-2, FY-73, 'PIZZERIA', 'c03030', 1, None, True); G.e(x-38, FY-20, 7, 3, 'e8a848'); G.e(x-24, FY-20, 5, 3, 'e8a848')
    flag(G, x+56, FY-80, 20, ['2c9048', 'ffffff', 'd83c40'])
    for x, q in ((100, 'e04848'), (150, 'f8f0dc')): G.r(x, FY-44, 2, 46, 'd0c4b0'); G.p([(x-24, FY-38), (x+25, FY-38), (x+1, FY-54)], q); G.p([(x+1, FY-38), (x+25, FY-38), (x+1, FY-54)], mix(c(q), (60, 40, 80), .25)); G.e(x+1, FY-14, 14, 3, 'f8f8ff'); G.r(x-1, FY-13, 3, 16, '6c6c80'); [G.r(x+z, FY-8, 9, 11, '3c7ca8') for z in (-22, 15)]
    sign(G, 60, FY+3, ['CROATIA', 'BOSNIA', '+ ITALY'], '2858a8', 'ffffff', hi='6090e0', h=20)

@scene('kotor', 380)
def kotor(F, M, G, r):
    F.grad(0, 110, ['2c70d0', '68a8ec', 'c8e8fc']); [cloud(F, x, y, s, r=r) for x, y, s in ((40, 30, 30), (170, 24, 34))]; mounts(F, 116, 96, ['588878', '3c6468'], 8, 58, ('a8b0b4', '84909c')); mounts(F, 118, 50, ['3c7858', '2c5c4c'], 21, 38); water(F, 114, 150, ['286ca0', '3888b8', '58a8c8'])
    M.e(120, 143, 52, 8, '8c8478'); M.e(120, 141, 50, 7, 'c4b8a4'); M.r(100, 112, 34, 28, 'f0e4d0'); M.r(126, 112, 8, 28, 'c8b4a0'); M.p([(97, 113), (137, 113), (130, 104), (104, 104)], 'c86848'); M.r(132, 84, 12, 56, 'e8d8c4'); M.r(140, 84, 4, 56, 'c0ac98'); M.p([(130, 85), (146, 85), (138, 68)], 'c86848'); arch(M, 135, 100, 6, 11, '4c4c60'); dome(M, 112, 104, 8, '78a8a0', '588880', 'b0d0c8'); arch(M, 108, 140, 8, 16, '5c4438'); [pine(M, x, 142, h, '1c4c38', '2c6c4c') for x, h in ((86, 34), (78, 26), (156, 38), (166, 28))]
    M.p([(230, 138), (268, 138), (262, 146), (236, 146)], 'e8f0f8'); M.r(246, 128, 12, 10, 'c84c48'); M.r(251, 112, 1, 18, '6c5c50')
    floor(G, FY, ['ccc4b8', 'dcd4c8', 'e8e0d4'], 'slab', 'aca498'); G.r(0, FY-8, 380, 10, 'b0a494'); G.r(0, FY-8, 380, 2, 'e8e0d0')
    for x in range(24, 380, 62): G.r(x, FY-19, 9, 13, '3c4454'); G.e(x+4, FY-19, 6, 3, '58647c')
    for x in range(28, 330, 62): G.d.arc((x, FY-24, x+62, FY-6), 0, 180, fill=c('d8c8a0'), width=2)
    for x in (120, 300): tree(G, x, FY+2, 60, ['285c3c', '3c8050', '58a064'], r=r); G.p([(x-14, FY+4), (x+14, FY+4), (x+11, FY-9), (x-11, FY-9)], 'c87850')
    sign(G, 205, FY+3, ['MONTENEGRO'], 'c03038', 'ffe070', hi='f07060', h=22)

@scene('sixflags', 440)
def sixflags(F, M, G, r):
    F.grad(0, 150, ['3c88e8', '7cc0f8', 'd8f0ff']); [cloud(F, x, y, s, r=r) for x, y, s in ((60, 40, 30), (170, 60, 24), (260, 34, 34))]; coaster(F, [(-10, 130), (40, 60), (80, 122), (120, 80), (160, 128), (200, 70), (250, 126), (310, 90)], 150, 'c8ccd8', 'dfe4ee', 2, 9)
    for x in range(0, M.w+10, 26): tree(M, x, 150, 38+r.randrange(12), ['2c7044', '409054', '60b068'], r=r)
    coaster(M, [(-20, 120), (30, 18), (72, 128), (104, 60), (146, 130), (190, 44), (232, 126), (290, 50), (350, 120)], 150, '2c5cc8', 'f0c040', 4, 16, .27); M.d.ellipse((92, 58, 140, 128), outline=c('2c5cc8'), width=4)
    floor(G, FY, ['b8b4b8', 'c8c4c8', 'd8d4d8'], 'slab', 'a09ca4')
    G.r(0, FY-10, 440, 8, '38a0e0'); G.r(0, FY-10, 440, 2, 'a0e0ff'); G.r(0, FY-2, 440, 6, 'a86048'); G.r(0, FY-2, 440, 2, 'd08868'); [G.r(x, FY, 1, 4, '7c4434') for x in range(0, 440, 9)]
    x = 210  # double-decker carousel
    G.p([(x-52, FY-78), (x+52, FY-78), (x+8, FY-112), (x-8, FY-112)], '40807c'); [G.p([(x-52+k*13, FY-78), (x-45.5+k*13, FY-78), (x-8+k*2, FY-112)], '60a898') for k in range(8)]; G.r(x-1, FY-128, 3, 18, 'f0c040'); G.e(x, FY-129, 3, 3, 'ffe880')
    for yy in (FY-80, FY-42): G.r(x-55, yy, 110, 9, 'fff4e4'); G.r(x-55, yy+7, 110, 3, 'f0c040'); [G.e(x-50+k*11, yy+4, 3.4, 3, ['f06080', '60b0e0'][k % 2]) for k in range(10)]
    G.r(x-48, FY-71, 96, 30, '5c3c5c'); G.r(x-48, FY-32, 96, 28, '5c3c5c')
    for yy in (FY-44, FY-8):
        for k in range(6): X = x-42+k*17; G.r(X, yy-24, 1, 26, 'ffe080'); q = ['fff8f0', 'f8c8d0', 'c8e0f8'][k % 3]; Y = yy-9+(k % 2)*3; G.e(X, Y, 6, 3.4, q); G.e(X+6, Y-5, 3, 3, q); [G.r(X+z, Y+2, 1, 5, q) for z in (-4, 3)]; G.r(X-2, Y-4, 4, 3, 'e04860')
    G.r(x-54, FY-6, 108, 6, 'f0c040'); [usa(G, a, FY, h) for a, h in ((30, 76), (100, 88), (318, 88), (390, 76))]
    for k in range(80): G.r(r.randrange(440), FY-14+r.randrange(5), 2, 2, r.choice(['ff5070', 'ffd040', 'ffffff', 'ff90c0']))
    sign(G, 392, FY+4, ['COASTERS', 'THIS WAY >'], 'd83c48', 'ffffff', hi='ff8070', h=16)

@scene('starved', 440)
def starved(F, M, G, r):
    F.grad(0, 150, ['58a0e0', 'a8d8f0', 'e8f8e8']); 
    for k, cl in enumerate((['4c8870', '5c9c7c'], ['3c7858', '4c8c64'])):
        for x in range(-10, F.w+10, 15): tree(F, x+r.randrange(6), 150+k*4, 90-k*22+r.randrange(22), cl, r=r)
    def cliff(L, pts, cols):
        L.p(pts, cols[1]); xs = [q[0] for q in pts]; x0, x1 = max(0, min(xs)), min(L.w-1, max(xs)); px = L.im.load(); base = c(cols[1])
        for x in range(int(x0), int(x1)):
            for y in range(0, 150):
                if px[x, y] == base:
                    v = math.sin(y*.42+math.sin(x*.035)*2.4+math.sin(x*.11)*.5)*1.1+r.random()*.3+(.5 if (x*7+y//9*31) % 53 == 0 else 0)
                    px[x, y] = c(cols[0]) if v > .95 else c(cols[2]) if v < -.8 else base
    P = ['e8c890', 'cca470', 'a07c58']
    cliff(M, [(-5, 150), (-5, 26), (40, 20), (74, 34), (92, 70), (98, 150)], P); cliff(M, [(132, 150), (138, 60), (160, 28), (210, 14), (360, 22), (360, 150)], P)
    M.r(98, 52, 36, 98, '7c6450'); M.r(98, 48, 36, 6, '4c8c4c'); [M.r(104+k*4, 52, 3, 92, ['d8f0ff', 'ffffff', 'a8d8f4'][k % 3]) for k in range(6)]; [M.e(100+k*5, 146, 6, 4, 'f0faff') for k in range(8)]
    for x in list(range(-4, 92, 11))+list(range(142, M.w, 11)): M.e(x, 22+(8 if x < 100 else 0)+math.sin(x)*6, 11, 7, '3c7c48'); M.e(x-2, 18+(8 if x < 100 else 0)+math.sin(x)*6, 8, 5, '58a058')
    floor(G, FY, ['9c7450', 'b08860', 'c09870'], 'dirt', '7c5a40')
    for x in range(-5, 440, 12): G.e(x, FY-1, 9, 6+r.randrange(3), '2c6c3c'); G.e(x-2, FY-4, 6, 4, '48944c')
    x = 110; G.p([(x-46, FY+8), (x+46, FY+8), (x+6, FY-44)], 'b82c38'); G.p([(x-46, FY+8), (x+4, FY+8), (x+6, FY-44)], 'e84850'); G.p([(x-26, FY+8), (x-4, FY+8), (x+3, FY-34)], '4c1828'); G.l([(x-46, FY+8), (x+6, FY-44), (x+46, FY+8)], 'f8f0e0', 2)
    x = 222; [G.e(x+math.cos(a)*18, FY+7+math.sin(a)*4, 5, 4, ['8c8c98', 'a8a8b4'][i % 2]) for i, a in enumerate([k*.63 for k in range(10)])]; G.l([(x-12, FY+7), (x+10, FY-2)], '6c4028', 4); G.l([(x+12, FY+7), (x-10, FY-2)], '7c4c30', 4)
    [G.p([(x-w, FY+4), (x+w, FY+4), (x+o, FY-h)], q) for w, h, o, q in ((12, 30, 2, 'e84820'), (8, 22, -2, 'ff9830'), (5, 13, 1, 'ffe870'))]
    G.r(268, FY-3, 48, 10, '7c5038'); G.r(268, FY-3, 48, 3, 'a87450'); G.e(268, FY+2, 4, 5, 'd8b080'); tree(G, 400, FY+4, 110, ['2c6038', '3c8048', '58a058'], r=r); tree(G, 10, FY+4, 100, ['2c6038', '3c8048', '58a058'], r=r)
    sign(G, 345, FY+4, ['STARVED', 'ROCK'], '6c4428', 'ffe8a8', h=20)

@scene('halfmara', 440)
def halfmara(F, M, G, r):
    F.grad(0, 112, ['2c78e0', '68b0f4', 'd0ecfc']); chicago(F, 30, 112, .55, '6880a8', '506890', '90a8c8', seed=2); water(F, 110, 150, ['1c60b0', '2c80c8', '48a0d8'])
    water(M, 128, 150, ['2c80c8', '3c98d8', '60b8e8'], n=40); [(M.p([(x, 128), (x+22, 128), (x+18, 133), (x+4, 133)], 'f8f8ff'), M.p([(x+10, 126), (x+10, 100), (x+24, 124)], 'ffffff'), M.p([(x+8, 126), (x+8, 106), (x-2, 124)], 'f0a0a0')) for x in (40, 210)]
    floor(G, FY, ['c0bcb8', 'd0ccc8', 'dcd8d4'], 'slab', 'a8a4a4'); G.r(0, FY-4, 440, 6, '9c9894'); G.r(0, FY-4, 440, 2, 'e8e4e0')
    crowd(G, FY+4, 10, 130, 9, 4, False, [('GO', 'RHETT'), ('YOU GOT', 'THIS!')], 1.05, ['f05070', '3890e0', '40b070', 'f0b030', '8050c0'], .7); crowd(G, FY+4, 320, 435, 9, 8, False, [('RUN!',), ('13.1', 'WOO')], 1.05, ['f05070', '3890e0', '40b070', 'f0b030', '8050c0'], .7)
    for x in (150, 300): G.r(x, FY-88, 7, 94, '3c4458'); G.r(x+5, FY-88, 2, 94, '242c3c')
    G.r(146, FY-102, 166, 27, '1c1424'); G.r(147, FY-101, 164, 25, '2868d0'); G.r(147, FY-101, 164, 3, '78b0ff'); G.t(229, FY-96, 'CHICAGO HALF MARATHON', 'ffffff', 1, '102860', True); G.t(229, FY-86, '13.1', 'ffe060', 1, '102860', True); [G.r(147+k*6, FY-76+(k % 2)*3, 6, 3, 'ffffff') for k in range(28)]
    table(G, 200, FY+5, '60b0f0', '3c88d0'); table(G, 250, FY+5, '60b0f0', '3c88d0'); [G.r(186+k*8, FY-17-(k % 2)*2, 4, 5, 'ffffff') for k in range(10)]; G.t(225, FY-8, 'WATER', 'ffffff', 1, '204880', True)

@scene('wedding', 440)
def wedding(F, M, G, r):
    F.grad(0, 150, ['5898e8', 'a0ccf4', 'fce8d8']); mounts(F, 150, 104, ['7488a8', '5c6c94'], 14, 50, ('f8fcff', 'd0dcf0')); mounts(F, 152, 40, ['58886c', '447058'], 31, 30)
    for x in range(-6, M.w, 24): tree(M, x, 150, 48+r.randrange(18), ['34704c', '4c9058', '74b46c'], r=r)
    floor(G, FY, ['58a050', '70b858', '88cc68'], 'grass', '408444')
    for x in range(20, 440, 42):
        if 150 < x < 285: continue
        G.r(x, FY-66, 11, 68, 'f8f4f0'); G.r(x+8, FY-66, 3, 68, 'd0c8d4'); G.r(x-3, FY-70, 17, 5, 'ffffff'); G.r(x-3, FY, 17, 5, 'e8e4ec')
    G.r(0, FY-80, 152, 11, 'f8f4f0'); G.r(0, FY-71, 152, 2, 'd0c8d4'); G.r(284, FY-80, 156, 11, 'f8f4f0'); G.r(284, FY-71, 156, 2, 'd0c8d4')
    x = 218; [G.r(x+q, FY-74, 5, 78, 'e8d8c0') for q in (-42, 38)]; G.d.arc((x-42, FY-108, x+42, FY-40), 180, 360, fill=c('e8d8c0'), width=5)
    for k in range(46): a = math.pi*(1+k/45); X, Y = x+math.cos(a)*41+r.randrange(-4, 5), FY-74+math.sin(a)*33+r.randrange(-4, 5); G.e(X, Y, 4, 4, r.choice(['ffffff', 'f8a0b0', 'f07848', '88a8f0', '589c58', '589c58']))
    for q in (-42, 40):
        for k in range(10): G.e(x+q+r.randrange(-3, 5), FY-70+k*5, 4, 4, r.choice(['ffffff', 'f8a0b0', 'f07848', '589c58']))
    G.r(x-52, FY-30, 0, 0, 'ffffff')
    for x in list(range(20, 150, 22))+list(range(290, 430, 22)): G.r(x, FY-8, 12, 2, 'ffffff'); G.r(x, FY-22, 2, 15, 'ffffff'); G.r(x+10, FY-6, 2, 14, 'e0dce8'); G.r(x, FY-6, 2, 14, 'ffffff'); G.e(x+1, FY-20, 3, 3, 'f8a0b0')
    bunting(G, 0, 150, 64, ['ffffff', 'f8c0c8', 'c8dcf8'], 6); bunting(G, 288, 440, 64, ['ffffff', 'f8c0c8', 'c8dcf8'], 6); sign(G, 385, FY+4, ['JUST', 'MARRIED'], 'fff8f0', 'c06070', hi='f8c0c8', h=0+14)

@scene('bean', 440)
def bean(F, M, G, r):
    F.grad(0, 150, ['3c80d8', '88b8ec', 'f0e8e0']); [cloud(F, x, y, s, r=r) for x, y, s in ((40, 40, 34), (190, 30, 36))]; chicago(F, 0, 150, 1.05, '90a0b8', '70809c', 'b8c8dc', seed=6); chicago(F, 230, 150, .9, '98a8c0', '7888a4', 'c0d0e0', seed=16)
    x = 0
    for i in range(8): w = r.randrange(34, 50); building(M, x, w, 30+r.randrange(50), 150, *r.choice([('b8a898', '94847c', '5c6880'), ('8898b0', '68788f', 'c8dcf0'), ('a87c68', '845c50', '4c5068')]), r=r, step=5); x += w+r.randrange(4)
    for x in range(-6, M.w, 20): tree(M, x, 152, 40+r.randrange(10), ['2c6c44', '3c8c50', '5cac60'], r=r)
    floor(G, FY, ['c8c4c4', 'd8d4d4', 'e4e0e0'], 'tile', 'b0acb0', gap=36)
    x, y = 222, FY-44; G.e(x, FY+8, 100, 7, 'a09ca4'); G.p([(x-70, FY-10), (x-92, FY+6), (x-40, FY+2), (x-22, FY-18), (x+22, FY-18), (x+40, FY+2), (x+92, FY+6), (x+70, FY-10)], '586478')
    G.e(x, y, 101, 45, '1c2434')
    px = G.im.load()
    for yy in range(int(y-44), int(y+45)):
        for xx in range(x-100, x+101):
            u, v = (xx-x)/100, (yy-y)/44; q = u*u+v*v
            if q < 1:
                h = -.18+.42*u*u; b = ((int((u*1.9+math.copysign(abs(u)**3, u))*13)*7919) % 11)/11*.34*(1-q)+.06
                col = c('4c88cc') if v < -.62 else c('78acdf') if v < h-b else c('6c7c98') if v < h and (xx+yy) % 7 else c('a8bcd8') if v < h else c('3c6c50') if v < h+.09 else c('a8a4b0') if v < .62 else c('747488')
                if -.6 < u+v*.6 < -.46 or (-.40 < u+v*.6 < -.37): col = mix(col, (255, 255, 255), .55)
                if q > .93: col = mix(col, (30, 36, 60), .4)
                px[xx, yy] = col
    cloud(G, x-30, y-33, 10, 'e8f4ff', 'b8d4f0', r); cloud(G, x+34, y-31, 8, 'e8f4ff', 'b8d4f0', r); G.p([(x-26, FY+3), (x-16, FY-13), (x+16, FY-13), (x+26, FY+3)], '3c4458'); G.p([(x-20, FY+3), (x-12, FY-9), (x+12, FY-9), (x+20, FY+3)], '9890a0')
    crowd(G, FY+3, 4, 110, 8, 5, False, (), 1, ['f05070', '3890e0', '40b070', 'f0b030', 'f8f8ff'], .3); crowd(G, FY+3, 336, 436, 8, 15, False, (), 1, ['f05070', '3890e0', '40b070', 'f0b030', 'f8f8ff'], .3)

@scene('museum', 440)
def museum(F, M, G, r):
    F.grad(0, 150, ['d8d0c0', 'ece4d4', 'f8f4e8'])
    for x in range(-20, F.w, 74): arch(F, x+16, 150, 46, 118, 'c0b4a4'); arch(F, x+20, 150, 38, 110, '90b8d8'); [F.r(x+20, y, 38, 1, 'd8d0c0') for y in range(56, 150, 14)]; F.r(x+38, 40, 2, 110, 'd8d0c0'); F.r(x, 0, 13, 150, 'fcf8f0'); F.r(x+9, 0, 4, 150, 'd0c4b4')
    B, D = 'e8d4a8', 'a88c64'   # sauropod skeleton overhead
    pts = [(x, 58+math.sin((x-40)*.021)*22-(max(0, x-210)*.55)) for x in range(-10, 330, 7)]
    for i, (x, y) in enumerate(pts): M.e(x, y, 5.5, 4.5, D); M.e(x-1, y-1, 4.5, 3.6, B); (M.r(int(x), int(y)-9, 2, 6, B) if x < 230 else None)
    for k in range(13): x = 70+k*9; yb = 58+math.sin((x-40)*.021)*22; M.d.arc((x-16, yb-6, x+4, yb+34-abs(k-6)*2), -80, 90, fill=c(B), width=3)
    for x in (72, 90, 172, 188): M.l([(x, 82), (x+4, 114), (x-2, 148)], B, 5); M.e(x+3, 114, 4, 4, D)
    hx, hy = pts[-3]; M.e(hx, hy, 12, 8, B); M.p([(hx, hy-6), (hx+20, hy+1), (hx+18, hy+7), (hx, hy+7)], B); M.e(hx+2, hy-1, 2.6, 2.6, '3c2c30')
    floor(G, FY, ['c8b8a4', 'dccdb8', 'ece0cc'], 'tile', 'b09c88', gap=38)
    x = 215; G.r(x-86, FY-84, 172, 88, '1c1424'); G.r(x-84, FY-82, 168, 84, '3888e0'); [cloud(G, x+a, FY-b, s, 'ffffff', 'b8dcf8', r) for a, b, s in ((-56, 62, 22), (54, 70, 24), (4, 22, 20))]
    W, H = 'e07838', 'f8b068'; G.p([(x-6, FY-44), (x-50, FY-74), (x-60, FY-44), (x-46, FY-50), (x-36, FY-36), (x-22, FY-42)], '2c8c94'); G.p([(x+6, FY-44), (x+50, FY-74), (x+60, FY-44), (x+46, FY-50), (x+36, FY-36), (x+22, FY-42)], '2c8c94'); G.e(x, FY-32, 16, 20, W); G.e(x, FY-26, 10, 14, H); G.e(x, FY-58, 12, 11, W); [G.p([(x+s*5, FY-66), (x+s*10, FY-64), (x+s*13, FY-78)], H) for s in (-1, 1)]; [(G.e(x+s*5, FY-59, 2.6, 3, 'ffffff'), G.r(x+s*5-1, FY-60, 2, 3, '1c1424')) for s in (-1, 1)]; G.r(x-4, FY-52, 9, 2, '7c3020')
    G.r(x-84, FY-94, 168, 13, '1c1424'); G.r(x-83, FY-93, 166, 11, 'ffd040'); G.t(x, FY-91, 'POCKET MONSTER FOSSILS', '2848a0', 1, None, True); rail(G, x-96, x+98, FY+6, 18, '7c5038', 'a87450', 24)
    for x in (22, 400): G.r(x-14, FY-22, 34, 26, 'a89880'); G.r(x-16, FY-24, 38, 4, 'd0c0a8'); G.r(x-12, FY-60, 30, 36, 'b8dcf0'); G.r(x-12, FY-60, 5, 36, 'e8f8ff'); G.e(x+3, FY-36, 9, 8, ['c89058', '70a880'][x > 100]); G.r(x-13, FY-62, 32, 2, '6c6478')
    [G.r(x, FY-100, 11, 106, 'fcf8f0') or G.r(x+8, FY-100, 4, 106, 'c8bcac') or G.r(x-3, FY-104, 18, 5, 'ffffff') for x in (66, 350)]

@scene('airshow', 440)
def airshow(F, M, G, r):
    F.grad(0, 112, ['1c70e0', '58a8f4', 'c0e8fc']); [cloud(F, x, y, s, r=r) for x, y, s in ((30, 84, 26), (270, 78, 30))]
    for k, (x, y) in enumerate(((150, 22), (134, 32), (134, 12), (118, 42), (118, 2+2), (116, 23))):
        for q in range(26): F.e(x-14-q*7, y+6+q*1.4+math.sin(q)*.8, 2+q*.14, 1.6+q*.12, mix(c('ffffff'), c('88c0f4'), min(1, q/30)))
        F.p([(x+14, y), (x-8, y+3), (x-12, y+10), (x-1, y+4), (x-10, y+3), (x-14, y-3), (x-8, y+1)], '1c3c9c'); F.p([(x+14, y), (x-6, y+1), (x-14, y+3)], 'ffd040')
    chicago(F, 180, 112, .4, '7890b8', '6078a4', '98b0d0', seed=22); water(F, 110, 150, ['1c68b8', '2c88d0', '50a8e0'])
    for x, s in ((20, 1), (100, 1.3), (190, 1), (270, 1.2)): M.p([(x, 134), (x+30*s, 134), (x+26*s, 141), (x+5, 141)], 'f8f8ff'); M.r(x+int(8*s), 128, int(12*s), 6, '3c5878')
    floor(G, FY+2, ['c4bcb0', 'd4ccc0', 'e0d8cc'], 'slab', 'aca498')
    for k in range(4): G.r(0, FY-28+k*8, 440, 8, ['bcb4a8', 'd4ccc0'][k % 2]); G.r(0, FY-28+k*8, 440, 2, 'ece4d8')
    crowd(G, FY-12, 0, 440, 26, 7, False, (), .9, ['f05070', '3890e0', '40b070', 'f0b030', 'f8f8ff', '8050c0'], .5)
    for x, a, b in ((70, 'e84858', 'ffffff'), (250, '3890e0', 'ffe060'), (380, '40a868', 'ffffff')):
        G.r(x, FY-46, 2, 52, 'e8e0d0'); [G.p([(x+1, FY-62), (x-30+k*10.4, FY-40), (x-30+(k+1)*10.4, FY-40)], (a, b)[k % 2]) for k in range(6)]
        G.r(x+16, FY-6, 20, 13, a); G.r(x+16, FY-8, 20, 4, 'ffffff')
    sign(G, 160, FY+5, ['AIR + WATER', 'SHOW'], '1c4ca0', 'ffe060', hi='5088e0', h=16)

@scene('renfaire', 460)
def renfaire(F, M, G, r):
    F.grad(0, 150, ['4c98e0', '94ccf4', 'f0f4e0']); [cloud(F, x, y, s, r=r) for x, y, s in ((50, 40, 34), (170, 54, 28), (270, 34, 32))]
    for x in range(-10, F.w+10, 16): tree(F, x, 156, 66+r.randrange(20), ['5c946c', '6ca874'], r=r)
    for x in range(-6, M.w, 28): tree(M, x, 152, 74+r.randrange(22), ['2c6440', '3c804c', '5ca05c'], r=r)
    floor(G, FY, ['b08c5c', 'c09c6c', 'ceac7c'], 'dirt', '947048')
    A, B, D = 'a8a098', '7c7480', 'd0c8bc'; x = 120   # castle gate
    for q in (-54, 34):
        G.r(x+q, FY-92, 22, 98, A); G.r(x+q+16, FY-92, 6, 98, B); [G.r(x+q-2+k*9, FY-101, 6, 10, A) for k in range(3)]; G.r(x+q-2, FY-93, 26, 3, D); arch(G, x+q+7, FY-54, 7, 18, '3c3444'); [G.r(x+q+r.randrange(16), FY-88+k*8, 6, 1, B) for k in range(11)]
        G.r(x+q+10, FY-124, 1, 24, '4c3428'); G.p([(x+q+11, FY-124), (x+q+27, FY-119), (x+q+11, FY-114)], ['d83c48', '3c68c8'][q > 0])
    G.r(x-32, FY-74, 66, 30, A); [G.r(x-32+k*11, FY-81, 7, 8, A) for k in range(6)]; G.r(x-32, FY-74, 66, 3, D); arch(G, x-20, FY+4, 42, 50, '3c3040'); [G.r(x-18+k*8, FY-42, 2, 14, '6c6474') for k in range(5)]; G.r(x-28, FY-67, 58, 14, '7c4c30'); G.t(x+1, FY-64, 'YE FAIRE', 'ffe070', 1, '1c1424', True)
    tent(G, 232, FY+5, 58, 70, 'd83c48', 'fff0d8'); tent(G, 318, FY+5, 52, 62, '3c60c0', 'fff0d8', 'ff6080'); tent(G, 424, FY+5, 50, 66, '3c9058', 'ffe8a8', 'd060d0')
    for x in (28, 372): G.e(x, FY-2, 10, 11, '8c5430'); G.r(x-9, FY-8, 19, 2, '5c6478'); G.r(x-9, FY+3, 19, 2, '5c6478'); G.e(x, FY-12, 8, 3, 'b87c48')
    x = 392; G.r(x-2, FY-40, 4, 46, '7c5038'); G.e(x, FY-30, 13, 13, 'ffffff'); G.e(x, FY-30, 10, 10, 'd83c48'); G.e(x, FY-30, 6, 6, 'ffffff'); G.e(x, FY-30, 3, 3, 'd83c48'); G.l([(x+2, FY-32), (x+14, FY-38)], '4c3428', 2)
    sign(G, 278, FY+4, ['TURKEY', 'LEGS'], '7c4c30', 'ffe8a8', h=6); bunting(G, 160, 460, 60, ['d83c48', 'ffd040', '3c68c8', '3c9058'], 6, 16)

@scene('michelin', 420)
def michelin(F, M, G, r):
    F.r(0, 0, F.w, 150, '3c2028')
    for y in range(0, 150, 6):
        for x in range(-(y//6 % 2)*7, F.w, 14): F.r(x, y, 13, 5, r.choice(['5c3034', '54282e', '683a38', '4c242c']))
    for x in range(10, M.w, 78):   # lit wine walls
        M.r(x, 30, 46, 100, '1c1018'); M.r(x+2, 32, 42, 96, '4c3020')
        for yy in range(36, 126, 9): [M.e(x+7+k*8, yy+3, 3, 3, r.choice(['7c1c30', '2c5c3c', 'a87830', '581828'])) for k in range(5)]; M.r(x+2, yy+7, 42, 1, 'ffd890')
        M.r(x+54, 40, 16, 90, '6c4028'); M.r(x+56, 42, 12, 86, '8c5838')
    floor(G, FY, ['4c2c28', '5c3830', '6c4438'], 'plank', '3c2020')
    for x in range(-10, 420, 74): G.r(x, FY-34, 66, 40, '1c1018'); G.r(x+1, FY-33, 64, 38, '8c2030'); G.r(x+1, FY-33, 64, 4, 'c04048'); [G.e(x+8+k*10, FY-22+(k % 2)*10, 3, 3, 'b03040') for k in range(6)]; [G.dot(x+8+k*10, FY-22+(k % 2)*10, 'e87068') for k in range(6)]
    for x in range(26, 420, 74):
        table(G, x, FY+8, 'fff8f0', 'd8ccd0'); G.r(x-1, FY-17, 2, 8, 'fffce8'); G.p([(x-2, FY-17), (x+2, FY-17), (x, FY-23)], 'ffc040'); [G.e(x+q, FY-9, 6, 2, 'ffffff') or G.e(x+q, FY-10, 2.5, 1.6, w) for q, w in ((-10, 'd06040'), (10, '68a048'))]; G.r(x+4, FY-19, 1, 9, 'e8f0ff'); G.e(x+4, FY-20, 2.4, 3, 'c02840')
    for x in range(50, 420, 106):  # drum chandeliers
        G.r(x, 0, 1, 44, '1c1018'); G.r(x-25, 42, 51, 22, '1c1018'); G.grad(43, 63, ['ffe8b0', 'fff8e0', 'ffd890'], x-24, x+25); [G.r(q, 43, 1, 20, 'e0b878') for q in range(x-24, x+25, 6)]
        for q in range(26): G.dot(x-20+(q*17) % 40, 66+(q*7) % 18, 'ffd890')
    x = 210; G.r(x-46, FY-86, 92, 22, '1c1018'); G.r(x-45, FY-85, 90, 20, 'a02030'); [G.e(x-31+math.cos(a)*4, FY-75+math.sin(a)*4, 3, 3, 'ffffff') for a in [k*math.pi/3 for k in range(6)]]; G.t(x+9, FY-83, 'HAPPY', 'ffe8a8', center=True); G.t(x+9, FY-74, 'ANNIV.', 'ffe8a8', center=True)

@scene('cedar', 440)
def cedar(F, M, G, r):
    F.grad(0, 128, ['28347c', '7c4c94', 'e0788c', 'ffc088']); [cloud(F, x, y, s, 'f0a0a0', 'a06890', r) for x, y, s in ((40, 60, 30), (190, 48, 34), (280, 76, 24))]; water(F, 124, 150, ['a86890', '6c5088', '4c4078'], 'ffc8a0')
    coaster(F, [(-10, 140), (30, 130), (90, 14), (118, 138), (160, 70), (196, 138), (236, 50), (300, 138)], 150, '3c3470', '4c4080', 3, 10)
    x, y, R = 70, 82, 46; M.d.ellipse((x-R, y-R, x+R, y+R), outline=c('f0e0f0'), width=3); M.d.ellipse((x-R+7, y-R+7, x+R-7, y+R-7), outline=c('a890c0'), width=1); M.l([(x, y), (x-26, 150)], 'd0c0d8', 4); M.l([(x, y), (x+26, 150)], 'd0c0d8', 4)
    for k in range(12): a = k*math.pi/6; X, Y = x+math.cos(a)*R, y+math.sin(a)*R; M.l([(x, y), (X, Y)], 'a890c0'); M.r(int(X)-4, int(Y), 8, 7, ['ff5868', 'ffd048', '50c0f0', '70e080'][k % 4]); M.dot(int(X), int(Y)-1, 'ffffff')
    coaster(M, [(120, 146), (160, 130), (212, 8), (240, 140), (290, 58), (330, 142), (380, 90)], 150, 'e04060', '5c5078', 4, 13, .46)
    floor(G, FY, ['585070', '686080', '787090'], 'slab', '48405c'); [G.r(r.randrange(440), FY+6+r.randrange(76), 8+r.randrange(26), 1, r.choice(['f0a0a0', 'a080b0', 'ffd0a0', '8878a8'])) for _ in range(130)]
    x = 250; G.r(x-66, FY-66, 132, 72, 'e4e0ec'); [G.r(x-66, y, 132, 1, 'b8b0c8') for y in range(FY-62, FY+4, 4)]; G.p([(x-76, FY-66), (x+76, FY-66), (x+52, FY-94), (x-52, FY-94)], '3c3450'); G.p([(x-20, FY-84), (x+20, FY-84), (x, FY-108)], 'd0c8dc')
    for q in (-60, -34, 26, 52): G.r(x+q, FY-66, 9, 72, 'fcf8ff'); G.r(x+q+6, FY-66, 3, 72, 'b8b0c8')
    for q in (-48, 38): G.r(x+q, FY-48, 12, 22, '1c1830'); G.r(x+q+2, FY-46, 8, 18, 'a8f070' if q < 0 else '30284c'); G.r(x+q+5, FY-46, 1, 18, '1c1830')
    arch(G, x-12, FY+5, 24, 44, '1c1830'); G.e(x-5, FY-22, 2, 2, 'ff5040'); G.e(x+4, FY-22, 2, 2, 'ff5040'); G.r(x-48, FY-80, 96, 13, '1c1424'); G.r(x-47, FY-79, 94, 11, '601020'); G.t(x, FY-77, 'HAUNTED MANOR', 'ff9070', center=True)
    def pump(x, y, s): G.e(x-s*.45, y-s*.6, s*.6, s*.65, 'd86820'); G.e(x+s*.45, y-s*.6, s*.6, s*.65, 'c85818'); G.e(x, y-s*.6, s*.55, s*.7, 'f08830'); G.r(x-1, int(y-s*1.5), 3, 4, '3c6c38'); [G.p([(x+q*s*.45-2, y-s*.6), (x+q*s*.45+2, y-s*.6), (x+q*s*.45, y-s*.95)], 'ffe860') for q in (-1, 1)]; G.r(int(x-s*.4), int(y-s*.4), int(s*.8), 2, 'ffe860')
    for q, s in ((20, 11), (38, 8), (166, 9), (336, 10), (352, 7), (420, 12)): pump(q, FY+6, s)
    for x in (92, 392): lamp(G, x, FY+4, 72, '2c2440', 'ffe8a0')
    sign(G, 118, FY+4, ['THE POINT'], 'e07820', 'ffffff', hi='ffb060', h=20)

@scene('niagara', 800)
def niagara(F, M, G, r):
    F.grad(0, 120, ['5888d8', 'a0b8e8', 'f8d0b8', 'ffe8c8']); [cloud(F, x, y, s, 'fff0e8', 'e0c0c8', r) for x, y, s in ((60, 34, 30), (200, 50, 34), (320, 30, 30))]
    [building(F, x, w, h, 100, 'a8a0b8', '9088a8', 'd0c8d8', r=r) for x, w, h in ((270, 16, 60), (292, 22, 48), (320, 14, 70), (340, 20, 56))]; F.r(306, 34, 4, 60, '9088a8'); F.e(308, 34, 9, 4, '9088a8'); F.r(0, 98, F.w, 52, '98a89c')
    for k in range(M.w):   # the falls
        top = 66+int(12*math.sin(k*.011+1)); 
        v = math.sin(k*.21)+math.sin(k*.53+2)*.7+math.sin(k*.077)*.6+r.random()*.35
        M.r(k, top-6, 1, 7, '3c9c98' if k % 5 else '58b8a8')
        for y0, y1, cs in ((top, 150, ('ffffff', 'eaf7fd', 'cfeaf6', 'aedaf0')),): q = cs[0] if v > 1 else cs[1] if v > .2 else cs[2] if v > -.7 else cs[3]; M.r(k, y0, 1, y1-y0, q)
    for x in (150, 420): M.p([(x-30, 150), (x-22, 58), (x+18, 54), (x+34, 150)], '5c5048'); M.p([(x-30, 150), (x-22, 58), (x-6, 57), (x-10, 150)], '7c6c5c'); [tree(M, x-20+k*9, 62, 24, ['c8602c', 'e89038', 'f8c050'], r=r) for k in range(5)]
    for k in range(90): M.e(r.randrange(M.w), 128+r.randrange(26), 8+r.randrange(12), 5+r.randrange(6), r.choice(['f4faff', 'e4f0fa', 'ffffff']))
    M.p([(230, 138), (276, 138), (268, 149), (238, 149)], 'f0f4ff'); M.r(240, 130, 26, 8, '3c60a0'); [M.r(238+k*4, 125, 3, 6, 'e83c58') for k in range(8)]
    floor(G, FY, ['707484', '7c8090', '888c9c'], 'none', '646878'); G.r(0, FY, 800, 5, 'c0bcb8'); G.r(0, FY+5, 800, 2, '9c98a0'); [G.r(x, 184, 26, 3, 'f8e060') for x in range(10, 800, 60)]
    for x in (-6, 330, 480, 790): tree(G, x, FY+2, 92, r.choice([['b84c28', 'd87430', 'f0a040'], ['c88828', 'e8b038', 'fce068'], ['a83838', 'd05040', 'f08058']]), r=r)
    crowd(G, FY+2, 0, 800, 46, 21, False, [('GO', 'STEVEE!'), ('26.2', 'WOO!'), ('WORST', 'PARADE', 'EVER'), ('YOU PAID', 'FOR THIS?'), ('RUN NOW', 'PIZZA', 'LATER'), ('GO RANDOM', 'STRANGER!'), ('THIS WAY', 'TO NAPS'), ('YOU GOT', 'THIS!'), ('FREE HIGH', 'FIVES'), ('RUN LIKE A', 'GOOSE IS', 'BEHIND YOU'), ('GO', 'RHETT!'), ('ALMOST', 'THERE!')], 1.0, ['3c5080', '804050', '408068', 'b07830', '604890', 'd05060'], .5)
    for x in range(0, 800, 50): G.r(x+1, FY-16, 48, 21, '1c1424'); G.r(x+2, FY-15, 46, 19, ['2868c8', '3c80e0'][x//50 % 2]); G.t(x+25, FY-10, ['26.2 KM?', 'MILES!', 'NIAGARA', 'GO GO GO'][x//50 % 4][:8], 'ffffff', center=True)
    for x in (566, 716): G.r(x, FY-96, 8, 104, 'e8ecf4'); G.r(x+6, FY-96, 2, 104, 'a8b0c4')
    G.r(562, FY-112, 166, 30, '1c1424'); G.r(563, FY-111, 164, 28, 'd82c40'); G.r(563, FY-111, 164, 3, 'ff8080'); G.t(645, FY-106, 'NIAGARA FALLS MARATHON', 'ffffff', 1, '601020', True); G.t(645, FY-96, 'FINISH  26.2', 'ffe060', 1, '601020', True); [G.r(563+k*4, FY-87+((k+j) % 2)*0+j*2, 4, 2, ['ffffff', '1c1424'][(k+j) % 2]) for k in range(41) for j in range(2)]; [G.r(612+k*6, y, 6, 6, ['ffffff', '3c4050'][(k+j) % 2]) for k in range(11) for j, y in enumerate(range(150, 222, 6))]

@scene('friends', 800)
def friends(F, M, G, r):
    F.grad(0, 150, ['0c1030', '1c2054', '44307c', '8c4c88']); [F.dot(r.randrange(F.w), r.randrange(70), r.choice(['ffffff', 'a0b0f0'])) for _ in range(90)]; F.e(330, 34, 12, 12, 'fff8d8'); F.e(326, 31, 10, 11, '1a1e50'); chicago(F, 10, 150, .95, '28285c', '1c1c48', '3c3c78', 'ffd870', 8, .45); chicago(F, 240, 150, .8, '2c2c64', '20204c', '3c3c78', 'ffe8a0', 18, .45)
    M.r(0, 70, M.w, 8, '3c4460'); M.r(0, 70, M.w, 2, '6c7898'); [(M.r(x, 78, 6, 72, '2c344c'), M.l([(x-10, 80), (x+3, 96), (x+16, 80)], '2c344c', 3)) for x in range(20, M.w, 64)]   # the L
    for k in range(4): x = 120+k*62; M.r(x, 40, 60, 28, '1c1424'); M.r(x+1, 41, 58, 26, 'a8b4c8'); M.r(x+1, 60, 58, 3, 'c83c48'); [M.r(x+5+q*11, 46, 8, 11, 'ffe8a0') for q in range(5)]; [M.r(x+q, 67, 9, 4, '2c2c3c') for q in (8, 42)]
    floor(G, FY, ['383450', '444060', '504c70'], 'slab', '2c2844')
    def shop(x, w, h, col, dk): 
        G.r(x, FY-h, w, h+4, '1c1424'); G.r(x+1, FY-h+1, w-2, h+2, col)
        for y in range(FY-h+3, FY+2, 5): [G.r(xx, y, 9, 1, dk) for xx in range(x+2+(y//5 % 2)*5, x+w-10, 11)]
        G.r(x-2, FY-h-3, w+4, 5, dk)
    def neon(x, y, s, col, k=1): w = font.width(s, k); G.r(x-w//2-5, y-4, w+10, 8*k+7, '100c1c'); G.t(x, y, s, col, k, mix(c(col), (20, 10, 40), .7), True)
    shop(10, 190, 100, '7c3c38', '5c2830'); G.r(24, FY-54, 110, 44, 'ffd080'); G.r(24, FY-54, 110, 3, 'fff0c0'); [G.r(q, FY-54, 2, 44, '3c2028') for q in (24, 60, 97, 132)]; crowd(G, FY-10, 30, 130, 7, 3, False, (), .95, ['c83c50', '3c70b0', '50905c', '8050a0'], .3); G.r(24, FY-14, 110, 6, '6c4028'); arch(G, 154, FY+3, 24, 46, 'ffb860'); G.r(152, FY-43, 1, 46, '3c2028'); neon(80, FY-78, 'BURGER BAR', 'ff7060'); x = 172; G.e(x, FY-76, 13, 8, 'f0a850'); G.r(x-13, FY-74, 27, 3, '68c050'); G.r(x-13, FY-71, 27, 4, '6c3420'); G.r(x-12, FY-67, 25, 4, 'f0a850')
    x = 220; shop(x, 250, 112, '3c3c6c', '2c2c54'); G.r(x+20, FY-96, 210, 34, '1c1424'); G.r(x+22, FY-94, 206, 30, 'fff4d8'); G.t(x+125, FY-91, 'NOW SHOWING', 'c02838', 1, None, True); G.t(x+125, FY-80, 'THE HANGRY GAMES', '1c1424', 1, None, True); G.t(x+125, FY-71, 'IN MEGAMAX', '1c1424', 1, None, True); [G.r(x+18+k*6, y, 3, 3, ['ffe060', 'ff9040'][k % 2]) for k in range(36) for y in (FY-99, FY-61)]
    for q, a, b in ((30, 'e05030', 'ffc040'), (66, '205090', '60d0ff'), (160, '3c1c50', 'f060c0'), (196, '184c38', '80f090')): G.r(x+q, FY-50, 26, 38, 'ffd860'); G.r(x+q+2, FY-48, 22, 34, a); G.e(x+q+13, FY-36, 6, 7, b); G.r(x+q+5, FY-24, 16, 3, 'ffffff'); G.r(x+q+7, FY-19, 12, 2, b)
    G.r(x+104, FY-48, 44, 52, 'ffc870'); [G.r(x+q, FY-48, 2, 52, '1c1424') for q in (104, 125, 147)]
    x = 490; shop(x, 160, 96, '2c5068', '1c384c'); neon(x+80, FY-82, 'STAR RECORDS', '60f0ff'); G.r(x+12, FY-56, 90, 44, '30204c'); [(G.e(x+26+k*21, FY-36, 9, 9, '100c18'), G.e(x+26+k*21, FY-36, 3, 3, ['ff5060', 'ffd040', '60d0ff', '80f080'][k])) for k in range(4)]; G.r(x+12, FY-18, 90, 6, '7c5038'); arch(G, x+118, FY+3, 24, 46, '80d0e0')
    x = 670; shop(x, 124, 108, '6c4c3c', '4c3430'); neon(x+62, FY-94, 'ESCAPE ROOM', 'ffd040'); G.r(x+12, FY-62, 44, 48, '1c1424'); G.t(x+34, FY-56, '?', '80f0a0', 4, None, True); G.r(x+70, FY-58, 36, 62, '5c3c28'); G.r(x+72, FY-56, 32, 58, '8c5c38'); G.e(x+88, FY-28, 9, 9, 'ffd040'); G.r(x+86, FY-32, 5, 9, '3c2028')
    for x in (205, 478, 658): lamp(G, x, FY+4, 90, '1c2034', 'ffe8a0')
    [xlights(G, a, b, 24, 7, 16, i) for i, (a, b) in enumerate(((0, 205), (205, 478), (478, 658), (658, 800)))]; [G.r(r.randrange(800), FY+8+r.randrange(74), 6+r.randrange(22), 1, r.choice(['ff7060', '60d8f0', 'ffd070', 'f070c0', '6c68a0'])) for _ in range(170)]

@scene('dec', 800)
def dec(F, M, G, r):
    F.grad(0, 150, ['1c2464', '4c4498', 'a868b0', 'f8a8b0']); [F.dot(r.randrange(F.w), r.randrange(60), 'ffffff') for _ in range(110)]; mounts(F, 150, 112, ['5c68a8', '444c88'], 40, 56, ('f4f0ff', 'c0b8e8')); mounts(F, 152, 46, ['3c4884', '2c3468'], 51, 34, ('c0c0f0', '9890d0'))
    for x in range(-8, M.w, 23): pine(M, x+r.randrange(8), 150, 54+r.randrange(34), '1c3c50', '2c5868', 'e0ecff', r.random() < .35, r)
    floor(G, FY, ['c8d4f4', 'dce6fc', 'f0f6ff'], 'snow', 'a8b8e4')
    def house(x, w, h, col, dk, roof, sd):
        G.r(x, FY-h, w, h+4, '1c1c3c'); G.r(x+1, FY-h+1, w-2, h+2, col); [G.r(x+1, y, w-2, 1, dk) for y in range(FY-h+5, FY+2, 5)]
        G.p([(x-9, FY-h), (x+w+9, FY-h), (x+w-16, FY-h-34), (x+16, FY-h-34)], roof); G.p([(x-9, FY-h-3), (x+w+9, FY-h-3), (x+w-12, FY-h-37), (x+12, FY-h-37)], 'f8fcff'); G.r(x-9, FY-h-4, w+18, 5, 'ffffff'); [G.p([(x-6+k*9, FY-h+1), (x-2+k*9, FY-h+1), (x-4+k*9, FY-h+5+(k*7) % 4)], 'd8ecff') for k in range((w+10)//9)]
        xlights(G, x-8, x+w+8, FY-h+3, 0, w//9, sd)
        for q in (int(w*.12), int(w*.64)): G.r(x+q, FY-h+14, 26, 24, 'fff8f0'); G.r(x+q+2, FY-h+16, 22, 20, 'ffd878'); G.r(x+q+12, FY-h+16, 2, 20, 'fff8f0'); G.r(x+q+2, FY-h+25, 22, 2, 'fff8f0'); G.r(x+q-2, FY-h+37, 30, 4, 'ffffff')
        d = x+int(w*.42); G.r(d, FY-32, 20, 36, '7c2030'); G.r(d+2, FY-30, 16, 34, 'c03040'); G.d.ellipse((d+4, FY-25, d+15, FY-14), outline=c('2c8c4c'), width=3); G.r(d+8, FY-15, 4, 3, 'ff5050'); G.dot(d+16, FY-10, 'ffd040')
    house(20, 128, 62, 'c88c70', 'a06c5c', '6c4454', 0); house(300, 134, 68, '7c98c4', '6078a8', '445080', 2); house(646, 128, 62, '8cb088', '6c9070', '44605c', 4)
    x = 218; [G.e(x, FY-q, s, s*.92, 'b0c4ec') or G.e(x-1.5, FY-q-1, s-1.5, s*.86, 'ffffff') for q, s in ((8, 17), (32, 12), (50, 9))]; G.r(x-9, FY-60, 19, 3, '24223a'); G.r(x-6, FY-72, 13, 13, '24223a'); G.r(x-6, FY-63, 13, 3, 'e03848'); G.p([(x+2, FY-51), (x+2, FY-47), (x+14, FY-48)], 'f88830'); G.r(x-1, FY-54, 2, 2, '24223a'); G.r(x+5, FY-54, 2, 2, '24223a'); G.r(x-9, FY-42, 19, 4, 'e03848'); G.r(x+4, FY-40, 5, 13, 'c02838'); G.l([(x-11, FY-34), (x-25, FY-44)], '6c4434', 2); G.l([(x+11, FY-34), (x+26, FY-46)], '6c4434', 2)
    pine(G, 500, FY+6, 122, '1c5040', '2c7854', 'f0f8ff', True, r); [G.r(q, FY-4, w, 12, a) or G.r(q+w//2-1, FY-4, 3, 12, b) or G.r(q, FY-6, w, 3, a) for q, w, a, b in ((474, 14, 'e03848', 'ffe060'), (490, 18, '3c80d8', 'ffffff'), (511, 13, '9048c0', 'ffd040'))]
    x = 580; G.r(x-32, FY-36, 64, 42, '7c4424'); G.r(x-31, FY-35, 62, 40, 'c07c40'); G.p([(x-40, FY-34), (x+40, FY-34), (x, FY-70)], 'a86030'); [G.e(x-36+k*8, FY-35+abs(0), 4.5, 3.6, 'ffffff') for k in range(10)]; [G.e(x+s*(32-k*7), FY-39-k*6.5, 3, 3, ['ff5868', '60d060', 'ffd848', '60b8f0'][k]) for k in range(4) for s in (-1, 1)]; arch(G, x-8, FY+5, 17, 27, '7c4424'); [G.r(x+q, FY-26, 11, 11, 'fff8e8') or G.r(x+q+2, FY-24, 7, 7, 'ffd878') for q in (-25, 14)]; [G.r(x+q, FY-26+k*4, 4, 4, ['ffffff', 'e83848'][k % 2]) for q in (-33, 30) for k in range(8)]
    for x in (180, 462, 632): lamp(G, x, FY+4, 74, '2c3458', 'ffe8a0', True); G.e(x, FY-56, 7, 6, '2c8c4c'); G.r(x-2, FY-52, 5, 5, 'f04050')
    for x in range(0, 800, 28): G.e(x+r.randrange(12), FY+4, 18, 3+r.randrange(3), 'ffffff')
    for x in range(0, 800, 36): G.e(x+r.randrange(30), 162+r.randrange(58), 15, 1.6, 'b8c8f0')

@scene('boss', 460)
def bossr(F, M, G, r):
    F.r(0, 0, F.w, 150, '0c1424')
    for k in range(3):
        x = 22+k*108; arch(F, x, 150, 78, 140, '24344c'); arch(F, x+5, 150, 68, 132, '081028'); 
        for y in range(20, 140): 
            for xx in range(x+6, x+72):
                if F.im.getpixel((min(xx, F.w-1), y))[:3] == (8, 16, 40):
                    v = math.sin(xx*.05+k+math.sin(y*.05)*1.2); q = max(0, 1-abs(y-58-v*18)/34); 
                    if xx < F.w and q > (BAY[y & 3][xx & 3]+.5)/16: F.im.putpixel((xx, y), c('58f0a0') if q > .8 else c('28a878') if q > .45 else c('1c5c6c'))
        [F.dot(x+8+r.randrange(60), 20+r.randrange(70), 'ffffff') for _ in range(14)]; F.r(x+38, 14, 3, 136, '24344c'); F.r(x+5, 90, 68, 3, '24344c')
    for x in range(-10, M.w, 92):
        M.r(x, 0, 24, 150, '34445c'); M.r(x+17, 0, 7, 150, '223048'); M.r(x+3, 0, 3, 150, '50688c'); [M.r(x, y, 24, 1, '1c2840') for y in range(8, 150, 13)]; M.r(x-3, 0, 30, 8, '445878')
        M.r(x+38, 8, 34, 66, '0c2c20'); M.r(x+39, 9, 32, 60, '186840'); M.p([(x+39, 68), (x+71, 68), (x+55, 80)], '186840'); M.e(x+55, 32, 11, 12, 'c0ccdc'); M.r(x+48, 29, 5, 3, 'ff5040'); M.r(x+57, 29, 5, 3, 'ff5040'); M.r(x+50, 37, 11, 4, '1c2840'); M.p([(x+45, 40), (x+66, 40), (x+55, 54)], 'f0f4fc')
    def gear(L, x, y, R, col, n=10): [L.p([(x+math.cos(a-.14)*R*1.22, y+math.sin(a-.14)*R*1.22), (x+math.cos(a+.14)*R*1.22, y+math.sin(a+.14)*R*1.22), (x+math.cos(a+.24)*R*.9, y+math.sin(a+.24)*R*.9), (x+math.cos(a-.24)*R*.9, y+math.sin(a-.24)*R*.9)], col) for a in [k*2*math.pi/n for k in range(n)]]; L.e(x, y, R, R, col); L.e(x, y, R*.45, R*.45, '0c1424')
    gear(M, 130, 118, 18, '7c6440'); gear(M, 160, 132, 12, '9c8050', 8); gear(M, 330, 120, 20, '7c6440')
    floor(G, FY, ['34405c', '404e6c', '4c5c7c'], 'tile', '24304a', gap=42); G.r(0, FY-6, 460, 8, '586c90'); G.r(0, FY-6, 460, 2, '88a0c8'); G.r(0, FY+2, 460, 2, '1c2840')
    x = 330; G.r(x-34, FY-20, 68, 22, '24344c'); G.r(x-44, FY-8, 88, 12, '34445c'); G.r(x-24, FY-92, 48, 74, '186840'); G.r(x-20, FY-86, 40, 60, '28905c'); G.p([(x-28, FY-92), (x+28, FY-92), (x, FY-118)], 'c89030'); G.e(x, FY-98, 6, 6, 'ff5040'); [G.r(x+q, FY-44, 9, 28, 'c89030') for q in (-31, 22)]; G.r(x-22, FY-30, 44, 12, 'c03040')
    for x in (30, 110, 230, 430): G.r(x-1, FY-40, 4, 42, '5c5048'); G.p([(x-7, FY-48), (x+9, FY-48), (x+5, FY-38), (x-3, FY-38)], '8c7450'); [G.p([(x+1-w, FY-48), (x+1+w, FY-48), (x+1+o, FY-48-h)], q) for w, h, o, q in ((7, 22, 2, '1c9c58'), (5, 15, -1, '58f098'), (2.5, 8, 1, 'e8ffe8'))]
    for x in (60, 78, 160, 180, 270): s = r.randrange(12, 18); q = r.choice([('e03848', 'ffe060'), ('3c80d8', 'ffffff'), ('9048c0', 'ffd040')]); G.r(x, FY+3-s, s, s, q[0]); G.r(x+s//2-1, FY+3-s, 3, s, q[1]); G.r(x, FY+1-s, s, 3, q[1])

def render(name):
    W, pf, pm, fn = S[name]; r = random.Random(sum(map(ord, name)))
    F, M, G = Lay(int(VW+(W-VW)*pf)+2, 150), Lay(int(VW+(W-VW)*pm)+2, 150), Lay(W)
    fn(F, M, G, r); return name, W, F.im, M.im, G.im
def q15(im): 
    a = im.split()[3]; rgb = im.convert('RGB').quantize(64, Image.MEDIANCUT, dither=0).convert('RGB'); rgb.putalpha(a.point(lambda v: 255 if v > 127 else 0)); return rgb
def render_all(names=None):
    with ProcessPoolExecutor() as ex: return list(ex.map(render, names or list(S)))
def preview(W, F, M, G, cam=None):
    im = Image.new('RGBA', (W, VH), (0, 0, 0, 255)); im.alpha_composite(F.resize((W, F.height), Image.NEAREST) if False else F.crop((0, 0, min(F.width, W), F.height)), (0, 0)); return im
if __name__ == '__main__':
    out = sys.argv[1]; R = render_all(sys.argv[2:] or None); shots = []
    for n, W, F, M, G in R:
        for cam in ([0, W-256] if W < 500 else [0, (W-256)//2, W-256]):
            v = Image.new('RGBA', (256, 224), (0, 0, 0, 255))
            for L, p in ((F, S[n][1]), (M, S[n][2]), (G, 1)): v.alpha_composite(L.crop((int(cam*p), 0, int(cam*p)+256, L.height)), (0, 0))
            shots.append(v)
    per = 12
    for i in range(0, len(shots), per):
        sh = Image.new('RGB', (4*260, 3*228), (255, 255, 255)); [sh.paste(s.convert('RGB'), ((k % 4)*260, (k//4)*228)) for k, s in enumerate(shots[i:i+per])]; sh.resize((sh.width*3//2, sh.height*3//2), Image.NEAREST).save(f'{out}/sc_{i//per}.png')
    print(len(shots))
