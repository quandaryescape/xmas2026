"""Doom Claus's minions, the boss himself, pickups and effects."""
import math, random
from px import *
from human import *
from heroes import YSH, OVR, PUR, KHAKI, SHOE, JRED, GRY, FUR, GLD
from people import NAV, BRN, WSH, GRY2, BLU, PNK, ORG, MINT, JEAN
GLOVE = ramp('8c90a8', 'c4c8d8', 'f0f2f8', 'ffffff'); STEEL = ramp('2c3240', '566074', '8c98ae', 'c4d0e0', 'f4faff')
GOLD = ramp('7a4a0c', 'c88a1c', 'f8c83c', 'fff2a0'); REDR = ramp('4a0c18', '94182a', 'd8303c', 'ff7060'); GRN = ramp('0c2c20', '14523a', '28845a', '58bc84')
MARB = ramp('6a7088', 'a0a8bc', 'd4dae6', 'f8faff'); WOOD = ramp('4a2814', '7c4a24', 'b0743c', 'dca868'); CARD = ramp('6c4826', '9c7040', 'c89a60', 'e8c48c')
INK = hx('1c1424'); RED = hx('e02838'); W = hx('ffffff'); GLOW = hx('ff4030')

# ---------------- mascots: a body with noodle limbs and a grumpy face ----------------
def face(f, x, y, mood, sp=3.2, big=1):
    if mood == 'h':
        for s in (-1, 1):
            for q in ((-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)): f.dot(x+s*sp+q[0], y+q[1], INK)
        for i in range(-2, 3): f.dot(x+i, y+5-(abs(i) == 1), INK)
        return
    for s in (-1, 1):
        f.ell((x+s*sp, y), 2*big, 2.5*big, [W, W], grp=200)
        f.dot(x+s*sp+.6, y+.3, INK); f.dot(x+s*sp+.6, y+1, INK)
        for i in range(-2, 3): f.dot(x+s*sp+i, y-2.4*big+(-s*i*.55), INK)
    if mood == 'a':
        f.ell((x+.5, y+6), 3.2, 2.2, [INK, INK], grp=201)
        for i in (-2, 0, 2): f.dot(x+i, y+4.6, W)
    else:
        for i in range(-3, 4): f.dot(x+i, y+5.4-(abs(i) < 2)*1, INK)

def mascot(body, y=-20, sho=(7, -2), legw=4, limb=ramp('241c2c', '3a3044', '544a60'), glove=GLOVE, shoe=JRED, arm=(6, 6), hold=None, leg=(5.5, 5.5)):
    def one(mode, i=0):
        f = Fig(); m = 'n'; dx = 0; lean = 0; a = 2*math.pi*i/4; by = y
        fn, ff, hn, hf = (-legw, 0), (legw, -1), (-7, 7), (8, 6)
        if mode == 'walk':
            fn = (-legw*.3+5*math.cos(-a), -max(0, math.sin(-a))*4); ff = (legw*.3+5*math.cos(-a+math.pi), -1-max(0, math.sin(-a+math.pi))*4)
            hn = (-4-4*math.cos(-a), 6); hf = (6+4*math.cos(-a), 5); by = y-1.4*abs(math.sin(a))
        if mode == 'wind': dx = -3; hn = (-8, -8); hf = (7, 1); m = 'a'; by = y+1
        if mode == 'atk': dx = 4; hn = (12, 1); hf = (12, 3); m = 'a'; fn = (-legw-3, 0)
        if mode in ('hurt', 'down'): dx = -3; hn = (-8, -4); hf = (9, -4); m = 'h'
        c = (dx, by)
        def lm(r, t, l1, l2, b, w, bias=0): k, t = ik(r, t, l1, l2, b); f.cap(k, t, w, w, limb, bias=bias); f.cap(r, k, w, w, limb, bias=bias); return t
        h = lm((c[0]+sho[0], c[1]+sho[1]), (c[0]+sho[0]+hf[0], c[1]+sho[1]+hf[1]), *arm, 1, 1.4, -.2); f.ell(h, 2.6, 2.6, glove, bias=-.15)
        for t, r, b in ((ff, legw*.7, -.2), (fn, -legw*.7, 0)):
            e = lm((c[0]+r, c[1]+8), (t[0], t[1]-2.6), *leg, -1, 1.5, b); f.cap((e[0]-.6, e[1]+.9), (e[0]+3, e[1]+1.1), 2.4, 2, shoe, bias=b)
        body(f, c, m, i)
        h = lm((c[0]-sho[0]+1, c[1]+sho[1]), (c[0]-sho[0]+hn[0], c[1]+sho[1]+hn[1]), *arm, 1, 1.4); f.ell(h, 2.8, 2.8, glove)
        if hold: hold(f, h, mode)
        return f.image(rot=90 if mode == 'down' else 0)
    return {'walk.0': one('walk', 0), 'walk.1': one('walk', 1), 'walk.2': one('walk', 2), 'walk.3': one('walk', 3), 'wind.0': one('wind'), 'atk.0': one('atk'), 'hurt.0': one('hurt'), 'down.0': one('down')}

def b_peanut(f, c, m, i):          # one big angry peanut, shell and all
    x, y = c; R = ramp('8c5a2a', 'c08c4c', 'e6bc7c', 'fae2ae'); cx, cy = round(x), round(y)
    def shell(u, v, i, X, Y): a, b = int(X)-cx, int(Y)-cy; return R[max(0, i-1)] if (a+b*2) % 6 == 0 and (b % 3) != 0 or (a-b*2) % 6 == 0 and (b % 3) == 1 else None
    f.cap((x, y-10), (x, y+3), 6, 6.6, R, grp=40, decal=shell); f.ell((x, y+3.5), 9.4, 8.4, R, grp=40, decal=shell); f.ell((x, y-11.5), 8.4, 8, R, grp=40, decal=shell)
    f.cap((x-.5, y-19.5), (x-2, y-21.5), 1.4, .9, R, grp=39); face(f, x+1, y-12, m, 3.2)
def b_pizza(f, c, m, i):
    x, y = c; CH = ramp('b06a10', 'e8a420', 'fcd048', 'fff09a')
    f.poly([(x-12, y-13), (x+13, y-13), (x+1, y+13)], CH, shade=lambda X, Y: 2 if (X-x)+(Y-y)*.5 < 5 else 1)
    for (a, b, r) in ((-6, -8, 2.7), (7, -9, 2.5), (1, 5, 2.3)): f.ell((x+a, y+b), r, r, REDR)
    f.cap((x-11.5, y-14), (x+12.5, y-14), 3.2, 3.2, WOOD)
    for a, l in ((-8, 4), (5, 5)): f.cap((x+a, y-2), (x+a+(1 if a < 0 else -1), y-2+l), 1.1, .9, CH, grp=60)
    face(f, x+.5, y-5, m, 3)
def b_cone(f, c, m, i):
    x, y = c; f.cap((x, y-15), (x, y+7), 2.4, 9, ramp('8a2c08', 'd8501c', 'ff8038', 'ffb070'), decal=lambda u, v, i, X, Y: GLOVE[i] if .28 < u < .42 or .72 < u < .85 else None)
    f.cap((x-10, y+9.5), (x+10, y+9.5), 2.3, 2.3, ramp('8a2c08', 'd8501c', 'ff8038', 'ffb070')); face(f, x+.5, y-1, m, 2.7)
