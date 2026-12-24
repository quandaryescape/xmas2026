"""Tiny pixel-art renderer: volumetric capsules/ellipses quantised to colour ramps, plus ASCII sprites."""
import math
import numpy as np
from PIL import Image

OUT = (8, 6, 12)

def hx(s):
    s = s.lstrip('#'); return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
def ramp(*cs): return [hx(c) for c in cs]

L = np.array([-0.28, -0.74, 0.61]); L = L / np.linalg.norm(L)
TH = {2: [.45], 3: [.18, .72], 4: [.02, .42, .84], 5: [-.1, .25, .58, .88]}

class Fig:
    """Collects parts back-to-front, then rasterises them."""
    def __init__(self, w=112, h=112, ox=56, oy=96):
        self.w, self.h, self.ox, self.oy = w, h, ox, oy
        self.rgb = np.zeros((h, w, 3), int); self.a = np.zeros((h, w), bool)
        self.grp = np.full((h, w), -1); self.lo = np.zeros((h, w, 3), int)
        ys, xs = np.mgrid[0:h, 0:w]
        self.X = xs + .5 - ox; self.Y = ys + .5 - oy
        self.g = 0; self.hat = None      # hat: top of the head, for things to wear

    def _put(self, m, nx, ny, rmp, bias, grp, decal=None, u=None, v=None):
        nz = np.sqrt(np.clip(1 - nx**2 - ny**2, 0, 1))
        t = nx*L[0] + ny*L[1] + nz*L[2] + bias
        idx = np.zeros(m.shape, int)
        for th in TH[len(rmp)]: idx += (t > th)
        cols = np.array(rmp)[idx]
        self.rgb[m] = cols[m]; self.a |= m; self.grp[m] = grp; self.lo[m] = rmp[0]
        if decal:
            for y, x in zip(*np.nonzero(m)):
                c = decal(u[y, x], v[y, x], idx[y, x], x - self.ox, y - self.oy)
                if c is not None: self.rgb[y, x] = c

    def cap(self, p, q, r1, r2, rmp, grp=None, bias=0, decal=None):
        if grp is None: self.g += 1; grp = self.g
        px, py = p; dx, dy = q[0]-px, q[1]-py; l2 = dx*dx+dy*dy or 1e-6
        u = np.clip(((self.X-px)*dx + (self.Y-py)*dy)/l2, 0, 1)
        cx, cy = px+u*dx, py+u*dy; r = r1+(r2-r1)*u
        nx, ny = (self.X-cx)/r, (self.Y-cy)/r
        m = nx**2+ny**2 <= 1
        ln = math.sqrt(l2); v = ((self.X-px)*(-dy)+(self.Y-py)*dx)/ln/r
        self._put(m, nx, ny, rmp, bias, grp, decal, u, -v)
        return grp

    def ell(self, c, rx, ry, rmp, rot=0, grp=None, bias=0, decal=None):
        if grp is None: self.g += 1; grp = self.g
        ca, sa = math.cos(rot), math.sin(rot)
        X, Y = self.X-c[0], self.Y-c[1]
        ex, ey = (X*ca+Y*sa)/rx, (-X*sa+Y*ca)/ry
        m = ex**2+ey**2 <= 1
        nx, ny = ex*ca-ey*sa, ex*sa+ey*ca
        self._put(m, nx, ny, rmp, bias, grp, decal, ex, ey)
        return grp

    def poly(self, pts, rmp, grp=None, tone=None, decal=None, shade=None):
        """Flat polygon. tone = ramp index, shade(x,y)->index for custom folds."""
        if grp is None: self.g += 1; grp = self.g
        m = np.zeros(self.a.shape, bool); n = len(pts)
        for i in range(n):
            (x1, y1), (x2, y2) = pts[i], pts[(i+1) % n]
            if y1 == y2: continue
            c = (self.Y >= min(y1, y2)) & (self.Y < max(y1, y2))
            m ^= c & (self.X < (self.Y-y1)*(x2-x1)/(y2-y1)+x1)
        t = len(rmp)//2 if tone is None else tone
        for y, x in zip(*np.nonzero(m)):
            X, Y = x-self.ox, y-self.oy
            i = shade(X, Y) if shade else t
            c = decal(0, 0, i, X, Y) if decal else None
            self.rgb[y, x] = c if c is not None else rmp[max(0, min(len(rmp)-1, i))]
            self.lo[y, x] = rmp[0]
        self.a |= m; self.grp[m] = grp
        return grp

    def map(self, rows, pal, at, grp=None, flip=False, center=True):
        """Blit an ASCII sprite. at = position of its centre-bottom."""
        if grp is None: self.g += 1; grp = self.g
        rows = rows.strip('\n').split('\n') if isinstance(rows, str) else rows
        w = max(map(len, rows)); h = len(rows)
        x0 = int(round(at[0] - w/2)) if center else int(at[0]); y0 = int(round(at[1]-h))
        for j, r in enumerate(rows):
            r = r.ljust(w, '.')
            if flip: r = r[::-1]
            for i, ch in enumerate(r):
                if ch in '. ': continue
                X, Y = x0+i+self.ox, y0+j+self.oy
                if 0 <= X < self.w and 0 <= Y < self.h:
                    self.rgb[Y, X] = pal[ch]; self.a[Y, X] = True; self.grp[Y, X] = grp
                    self.lo[Y, X] = [int(c*.5) for c in pal[ch]]
        return grp

    def top(self, rows, at):
        """Remember where the crown of an ASCII head is."""
        rows = rows.strip('\n').split('\n') if isinstance(rows, str) else rows; t = next(j for j, q in enumerate(rows) if q.strip('. ')); q = rows[min(len(rows)-1, t+4)]
        self.hat = (int(round(at[0]-max(map(len, rows))/2))+(len(q)-len(q.lstrip('. '))+len(q.rstrip('. ')))//2, int(round(at[1]-len(rows)))+t)

    def dot(self, x, y, c, only=True):
        X, Y = int(round(x+self.ox)), int(round(y+self.oy))
        if 0 <= X < self.w and 0 <= Y < self.h and (self.a[Y, X] or not only):
            self.rgb[Y, X] = c; self.a[Y, X] = True

    def image(self, outline=OUT, inner=True, rot=0):
        rgb, a, g = self.rgb.copy(), self.a.copy(), self.grp
        if inner:
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                ng = np.roll(g, (dy, dx), (0, 1)); na = np.roll(a, (dy, dx), (0, 1))
                m = a & na & (ng > g)
                rgb[m] = (self.lo[m]*.42).astype(int)
        if outline is not None:
            o = np.zeros_like(a)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): o |= np.roll(a, (dy, dx), (0, 1))
            o &= ~a; rgb[o] = outline; a = a | o
        im = np.dstack([np.clip(rgb, 0, 255), a*255]).astype('uint8')
        im = Image.fromarray(im, 'RGBA')
        if rot: im = im.rotate(rot, Image.NEAREST, center=(self.ox, self.oy-20))
        im.hat = None if rot else self.hat
        return im

def ik(root, tgt, l1, l2, bend):
    dx, dy = tgt[0]-root[0], tgt[1]-root[1]; d = math.hypot(dx, dy) or 1e-6
    if d > l1+l2-.05:
        k = (l1+l2-.05)/d; tgt = (root[0]+dx*k, root[1]+dy*k); dx *= k; dy *= k; d = l1+l2-.05
    d2 = max(d, abs(l1-l2)+.05)
    a = math.acos(max(-1, min(1, (l1*l1+d2*d2-l2*l2)/(2*l1*d2))))
    b = math.atan2(dy, dx)+bend*a
    return (root[0]+l1*math.cos(b), root[1]+l1*math.sin(b)), tgt

def strip(frames, scale=4, bg=(120, 150, 130), cols=10):
    w, h = frames[0].size; rows = (len(frames)+cols-1)//cols
    S = Image.new('RGBA', (w*min(cols, len(frames)), h*rows), bg+(255,))
    for i, f in enumerate(frames): S.alpha_composite(f, ((i % cols)*w, (i//cols)*h))
    return S.resize((S.width*scale, S.height*scale), Image.NEAREST)
