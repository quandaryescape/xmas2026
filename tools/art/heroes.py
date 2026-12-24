import math
from px import *
from human import *

# ---------- RHETT ----------
RP = {'h': hx('5e3f2a'), 'H': hx('37241b'), 'i': hx('805638'), 'l': hx('fbd0a8'), 's': hx('ecb088'), 'S': hx('c98663'),
      'd': hx('93573f'), 'b': hx('37241b'), 'k': hx('1a1014'), 'w': hx('ffffff'), 'e': hx('6b4026'), 'm': hx('86473a'), 'n': hx('cf8a66'), 'u': hx('c98663'), 'r': hx('b84a48')}
RN = """
.......hhhhhhhhh......
.....hhhiihhiihhhh....
....hhiihhhiihhiihhh..
...hhiihhhiihhhihhihh.
..hhhihhhhihhhhhhhhhh.
..hhhhhhhhhhhhhhhhhhh.
..hhhhhhHHHhhhHHHhhhh.
..hhhHHHHsssssssssHhh.
..hhHHHsssslllllllsHh.
..HhHHsssslllllllllsH.
..HhHSssbbbbslllsbbbb.
..HHHSssssssslllsssss.
.sSHHSsskkkkssllskkks.
ssSSHSsswwkessllswkes.
sdsSSSssswkesslnswkss.
.sdsSSsssssssslnssss..
.ssSSSssssssssllnsss..
..SSSSssssssssSnndss..
....SSSssssssssssss...
....SSSsssmmmmmmsss...
....dSSSsssssssssS....
.....dSSSssuuuSssS....
......dSSSssssssS.....
.......dSSSSSSSS......
"""
RA = """
.......hhhhhhhhh......
.....hhhiihhiihhhh....
....hhiihhhiihhiihhh..
...hhiihhhiihhhihhihh.
..hhhihhhhihhhhhhhhhh.
..hhhhhhhhhhhhhhhhhhh.
..hhhhhhHHHhhhHHHhhhh.
..hhhHHHHsssssssssHhh.
..hhHHHsssslllllllsHh.
..HhHHsssslllllllllsH.
..HhHSsssssssslllssss.
..HHHSsbbbsslllssbbbs.
.sSHHSssbbbbbssbbbbbs.
ssSSHSsswkkkssllkkkes.
sdsSSSssswkesslnswkss.
.sdsSSsssssssslnssss..
.ssSSSssssssssllnsss..
..SSSSssssssssSnndss..
....SSSssssssssssss...
....SSSsssmmmmmssss...
....dSSSssmrrrmssS....
.....dSSSssmmmsssS....
......dSSSssssssS.....
.......dSSSSSSSS......
"""
RH = """
.......hhhhhhhhh......
.....hhhiihhiihhhh....
....hhiihhhiihhiihhh..
...hhiihhhiihhhihhihh.
..hhhihhhhihhhhhhhhhh.
..hhhhhhhhhhhhhhhhhhh.
..hhhhhhHHHhhhHHHhhhh.
..hhhHHHHsssssssssHhh.
..hhHHHsssslllllllsHh.
..HhHHsssslllllllllsH.
..HhHSssssbbsllbbssss.
..HHHSssbbbslllsbbbbs.
.sSHHSsskkssssllskkss.
ssSSHSsssskksslskksss.
sdsSSSsskksssslnskkss.
.sdsSSsssssssslnssss..
.ssSSSssssssssllnsss..
..SSSSssssssssSnndss..
....SSSssssssssssss...
....SSSssssmmssmsss...
....dSSSssmssmmssS....
.....dSSSssssssssS....
......dSSSssssssS.....
.......dSSSSSSSS......
"""
# ---------- MARY ----------
MP = {'h': hx('a06c3e'), 'H': hx('66402a'), 'i': hx('c48c50'), 'j': hx('e2b474'), 'l': hx('ffe0c8'), 's': hx('f6c4a2'), 'S': hx('d6957a'),
      'd': hx('a4644f'), 'b': hx('7a4c30'), 'k': hx('2a1a20'), 'w': hx('ffffff'), 'E': hx('1f4a8c'), 'e': hx('5a9ee0'), 'm': hx('a8485a'), 'M': hx('cf7078'), 'n': hx('d6957a'), 'g': hx('ffcc40'), 'p': hx('f0aa94'), 'r': hx('c85060')}