def b_cake(f, c, m, i):
    x, y = c; WH = ramp('b8a8b8', 'e4d8e4', 'fcf4fa', 'ffffff')
    for yy, w, h in ((y+4, 14, 7), (y-9, 10, 6), (y-20, 6.5, 5)):
        f.poly([(x-w, yy-h), (x+w, yy-h), (x+w, yy+h), (x-w, yy+h)], WH, shade=lambda X, Y, w=w: 3 if X-x < -w*.5 else 2 if X-x < w*.4 else 1)
        for k in range(int(-w)+2, int(w), 4): f.ell((x+k, yy-h+1), 2.2, 2.4, PNK, grp=70)
    f.cap((x-2.5, y-31), (x-2.5, y-27), 1.7, 1.5, NAV); f.cap((x+2.5, y-31), (x+2.5, y-27), 1.7, 2.4, GLOVE); f.ell((x-2.5, y-33.5), 1.6, 1.6, SKIN); f.ell((x+2.5, y-33.5), 1.6, 1.6, SKIN)
    face(f, x+1, y-1, m, 4, 1.2)
def b_popcorn(f, c, m, i):
    x, y = c
    for k in range(11): f.ell((x-9+(k*5) % 19, y-13-(k*3) % 7), 3.4, 3.1, ramp('b08a40', 'f0d890', 'fff8d8', 'ffffff'), grp=60+k)
    f.poly([(x-11, y-11), (x+11, y-11), (x+8.5, y+11), (x-8.5, y+11)], REDR, decal=lambda u, v, i, X, Y: (hx('d8303c') if int((X-x+30)/3.7) % 2 else hx('fff6ee')) if X-x < 6 else (hx('94182a') if int((X-x+30)/3.7) % 2 else hx('c4b8c0'))); face(f, x, y-3, m, 3.4)
def b_ginger(f, c, m, i):
    x, y = c; G = ramp('6a3414', 'a05a28', 'cc8040', 'eaa868'); f.cap((x, y-2), (x, y+7), 6.8, 7, G); f.ell((x, y-12), 9.4, 8.6, G, grp=1)
    for k in (-1, 4): f.ell((x+1.5, y+k), 1.3, 1.3, REDR if k < 0 else GRN)
    for k in range(-6, 7): f.dot(x+k, y-18.5+(abs(k) > 3)+(k % 2)*.9+(abs(k) > 5), W)
    face(f, x+1, y-12.5, m, 3.5)
def b_barrel(f, c, m, i):
    x, y = c; f.cap((x, y-7), (x, y+5), 10.5, 10.5, WOOD, decal=lambda u, v, i, X, Y: STEEL[i] if int(Y-y) in (-12, -11, 8, 9) else (WOOD[0] if int(X-x+40) % 5 == 0 else None)); face(f, x+1, y-3, m, 3.6)
def b_turkey(f, c, m, i):
    x, y = c; cols = (REDR, ORG, GOLD, ORG, REDR, ORG, GOLD)
    for k, col in enumerate(cols): a = math.pi*(1.12+k*.13); f.cap((x-3, y), (x-3+17*math.cos(a), y+17*math.sin(a)), 2, 4, col, bias=-.1)
    f.ell((x, y+1), 10, 9.6, BRN); f.cap((x+5, y-4), (x+8, y-13), 3.6, 3.2, BRN, grp=2); f.ell((x+8.5, y-14), 4.4, 4, ramp('3c5a90', '6a8cc4', '9cc0ec')); f.cap((x+12, y-13.5), (x+15, y-12.5), 1.6, .8, GOLD); f.cap((x+11.5, y-11), (x+11, y-7), 1.3, 1.5, REDR)
    if m == 'h': [f.dot(x+9+q[0], y-14+q[1], INK) for q in ((-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0))]
    else: f.ell((x+9.4, y-14.4), 1.6, 1.8, [W, W]); f.dot(x+9.6, y-14.6, INK); [f.dot(x+8+q, y-17+q*.6, INK) for q in range(4)]
def b_caps(f, c, m, i):
    x, y = c; f.ell((x, y), 11.5, 11.5, ramp('0c4a50','148088','2cc0c0','90f4ec'), decal=lambda u, v, i, X, Y: INK if abs(Y-y) < 1.2 else (GLOVE[i] if Y > y else None)); f.ell((x+1, y), 3.4, 3.4, [INK, INK]); f.ell((x+1, y), 2.2, 2.2, GLOVE); face(f, x+1, y-6, m, 4) if m != 'h' else face(f, x+1, y-5, m, 4)

# ---------------- humanoid minions ----------------
def hd(rows, pal, drop=0):
    p = {k: hx(v) for k, v in pal.items()}; return lambda f, at, m: f.map(rows if not isinstance(rows, dict) else rows.get(m, rows['n']), p, (at[0], at[1]+drop))
