// Pixel drawing helpers: sprites, bitmap font, scene layers.
export const VW = 256, VH = 224;
export let ctx, M, S; let atlas, white, gold, blue; const layers = {}, glyphs = {};
// everything loads from the same numbered folder as this file; a hiccup gets a few more tries
const BASE = new URL('../assets/', import.meta.url).href;
async function again(f) { for (let n = 0; ; n++) try { return await f(n ? '?r=' + n : ''); } catch (e) { if (n > 4) throw e; await new Promise(r => setTimeout(r, 500 + n * 500)); } }
const img = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('Could not load ' + src)); i.src = src; });
export const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
function tint(src, col) { const c = canvas(src.width, src.height), g = c.getContext('2d'); g.drawImage(src, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = col; g.fillRect(0, 0, c.width, c.height); return c; }
export async function load(cv, onProgress) {
  ctx = cv.getContext('2d', { alpha: false }); ctx.imageSmoothingEnabled = false;
  M = await again(async q => { const r = await fetch(BASE + 'meta.json' + q); if (!r.ok) throw new Error('meta ' + r.status); return r.json(); }); S = M.sprites;
  const names = Object.keys(M.scenes); let n = 0; const total = names.length * 3 + 1, tick = v => { onProgress(++n / total); return v; };
  await Promise.all([again(q => img(BASE + 'sprites.png' + q)).then(i => { atlas = tick(i); white = tint(i, '#fff'); gold = tint(i, '#ffd54a'); blue = tint(i, '#7fd0ff'); }),
    ...names.flatMap(k => ['f', 'm', 'g'].map(l => again(q => img(`${BASE}${k}_${l}.png${q}`)).then(i => { layers[k + l] = tick(i); })))]);
}
export function ears(n, x, y, f = 1, a = 1, g = ctx) { const h = M.hats?.[n]; if (h) spr('fx.ears.' + h[2], Math.round(x) + (f >= 0 ? h[0] : -h[0]), Math.round(y) + h[1], f, '', a, g); }      // mouse ears for sprite n
export function spr(name, x, y, f = 1, fx = '', a = 1, g = ctx) {
  const m = S[name]; if (!m) return; x = Math.round(x); y = Math.round(y);
  const [sx, sy, w, h, ax, ay] = m, src = fx === 'w' ? white : fx === 'g' ? gold : fx === 'b' ? blue : atlas;
  if (a !== 1) g.globalAlpha = a;
  if (f >= 0) g.drawImage(src, sx, sy, w, h, x - ax, y - ay, w, h);
  else { g.save(); g.translate(x, 0); g.scale(-1, 1); g.drawImage(src, sx, sy, w, h, -ax, y - ay, w, h); g.restore(); }
  if (a !== 1) g.globalAlpha = 1;
}
export const shadow = (x, y, r, a = .28) => { x = Math.round(x); y = Math.round(y); ctx.fillStyle = `rgba(10,8,30,${a})`; ctx.fillRect(x - r, y - 1, r * 2, 3); ctx.fillRect(x - r + 3, y - 2, r * 2 - 6, 5); };
// ---- font ----
function glyph(ch, col, sc) {
  const k = ch + col + sc; if (glyphs[k]) return glyphs[k]; const b = M.font[ch] || M.font['?'], c = canvas(b.length * sc || 1, 8 * sc), g = c.getContext('2d'); g.fillStyle = col;
  b.forEach((v, x) => { for (let y = 0; y < 8; y++) if (v >> y & 1) g.fillRect(x * sc, y * sc, sc, sc); }); return glyphs[k] = c;
}
const clean = t => String(t).toUpperCase();
export const tw = (t, sc = 1) => { let w = 0; for (const ch of clean(t)) w += ((M.font[ch] || M.font['?']).length + 1) * sc; return w - sc; };
export function text(t, x, y, col = '#fff', o = {}) {
  const sc = o.s || 1, g = o.g || ctx; t = clean(t); if (o.c) x -= tw(t, sc) / 2; if (o.r) x -= tw(t, sc); x = Math.round(x); y = Math.round(y);
  const put = (dx, dy, c) => { let X = x + dx; for (const ch of t) { const i = glyph(ch, c, sc); if (ch !== ' ') g.drawImage(i, X, y + dy); X += i.width + sc; } };
  if (o.o) for (const [a, b] of [[-1, 0], [1, 0], [0, -1], [0, 1], [1, 1], [-1, 1], [1, -1], [-1, -1]]) put(a * (o.ow || 1), b * (o.ow || 1), o.o); if (o.sh) put(sc, sc, o.sh);
  put(0, 0, col);
}
export function wrap(t, w) { const L = []; let l = ''; for (const q of clean(t).split(' ')) { const n = l ? l + ' ' + q : q; if (tw(n) > w && l) { L.push(l); l = q; } else l = n; } if (l) L.push(l); return L; }
export function box(x, y, w, h, fill = '#14122b', edge = '#fff', g = ctx) { x = Math.round(x); y = Math.round(y); g.fillStyle = '#06060e'; g.fillRect(x - 2, y - 1, w + 4, h + 2); g.fillRect(x - 1, y - 2, w + 2, h + 4); g.fillStyle = edge; g.fillRect(x - 1, y, w + 2, h); g.fillRect(x, y - 1, w, h + 2); g.fillStyle = fill; g.fillRect(x, y, w, h); }
export function bubble(lines, x, y, o = {}) {          // speech bubble whose tail points at (x, y)
  const L = Array.isArray(lines) ? lines : wrap(lines, o.w || 130), w = Math.max(...L.map(l => tw(l))) + 10, h = L.length * 9 + 7, bx = Math.max(4, Math.min(VW - 4 - w, Math.round(x - w / 2))), by = Math.max(31, Math.round(y - h - 7));
  box(bx, by, w, h, '#fff', '#fff'); const tx = Math.max(bx + 6, Math.min(bx + w - 8, Math.round(x)));
  ctx.fillStyle = '#06060e'; for (let i = 0; i < 6; i++) ctx.fillRect(tx - 4 + (i >> 1), by + h + 1 + i, 9 - i, 1); ctx.fillStyle = '#fff'; for (let i = 0; i < 5; i++) ctx.fillRect(tx - 3 + (i >> 1), by + h - 1 + i, 7 - i, 1);
  L.forEach((l, i) => text(l, bx + w / 2, by + 4 + i * 9, o.col || '#1a1330', { c: 1 }));
}
// ---- scenery ----
export function scene(name, c, x0 = 0, x1 = VW, g = ctx) {      // c = camera offset inside the scene
  const [, pf, pm] = M.scenes[name]; x0 = Math.max(0, Math.round(x0)); x1 = Math.min(VW, Math.round(x1)); if (x1 <= x0) return;
  g.save(); g.beginPath(); g.rect(x0, 0, x1 - x0, VH); g.clip();
  g.drawImage(layers[name + 'f'], Math.round(-c * pf), 0); g.drawImage(layers[name + 'm'], Math.round(-c * pm), 0); g.drawImage(layers[name + 'g'], Math.round(-c), 0); g.restore();
}