MN = """
........hhii...hhii.....
.....hihhijjhihijjihh...
...hihjjihhijihhijihhii.
.hhijihhihhhhihhhihiihhi
hihihhihhhihhhihhhhihhih
hhihhhhhHhhhhhHhhhihhih.
.hhhihHHHssshhhHhhhihh..
hihhhHHssssssshhHhhihhh.
ihhihHHssslllllsshHhhhih
hhihhHssslllllllllsHhihh
hihhHHssbbbbslllsbbbHhh.
.hhihHsssssssslllssssHh.
hihhhHSskkkkkssllkkkkh..
hhihHHSswwEessllswEesh..
ihhhHsSsswEesslnswEss...
hihhHgSssssssslnsssss...
.hihHgSspssssssllnsps...
.hhihHSSsssssssSnsss....
hihhH.SSsssssssssss.....
.hhiH..SSsssmmmmsss.....
.hihH..dSSsssMMsss......
..hhiH..dSSsssssS.......
..hiH....dSSSSSS........
...hH...................
"""
MA = """
........hhii...hhii.....
.....hihhijjhihijjihh...
...hihjjihhijihhijihhii.
.hhijihhihhhhihhhihiihhi
hihihhihhhihhhihhhhihhih
hhihhhhhHhhhhhHhhhihhih.
.hhhihHHHssshhhHhhhihh..
hihhhHHssssssshhHhhihhh.
ihhihHHssslllllsshHhhhih
hhihhHssslllllllllsHhihh
hihhHHsssssssslllsssHhh.
.hhihHssbbbssllllsbbsHh.
hihhhHSssbbbbbssbbbbsh..
hhihHHSswkkkkssllkkkeh..
ihhhHsSsswEesslnswEss...
hihhHgSssssssslnsssss...
.hihHgSspssssssllnsps...
.hhihHSSsssssssSnsss....
hihhH.SSsssssssssss.....
.hhiH..SSsssmmmmsss.....
.hihH..dSSssmrrmss......
..hhiH..dSSsssssS.......
..hiH....dSSSSSS........
...hH...................
"""
MH = """
........hhii...hhii.....
.....hihhijjhihijjihh...
...hihjjihhijihhijihhii.
.hhijihhihhhhihhhihiihhi
hihihhihhhihhhihhhhihhih
hhihhhhhHhhhhhHhhhihhih.
.hhhihHHHssshhhHhhhihh..
hihhhHHssssssshhHhhihhh.
ihhihHHssslllllsshHhhhih
hhihhHssslllllllllsHhihh
hihhHHssssbbslllbbssHhh.
.hhihHssbbbssllllsbbsHh.
hihhhHSskkssssllskkssh..
hhihHHSssskkssllkkssh...
ihhhHsSskkssssslskkss...
hihhHgSssssssslnsssss...
.hihHgSspssssssllnsps...
.hhihHSSsssssssSnsss....
hihhH.SSsssssssssss.....
.hhiH..SSsssmmssmss.....
.hihH..dSSsmssmmss......
..hhiH..dSSsssssS.......
..hiH....dSSSSSS........
...hH...................
"""
# super saiyan hair: spikes stacked above the same faces
GOLD = {'y': hx('ffd83a'), 'Y': hx('e09a18'), 'z': hx('fff6a0'), 'q': hx('a86410')}
SPIKE_R = """
...........z..........
......z....zy....z....
..z...zy..zyy...zy....
..zy..zyy.zyyy.zyy..z.
..zyy.zyyYzyyyYzyyyzy.
.zzyyYzyyyzyyyyzyyyyY.
.zyyyyyzyyyzyyyyyzyyY.
zyyzyyyyzyyyzyyyyyyY..
zyyyzyyyyzyyyyzyyyyyY.
.zyyyzyyyyyyyyyyzyyYY.
..YzyyyyYyyyyYyyyYyY..
.YyyyYyyyYyyyyYyyyyyY.
"""
SPIKE_M = """
............z...........
......z....zyy....z.....
..z...zy...zyyy..zy.....
..zy..zyy.zyyyy.zyy..z..
.zzyy.zyyYzyyyyYzyyyzy..
.zyyyYzyyyzyyyyyzyyyyYz.
zzyyyyyzyyyzyyyyyyzyyyY.
zyyzyyyyzyyyzzyyyyyyyyY.
zyyyzyyyyzyyyyzyyyzyyyY.
.zyyyzyyyyyyyyyyzyyyzYY.
YzyyzyyyYyyyyyYyyyYyyyY.
.YzyyyYyyyyyyyyyyyyYyy..
"""
def superize(rows, pal, spikes, cut, eye):
    """Swap the hair for gold and stack spikes on top."""
    rows = rows.strip('\n').split('\n'); w = max(map(len, rows))
    sp = spikes.strip('\n').split('\n'); sw = max(map(len, sp)); w2 = max(w, sw)
    conv = {'h': 'y', 'H': 'Y', 'i': 'z', 'j': 'z', 'b': 'q'}
    body = [''.join(conv.get(c, c) for c in r.ljust(w, '.')).ljust(w2, '.') for r in rows[cut:]]
    p = dict(pal); p.update(GOLD); p['e'] = eye; p['E'] = hx('0c6c68')
    return '\n'.join([r.ljust(w2, '.') for r in sp]+body), p