CROWN = """
...y.....yy.....yy.....y
...yy....yy.....yy....yy
...yyy..yyyy...yyyy..yyy
...yyyyyyyyyyyyyyyyyyyyy
...yYyyrryyyyrryyyyrryYy
...YYyyrryyyyrryyyyrryYY
...YYYYYYYYYYYYYYYYYYYYY
....wssssssssssssssssSS.
....wssssssssssssssssSS.
..bbwskkkkkssskkkkkssSS.
..bbwsskkkkkskkkkksssSS.
..bbwsskRRRkskRRRksssSb.
..bbwsskkkkkskkkkksssSb.
....wssssssssssssssssS..
....wsssssssSSsssssssS..
....wssssssssssssssssS..
....sskbkbkbkbkbkbssSS..
....sskbkbkbkbkbkbssS...
.....sssssssssssssSS....
......SSSSSSSSSSSSS.....
"""
ELF = """
....G...................
...GGG..................
...gGGG.................
....gGGGGG..............
.....gGGGGGGG...........
.....gGGGGGGGGGG........
....gGGGGGGGGGGGG.......
....gGGGGGGGGGGGGG......
...gGGGGGGGGGGGGGGG.....
...rrrrrrrrrrrrrrrrr....
...rRrrRrrRrrRrrRrrr....
.......sssslllllllss....
......sssslllllllllss...
SS...Sssssssslllssss....
.SSs.Ssbbbsslllssbbbs...
..SSsSssbbbbbssbbbbbs...
.ssSSSsswkkkssllkkkes...
.sdsSSssswkesslnswkss...
..sdSSsssssssslnssss....
..ssSSssssssssllnsss....
...SSSssssssssSnndss....
....SSSssssssssssss.....
....SSSsssmmmmmmsss.....
....dSSSsssssssssS......
.....dSSSssuuuSssS......
......dSSSssssssS.......
.......dSSSSSSSS........
"""
BOXB = """
...........r............
...........k............
...........k............
..cccccccccccccccccccc..
..lcccccccccccccccccCC..
..lcccccccccccccccccCC..
..lcckkkkkkcckkkkkkcCC..
..lcckyyyykcckyyyykcCC..
..lcckykkykcckykkykcCC..
..lcckyyyykcckyyyykcCC..
..lcckkkkkkcckkkkkkcCC..
..lcccccccccccccccccCC..
..lcccccccccccccccccCC..
..lccckkkkkkkkkkkkccCC..
..lccckWkWkWkWkWkkccCC..
..lccckkkkkkkkkkkkccCC..
..lcccccccccccccccccCC..
..lcccccccccccccccccCC..
..CCCCCCCCCCCCCCCCCCCC..
"""
NINJ = """
........................
.......kkkkkkkkk........
.....kkjjkkkkkkkkk......
....kjjkkkkkkkkkkkk.....
...kjjkkkkkkkkkkkkkk....
...kjkkkkkkkkkkkkkkk....
r.kkkkkkkkkkkkkkkkkkk...
rrrrrrrrrrrrrrrrrrrrr...
rrrRRRRRRRRRRRRRRRRRR...
.r.kRRRRRRRRRRRRRRRRk...
rr.kkkksssssslllssskk...
r..kkkkbbbsslllssbbbk...
..skkkksbbbbbssbbbbbk...
.sskkkkswkkkssllkkkek...
.sdkkkksswkesslnswkkk...
..skkkkkkkkssskkkkkkk...
..skjkkkkkkkkkkkkkkkk...
...kjkkkkkkkkkkkkkkkk...
...kjjkkkkkkkkkkkkkk....
....kjkkkkkkkkkkkkkk....
....kkkkkkkkkkkkkkk.....
.....kkkkkkkkkkkkk......
......kkkkkkkkkkk.......
.......kkkkkkkkk........
"""
STAT = """
......rrrrrrrrrrrr......
....rrRrrRrrRrrRrrrr....
...rRrrRrrRrrRrrRrrRr...
...rrrrrrrrrrrrrrrrrr...
.....yyyyyyyyyyyyyy.....
....yYyyyyyyyyyyyyyy....
...yYyyyyyyyyyyyyyyyy...
...yYyyyyyyyyyyyyyyyy...
...yYYYYYYYYYYYYYYYYYy..
...yyyy..sssssssss......
...yyy.sssslllllllss....
...yyysssslllllllllss...
...yyyssssssslllssss....
....yysbbbsslllssbbbs...
..sSyyssbbbbbssbbbbbs...
.ssSyysswkkkssllkkkes...
.sdsyyysswkesslnswkss...
..sdyyyssssssslnssss....
..ssyyysssssssllnsss....
...SyyssssssssSnndss....
....SSSssssssssssss.....
....SSSsssmmmmmmsss.....
....dSSSsssssssssS......
.....dSSSssuuuSssS......
......dSSSssssssS.......
.......dSSSSSSSS........
"""
KNIG = """
........rrrrr...........
......rrrrRRrr..........
.....rrrRRRrr...........
....rrRRrraaaaaa........
....rrr.aaaaaaaaaa......
...rr.aaAAaaaaaaaaa.....
...r.aaAAaaaaaaaaaab....
....aaAAaaaaaaaaaaabb...
....aaAaaaaaaaaaaaaab...
....aaAaaaaaaaaaaaaab...
....yyyyyyyyyyyyyyyyyy..
....aakkkkkkkkkkkkkkkk..
....aakkyyRkkkkkyyRkkk..
....aakkkkkkkkkkkkkkkk..
....yyyyyyyyyyyyyyyyyy..
....aaAabbbabbbabbbbb...
....aaAabkbabkbabkbbb...
....aaAabkbabkbabkbb....
....aaAabkbabkbabkbb....
.....aaabbbabbbabbb.....
......abbbbbbbbbbb......
.......bbbbbbbbb........
"""
CHEF = """
.......WWWWWWWWWW.......
.....WWWWWWWWWWWWWWW....
...WWWWVWWWWVWWWWVWWWW..
..WWVWWWVWWWVWWWVWWWVWW.
..WVWWWWVWWWVWWWVWWWWVW.
..VWWWWWVWWWVWWWVWWWWWV.
...VVWWWVWWWVWWWVWWWVV..
.....VWWWWWWWWWWWWWV....
.....WWWWWWWWWWWWWWW....
.....VVVVVVVVVVVVVVV....
.....hhhhhhhhhhhhhhh....
....hhhhssslllllllss....
....hhhssslllllllllss...
....hhssssssslllssss....
...hhSsbbbsslllssbbbs...
..sSSSssbbbbbssbbbbbs...
.ssSSSsswkkkssllkkkes...
.sdsSSssswkesslnswkss...
..sdSSsssssssslnssss....
..ssSSssssssssllnsss....
...SSSssssssssSnndss....
....SSSshhhhhhhhhhh.....
....SSShhhmhhhhmshhh....
....dSSSsssssssssS......
.....dSSSssuuuSssS......
......dSSSssssssS.......
.......dSSSSSSSS........
"""
NUTC = """
.....KKKKKKKKKKKKKK.....
....KkKKKKKKKKKKKKKK....
....KkKKKKKyyKKKKKKK....
....KkKKKKyyyyKKKKKK....
....KkKKKyyyyyyKKKKK....
....KkKKKKyyyyKKKKKK....
....KkKKKKKyyKKKKKKK....
....KkKKKKKKKKKKKKKK....
....yyyyyyyyyyyyyyyy....
....YYYYYYYYYYYYYYYY....
...KKKKKKKKKKKKKKKKKKKK.
....hhKKKKKKKKKKKKKKKK..
....hhhsssssslllssss....
....hhhbbbsslllssbbbs...
..sShhssbbbbbssbbbbbs...
.sshhSsswkkkssllkkkes...
.sdsSSssswkesslnswkss...
..sdSSppsssssslpssss....
..ssSSssssssssllnsss....
...ShhhhhWWWWWWWhhhs....
....hhhhWWkWkWkWWhh.....
....hhhhhhhhhhhhhhh.....
....dhhhWhhhWhhhhh......
.....dhhhhWhhhhhhS......
......dhhhhhWhhhS.......
.......dShhhhhSS........
"""
def foe_poses(slow=False, wp=None):
    A = {}
    for i, p in enumerate(walk(4, stride=8, lift=4, arm=6, hipy=-26.5)): A[f'walk.{i}'] = p
    A['wind.0'] = pose(hip=(-2, -25), lean=-3, hn=(-10, -7) if wp else (-6, 2), hf=(9, 5), fn=(-7, 0), ff=(5, -1), face='a')
    A['atk.0'] = pose(hip=(3, -25), lean=6, hn=(16, 3), hf=(6, 7), fn=(-7, 0), ff=(9, -1), face='a')
    A['hurt.0'] = pose(hip=(-3, -24), lean=-6, hn=(7, 5), hf=(10, 3), fn=(-7, 0), ff=(5, -1), face='h', head=(-2, 1))
    A['down.0'] = pose(hip=(0, -26), hn=(3, 14), hf=(6, 12), fn=(-1, 0), ff=(4, -2), face='h', rot=90)
    return A
def foe(top, pants, shoe, headfn, hand=None, sleeve=None, fore=None, shin=None, wp=None, **k):
    sp = dict(skin=hand or SKIN, hand=hand, top=top, sleeve=sleeve or top, fore=fore or top, pants=pants, shin=shin or pants, shoe=shoe, headfn=headfn, chest=7, waist=6.4, sw=4.2, torso=14.5); sp.update(k)
    if not hand: sp.pop('hand')
    if wp: sp['front'] = lambda f, ps, o: wp(f, o['hn'], ps)
    return {n: human(sp, p).image(rot=p['rot']) for n, p in foe_poses(wp=wp).items()}
def stick(col, l=17, tip=None, r=1.5):
    def w(f, h, ps):
        up = ps['hn'][1] < 0; fw = ps['hn'][0] > 12
        d = (-.45, -.9) if up else (.98, -.1) if fw else (.5, -.86)
        e = (h[0]+d[0]*l, h[1]+d[1]*l); f.cap((h[0]-d[0]*3, h[1]-d[1]*3), e, r, r, col); f.ell(h, 2.8, 2.8, ps.get('hc', GLOVE))
        if tip: tip(f, e, d)
    return w
def turkeyleg(f, e, d): f.ell(e, 5.4, 4.2, ramp('5a2810', '96501c', 'c87c34', 'eab070'), rot=math.atan2(d[1], d[0]))
def cape(col, l=1.0):
    def b(f, ps, hip, ch):
        x, y = ch; s = hip[0]-ch[0]
        f.poly([(x-4, y), (x+6, y+1), (x+2+s, -5), (x-6+s*2, -3+ps['dy']), (x-13+s*2, -5+ps['dy'])], col, shade=lambda X, Y: 1 if (X+Y*.25) % 6 < 2 else 2)
    return b
def buttons(c1, belt=None):
    def d(u, v, i, x, y):
        if belt and .72 < u < .86: return belt[2] if .15 < v < .5 else INK
        if abs(v-.35) < .1 and int(y) % 4 == 0: return c1
        return None
    return d
