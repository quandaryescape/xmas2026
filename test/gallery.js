// Dev only: draws staged moments side by side so the art and effects can be checked at a glance.
const el = document.querySelector('[data-b]'), J = '/b/' + el.dataset.b + (+el.dataset.n ? '~' + el.dataset.n : '') + '/js/'; const [sim, W, lv] = await Promise.all(['sim', 'world', 'level'].map(f => import(J + f + '.js')));
const cv = document.getElementById('c'), big = document.createElement('canvas'); big.width = 1024; big.height = 896; const g = big.getContext('2d'); let n = 0;
const shot = s => { W.draw(s, {}); g.drawImage(cv, (n % 4) * 256, (n >> 2) * 224); n++; };
const mk = (sc, off, me = 0) => { const s = sim.newGame(11, [0, 1, 2].map(i => +(i === me))); W.resetView(me); W.V.showMe = true; W.V.intro = 0; const z = lv.SCENES.find(q => q.n === sc).x + off; s.cam = z; s.zi = lv.ZONES.findIndex(q => q.x >= z); if (s.zi < 0) s.zi = lv.ZONES.length; s.ni = lv.ITEMS.findIndex(i => i.x > z); if (s.ni < 0) s.ni = 999; s.fb = 2; s.pl.forEach((p, i) => { p.x = z + 70 + i * 36; }); return s; };
const run = (s, k, f = () => [0, 0, 0]) => { for (let i = 0; i < k; i++) { sim.step(s, f(s, i)); W.events(s); W.viewTick(s); } };
const show = () => { let d = document.getElementById('sheet'); if (!d) { d = document.createElement('div'); d.id = 'sheet'; d.style.cssText = 'position:fixed;inset:0;z-index:99;background:#000'; document.body.append(d); } d.replaceChildren(big); big.style.cssText = 'width:1024px;height:896px;image-rendering:pixelated'; return n; };
export function moves() {
  window.__G.scr = 'load'; n = 0; g.clearRect(0, 0, 1024, 896); let s = mk('niagara', 60); run(s, 100); for (const k of [4, 4, 8, 8, 1, 2, 1, 2, 32, 16]) { run(s, 2, () => [k, 0, 0]); run(s, 2); } run(s, 8); shot(s); run(s, 60); shot(s);
  for (const c of [1, 2]) { s = mk('niagara', 60, c); run(s, 150); sim.setSS(s, s.pl[c], true); run(s, 45, (q, i) => { const a = [0, 0, 0]; a[c] = i % 16 < 3 ? 16 : 0; return a; }); shot(s); }
  const give = (s, k) => s.it.push({ id: s.nid++, k, x: s.pl[0].x, y: s.pl[0].y, z: 0, vz: 0, l: 9000 });
  s = mk('dec', 50); run(s, 110); give(s, 'lock'); run(s, 40); shot(s); s = mk('friends', 60); run(s, 110); give(s, 'printer'); give(s, 'skates'); run(s, 100, (q, i) => [i % 60 < 30 ? 2 : 1, 0, 0]); shot(s);
  s = mk('cedar', 130); run(s, 130); s.pl[0].mp = 100; run(s, 95, (q, i) => [i < 3 ? 64 : 0, 0, 0]); shot(s); s = mk('renfaire', 130, 1); run(s, 130); s.pl[1].mp = 100; run(s, 42, (q, i) => [0, i < 3 ? 64 : 0, 0]); shot(s);
  for (const st of ['slam', 'aim', 'laser', 'throwup']) { s = mk('boss', 190); run(s, 60); const b = s.en.find(e => e.k === 'boss'); b.st = 'walk'; b.z = 0; b.s = 0; b.y = 184; b.x = s.cam + 190; run(s, 2); b.st = st === 'slam' ? 'slamup' : st === 'laser' ? 'aim' : st; b.s = 0; b.ly = s.pl[0].y; b.hl = []; run(s, st === 'slam' ? 48 : st === 'aim' ? 46 : st === 'laser' ? 66 : 60); shot(s); }
  s = mk('cedar', 60); s.fb = 1; run(s, 80); shot(s); s = mk('boss', 190); run(s, 60); const b = s.en.find(e => e.k === 'boss'); Object.assign(b, { hp: 1, st: 'walk', z: 0, x: s.pl[0].x + 30, y: s.pl[0].y }); run(s, 60, (q, i) => [i % 16 < 3 ? 16 : 0, 16, 0]); shot(s); run(s, 180); shot(s); return show();
}
export function people() { window.__G.scr = 'load'; n = 0; g.clearRect(0, 0, 1024, 896); for (const [k, o] of [['jan', 0], ['disney', 180], ['c2e2', 60], ['istanbul', 100], ['croatia', 100], ['kotor', 60], ['sixflags', 100], ['starved', 100], ['wedding', 160], ['bean', 160], ['museum', 60], ['airshow', 100], ['michelin', 80], ['cedar', 100], ['friends', 230], ['dec', 430]]) { const s = mk(k, o); run(s, 140); W.V.month = null; W.V.tip = null; shot(s); } return show(); }
// four big pictures at a time: zoom([['dec', 100], ['disney', 170, 'fight'], ['niagara', 60, 'ss']])
export function zoom(list) {
  window.__G.scr = 'load'; n = 0; g.imageSmoothingEnabled = false; g.clearRect(0, 0, 1024, 896);
  list.forEach(([k, o, how], i) => {
    const s = mk(k, o); s.sc = -1; run(s, how === 'month' ? 60 : how === 'fight' ? 200 : 140); if (how !== 'month') W.V.month = null; W.V.tip = null;
    if (how === 'ss') { sim.setSS(s, s.pl[0], true); run(s, 200); }
    W.draw(s, {}); g.drawImage(cv, 0, 0, 256, 224, (i % 2) * 512, (i >> 1) * 448, 512, 448);
  }); return show();
}
// Normal mode: warnings, knocked out, everybody down, back up; walk(): every 8th tick of the crew walking to the next month
const quad = i => g.drawImage(cv, 0, 0, 256, 224, (i % 2) * 512, (i >> 1) * 448, 512, 448), down = p => { p.st = 'ko'; p.s = 0; p.hp = 0; p.z = 0; p.vz = 0; };
export function hard() {
  window.__G.scr = 'load'; g.imageSmoothingEnabled = false; let s = mk('sixflags', 120); for (let i = 0; i < 400 && s.en.filter(e => e.st === 'wind').length < 2; i++) run(s, 1); W.V.month = W.V.tip = null; W.draw(s, {}); quad(0);
  s = mk('niagara', 60); run(s, 160); down(s.pl[0]); run(s, 200); W.V.month = W.V.tip = null; W.draw(s, {}); quad(1); s.pl.forEach(down); run(s, 60); W.draw(s, {}); quad(2); run(s, 195); W.draw(s, {}); quad(3); return show();
}
export function walk() {
  window.__G.scr = 'load'; g.imageSmoothingEnabled = false; g.fillStyle = '#000'; g.fillRect(0, 0, 1024, 896); const s = mk('istanbul', 250); s.zi = lv.ZONES.findIndex(q => q.x > s.cam); run(s, 90, () => [2, 0, 0]); W.V.month = W.V.tip = null;
  for (let i = 0; i < 16; i++) { W.draw(s, {}); g.drawImage(cv, 0, 110, 256, 112, (i % 4) * 256, (i >> 2) * 112, 256, 112); run(s, 8, () => [2, 0, 0]); } return show();
}
// Disneyland: walking in, peanuts arriving, mid-fight, knocked down
export function park() {
  window.__G.scr = 'load'; g.imageSmoothingEnabled = false; let s = mk('disney', 4); run(s, 60, () => [2, 0, 0]); W.V.month = W.V.tip = null; W.draw(s, {}); quad(0);
s = mk('disney', 120); run(s, 95); W.V.month = W.V.tip = null; W.draw(s, {}); quad(1); run(s, 110, (q, i) => [i % 16 < 3 ? 16 : 0, 0, 0]); W.V.month = W.V.tip = null; W.draw(s, {}); quad(2);
  for (let i = 0; i < 500 && !s.en.some(e => e.st === 'fall' || e.st === 'dead'); i++) run(s, 1, q => [q.t % 16 < 3 ? 16 : 0, 0, 0]); run(s, 6); W.V.month = W.V.tip = null; W.draw(s, {}); quad(3); return show();
}