# ---- outfits ----
RED, BLK, WEB = hx('d02a30'), hx('24222f'), hx('ff6a5a')
JKT = ramp('14121e', '262433', '3d3b4e', '5a5870'); JRED = ramp('5a0f20', 'a01c2c', 'd8323a', 'ff6a5a')
KHAKI = ramp('6b5a3e', 'a08a5e', 'cdb886', 'ece0b8')
SHOE = ramp('121018', '2a2836', '4a4860', '8c8ca8')
def r_top(u, v, i, x, y):
    if .12+u*.1 < v < .78: # open jacket shows white tee
        if u > .95: return None
        if .3 < u < .62 and .28 < v < .68: return RED if int(x+y) % 2 else BLK   # graphic on the tee
        return WHITE[max(1, i)]
    if u < .22: return JRED[min(3, i+0)]
    if (x+y) % 5 == 0 or (x-y) % 7 == 0: return JRED[max(1, i-0)]
    return None
def r_slv(u, v, i, x, y):
    if u > .85: return JKT[i]
    if (x+2*y) % 6 == 0: return JKT[1]
    return None
def r_fore(u, v, i, x, y):
    if u > .82: return JKT[1]
    if (x-y) % 5 == 0: return JRED[max(1, i)]
    return None
def r_shin(u, v, i, x, y):
    return SHOE[min(2, i)] if u > .62 else None
RHETT = dict(skin=SKIN, top=JKT, sleeve=JRED, fore=JKT, pants=KHAKI, shin=SKIN, shoe=SHOE, dtop=r_top, dsleeve=r_slv, dfore=r_fore, dshin=r_shin,
             pal=RP, heads=dict(n=RN, a=RA, h=RH), chest=8.2, waist=7.2, sw=5, hem=.7, torso=15.5, ra=(3.8, 3.1, 3.1))