def boxbody(f, ps, hip, ch):
    x, y = ch; f.poly([(x-9, y-1), (x+9, y-1), (hip[0]+9, hip[1]+1), (hip[0]-9, hip[1]+1)], CARD, shade=lambda X, Y: 3 if X-x < -7 else 1 if X-x > 5 else 2,
        decal=lambda u, v, i, X, Y: hx('88e0f0') if abs(X-x-1) < 4 and abs(Y-y-7) < 2.6 else (RED if (X-x, Y-y) in ((-4., 11.), (0., 11.)) else None))

def humanoids():
    st = {'a': '98a4ba', 'A': 'e8f0fc', 'b': '586480', 'k': '0c0a14', 'r': 'd8303c', 'R': 'ff7060', 'y': 'd8a838'}
    return {
     'crown': foe(REDR, STEEL, BLACK, hd(CROWN, {'y': 'ffd040', 'Y': 'c88a1c', 'r': 'e02838', 's': 'a8b4c8', 'S': '606c84', 'b': '3c465c', 'w': 'e8f0fc', 'k': '14101c', 'R': 'ff4030'}), hand=GOLD, fore=STEEL, behind=cape(PUR), chest=7.6, dtop=buttons(hx('ffd040'), GOLD), wp=stick(GOLD, 15, lambda f, e, d: f.ell(e, 3, 3, ramp('3c8cd0', '88d0ff', 'e0f8ff')))),
     'elf': foe(GRN, GRN, REDR, hd(ELF, {'G': '1f6a48', 'g': '3f9c70', 'r': 'e02838', 'R': 'ffffff', 'l': 'd4ecb8', 's': 'b4d498', 'S': '7ca070', 'd': '4c6c44', 'b': '2c4428', 'k': '14201a', 'w': 'fff8c0', 'e': 'e0a020', 'm': '3c5430', 'n': '7ca070', 'u': '7ca070'}), hand=ramp('4c6c44', '7ca070', 'b8d8a0', 'd8f0c4'), dtop=buttons(W, GOLD), leg=.85, legs=(10.6, 10.6), torso=13, shin=ramp('94182a', 'd8303c', 'fff0f0', 'ffffff')),
     'boxbot': foe(CARD, GRY2, BLU, hd(BOXB, {'r': 'e02838', 'k': '2a2030', 'c': 'c89a60', 'C': '8c6236', 'l': 'e8c48c', 'y': '88f0ff', 'W': 'ffffff'}), sleeve=STEEL, fore=STEEL, hand=CARD, over=boxbody),
     'ninja': foe(BLACK, BLACK, BLACK, hd(NINJ, {'l': 'fbd0a8', 's': 'ecb088', 'S': 'c98663', 'd': '93573f', 'b': '37241b', 'k': '2a2838', 'w': 'ffffff', 'e': '6b4026', 'm': '86473a', 'n': 'cf8a66', 'u': 'c98663', 'j': '4e4c66', 'r': 'e02838', 'R': '94182a'}), sleeve=BLACK, dtop=lambda u, v, i, x, y: REDR[i] if .66 < u < .84 else (hx('4e4c66') if abs(v-u*.6) < .12 and u < .6 else None), wp=stick(STEEL, 18)),
     'statue': foe(MARB, MARB, MARB, hd(STAT, {'r': 'c02838', 'R': 'f06058', 'y': 'd8a838', 'Y': '8c6420', 'l': 'ffffff', 's': 'e0e5f0', 'S': 'a0a8bc', 'd': '6a7088', 'b': '6a7088', 'k': '4a5068', 'w': 'ffffff', 'e': 'a0a8bc', 'm': '5a607a', 'n': 'a0a8bc', 'u': 'a0a8bc'}), hand=MARB, shin=MARB, dtop=lambda u, v, i, x, y: GOLD[i] if .74 < u < .84 else (MARB[0] if (x+y*2) % 13 == 0 else None), chest=7.8, wp=stick(GOLD, 20, lambda f, e, d: f.ell(e, 3.6, 1.8, STEEL, rot=math.atan2(d[1], d[0])))),
     'knight': foe(STEEL, STEEL, STEEL, hd(KNIG, st), hand=STEEL, chest=8.6, waist=7.4, ra=(4.4, 3.3, 3.2), rl=(4.8, 4, 3.4), dtop=lambda u, v, i, x, y: (REDR if v < .15 else GOLD)[min(3, i)] if .12 < u < .8 and abs(v-.15) < .6 else None, wp=stick(WOOD, 13, turkeyleg)),
     'chef': foe(GLOVE, NAV, BLACK, hd(CHEF, {'l': 'fbd0a8', 's': 'ecb088', 'S': 'c98663', 'd': '93573f', 'b': '37241b', 'k': '1a1014', 'w': 'ffffff', 'e': '6b4026', 'm': '86473a', 'n': 'cf8a66', 'u': 'c98663', 'W': 'ffffff', 'V': 'b4bed6', 'h': '3a2018'}), chest=8.4, waist=8.6, dtop=buttons(INK, None), wp=stick(BLACK, 10, lambda f, e, d: f.ell(e, 5.6, 2.6, BLACK, rot=math.atan2(d[1], d[0])), 1.2)),
     'nutc': foe(REDR, BLU, BLACK, hd(NUTC, {'l': 'fbd0a8', 's': 'ecb088', 'S': 'c98663', 'd': '93573f', 'b': '37241b', 'k': '1a1014', 'w': 'ffffff', 'e': '6b4026', 'm': '86473a', 'n': 'cf8a66', 'u': 'c98663', 'K': '24222f', 'y': 'ffd040', 'Y': 'c88a1c', 'h': 'e4e8f2', 'W': 'ffffff', 'p': 'f08070'}), hand=GLOVE, dtop=lambda u, v, i, x, y: GOLD[min(3, i)] if (int(y) % 4 == 0 and abs(v-.3) < .5 and u < .7) else (INK if .74 < u < .86 else None), wp=stick(WOOD, 18, lambda f, e, d: f.cap(e, (e[0]+d[0]*6, e[1]+d[1]*6), 1.1, .7, STEEL))),
    }

# ---------------- critters and flyers ----------------
def eye(f, x, y, m, r=1.8):
    if m == 'h': [f.dot(x+q[0], y+q[1], INK) for q in ((-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0))]
    else: f.ell((x, y), r, r, [W, W]); f.dot(x+.6, y, INK); f.dot(x+.6, y+1, INK); [f.dot(x-1.6+q, y-r-.6+q*.5, INK) for q in range(4)]
def gull(mode, i):
    f = Fig(); m = 'h' if mode in ('hurt', 'down') else 'n'; y = -30; wy = {0: -13, 1: -3, 2: 8, 3: -3}[i]
    if mode == 'atk': wy = -12
    f.cap((-1, y-1), (6, y+wy*.8), 3, 2.2, GRY2, bias=-.3); f.cap((-10, y+1), (-15, y+1), 3, 2, GRY2)
    f.cap((-8, y), (5, y), 5.2, 5.4, GLOVE); f.ell((9, y-4), 5.2, 4.8, GLOVE); f.cap((13, y-3), (18, y-2), 1.9, 1.2, GOLD); f.dot(17, y-1, RED); eye(f, 10.5, y-5, m)
    f.cap((-2, y-2), (-7, y+wy*.7), 3.8, 3, GRY2); f.cap((-7, y+wy*.7), (-14, y+wy*1.2), 3, 1.4, GRY2, decal=lambda u, v, i, X, Y: INK if u > .6 else None)
    if mode == 'atk': f.cap((2, y+4), (6, y+9), 1.1, 1.1, GOLD); f.cap((-2, y+4), (2, y+9), 1.1, 1.1, GOLD)
    return f.image(rot={'down': 90, 'atk': -18}.get(mode, 0))
