"""Humanoid rig: every pose is hand/foot targets solved with 2-bone IK."""
import math
from px import *

SKIN = ramp('8a4a3c', 'c97f5f', 'eeb088', 'ffd3ae')
WHITE = ramp('7c86a8', 'b4bed6', 'e2e8f4', 'ffffff')
BLACK = ramp('14121e', '24222f', '3a3848', '57566a')

P = dict(hip=(0, -25), lean=1, hn=(3, 13), hf=(6, 12), fn=(-3, 0), ff=(5, -1), head=(0, 0), face='n',
         bn=1, bf=1, kn=-1, kf=-1, tn=0, tf=0, rot=0, dy=0, dx=0)
def pose(**k): d = dict(P); d.update(k); return d

def human(sp, ps, fig=None):
    s = sp.get('s', 1.0)
    f = fig or Fig()
    dx, dy = ps['dx'], ps['dy']
    LK = sp.get('leg', 1)*.66          # squat, big-headed proportions
    hip = (ps['hip'][0]*.9+dx, ps['hip'][1]*LK+dy)
    ps = dict(ps, fn=(ps['fn'][0]*.86, ps['fn'][1]*LK), ff=(ps['ff'][0]*.86, ps['ff'][1]*LK))
    AK = sp.get('ak', .88); ps['hn'] = (ps['hn'][0]*AK, ps['hn'][1]*AK); ps['hf'] = (ps['hf'][0]*AK, ps['hf'][1]*AK)
    tl = sp.get('torso', 15)*.84
    ch = (hip[0]+ps['lean'], hip[1]-tl)
    A1, A2 = [q*AK for q in sp.get('arm', (8.5, 8.5))]; G1, G2 = [q*.66 for q in sp.get('legs', (12.5, 12.5))]
    sn, sf = (ch[0]-sp.get('sw', 4), ch[1]+1.5), (ch[0]+sp.get('sw', 4)+1, ch[1]+1.5)
    ra, rf, rh = sp.get('ra', (3.3, 2.7, 2.9))
    rt, rk, rs = sp.get('rl', (4.4, 3.5, 2.6))
    def arm(sh, h, bend, bias):
        tgt = (sh[0]+h[0], sh[1]+h[1]); el, tg = ik(sh, tgt, A1, A2, bend)
        g = f.cap(el, tg, rf, rf*.88, sp['fore'], bias=bias, decal=sp.get('dfore'))
        f.cap(sh, el, ra, rf+.2, sp['sleeve'], bias=bias, decal=sp.get('dsleeve'))
        d = math.hypot(tg[0]-el[0], tg[1]-el[1]) or 1
        hp = (tg[0]+(tg[0]-el[0])/d*1.6, tg[1]+(tg[1]-el[1])/d*1.6)
        f.ell(hp, rh, rh, sp.get('hand', sp['skin']), bias=bias+.1)
        return hp
    def leg(hp, ft, bend, tilt, bias):
        an = (ft[0]+dx, ft[1]-3.2+dy); kn, an = ik(hp, an, G1, G2, bend)
        f.cap(kn, an, rk-.2, rs, sp['shin'], bias=bias, decal=sp.get('dshin'))
        f.cap(hp, kn, rt, rk+sp.get('hem', 0), sp['pants'], bias=bias, decal=sp.get('dpants'))
        ca, sa = math.cos(tilt), math.sin(tilt)
        f.cap((an[0]-1.2*ca, an[1]+1.2-1.2*sa), (an[0]+4.6*ca, an[1]+1.4+4.6*sa), 2.5, 2.2, sp['shoe'], bias=bias, decal=sp.get('dshoe'))
    out = {}
    if sp.get('behind'): sp['behind'](f, ps, hip, ch)
    out['hf'] = arm(sf, ps['hf'], ps['bf'], -.28)
    leg((hip[0]+2.4, hip[1]), ps['ff'], ps['kf'], ps['tf'], -.25)
    leg((hip[0]-1.6, hip[1]), ps['fn'], ps['kn'], ps['tn'], 0)
    cw, ww = sp.get('chest', 7.2), sp.get('waist', 6.2)
    if sp.get('neck', True): f.cap((ch[0]+.5, ch[1]+2), (ch[0]+1+ps['head'][0]*.5, ch[1]-5), 2.9, 2.9, sp['skin'], bias=-.35)
    f.cap((ch[0], ch[1]+cw-4.6), (hip[0], hip[1]-1.5), cw, ww, sp['top'], decal=sp.get('dtop'))
    if sp.get('over'): sp['over'](f, ps, hip, ch)
    hc = (ch[0]+1+ps['head'][0]+sp.get('hdx', 0), ch[1]+2.6+ps['head'][1])
    if sp.get('headfn'): sp['headfn'](f, hc, ps['face'])
    else:
        hd = sp['heads']; rows = hd.get(ps['face'], hd['n']); f.map(rows, sp['pal'], hc); f.top(rows, hc)
    out['hn'] = arm(sn, ps['hn'], ps['bn'], 0)
    if sp.get('front'): sp['front'](f, ps, out)
    return f