PUR = ramp('3e1c58', '6a2f92', '9448c4', 'bd78e8')
OVR = ramp('10131f', '1f2536', '323b54', '4d5a7c')
YSH = ramp('8a5a18', 'd09a28', 'f8d048', 'fff2a0')
def m_top(u, v, i, x, y):
    if u > .42 and -.55 < v < .92:
        if abs(u-.5) < .07 and (abs(v+.3) < .15 or abs(v-.7) < .15): return YSH[2]  # buckles
        if .62 < u < .85 and .0 < v < .5 and int(y) % 4 == 0: return OVR[3]
        return OVR[i]
    if u <= .42 and (abs(v+.3) < .18 or abs(v-.68) < .18): return OVR[min(3, i+1)]
    if u > .8: return OVR[i]
    return None
def m_shin(u, v, i, x, y): return OVR[min(3, i+1)] if u > .86 else None
MARY = dict(skin=ramp('9a5a48', 'dd9a7c', 'fbcba8', 'ffe6cf'), top=PUR, sleeve=PUR, fore=ramp('9a5a48', 'dd9a7c', 'fbcba8', 'ffe6cf'), pants=OVR, shin=OVR, shoe=YSH,
            dtop=m_top, dshin=m_shin, pal=MP, heads=dict(n=MN, a=MA, h=MH), chest=7.2, waist=6.6, sw=4.4, torso=15, ra=(3.3, 2.7, 2.7), rl=(4.4, 3.7, 3.3), hdx=-.5)

def sup(sp, spikes, cut):
    d = dict(sp); hs = {}
    for k, r in sp['heads'].items(): hs[k], d['pal'] = superize(r, sp['pal'], spikes, cut, hx('20b8a8'))
    d['heads'] = hs; return d
RHETT_SS = sup(RHETT, SPIKE_R, 7); MARY_SS = sup(MARY, SPIKE_M, 6)

# ---- special-move costumes: marathon Rhett, Nurse Mary ----
YEL = ramp('8a6a10', 'd8a818', 'f8d838', 'fff49a'); RBLU = ramp('10204a', '1c3c8c', '3468d0', '6c9cf4'); GRYS = ramp('2c2e3a', '4a4e60', '70768c', 'a0a8bc')
SCRUB = ramp('1c3c7a', '2c64b4', '4c94e4', '8cc4ff')
def run_top(u, v, i, x, y):
    if .45 < u < .72 and -.1 < v < .75: return hx('d83038') if u < .52 else (hx('202030') if int(x) % 2 == 0 and .54 < u < .66 else hx('ffffff'))
    if abs(v-.35) < .16 and u <= .45: return RBLU[2]
    return RBLU[i] if u > .72 else None
def medal(f, ps, hip, ch): f.ell((ch[0]+3, ch[1]+8), 2.3, 2.3, ramp('a06a10', 'f0b828', 'fff09a'))
def headband(rows, a='y', at=6):
    r = rows.strip('\n').split('\n'); out = list(r)
    for j in (at, at+1): out[j] = ''.join(c if c == '.' else (a if j == at else 'Y') for c in r[j])
    return '\n'.join(out)
RP2 = dict(RP); RP2.update(GOLD) if 'GOLD' in globals() else None
RHETT_RUN = dict(RHETT, top=YEL, sleeve=YEL, fore=SKIN, pants=GRYS, dtop=run_top, dsleeve=None, dfore=None, dshin=None, shoe=RBLU, pal=RP2, over=medal, heads={k: headband(v) for k, v in RHETT['heads'].items()})
def ncap(rows):
    r = rows.strip('\n').split('\n')
    cap = ['.......WWWWWWWWWWW......', '......WWWWWrrWWWWWW.....', '......WWWWrrrrWWWWW.....', '......VWWWWrrWWWWWV.....']
    return '\n'.join(cap[:2]+[''.join(a if a != '.' else b for a, b in zip(c, l.ljust(24, '.'))) for c, l in zip(cap[2:], r[:2])]+r[2:])