def mosq(mode, i):
    f = Fig(); m = 'h' if mode in ('hurt', 'down') else 'n'; y = -30; PU = ramp('2c1c3c', '54346c', '7c54a0', 'a884cc'); WG = ramp('88a8c0', 'b8d8ec', 'e4f6ff', 'ffffff')
    wa = (-2.2, -1.2)[i % 2]
    f.ell((-6+math.cos(wa)*8, y-6+math.sin(wa)*8), 9, 3.4, WG, rot=wa)
    f.cap((-3, y+2), (-14, y+8), 4.6, 2.2, PU, decal=lambda u, v, i, X, Y: PU[0] if int(u*8) % 2 else None); f.ell((0, y), 5.4, 5.2, PU); f.ell((7, y-1), 4.8, 4.6, PU); f.cap((11, y+1), (21, y+(4 if mode != 'atk' else 1)), 1.1, .6, STEEL); eye(f, 8, y-2, m, 2)
    for k in (-3, 0, 3): f.cap((k, y+4), (k-2, y+9), .7, .6, PU); f.cap((k-2, y+9), (k+1, y+13), .6, .5, PU)
    f.ell((-5+math.cos(wa+.5)*8, y-5+math.sin(wa+.5)*8), 9, 3.2, WG, rot=wa+.5)
    return f.image(rot={'down': 90, 'atk': -25}.get(mode, 0))
def plane(mode, i):
    f = Fig(); y = -32; m = 'h' if mode in ('hurt', 'down') else 'n'
    f.poly([(-16, y-2), (-22, y-13), (-15, y-13), (-9, y-3)], REDR); f.cap((-16, y), (12, y), 3, 6.4, BLU, decal=lambda u, v, i, X, Y: GOLD[i] if .3 < u < .4 else None)
    f.cap((2, y-7), (-2, y-15), 2.6, 1.6, BLU, bias=-.3); f.ell((4, y-4), 5, 4.4, ramp('3c8cd0', '88d0ff', 'e0f8ff')); eye(f, 5.5, y-3, m, 2)
    f.poly([(4, y+1), (-6, y+1), (-14, y+12), (-7, y+12)], REDR, shade=lambda X, Y: 3 if X+Y < y-2 else 2); f.ell((18.5, y), 2, 2.4, GOLD)
    if i % 2: f.cap((19, y-9), (19, y+9), .8, .8, STEEL)
    else: f.cap((19, y-3), (19, y+3), 1, 1, STEEL)
    return f.image(rot={'down': 90, 'atk': -22}.get(mode, 0))
def ghost(mode, i):
    f = Fig(); y = -26; m = {'hurt': 'h', 'down': 'h', 'wind': 'a', 'atk': 'a'}.get(mode, 'n'); G = ramp('7a88c0', 'aabce8', 'd8e4ff', 'ffffff'); w = math.sin(i*math.pi/2)*2
    f.cap((0, y-8), (-2, y+6), 10, 9.4, G); 
    for k in range(4): f.ell((-9+k*5+w, y+15+(k+i) % 2*2), 3, 5, G, grp=1)
    r = 12 if mode == 'atk' else 6; f.cap((7, y-2), (7+r, y-3), 3, 2.4, G); f.cap((-7, y), (-7+r, y+(-2 if mode == 'atk' else 5)), 3, 2.4, G); face(f, 2, y-9, m, 3.6)
    return f.image(rot=90 if mode == 'down' else 0)
def goose(mode, i):
    f = Fig(); m = 'h' if mode in ('hurt', 'down') else 'n'; a = i*math.pi/2; y = -17; TAN = ramp('4a3c30', '7c6650', 'aa9274', 'd8c4a4')
    lg = lambda x, p: (x+6*math.cos(-a+p), -1-max(0, math.sin(-a+p))*4)
    for x, p, b in ((2, math.pi, -.2), (-2, 0, 0)): t = lg(x, p) if mode == 'walk' else (x+(3 if p else -3), -1); f.cap((x-1, y+7), t, 1.2, 1.1, ramp('14121e', '3a3848'), bias=b); f.cap(t, (t[0]+3, t[1]), 1.4, 1.2, BLACK, bias=b)
    f.cap((-12, y-3), (-17, y-6), 3.5, 2, BLACK); f.cap((-7, y), (4, y), 8.4, 7.4, TAN); f.ell((5, y+3), 5, 5, GLOVE, grp=2, bias=-.2)
    lo = mode in ('atk', 'wind'); nk = (18, y-4) if mode == 'atk' else (4, y-16) if mode == 'wind' else (9, y-17)
    mid = (12, y-5) if mode == 'atk' else (9, y-8); f.cap((6, y-2), mid, 4, 2.9, BLACK, grp=5); f.cap(mid, nk, 2.9, 2.6, BLACK, grp=5); f.ell((nk[0]+1, nk[1]-1), 4.2, 3.6, BLACK, grp=5); f.ell((nk[0]-.5, nk[1]+1.2), 2, 1.8, GLOVE, grp=6)
    f.cap((nk[0]+4, nk[1]-.5), (nk[0]+9, nk[1]-.3), 1.6, 1.1, BLACK)
    if lo: f.cap((nk[0]+4, nk[1]+1.5), (nk[0]+8, nk[1]+3), 1.2, .8, ramp('b02840', 'f07080'))
    eye(f, nk[0]+2, nk[1]-2, m, 1.4)
    if lo: f.cap((-2, y-3), (-10, y-16), 4.4, 2.2, TAN)
    else: f.cap((0, y-1), (-11, y), 4.6, 2.4, TAN, bias=-.12)
    return f.image(rot=90 if mode == 'down' else 0)
def racc(mode, i):
    f = Fig(); m = 'h' if mode in ('hurt', 'down') else 'n'; a = i*math.pi/2; y = -13; R = ramp('2c2c38', '50505f', '7c7c8c', 'a8a8b8'); bx = 4 if mode == 'atk' else -2 if mode == 'wind' else 0
    for k in range(5): f.ell((-13-k*3.2+bx, y-3-k*2.6), 4.6-k*.3, 4.4-k*.3, BLACK if k % 2 else R, grp=20+k)
    st = lambda x, p: (x+bx+5*math.cos(-a+p), -1.5-max(0, math.sin(-a+p))*4) if mode == 'walk' else (x+bx, -1.5)
    for x, p, b in ((8, 0, -.25), (-6, 2, -.25), (5, math.pi, 0), (-9, math.pi+2, 0)): f.cap((x+bx, y+3), st(x, p), 2.7, 1.9, BLACK, bias=b+.1)
    f.cap((-7+bx, y-1), (5+bx, y-1), 7.4, 6.6, R); hx_, hy = 12+bx, y-7
    for s in (-3, 3): f.cap((hx_+s-1, hy-4), (hx_+s-1.5, hy-7), 2.2, 1.6, R)
    f.ell((hx_, hy), 7.4, 6, R); f.ell((hx_+1.5, hy-.5), 6, 2.4, BLACK, grp=30); f.ell((hx_+5, hy+2.4), 3.6, 2.4, GLOVE); f.ell((hx_+8, hy+1.4), 1.3, 1.2, BLACK); eye(f, hx_+3, hy-.8, m, 1.6)
    if mode in ('atk', 'wind'): f.cap((hx_+4, hy+4), (hx_+7, hy+5), 1, .8, ramp('b02840', 'f07080'))
    return f.image(rot=90 if mode == 'down' else 0)