def walk(n=8, stride=10.5, lift=5, arm=9, lean=2, bob=1.2, hipy=-27, **kw):
    fr = []
    for i in range(n):
        a = 2*math.pi*i/n
        def foot(p): return (stride*math.cos(p)+1, -max(0, math.sin(p))*lift)
        # moving right: planted foot slides back (cos falls), lifted foot swings forward
        fn, ff = foot(-a), foot(-a+math.pi)
        tn = -.35*max(0, math.cos(-a)) if fn[1] > -1 else .4
        fr.append(pose(hip=(0, hipy+bob*abs(math.sin(a))*1.0), lean=lean, fn=fn, ff=(ff[0]+1, ff[1]-1), tn=tn*.6,
                       tf=0, hn=(-arm*math.cos(-a)+3, 11), hf=(arm*math.cos(-a)+3, 11), bn=1, bf=1, **kw))
    return fr

def hero_poses():
    A = {}
    A['idle'] = [pose(hip=(0, -27.4+d), hn=(6, 7+d*.3), hf=(9, 5+d*.3), fn=(-6, 0), ff=(5, -1), lean=2) for d in (0, .5, 1, .5)]
    A['walk'] = walk()
    A['p1'] = [pose(hip=(-1, -25.5), lean=1, hn=(-2, 6), hf=(8, 5), fn=(-6, 0), ff=(6, -1)),
               pose(hip=(2, -25.5), lean=5, hn=(17, 0), hf=(5, 6), fn=(-6, 0), ff=(8, -1), face='a'),
               pose(hip=(1, -25.5), lean=3, hn=(9, 5), hf=(8, 5), fn=(-6, 0), ff=(7, -1))]
    A['p2'] = [pose(hip=(0, -25.5), lean=1, hn=(7, 5), hf=(-2, 6), fn=(-6, 0), ff=(7, -1)),
               pose(hip=(3, -25.5), lean=6, hn=(4, 6), hf=(16, -1), fn=(-7, 0), ff=(8, -1), face='a'),
               pose(hip=(1, -25.5), lean=3, hn=(7, 5), hf=(9, 5), fn=(-6, 0), ff=(7, -1))]
    A['up'] = [pose(hip=(0, -20), lean=4, hn=(-1, 11), hf=(8, 6), fn=(-6, 0), ff=(7, -1)),
               pose(hip=(3, -27), lean=4, hn=(17, -13), hf=(2, 9), fn=(-4, -3), ff=(6, 0), tn=.7, face='a', head=(-2, -1)),
               pose(hip=(2, -26), lean=3, hn=(16, -10), hf=(3, 9), fn=(-4, -1), ff=(6, 0), tn=.3, face='a'),
               pose(hip=(1, -25.5), lean=2, hn=(8, 2), hf=(8, 6), fn=(-5, 0), ff=(6, -1))]
    A['kick'] = [pose(hip=(-1, -25), lean=0, hn=(3, 8), hf=(8, 5), fn=(3, -10), ff=(-1, -1), kn=-1),
                 pose(hip=(0, -26), lean=-6, hn=(-5, 8), hf=(6, 8), fn=(22, -27), ff=(-3, 0), tn=-.9, face='a', head=(-1, 1)),
                 pose(hip=(0, -26), lean=-5, hn=(-4, 8), hf=(6, 8), fn=(21, -25), ff=(-3, 0), tn=-.8, face='a', head=(-1, 1)),
                 pose(hip=(0, -25), lean=0, hn=(4, 8), hf=(8, 5), fn=(8, -9), ff=(-2, 0))]
    A['jump'] = [pose(hip=(0, -28), lean=2, hn=(-8, -4), bn=-1, hf=(11, -5), fn=(-4, -6), ff=(6, -11), tn=.6),
                 pose(hip=(0, -28), lean=1, hn=(-7, 0), hf=(11, -1), fn=(-6, -8), ff=(4, -4), tn=.5)]
    A['jk'] = [pose(hip=(-2, -29), lean=-3, hn=(-6, 3), hf=(8, 4), fn=(17, -15), ff=(3, -17), tn=-.2, face='a')]
    A['hurt'] = [pose(hip=(-2, -23), lean=-5, hn=(6, 8), hf=(9, 7), fn=(-6, 0), ff=(5, -1), face='h', head=(-1, 1)),
                 pose(hip=(-3, -22), lean=-6, hn=(7, 5), hf=(10, 4), fn=(-7, 0), ff=(5, -1), face='h', head=(-2, 2))]
    A['fall'] = [pose(hip=(0, -26), lean=-3, hn=(9, 2), hf=(11, -2), fn=(8, -8), ff=(13, -12), face='h', rot=48)]
    A['down'] = [pose(hip=(0, -26), lean=0, hn=(3, 14), hf=(6, 12), fn=(-1, 0), ff=(4, -2), face='h', rot=90)]
    A['getup'] = [pose(hip=(0, -13), lean=6, hn=(8, 12), hf=(10, 8), fn=(-7, 0), ff=(7, -1), face='h', head=(1, 2))]
    A['win'] = [pose(hip=(0, -25), lean=0, hn=(-10, -13), bn=-1, hf=(6, 9), fn=(-4, 0), ff=(5, -1), face='a'),
                pose(hip=(0, -27), lean=0, hn=(-9, -15), bn=-1, hf=(6, 8), fn=(-4, -2), ff=(5, -3), face='a', tn=.3)]
    A['sp'] = [pose(hip=(0, -21), lean=2, hn=(-5, 8), hf=(9, 9), fn=(-7, 0), ff=(8, -1)),
               pose(hip=(0, -26), lean=0, hn=(-11, -11), bn=-1, hf=(12, -12), fn=(-6, 0), ff=(7, -1), face='a'),
               pose(hip=(0, -25), lean=1, hn=(-13, -3), hf=(15, -3), fn=(-7, 0), ff=(8, -1), face='a')]
    return A