MP2 = dict(MP); MP2.update({'W': hx('ffffff'), 'V': hx('b4bed6'), 'r': hx('e02838')})
def scrub(u, v, i, x, y): return hx('fbcba8') if u < .3 and abs(v-.3) < .28-u*.8 else (hx('ffffff') if .4 < u < .6 and -.5 < v < -.1 else None)
def paddles(f, ps, out):
    for k in ('hf', 'hn'):
        h = out[k]; f.ell((h[0]+2, h[1]), 2.2, 3.4, ramp('606878', 'b8c0d0', 'f0f4fc')); f.dot(h[0]+2, h[1], hx('e02838'))
MARY_NUR = dict(MARY, top=SCRUB, sleeve=SCRUB, pants=SCRUB, shin=SCRUB, shoe=WHITE, dtop=scrub, dshin=None, pal=MP2, front=paddles, heads={k: ncap(v) for k, v in MARY['heads'].items()})

# ---------- CHELINA the greyhound ----------
FUR = ramp('0d0c14', '1d1c28', '32313f', '4d4c5e', '7c7b90')
GRY = ramp('3a3a4a', '6d6d80', 'a0a0b2', 'd0d0dc', 'f6f6fa')
GLD = ramp('8a4a08', 'c98410', 'f8bc28', 'ffe25a', 'fffbc0')
GLT = ramp('b07010', 'e8a820', 'ffd850', 'fff09a', 'ffffff')
COL = ramp('7a2410', 'd85a20', 'ffa040')
D = dict(by=0, bx=0, tilt=0, neck=(9, -11), head=(9, 1.5), hr=.18, legs=((0, 0), (0, 0), (0, 0), (0, 0)), tail=(-6, 12), jaw=0, ear=0, dy=0, rot=0, eye='o', arch=0)
def dp(**k): d = dict(D); d.update(k); return d