def rex(mode, i):
    f = Fig(); m = 'h' if mode in ('hurt', 'down') else 'n'; a = i*math.pi/2; B = ramp('6a5638', 'a89068', 'dcc89c', 'fbf2d8'); bx = {'atk': 5, 'wind': -4}.get(mode, 0); y = -30
    lg = lambda x, p: (x+7*math.cos(-a+p), -max(0, math.sin(-a+p))*4) if mode == 'walk' else (x+(4 if p else -4), 0)
    def leg(x, p, b): t = lg(x, p); h = (-4+bx, y+3); k, an = ik(h, (t[0]-2, t[1]-4), 12, 12, -1); f.cap(k, an, 1.8, 1.6, B, bias=b); f.cap(h, k, 3, 2, B, bias=b); f.cap(an, (t[0]+5, t[1]-1.4), 2, 1.5, B, bias=b)
    leg(2, math.pi, -.3)
    for k in range(9): f.ell((-7-k*3.4+bx, y+k*k*.13), 3.1-k*.23, 2.8-k*.2, B, grp=40+k)
    for k in range(6): f.ell((-3+k*3+bx, y-2-k*1.5), 3, 2.8, B, grp=50+k)
    for k in range(5): f.cap((-2+k*3+bx, y-k*1.2), (1+k*2.4+bx, y+9-k*1.3), 1, .8, B, grp=60+k)
    leg(-3, 0, 0); hx_, hy = 17+bx, y-14; op = {'atk': 1, 'wind': 6, 'hurt': 4}.get(mode, 2)
    f.cap((12+bx, y-3), (17+bx, y+2), 1.1, .9, B); f.cap((hx_-2, hy+4), (hx_+11, hy+5+op), 2.2, 1.5, B); f.ell((hx_-1, hy), 6.6, 6, B); f.cap((hx_, hy), (hx_+13, hy+1.5), 5, 3, B, grp=71)
    for k in range(5): f.dot(hx_+4+k*2.4, hy+4.5, W); f.dot(hx_+4+k*2.4, hy+5.5, W, False)
    f.ell((hx_+1, hy-1), 2.4, 2.4, [INK, INK])
    if m != 'h': f.dot(hx_+1.5, hy-1, GLOW); f.dot(hx_+2.5, hy-1, GLOW)
    f.ell((hx_+11, hy-.5), 1, .9, [INK, INK])
    return f.image(rot=90 if mode == 'down' else 0)
def set8(fn, n=4):
    o = {f'walk.{i}': fn('walk', i) for i in range(n)}; o.update({'wind.0': fn('wind', 0), 'atk.0': fn('atk', 0), 'hurt.0': fn('hurt', 0), 'down.0': fn('down', 0)}); return o

# ---------------- DOOM CLAUS ----------------
FURW = ramp('9aa0b8', 'ccd2e2', 'f0f3fa', 'ffffff'); IRON = ramp('262b38', '4c5568', '7d899f', 'b4c0d2', 'eef4fc')
def boss(mode, i=0):
    f = Fig(176, 168, 80, 152); bob = (0, 1, 2, 1)[i % 4]; y = -46+bob; lean = 0; hurt = mode == 'hurt'
    hn, hf = (-26, y+24), (30, y+22); fx = (-13, 14)
    if mode == 'walk': a = i*math.pi/2; fx = (-9+9*math.cos(-a), 10+9*math.cos(-a+math.pi))
    if mode == 'slamup': hn = (-20, y-46); hf = (24, y-48); lean = -4
    if mode == 'slam': hn = (34, -9); hf = (44, -11); lean = 14; y = -40
    if mode == 'cast': hn = (-30, y-30); hf = (40, y-28); lean = -2
    if mode == 'laser': hn = (-24, y+10); hf = (34, y+4); lean = 6
    if mode == 'throwup': hn = (-32, y-24); hf = (30, y+10); lean = -5
    if mode == 'throw': hn = (40, y-2); hf = (22, y+20); lean = 8
    if hurt: hn = (-30, y+4); hf = (28, y); lean = -8
    if mode == 'fly': y = -58+bob; fx = (-10, 8); hn = (-30, y+14); hf = (32, y+12)
    ch = (lean, y-22); fy = [0, 0]
    if mode == 'fly': fy = [-12, -16]
    # cape
    sw = bob*1.5 + (6 if mode in ('fly', 'slam') else 0)
    f.poly([(ch[0]-22, ch[1]-6), (ch[0]+24, ch[1]-6), (30+sw*.3, -10), (22, -4), (12, -8), (0, -3), (-14, -7), (-28-sw, -3), (-40-sw, -9)], GRN, shade=lambda X, Y: (0 if (X+(Y+60)*(-.1)) % 11 < 3 else 2 if (X+(Y+60)*(-.1)) % 11 > 8 else 1))
    def arm(sh, h, b, bias):
        k, h = ik(sh, h, 22, 21, b); f.cap(k, h, 6.6, 7.4, IRON, bias=bias, decal=lambda u, v, i, X, Y: IRON[0] if int(u*22) % 6 == 0 else None); f.cap(sh, k, 8.6, 7, REDR, bias=bias); f.ell(k, 5.4, 5.4, IRON, bias=bias)
        d = math.hypot(h[0]-k[0], h[1]-k[1]) or 1; n = ((h[0]-k[0])/d, (h[1]-k[1])/d); f.cap((h[0]-n[1]*7, h[1]+n[0]*7), (h[0]+n[1]*7, h[1]-n[0]*7), 3.2, 3.2, FURW, bias=bias)
        c = (h[0]+n[0]*7, h[1]+n[1]*7); f.ell(c, 7.4, 7, GRN, bias=bias+.1)
        for q in (-1, 0, 1): f.ell((c[0]+n[0]*5-n[1]*q*4, c[1]+n[1]*5+n[0]*q*4), 3, 3, GRN, bias=bias+.15)
        return c
    far = arm((ch[0]+19, ch[1]), hf, 1, -.25)
    for k, (x, b) in enumerate(((fx[1], -.25), (fx[0], 0))):
        hp = (6 if k == 0 else -8, y+4); an = (x, -13+fy[1-k]); kn, an = ik(hp, an, 17, 17, -1)
        f.cap(kn, an, 7, 6.4, IRON, bias=b, decal=lambda u, v, i, X, Y: IRON[0] if int(u*17) % 6 == 0 else None); f.cap(hp, kn, 9, 7.4, REDR, bias=b); f.ell(kn, 5.4, 5.4, IRON, bias=b)
        f.cap((an[0]-5, an[1]+1), (an[0]+5, an[1]+1), 3.4, 3.4, FURW, bias=b); f.cap((an[0]-1, an[1]+8), (an[0]+9, an[1]+9), 5.4, 4, BLACK, bias=b)
    # torso
    def tunic(u, v, i, X, Y):
        if abs(v-.12) < .1 and u < .72: return FURW[i]
        if .72 < u < .87: return GOLD[min(3, i+1)] if abs(v-.12) < .2 and not (abs(v-.12) < .1 and .76 < u < .83) else BLACK[min(3, i)]
        if u < .12 and abs(v) < .9 and abs(abs(v)-.55) < .07: return GOLD[2]
        return None
    f.cap(ch, (lean*.3, y+1), 20, 17, REDR, decal=tunic); f.cap((lean*.3-13, y+12), (lean*.3+14, y+12), 4, 4, FURW)
    # hood, mask, metal beard
    hx_, hy = ch[0]+4, ch[1]-21
    f.cap((ch[0]-17, ch[1]-9), (ch[0]+20, ch[1]-9), 6.5, 6.5, GRN)
    for s in (-14, 18): f.ell((ch[0]+s, ch[1]-6), 4, 4, GOLD)
    f.cap((hx_-6, hy-10), (hx_-19, hy-16+bob*.6), 8, 3.4, GRN); f.cap((hx_-19, hy-16+bob*.6), (hx_-25, hy-8+bob), 3.4, 2.4, GRN); f.ell((hx_-26, hy-5+bob), 4.6, 4.6, FURW)
    f.ell((hx_-1, hy-1), 17, 17.5, GRN); f.ell((hx_+1.5, hy+1), 13.6, 14.4, FURW); f.ell((hx_+2.5, hy+2), 10.6, 11.6, BLACK)
    f.cap((hx_+3, hy-2), (hx_+3, hy+6), 9.6, 8.4, IRON, decal=lambda u, v, i, X, Y: IRON[1] if abs(X-hx_-4) < .8 and Y < hy+2 else None)
    ec = hx('ff5030') if not hurt else hx('ffe060')
    for s in (-1, 1):
        for q in range(-3, 4):
            for r in range(3): f.dot(hx_+4+s*4.6+q, hy-1.5+r-(s*q*.3), INK if r == 0 or abs(q) == 3 else ec)
        f.dot(hx_+4+s*4.6, hy-.5, W); f.dot(hx_+4+s*7, hy+6, INK); f.dot(hx_+4+s*7, hy-6, INK)
    for q in range(-4, 5):
        for r in range(4): f.dot(hx_+4+q, hy+6+r, INK if q % 2 == 0 else IRON[1])
    for k in range(7):  # riveted beard plates
        x = hx_-7+k*3.6; f.cap((x, hy+11-abs(k-3)*1.3), (hx_+3.5+(k-3)*2.5, hy+20-abs(k-3)*2.4), 2.6, 1.5, FURW)
    f.cap((hx_-2, hy+4.5), (hx_-8, hy+7.5), 2.2, 1.2, FURW); f.cap((hx_+9, hy+4.5), (hx_+15, hy+7.5), 2.2, 1.2, FURW)
    near = arm((ch[0]-19, ch[1]+1), hn, 1 if mode not in ('slamup', 'cast', 'throwup') else -1, 0)
    if mode == 'cast':
        for c in (near, far):
            for r, col in ((9, ramp('1c7c44', '58e090', 'c8ffd8')),): f.ell((c[0], c[1]-9), r*.7, r*.7, col)
    return f.image(rot={'down': 0}.get(mode, 0))

