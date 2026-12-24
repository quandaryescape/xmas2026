"""Renders everything and packs it into /public/assets."""
import hashlib, json, os, sys
from PIL import Image
import heroes, people, family, foes, scenes, font
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets')
def anchor(key, im):
    n = key.split('.')[0]
    if key.startswith(('item', 'shot')): return im.width//2, im.height-3
    if key == 'fx.sleigh.0': return 60, 40
    if key == 'fx.cage.0': return 30, 57
    if n == 'boss': return 80, 152
    a = 96
    if '.down.' in key: a = im.getbbox()[3]-1      # rest lying bodies on the floor
    return 56, a
def pack(frames, name, W=1024):
    items = []
    for k, im in frames.items():
        b = im.getbbox(); ax, ay = anchor(k, im); items.append((k, im.crop(b), ax-b[0], ay-b[1]))
    items.sort(key=lambda t: (-t[1].height, -t[1].width)); x = y = h = 0; pos = {}; seen = {}
    for k, im, ax, ay in items:
        sig = im.tobytes()+bytes(im.size)
        if sig in seen: p = seen[sig]; pos[k] = [p[0], p[1], im.width, im.height, ax, ay]; continue
        if x+im.width+1 > W: x = 0; y += h+1; h = 0
        seen[sig] = (x, y); pos[k] = [x, y, im.width, im.height, ax, ay]; h = max(h, im.height); x += im.width+1
    S = Image.new('RGBA', (W, y+h)); done = set()
    for k, im, *_ in items:
        p = tuple(pos[k][:2])
        if p not in done: S.paste(im, p); done.add(p)
    S.save(f'{OUT}/{name}.png', optimize=True); print(name, S.size, len(items), os.path.getsize(f'{OUT}/{name}.png')//1024, 'KB'); return pos
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); fr = heroes.build(); fr.update(people.build()); fr.update(family.build()); fr.update(foes.build())
    meta = {'sprites': pack(fr, 'sprites')}; meta['font'] = {k: v for k, v in font.G.items()}; meta['scenes'] = {}; tot = 0
    who = dict(rhett=0, mary=1, chelina=2, mom=1, sis=1, bro=0, sis2=1, capguy=0, girl=1, boy=0, teen=0)      # mouse ears: plain, with a bow, dog size
    meta['hats'] = {k: [*im.hat, who[k.split('.')[0]]] for k, im in fr.items() if k.split('.')[0] in who and getattr(im, 'hat', None)}
    for n, W, F, M, G in scenes.render_all():
        meta['scenes'][n] = [W, scenes.S[n][1], scenes.S[n][2]]
        for l, im in (('f', F), ('m', M), ('g', G)):
            p = f'{OUT}/{n}_{l}.png'; q = scenes.q15(im)
            try: q = q.quantize(65, Image.FASTOCTREE, dither=0) if False else q
            except Exception: pass
            q.save(p, optimize=True); tot += os.path.getsize(p)
    h = hashlib.sha1()                      # image links carry this, so a new build never mixes with cached old art
    for f in sorted(os.listdir(OUT)):
        if f.endswith('.png'): h.update(open(f'{OUT}/{f}', 'rb').read())
    meta['v'] = h.hexdigest()[:8]
    json.dump(meta, open(f'{OUT}/meta.json', 'w'), separators=(',', ':')); print('scenes', tot//1024, 'KB')