def dog(ps, gold=False):
    f = Fig(); F, G = (GLD, GLT) if gold else (FUR, GRY)
    bx, by = ps['bx'], ps['by']+ps['dy']; dy = ps['dy']
    t = ps['tilt']; rot = lambda x, y: (bx+x*math.cos(t)-y*math.sin(t), by-25+x*math.sin(t)+y*math.cos(t))
    chest, rump = rot(9, 1), rot(-12, 0); mid = rot(-2, -4-ps['arch'])
    def foreleg(root, o, bias):
        ft = (root[0]+1+o[0], -1.6+o[1]+dy); el, ft = ik(root, ft, 11, 11.5, .9 if o[1] < -2 else .25)
        f.cap(el, ft, 1.7, 1.35, F, bias=bias); f.cap(root, el, 2.9, 1.8, F, bias=bias)
        f.ell((ft[0]+1.2, ft[1]+.5), 2.3, 1.5, G if not gold else F, bias=bias-.1)
    def hindleg(root, o, bias):
        ft = (root[0]-3+o[0], -1.6+o[1]+dy)
        hock = (ft[0]-3.2, ft[1]-7.5); kn, _ = ik(root, hock, 9.5, 9.5, -1.0)
        f.cap(hock, ft, 1.6, 1.35, F, bias=bias); f.cap(kn, hock, 2.6, 1.5, F, bias=bias); f.cap(root, kn, 5.2, 3, F, bias=bias)
        f.ell((ft[0]+1.4, ft[1]+.5), 2.3, 1.5, G if not gold else F, bias=bias-.1)
    l = ps['legs']
    tb = rot(-16, -1); tm = (tb[0]+ps['tail'][0]*.6, tb[1]+ps['tail'][1]*.65); te = (tb[0]+ps['tail'][0], tb[1]+ps['tail'][1])
    foreleg((chest[0]+1, chest[1]+4), l[1], -.35); hindleg((rump[0]+2, rump[1]+2), l[3], -.35)
    f.cap(tm, te, 1.1, .8, F, grp=90); f.cap(tb, tm, 1.7, 1.1, F, grp=90)
    g = 91
    f.cap(mid, rump, 5.6, 6.6, F, grp=g); f.cap(chest, mid, 8.2, 5.4, F, grp=g)
    f.ell((chest[0]+1.5, chest[1]+2.5), 6.8, 7.4, F, grp=g)
    if not gold:
        f.cap((chest[0]+5.5, chest[1]+2.5), (chest[0]+4, chest[1]+7), 1.6, 1.4, ramp('32313f', '4d4c5e', '8a8a9c', 'b8b8c8'), grp=g)
        for i in range(4):
            for k in range(3): f.dot(chest[0]-7-i*2.6+k*.5, chest[1]-1+k*1.6, F[1])   # ribs
    else:
        for i in range(4):
            for k in range(3): f.dot(chest[0]-7-i*2.6+k*.5, chest[1]-1+k*1.6, F[1])
    hindleg((rump[0]-1, rump[1]+2), l[2], 0); foreleg((chest[0]-1, chest[1]+5), l[0], 0)
    nb = (chest[0]+3, chest[1]-3); nt = (nb[0]+ps['neck'][0], nb[1]+ps['neck'][1])
    f.cap(nb, nt, 5, 3.3, F, grp=g)
    cx, cy = nb[0]*.42+nt[0]*.58, nb[1]*.42+nt[1]*.58
    n = math.hypot(*ps['neck']); px_, py_ = -ps['neck'][1]/n*3.9, ps['neck'][0]/n*3.9
    f.cap((cx-px_, cy-py_), (cx+px_, cy+py_), 1.5, 1.5, COL if not gold else ramp('5a1020', 'c02838', 'ff6a5a')); f.ell((cx+px_*.8, cy+py_*.8+2), 1.5, 1.5, YSH)
    # head: skull + long tapering muzzle, silver with age
    a = ps['hr']; hd = (nt[0]+1.5, nt[1]-.8); R = lambda x, y: (hd[0]+x*math.cos(a)-y*math.sin(a), hd[1]+x*math.sin(a)+y*math.cos(a))
    if ps['jaw']: f.cap(R(4, 4), R(13, 4.5+ps['jaw']), 2, 1.3, G, grp=95, bias=-.3); f.cap(R(4, 3.4), R(11, 3.4+ps['jaw']*.7), 1.1, .8, ramp('601828', 'e05870'), grp=95)
    f.ell(hd, 6, 5.4, F, rot=a, grp=96); f.cap(R(2.4, 1), R(15, 2.1), 4.4, 2, G, grp=96); f.ell(R(1.8, -.2), 5, 4.5, G, rot=a, grp=96, bias=-.1)
    f.ell(R(16.4, 1), 1.9, 1.6, BLACK, grp=97)
    ex, ey = R(3.6, -1.8)
    if ps['eye'] == 'x':
        for q in ((-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)): f.dot(ex+q[0], ey+q[1], OUT)
    elif ps['eye'] == '-':
        for q in (-1, 0, 1): f.dot(ex+q, ey, OUT)
    else:
        for q in ((0, 0), (1, 0), (0, 1), (1, 1)): f.dot(ex+q[0], ey+q[1], OUT if not gold else hx('108878'))
        f.dot(ex+1, ey, hx('ffffff'))
        if ps['eye'] == 'a': [f.dot(ex+q, ey-1-(q < 0), OUT) for q in (-1, 0, 1, 2)]
    e = ps['ear']; f.cap(R(-2.4, -3.8), R(-7.6+e*2, -2.8-e*5), 2.6, 1.4, F, grp=98, bias=-.1)
    if gold: # spiky crest and mane
        for k, (x, y, s) in enumerate(((1, -4, 9), (-2, -4, 11), (-5, -2, 10), (-8, 3, 9), (-11, 8, 8))):
            b = R(x, y); tip = (b[0]-s*.62, b[1]-s*.85)
            f.poly([(b[0]-3, b[1]+2), (b[0]+3, b[1]+.5), tip], ramp('e09a18', 'ffd83a', 'fff6a0'), grp=99+k, shade=lambda X, Y, b=b: 2 if X > b[0]-1 else 1)
    q = R(-1, -5.4); f.hat = (int(round(q[0])), int(round(q[1])))
    if ps['rot'] == 180:
        im = f.image(); return im.transpose(Image.ROTATE_180)
    return f.image(rot=ps['rot'])