# ---------------- pickups / fx ----------------
def item(fn, s=32):
    f = Fig(s, s, s//2, s-3); fn(f); return f.image()
def items():
    I = {}
    def pz(f):
        f.ell((0, -8), 9.4, 8.4, WOOD); f.ell((0, -8.5), 7.4, 6.4, ramp('b06a10', 'e8a420', 'fcd048', 'fff09a')); [f.ell(p, 1.8, 1.6, REDR) for p in ((-3, -11), (3, -10), (-2, -6), (3, -5))]
    def cocoa(f):
        f.ell((7, -6), 3.6, 3.8, REDR); f.ell((7, -6), 1.8, 2, [INK, INK]); f.cap((0, -10), (0, -4), 6.6, 5.6, REDR); f.ell((0, -13), 6.4, 2.6, BRN); f.ell((-2, -14), 2.2, 1.7, FURW); f.ell((2.5, -13.5), 2.2, 1.7, FURW)
    def greenie(f):
        G = ramp('1c5c2c', '34a048', '6cdc70', 'b8ffa8'); f.cap((-7, -7), (6, -9), 2.4, 2.4, G); [f.ell(p, 2.9, 2.9, G, grp=1) for p in ((-8.5, -9), (-8, -4.5), (7.5, -11), (8, -6.5))]
        for k in (-4, -1, 2, 5): f.cap((k, -8), (k, -4), .9, .8, G)
    def skates(f):
        for dx, b in ((3, -.2), (-3, 0)): f.cap((dx-3, -14), (dx-3, -8), 3.4, 3.4, PNK, bias=b); f.cap((dx-3, -7), (dx+4, -6.5), 3.2, 2.6, PNK, bias=b); [f.ell((dx+q, -2), 1.9, 1.9, GOLD, bias=b) for q in (-4, 0, 4)]
    def medal(f):
        f.cap((-4, -20), (0, -11), 2, 2, BLU); f.cap((4, -20), (0, -11), 2, 2, BLU); f.ell((0, -7), 6.8, 6.8, GOLD); f.ell((0, -7), 4.4, 4.4, ramp('c88a1c', 'f8c83c', 'fff2a0')); [f.dot(x, y, hx('7a4a0c')) for x, y in ((-2, -9), (-1, -9), (-1, -8), (-2, -7), (-2, -6), (-1, -6), (1, -9), (1, -8), (2, -7), (1, -7), (2, -6), (1, -6))]
    def printer(f):
        f.poly([(-10, -20), (10, -20), (10, 0), (-10, 0)], BLACK, tone=1); f.poly([(-7, -17), (7, -17), (7, -4), (-7, -4)], ramp('0c0a14', '14121e', '1c1a28'), tone=1); f.cap((-7, -13), (7, -13), .9, .9, STEEL); f.cap((1, -14), (1, -10), 2, 1, ORG); f.cap((-3, -5.5), (4, -5.5), 1.6, 1.6, MINT); f.dot(7, -2, hx('58f080')); f.dot(5, -2, RED)
    def lock(f):
        [f.ell((3.8*math.cos(a), -13+5*math.sin(a)), 1.5, 1.5, STEEL, grp=1) for a in [math.pi+k*math.pi/9 for k in range(10)]]; f.cap((-3.8, -13), (-3.8, -9), 1.5, 1.5, STEEL, grp=1); f.cap((3.8, -13), (3.8, -9), 1.5, 1.5, STEEL, grp=1)
        f.poly([(-8, -11), (8, -11), (8, 0), (-8, 0)], GOLD, shade=lambda X, Y: 3 if Y < -9 else 1 if X > 5 or Y > -3 else 2); f.ell((0, -6.5), 1.9, 1.9, [INK, INK]); f.cap((0, -6), (0, -3), .9, 1.1, [INK, INK])
    def gaunt(f):
        f.cap((-6, -5), (0, -8), 5, 5.4, BLU); [f.ell((5, -12+k*4), 3, 2.4, BLU, grp=3+k) for k in range(3)]; f.cap((-7, -9), (-7, -1), 1.8, 1.8, GOLD); f.ell((0, -8), 2.2, 2.2, ramp('2ca0d8', '80f0ff', 'ffffff'))
    def drpepper(f):                                  # a maroon can with a silver lid
        C = ramp('3c0814', '6c1024', '9c1c34', 'cc4058'); f.poly([(-7, -20), (7, -20), (7, -1), (-7, -1)], C, shade=lambda X, Y: 3 if X in (-6, -5) else 1 if X >= 4 else 0 if X >= 6 else 2)
        f.cap((-5.4, -20.4), (5.4, -20.4), 1.5, 1.5, STEEL); f.cap((-5.4, -.8), (5.4, -.8), 1.1, 1.1, STEEL); f.dot(1, -21, INK)
        for k, r in enumerate(('##..##.', '#.#.#.#', '#.#.##.', '#.#.#.#', '##..#.#')): [f.dot(-4+i+(1 if i > 3 else 0), -17+k, W) for i, c in enumerate(r) if c == '#']
        [f.dot(x, -10, W) for x in range(-6, 7)]; [f.dot(x, y, W) for x, y in ((-5, -8), (-4, -8), (-5, -7), (-3, -8), (-2, -7), (-1, -8), (0, -8), (0, -7), (2, -8), (3, -8), (2, -7), (4, -7), (5, -8))]; [f.dot(x, -5, hx('e8a0ac')) for x in range(-6, 7)]
    def bomb(f):
        f.poly([(-8, -14), (8, -14), (8, 0), (-8, 0)], GRN, shade=lambda X, Y: 3 if X < -5 else 1 if X > 4 else 2); f.cap((0, -13), (0, -1), 1.6, 1.6, REDR); f.cap((-7, -7), (7, -7), 1.4, 1.4, REDR); f.ell((-3, -16), 3, 2, REDR); f.ell((3, -16), 3, 2, REDR); f.dot(0, -19, hx('ffe060'), False)
    def memory(f): f.poly([(-8, -19), (8, -19), (8, 0), (-8, 0)], FURW, tone=3); f.poly([(-6, -17), (6, -17), (6, -5), (-6, -5)], BLU, shade=lambda X, Y: 3 if Y < -12 else 2 if Y < -9 else 0); f.ell((3, -14), 1.8, 1.8, GOLD); f.ell((-2, -7), 3.4, 2.4, GRN)
    for n, fn in dict(pizza=pz, cocoa=cocoa, greenie=greenie, skates=skates, medal=medal, printer=printer, lock=lock, gaunt=gaunt, drpepper=drpepper, bomb=bomb, memory=memory).items(): I['item.'+n+'.0'] = item(fn)
    # projectiles
    def snow(f): f.ell((0, -9), 4.4, 4.4, FURW)
    def plate(f): f.ell((0, -9), 7, 3, GLOVE); f.ell((0, -9.5), 4, 1.5, ramp('9aa0b8', 'ccd2e2')); 
    def kernel(f): [f.ell(p, 2.6, 2.4, ramp('b08a40', 'f0d890', 'fff8d8', 'ffffff'), grp=1) for p in ((-2, -8), (2, -9), (0, -11))]
    def coal(f): f.ell((0, -8), 5, 4.6, BLACK); f.dot(-2, -10, W)
    def benchy(f):
        O = ORG; f.poly([(-9, -8), (10, -10), (6, -1), (-7, -1)], O, tone=2); f.poly([(-5, -14), (1, -14), (1, -8), (-5, -8)], O, shade=lambda X, Y: 3 if Y < -12 else 1 if abs(X+2) < 2 else 2); f.cap((-7, -15.5), (3, -15.5), 1.2, 1.2, O); f.cap((-4, -19), (-4, -16), 1.4, 1.4, O)
    def shoe(f): f.cap((-4, -8), (4, -7), 3.4, 2.6, PNK); f.cap((-5, -5), (6, -4.6), 1.2, 1.2, GLOVE); f.dot(0, -10, W); f.dot(2, -9, W)
    def cone(f): f.cap((0, -4), (0, -10), 1, 4, WOOD); f.ell((0, -13), 4.4, 3.8, PNK); f.ell((0, -16), 1.6, 1.4, REDR)
    def candy(f):
        c = lambda u, v, i, X, Y: REDR[i] if int(X+Y+60) % 6 < 3 else None; f.cap((-1, -2), (-1, -15), 2, 2, FURW, decal=c, grp=1); [f.ell((3+4*math.cos(a), -15+4.4*math.sin(a)), 2, 2, REDR if k % 2 else FURW, grp=1) for k, a in enumerate([math.pi+k*math.pi/6 for k in range(7)])]
    def orb(f): f.ell((0, -10), 6, 6, ramp('0c7c44', '30d080', 'a8ffc8', 'ffffff')); f.ell((0, -10), 3, 3, [W, W])
    for n, fn in dict(snow=snow, plate=plate, kernel=kernel, coal=coal, benchy=benchy, shoe=shoe, icecream=cone, candy=candy, orb=orb).items(): I['shot.'+n+'.0'] = item(fn)
    def cage(f):
        for k in range(6): f.cap((-20+k*8, -44), (-20+k*8, -1), 1.3, 1.3, STEEL)
        f.cap((-21, -45), (21, -45), 2.2, 2.2, STEEL); f.cap((-21, -2), (21, -2), 2.2, 2.2, STEEL)
    I['fx.cage.0'] = item(cage, 60)
    EAR = ramp('16131f', '262333', '3a3648', '6a667c')
    for k, (r, xs, y) in enumerate(((4.9, (-7, 7), -3.4), (4.9, (-7, 7), -3.4), (3.6, (-4.6, 3.4), -3.2))):      # plain, with a bow, dog size
        f = Fig(); f.cap((xs[0]+1.5, 1), (xs[1]-1.5, 1), 1.1, 1.1, EAR); [f.ell((x, y), r, r, EAR) for x in xs]
        if k == 1: f.ell((-3, -.6), 3.1, 2.5, REDR); f.ell((3, -.6), 3.1, 2.5, REDR); f.ell((0, -.6), 1.4, 1.5, REDR, bias=.3); [f.dot(x, y, W) for x, y in ((-4, -1), (-2.6, .4), (3, -1.4), (4, .2))]
        I[f'fx.ears.{k}'] = f.image()
    # Doom Claus's sleigh for the flyover
    f = Fig(120, 72, 60, 64); f.cap((-34, -8), (26, -8), 2, 2, GOLD); f.cap((26, -8), (36, -16), 2, 1.6, GOLD); [f.cap((x, -9), (x, -16), 1.4, 1.4, GOLD) for x in (-20, 14)]
    f.poly([(-34, -38), (-24, -26), (18, -26), (30, -34), (26, -14), (-28, -14)], REDR, shade=lambda X, Y: 3 if Y < -28 else 1 if Y > -18 else 2); f.cap((-33, -38), (-24, -27), 1.8, 1.8, GOLD); f.cap((-24, -26), (18, -26), 1.6, 1.6, GOLD)
    f.ell((-19, -38), 11, 12, BRN); f.ell((4, -40), 10, 10, GRN); f.ell((6, -39), 7.5, 8, FURW); f.ell((7, -39), 5.6, 6.2, IRON); [f.dot(7+s*2.4+q, -40, GLOW) for s in (-1, 1) for q in (0, 1)]; f.cap((3, -34), (11, -33), 2.4, 2, FURW); f.cap((-1, -47), (-10, -50), 4, 2, GRN); f.ell((-12, -49), 2.6, 2.6, FURW)
    I['fx.sleigh.0'] = f.image()
    return I

def build():
    out = {}
    M = {'peanut': mascot(b_peanut, -21, (7, 1), 3.5), 'pizza': mascot(b_pizza, -22, (7, -4), 3), 'cone': mascot(b_cone, -20, (6, 0), 4), 'cake': mascot(b_cake, -20, (13, 2), 7, shoe=PNK),
         'popcorn': mascot(b_popcorn, -21, (9, -3), 4), 'ginger': mascot(b_ginger, -19, (6, -1), 3.5, limb=ramp('6a3414', 'a05a28', 'cc8040'), glove=ramp('6a3414', 'a05a28', 'cc8040', 'eaa868'), shoe=ramp('6a3414', 'a05a28', 'cc8040', 'eaa868')),
         'barrel': mascot(b_barrel, -22, (10, 0), 5), 'turkey': mascot(b_turkey, -19, (7, 0), 4, limb=ramp('8a5a10', 'd89a28', 'f8c83c'), shoe=GOLD, glove=BRN), 'caps': mascot(b_caps, -20, (10, 1), 4)}
    M.update(humanoids())
    M.update(gull=set8(gull), mosq=set8(mosq), plane=set8(plane), ghost=set8(ghost), goose=set8(goose), raccoon=set8(racc), rex=set8(rex))
    for n, d in M.items():
        for k, im in d.items(): out[f'{n}.{k}'] = im
    for m, n in dict(idle=4, walk=4, slamup=1, slam=1, cast=2, laser=2, throwup=1, throw=1, hurt=1, fly=4).items():
        for i in range(n): out[f'boss.{m}.{i}'] = boss(m, i)
    out.update(items())
    return out
if __name__ == '__main__':
    import sys
    B = build(); o = sys.argv[1]
    names = [n for n in dict.fromkeys(k.split('.')[0] for k in B) if n not in ('boss', 'item', 'shot', 'fx')]
    strip([B[f'{n}.{a}'].crop((22, 20, 98, 102)) for n in names for a in ('walk.0', 'atk.0')], 2, cols=12).save(o+'/foes.png')
    strip([B[k] for k in B if k.startswith('boss')], 2, cols=6).save(o+'/boss.png')
    strip([B[k] for k in B if k.startswith(('item', 'shot'))], 5, cols=11).save(o+'/items.png'); strip([B['fx.sleigh.0']], 4).save(o+'/sleigh.png')