def dog_poses():
    A = {}
    A['idle'] = [dp(by=d, tail=(-6+w, 12-abs(w)), legs=((0, 0), (3, 0), (0, 0), (4, 0))) for d, w in ((0, 0), (.4, -2), (.8, -4), (.4, -2))]
    def gait(n, st, lf, ph, **k):
        out = []
        for i in range(n):
            a = 2*math.pi*i/n; o = lambda p: (st*math.cos(p), -max(0, math.sin(p))*lf)
            out.append(dp(by=-.8*abs(math.sin(a)), legs=(o(-a+ph[0]), o(-a+ph[1]), o(-a+ph[2]), o(-a+ph[3])), tail=(-9, 8+2*math.sin(a)), **k))
        return out
    A['walk'] = gait(8, 10, 5, (0, math.pi, math.pi*.5, math.pi*1.5), neck=(10, -9))
    run = []
    for i in range(6):   # double-suspension gallop: stretch, land, tuck
        a = 2*math.pi*i/6; c = math.cos(a); s = math.sin(a)
        run.append(dp(by=-2-2*abs(c), tilt=.09*s, arch=max(0, -c)*4, neck=(12, -5), hr=.06, tail=(-13, 2+3*s), ear=.1, eye='a',
                      legs=((13*c, -3-3*abs(c)+2*s), (11*c+3, -4-3*abs(c)-2*s), (-13*c+3, -3-3*abs(c)-2*s), (-11*c, -4-3*abs(c)+2*s))))
    A['run'] = run
    b = ((-2, 0), (2, 0), (-2, 0), (2, 0))
    A['p1'] = [dp(bx=-3, neck=(6, -11), legs=b, eye='a'), dp(bx=5, neck=(13, -5), jaw=5, hr=.05, legs=((-3, 0), (0, 0), (-7, 0), (-3, 0)), eye='a', tail=(-10, 6)), dp(bx=2, neck=(11, -7), jaw=1, legs=((-1, 0), (1, 0), (-4, 0), (0, 0)), eye='a')]
    A['p2'] = [dp(bx=-2, neck=(8, -13), legs=b, eye='a', jaw=4), dp(bx=6, neck=(13, -8), jaw=1, hr=.3, legs=((-3, 0), (0, 0), (-8, 0), (-4, 0)), eye='a', tail=(-10, 6)), dp(bx=3, neck=(11, -9), legs=((-1, 0), (1, 0), (-4, 0), (0, 0)), eye='a')]
    A['up'] = [dp(by=3, neck=(12, -2), hr=.3, legs=((0, 0), (3, 0), (1, 0), (4, 0)), eye='a'), dp(tilt=-.62, bx=2, by=-5, neck=(9, -12), hr=-.35, legs=((14, -16), (11, -20), (2, 0), (6, 0)), jaw=3, eye='a', tail=(-9, 9)),
               dp(tilt=-.55, bx=2, by=-4, neck=(9, -12), hr=-.3, legs=((12, -13), (9, -17), (2, 0), (6, 0)), eye='a', tail=(-9, 9)), dp(tilt=-.2, by=-1, legs=((5, -3), (3, -5), (0, 0), (4, 0)), eye='a')]
    A['kick'] = [dp(tilt=.1, by=1, legs=((1, 0), (4, 0), (5, -2), (8, -2)), eye='a'), dp(tilt=-.5, bx=4, by=-6, neck=(12, -9), jaw=5, hr=-.1, legs=((12, -12), (9, -9), (1, 0), (5, 0)), eye='a', tail=(-10, 5)),
                 dp(tilt=-.45, bx=5, by=-5, neck=(12, -8), jaw=1, legs=((11, -10), (8, -7), (0, 0), (4, 0)), eye='a', tail=(-10, 5)), dp(tilt=-.1, by=0, legs=((3, -1), (3, 0), (0, 0), (4, 0)))]
    A['jump'] = [dp(tilt=-.35, neck=(10, -9), legs=((9, -11), (6, -8), (-6, -3), (-3, -4)), tail=(-9, 9), ear=.6), dp(tilt=.2, neck=(11, -7), legs=((8, -3), (6, -6), (-9, -9), (-6, -8)), tail=(-9, -5), ear=1)]
    A['jk'] = [dp(tilt=.18, neck=(13, -3), jaw=4, hr=.25, legs=((12, -5), (9, -8), (-12, -10), (-10, -8)), tail=(-13, -3), eye='a', ear=.8)]
    A['hurt'] = [dp(bx=-3, tilt=.06, neck=(5, -11), hr=.6, legs=((2, 0), (5, 0), (-1, 0), (3, 0)), tail=(-2, 13), eye='x', ear=1), dp(bx=-4, by=2, tilt=.08, neck=(5, -9), hr=.7, legs=((3, 0), (6, 0), (0, 0), (4, 0)), tail=(0, 13), eye='x', ear=1)]
    A['fall'] = [dp(tilt=.1, neck=(8, -9), legs=((6, -6), (9, -9), (6, -8), (9, -4)), rot=60, eye='x')]
    A['down'] = [dp(by=-8, dy=0, neck=(12, 1), hr=-.1, legs=((3, -13), (8, -10), (-3, -14), (3, -11)), tail=(-9, 3), eye='-', ear=1, rot=180)]
    A['getup'] = [dp(by=8, neck=(9, -8), hr=.4, legs=((6, 0), (9, 0), (7, 0), (10, 0)), tail=(-8, 5), eye='-')]
    A['win'] = [dp(tilt=.42, by=2, bx=-2, neck=(9, -11), hr=-.1, legs=((9, 0), (12, 0), (0, 0), (4, 0)), tail=(-5, -13), jaw=3), dp(tilt=.42, by=1, bx=-2, neck=(9, -12), hr=-.2, legs=((9, 0), (12, 0), (0, 0), (4, 0)), tail=(-11, -9), jaw=4)]
    A['sp'] = [dp(by=5, bx=-3, neck=(8, -8), hr=.1, legs=((5, 0), (8, 0), (4, 0), (7, 0)), eye='a', tail=(-9, -6))]+run[:2]
    return A

def build():
    H = hero_poses(); out = {}
    for nm, sp in (('rhett', RHETT), ('mary', MARY), ('rhettS', RHETT_SS), ('maryS', MARY_SS)):
        for a, ps in H.items():
            for i, p in enumerate(ps):
                q = dict(p)
                if a == 'idle' and i == 0: pass
                use = sp
                if a == 'sp' and nm == 'rhett': use = RHETT_RUN
                if a == 'sp' and nm == 'mary': use = MARY_NUR
                out[f'{nm}.{a}.{i}'] = human(use, q).image(rot=q['rot'])
    for a, ps in dog_poses().items():
        for i, p in enumerate(ps):
            out[f'chelina.{a}.{i}'] = dog(p); out[f'chelinaS.{a}.{i}'] = dog(p, True)
    return out

if __name__ == '__main__':
    import sys
    o = sys.argv[1]; B = build()
    for nm in ('rhett', 'mary', 'chelina'):
        fr = [B[k] for k in B if k.startswith(nm+'.')]
        strip([im.crop((12, 14, 100, 100)) for im in fr], 2, cols=11).save(f'{o}/h_{nm}.png')
    big = [B[f'{n}.{a}'] for n in ('rhett', 'rhettS', 'mary', 'maryS', 'chelina', 'chelinaS') for a in ('idle.0', 'p1.1')]
    strip([im.crop((14, 12, 100, 100)) for im in big], 5, cols=4).save(f'{o}/h_big.png')
