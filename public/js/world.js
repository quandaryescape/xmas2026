// Draws a simulation state: scenery, fighters, effects, HUD.
import { ctx, spr, ears, shadow, text, tw, wrap, box, bubble, scene, canvas, VW, VH, S } from './gfx.js';
import { SCENES, ZONES, LEN, MONTHS, sceneAt } from './level.js';
import { CH, FOE, SST, KOT } from './sim.js';
import { sfx, music } from './audio.js';
const SONG = { jan: 'jingle', disney: 'jingle', beach: 'jingle', c2e2: 'godrest', istanbul: 'wences', croatia: 'wences', kotor: 'wences', sixflags: 'jingle', starved: 'jingle', halfmara: 'joy', wedding: 'joy', bean: 'deck', museum: 'deck', airshow: 'godrest', renfaire: 'godrest', michelin: 'wences', cedar: 'wences', niagara: 'joy', friends: 'jingle', dec: 'deck', boss: 'carol' };
const BORE = ['DID I MENTION I RAN A MARATHON?', 'SO, 26.2 MILES. NOT KILOMETERS. MILES.', 'ANYWAY, BY MILE 18 MY KNEES...', 'WANT TO SEE MY MARATHON SPLITS?', 'IT WAS A MARATHON. IN NIAGARA FALLS.', "I DON'T LIKE TO BRAG, BUT: MARATHON."];
const BOSS = [['HO. HO. HO.', '2026 BELONGS TO DOOM CLAUS!'], ['YOUR MEMORIES ARE', 'ON MY NAUGHTY LIST!'], ['ENOUGH! KNEEL', 'BEFORE THE CLAUS!']];
const TIPS = { cocoa: 'HOT COCOA', pizza: 'CHICAGO DEEP DISH', greenie: 'GREENIE!', drpepper: 'DR PEPPER: SPECIAL READY', skates: 'ROLLER SKATES!', medal: 'MARATHON MEDAL: INVINCIBLE!', printer: '3D PRINTER ONLINE!', lock: 'ESCAPE ROOM! LOCKED IN!', gaunt: 'POWER GAUNTLET: BIG HITS!', bomb: 'JINGLE BOMB!' };
const LINES = { stevee: ['WE GOT YOUR BACK!', 'NICE HIT!'], piper: ['HAVE SOME ICE CREAM!', 'GET THEM!'], steverun: ['PACE YOURSELF!', 'HYDRATE!'], pirate: ['ARRR!', 'WALK THE PLANK!'], dal: ['DOWN IN FRONT!', 'GET THEM!'], joe: ['SAVE ME A BURGER!', 'NICE HIT!'] };
export const V = { parts: [], says: [], shake: 0, flash: 0, fcol: '#fff', month: null, card: null, tip: null, go: 0, seen: new Map(), off: new Map(), gait: [], t: 0, intro: 0, me: 0, zz: 0 };
export function resetView(me) { Object.assign(V, { parts: [], says: [], shake: 0, flash: 0, month: null, card: null, tip: null, go: 0, gait: [], t: 0, intro: 470, me, stall: 0 }); V.seen.clear(); V.off.clear(); }
const PARK = SCENES.find(q => q.n === 'disney'), atPark = x => x >= PARK.x && x < PARK.x + PARK.w;      // where everybody wears mouse ears
const R = Math.random, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
function spark(x, y, n, cols, sp = 2, life = 18, g = .12, size = 2) { for (let i = 0; i < n && V.parts.length < 260; i++) { const a = R() * 6.283, v = sp * (.4 + R() * .8); V.parts.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - .6, l: life * (.6 + R() * .6), m: life, c: cols[i % cols.length], g, s: size }); } }
const say = (id, lines, t = 100) => { V.says = V.says.filter(q => q.id !== id); V.says.push({ id, lines, t }); };
export const thumb = (() => { const C = {}; return n => { if (C[n]) return C[n]; const c = canvas(VW, VH), g = c.getContext('2d'), s = SCENES.find(q => q.n === n); g.imageSmoothingEnabled = false; scene(n, Math.min(s.w - VW, { niagara: 470, dec: 40, jan: 60, c2e2: 60, friends: 60 }[n] ?? 90), 0, VW, g); const d = canvas(96, 66), h = d.getContext('2d'); h.imageSmoothingEnabled = true; h.drawImage(c, 0, 26, VW, 176, 0, 0, 96, 66); return C[n] = d; }; })();
export const MSCENE = ['jan', 'disney', 'c2e2', 'istanbul', 'sixflags', 'halfmara', 'bean', 'airshow', 'cedar', 'niagara', 'friends', 'dec'];

export function events(s) {
  for (const e of s.ev) {
    const key = e.k + '|' + (e.e || e.a), old = V.seen.get(key), win = e.k === 'hit' || e.k === 'swing' ? 7 : 20; if (old !== undefined && Math.abs(e.t - old) < win) continue; V.seen.set(key, e.t);
    const x = e.x, y = e.y - e.z, mine = e.e === V.me + 1;
    switch (e.k) {
      case 'hit': sfx('hit', e.a); spark(x, y - 26, e.a ? 12 : 7, ['#fff', '#ffe27a', '#ff9d3c'], e.a ? 2.6 : 1.8); V.parts.push({ x, y: y - 26, l: e.a ? 8 : 5, m: 8, star: e.a ? 11 : 7 }); if (e.a) V.shake = Math.max(V.shake, 3); break;
      case 'die': sfx('die'); spark(x, y - 20, 14, ['#ffd54a', '#fff', '#ff5d6c', '#6fe08a'], 2.4, 28); break;
      case 'ouch': sfx('ouch'); spark(x, y - 26, 8, ['#ff5d6c', '#fff'], 2); if (mine) { V.shake = Math.max(V.shake, 4); if (navigator.userActivation?.hasBeenActive) navigator.vibrate?.(30); } break;
      case 'swing': if (e.e === 3 && R() < .3) sfx('yip'); else sfx('swing'); break;
      case 'special': sfx('special'); V.flash = 6; V.fcol = '#fff'; if (e.e === 1) say(1, wrap(BORE[e.a % 6], 120), 125), sfx('snore'); if (e.e === 2) say(2, ['NURSE MODE!'], 38); if (e.e === 3) say(3, ['ZOOMIES!!!'], 60), sfx('zoom'); break;
      case 'zap': sfx('zap'); say(2, ['CLEAR!'], 46); V.flash = 8; V.fcol = '#9ff0ff'; V.shake = 6; for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283; V.parts.push({ x: x + Math.cos(a) * 14, y: y - 22 + Math.sin(a) * 8, vx: Math.cos(a) * 4.4, vy: Math.sin(a) * 2.2, l: 24, m: 24, c: i % 2 ? '#7fe9ff' : '#fff', g: 0, s: 3 }); } break;
      case 'heal': sfx('heal'); for (let i = 0; i < 7; i++) V.parts.push({ x: x + R() * 24 - 12, y: y - R() * 40, vx: 0, vy: -.7, l: 34, m: 34, plus: 1, g: 0 }); break;
      case 'item': sfx(e.a === 'printer' ? 'print' : e.a === 'lock' ? 'lock' : e.a === 'bomb' ? 'boom' : 'item'); if (mine || ['lock', 'printer', 'bomb'].includes(e.a)) V.tip = { s: TIPS[e.a], t: 110 }; if (e.a === 'bomb') { V.flash = 10; V.fcol = '#ffe27a'; V.shake = 8; } if (e.a === 'lock') V.shake = 3; spark(x, y - 20, 8, ['#ffd54a', '#fff'], 1.6); break;
      case 'ss': sfx('ss'); V.flash = 26; V.fcol = '#fff3b0'; V.shake = 14; V.tip = { s: 'SUPER SAIYAN ' + ['RHETT', 'MARY', 'CHELINA'][e.e - 1] + '!!!', t: 170, g: 1 }; spark(x, y - 28, 50, ['#ffd54a', '#fff', '#ffef9a'], 4.5, 40, -.03, 3); break;
      case 'ssoff': sfx('no'); if (mine) V.tip = { s: 'POWER LEVEL: BACK TO NORMAL', t: 100 }; break;
      case 'slam': sfx('slam'); V.shake = 11; spark(x, y, 22, ['#fff', '#cfd6ee', '#9aa3c7'], 3, 26); break;
      case 'boom': sfx('boom'); V.shake = Math.max(V.shake, 6); spark(x, y - 8, 20, ['#ff9d3c', '#ffe27a', '#ff5d3c', '#5b5470'], 3, 26, .05, 3); break;
      case 'laser': sfx('laser'); V.shake = 5; break; case 'bosstalk': say(e.e, BOSS[e.a] || BOSS[0], 150); sfx('ho'); break; case 'bossfly': sfx('ho'); break;
      case 'bossdead': V.flash = 40; V.fcol = '#fff'; V.shake = 26; sfx('boom'); music(null); break;
      case 'ko': say(e.e, e.e === 3 ? ['*WHIMPER*'] : ['OOF...'], 60); if (mine) { sfx('no'); V.shake = 9; V.flash = 8; V.fcol = '#ff5d6c'; if (navigator.userActivation?.hasBeenActive) navigator.vibrate?.([60, 40, 140]); } break;
      case 'wipe': sfx('no'); V.shake = 12; break; case 'retry': V.flash = 14; V.fcol = '#fff'; V.tip = { s: "BACK ON YOUR FEET! LET'S GO!", t: 130 }; break; case 'revive': sfx('revive'); break;
      case 'month': V.month = { m: e.a, t: 190 }; break; case 'memory': V.card = { m: e.a, t: 210 }; sfx('memory'); break;
      case 'scene': { const n = SCENES[e.a].n; if (n !== 'boss') music(SONG[n]); break; } case 'lock': if (e.a === 1) music('carol'); else if (ZONES[s.zi]?.waves[0][0] === 'peanut') say(2, ['OH NO...', 'PEANUTS!'], 120); break;
      case 'go': V.go = 150; sfx('go'); break; case 'sleigh': sfx('ho'); V.tip = { s: 'LOOK OUT! DOOM CLAUS FLYBY!', t: 120 }; break; case 'gift': sfx('coin'); break; case 'pop': sfx('pop'); spark(x, y - 8, 6, ['#fff', '#bfe3ff'], 1.4, 12); break;
      case 'wind': break; case 'summon': sfx('ho'); break; case 'jump': case 'land': case 'thud': case 'launch': case 'print': case 'ki': sfx(e.k); if (e.k === 'thud') spark(e.x, e.y, 5, ['#fff', '#c9c4dd'], 1.2, 12); break;
    }
  }
  if (V.seen.size > 400) for (const [k, t] of V.seen) if (s.t - t > 200) V.seen.delete(k);
}
export function viewTick(s) {
  V.t++; for (const p of V.parts) { p.l--; if (p.vx !== undefined) { p.x += p.vx; p.y += p.vy; p.vy += p.g; } } V.parts = V.parts.filter(p => p.l > 0); for (const q of V.says) q.t--; V.says = V.says.filter(q => q.t > 0);
  for (const k of ['shake', 'flash', 'go', 'intro']) if (V[k] > 0) V[k]--; for (const k of ['month', 'card', 'tip']) if (V[k] && --V[k].t <= 0) V[k] = null;
  for (const [k, o] of V.off) { o.x *= .82; o.y *= .82; o.z *= .82; if (Math.abs(o.x) + Math.abs(o.y) + Math.abs(o.z) < .3) V.off.delete(k); }
  V.stall = !s.lk && s.mode === 'play' && Math.abs(s.cam - (V.lc || 0)) < .05 ? V.stall + 1 : 0; V.lc = s.cam; if (V.stall > 420 && !V.go && V.intro <= 0) { V.go = 150; V.stall = 0; }
  if (s.hp.length && s.lk && V.t % 460 === 200) { const h = s.hp[V.t % s.hp.length], L = LINES[h.k]; if (L && !h.out) say(h.id, [L[(V.t / 460 | 0) % L.length]], 90); }
  for (const p of s.pl) { const g = V.gait[p.c] ||= { x: p.x, y: p.y, d: 0, w: 0 }, m = Math.abs(p.x - g.x) + Math.abs(p.y - g.y) * .9; g.x = p.x; g.y = p.y; if (p.st === 'walk') { g.w = 8; g.d += m < .2 ? .6 : Math.min(m, 6); } else if (p.st !== 'idle') g.w = 0; else if (g.w) g.w--; }      // legs move with the ground covered
  for (const p of s.pl) { if (p.ss && V.t % 3 === 0) V.parts.push({ x: p.x + R() * 30 - 15, y: p.y - p.z - R() * 20, vx: 0, vy: -1.4 - R(), l: 20, m: 20, c: R() < .5 ? '#ffe27a' : '#fff6c9', g: -.02, s: 2 }); if (p.st === 'sp' && p.c === 2 && p.s > 22 && V.t % 2) V.parts.push({ x: p.x - p.f * 26, y: p.y - 4 - R() * 6, vx: -p.f * R(), vy: -.4, l: 14, m: 14, c: '#d9d4ea', g: 0, s: 3 }); if (p.sk && p.st === 'walk' && V.t % 5 === 0) V.parts.push({ x: p.x - p.f * 8, y: p.y, vx: -p.f, vy: -.5, l: 9, m: 9, c: '#ffe27a', g: .1, s: 1 }); }
}
export function smooth(a, b) {        // remember how far each fighter moved when a server correction arrives, then ease it out
  const B = new Map([...b.pl, ...b.en].map(q => [q.id, q])); for (const q of [...a.pl, ...a.en]) { const n = B.get(q.id); if (!n) continue; const o = V.off.get(q.id) || { x: 0, y: 0, z: 0 }, x = q.x + o.x - n.x, y = q.y + o.y - n.y, z = q.z + o.z - n.z; if (Math.abs(x) + Math.abs(y) < 60) { if (Math.abs(x) + Math.abs(y) + Math.abs(z) > .3) V.off.set(q.id, { x, y, z }); } else V.off.delete(q.id); }
  const c = a.cam + (V.off.get('cam')?.x || 0) - b.cam; if (Math.abs(c) < 40 && Math.abs(c) > .2) V.off.set('cam', { x: c, y: 0, z: 0 });
}

function aura(x, y, dog) {
  const w = dog ? 34 : 19, h = dog ? 50 : 66, t = V.t; for (const [k, col] of [[1, 'rgba(255,196,40,.34)'], [.72, 'rgba(255,240,150,.42)']]) { ctx.fillStyle = col; for (let i = -w; i < w; i += 2) { const u = i / w, H = (Math.sqrt(1 - u * u) * h + Math.sin(i * .9 + t * .55) * 7 + Math.sin(i * 2.3 - t * .8) * 5) * k; if (Math.abs(u) < k && H > 0) ctx.fillRect(Math.round(x + i), Math.round(y + 3 - H), 2, Math.round(H)); } }
}
function pose(p) {
  const s = p.s, f = (n, r) => Math.floor(s / r) % n, g = V.gait[p.c]; switch (p.st) {
    case 'idle': if (!(g?.w && !p.sk)) return 'idle.' + (Math.floor((V.t + p.c * 9) / 14) % 4); case 'walk': return 'walk.' + (p.sk ? [1, 1, 5, 5][f(4, 9)] : Math.floor((g?.d || 0) / [6.75, 7.25, 15][p.c]) % 8); case 'p1': case 'p2': return p.st + '.' + (s < 3 ? 0 : s < 10 ? 1 : 2); case 'up': return 'up.' + (s < 5 ? 0 : s < 9 ? 1 : s < 19 ? 2 : 3); case 'kick': return 'kick.' + (s < 5 ? 0 : s < 8 ? 1 : s < 18 ? 2 : 3);
    case 'jump': return 'jump.' + (p.vz > 0 ? 0 : 1); case 'jk': return 'jk.0'; case 'hurt': return 'hurt.' + (s < 8 ? 0 : 1); case 'fall': return 'fall.0'; case 'down': case 'ko': return 'down.0'; case 'getup': return 'getup.0'; case 'win': return 'win.' + f(2, 18);
    case 'sp': return p.c === 2 ? s < 22 ? 'sp.' + f(3, 5) : 'run.' + f(6, 3) : p.c === 1 ? 'sp.' + (s < 14 ? 0 : s < 40 ? 1 : 2) : 'sp.' + f(3, 14);
  } return 'idle.0';
}
function player(s, p, cx) {
  const o = V.off.get(p.id) || { x: 0, y: 0, z: 0 }, x = p.x + o.x - cx, gy = p.y + o.y, y = gy - Math.max(0, p.z + o.z); shadow(x, gy, p.c === 2 ? 21 : 11);
  if (p.ss && p.st !== 'ko') aura(x, y, p.c === 2); const al = p.inv && p.st !== 'sp' && !p.md && V.t % 8 < 4 && p.st !== 'win' ? .45 : 1;      // just got hit: flicker, never vanish
  const n = CH[p.c] + (p.ss ? 'S' : '') + '.' + pose(p); if (p.st === 'sp' && p.c === 2 && p.s > 22) for (let i = 3; i > 0; i--) spr(n, x - p.f * i * 11, y, p.f, i % 2 ? 'g' : 'b', .28);
  if (p.gn) { spr(n, x - 1, y, p.f, 'g', .5 + .3 * Math.sin(V.t * .3)); spr(n, x + 1, y, p.f, 'g', .5); }
  spr(n, x, y, p.f, '', al); if (atPark(p.x)) ears(n, x, y, p.f, al); if (p.md) spr(n, x, y, p.f, ['g', 'w', 'b'][V.t / 4 % 3 | 0], .5); if (p.hs && p.st !== 'sp' && (p.st === 'hurt' || p.st === 'fall')) spr(n, x, y, p.f, 'w', .8);
  if (p.sk && p.z <= 0 && !['fall', 'down', 'ko', 'win'].includes(p.st)) { const L = p.c === 2 ? [-16, -10, 9, 15] : [-7, -2, 4, 9]; for (const d of L) { ctx.fillStyle = '#0a0812'; ctx.fillRect(Math.round(x + d * p.f) - 2, gy - 1, 4, 4); ctx.fillStyle = V.t % 6 < 3 ? '#ff6fae' : '#ffd3e6'; ctx.fillRect(Math.round(x + d * p.f) - 1, gy, 2, 2); } }
  if (p.st === 'ko') for (let i = 0; i < 3; i++) { const a = V.t * .1 + i * 2.1; text('*', x + Math.cos(a) * 12, y - 20 + Math.sin(a) * 4, '#ffe27a', { o: '#1a1330' }); }
  if (p.st === 'ko' && s.mode === 'play' && !s.wo) text(Math.max(1, Math.ceil((KOT(s) - p.s) / 60)), x, y - 46, '#fff', { s: 2, c: 1, o: '#5a1030', ow: 2 });      // seconds until they get up
  if (p.ss && s.mode === 'play' && p.st !== 'ko' && (p.ss > 180 || V.t % 16 < 11)) text(Math.ceil(p.ss / 60), x, y - (p.c === 2 ? 58 : 64) - 25, p.ss > 180 ? '#ffe27a' : '#fff', { s: 2, c: 1, o: '#8c1230', ow: 2 });      // seconds of Super Saiyan left
  if (p.c === V.me && V.showMe) { const b = y - (p.c === 2 ? 58 : 64) - (p.ss ? 6 : atPark(p.x) ? 11 : 0) + (V.t % 40 < 20 ? 0 : 1); ctx.fillStyle = '#06060e'; ctx.fillRect(Math.round(x) - 5, b, 11, 4); ctx.fillRect(Math.round(x) - 3, b + 3, 7, 3); ctx.fillStyle = '#ffe27a'; ctx.fillRect(Math.round(x) - 4, b + 1, 9, 2); ctx.fillRect(Math.round(x) - 2, b + 3, 5, 1); ctx.fillRect(Math.round(x), b + 4, 1, 1); }
}
function zzz(x, y) { for (let i = 0; i < 3; i++) { const t = (V.t * .7 + i * 22) % 66; text('Z', x + 6 + t * .22 + Math.sin(t * .15) * 2, y - 14 - t * .5, `rgba(255,255,255,${1 - t / 66})`, { s: t > 34 ? 2 : 1 }); } }
function foe(s, e, cx) {
  const o = V.off.get(e.id) || { x: 0, y: 0, z: 0 }, x = e.x + o.x - cx, gy = e.y + o.y, F = FOE[e.k]; if (e.k === 'boss') return boss(s, e, x, gy, e.z + o.z);
  let n, z = e.z + o.z; const fl = F.b === 'fly' || e.k === 'ghost'; if (F.b === 'fly' && !['down', 'sleep', 'dead'].includes(e.st)) z = Math.max(0, z - 22);
  switch (e.st) { case 'wind': n = 'wind.0'; break; case 'atk': n = 'atk.0'; break; case 'rec': n = 'walk.0'; break; case 'hurt': case 'fall': n = 'hurt.0'; break; case 'down': case 'sleep': n = 'down.0'; break; case 'dead': n = e.s < 14 ? 'hurt.0' : 'down.0'; break; case 'lock': n = 'hurt.0'; break; default: n = 'walk.' + (Math.floor((s.t + e.id * 5) / (F.sp > .9 ? 5 : 7)) % 4); }
  if (e.st === 'dead' && e.s > 22 && e.s % 4 < 2) return; shadow(x, gy, F.big ? 18 : 11, fl ? .18 : .28); const jx = e.st === 'wind' && V.t % 4 < 2 ? 1 : 0; n = e.k + '.' + n;
  spr(n, x + jx, gy - z, e.f); if (e.hs) spr(n, x + jx, gy - z, e.f, 'w', .85); else if (e.st === 'wind' && V.t % 8 < 4) spr(n, x + jx, gy - z, e.f, 'g', .35);
  const top = gy - z - (S[n] ? S[n][5] : 50); if (e.st === 'wind') s.ez ? text('!', x, top - 11, '#ffe27a', { o: '#b01030', c: 1 }) : text('!', x, top - 18, V.t % 6 < 3 ? '#fff' : '#ffe27a', { s: 2, o: '#b01030', ow: 2, c: 1 }); if (e.st === 'sleep') zzz(x, top + 8); if (e.st === 'lock') { spr('fx.cage.0', x, gy + 3, 1); const t = e.tm - e.s; if (t < 90 && t % 12 < 6) spr('fx.cage.0', x, gy + 3, 1, 'w', .5); }
  if (F.big && e.hp < e.mh && e.hp > 0) { ctx.fillStyle = '#06060e'; ctx.fillRect(Math.round(x) - 14, top - 6, 28, 4); ctx.fillStyle = '#ff5d6c'; ctx.fillRect(Math.round(x) - 13, top - 5, Math.round(26 * e.hp / e.mh), 2); }
}
function boss(s, e, x, gy, z) {
  if (e.st === 'dead' && s.wt > 145) return; let n = 'idle.' + (V.t / 12 % 4 | 0), jx = 0; const f = r => Math.floor(e.s / r) % 2; switch (e.st) { case 'intro': if (z > 0) n = 'fly.' + (V.t / 6 % 4 | 0); else if (e.s < 60) n = 'slam.0'; break; case 'walk': n = 'walk.' + (e.s / 9 % 4 | 0); break; case 'slamup': n = 'slamup.0'; jx = V.t % 4 < 2 ? 1 : 0; break; case 'slam': n = 'slam.0'; break; case 'throwup': n = e.s % 26 < 20 ? 'throwup.0' : 'throw.0'; break; case 'aim': n = 'laser.0'; jx = e.s > 40 && V.t % 4 < 2 ? 1 : 0; break; case 'laser': n = 'laser.1'; break; case 'cast': n = 'cast.' + f(8); break; case 'fly': case 'land': n = 'fly.' + (V.t / 5 % 4 | 0); break; case 'sleep': n = 'hurt.0'; break; case 'dead': n = 'hurt.0'; jx = V.t % 4 < 2 ? 2 : -2; break; }
  if (e.st === 'land' || e.st === 'intro' && z > 0) { const r = 14 + Math.max(0, 40 - z / 4); shadow(x, gy, r, .2 + .2 * (V.t % 8 < 4)); } else if (e.st !== 'fly') shadow(x, gy, 30);
  if (e.st === 'aim' && V.t % 6 < 4) { ctx.fillStyle = e.s > 40 ? 'rgba(255,40,60,.75)' : 'rgba(255,90,90,.45)'; for (let i = 0; i < 60; i++) { const X = x + e.f * (16 + i * 8); if (X > 0 && X < VW) ctx.fillRect(Math.round(X), Math.round(e.ly) - (e.s > 40 ? 6 : 1), 5, e.s > 40 ? 12 : 2); } }
  n = 'boss.' + n; spr(n, x + jx, gy - z, e.f); if (e.hs) spr(n, x + jx, gy - z, e.f, 'w', .6); if (e.st === 'sleep') zzz(x + 8, gy - 86);
  if (e.st === 'laser' && e.s < 38) { const ex = x + e.f * 10, ey = gy - 78, X1 = e.f > 0 ? VW + 10 : -10, w = 5 + (V.t % 4); for (const [k, c] of [[w + 6, 'rgba(255,40,60,.45)'], [w, '#ff5d6c'], [w - 3, '#fff']]) { ctx.strokeStyle = c; ctx.lineWidth = k; ctx.beginPath(); ctx.moveTo(ex, ey); ctx.lineTo(x + e.f * 46, e.ly - 6); ctx.lineTo(X1, e.ly - 6); ctx.stroke(); } if (V.t % 2) spark(e.x + e.f * (50 + R() * 140), e.ly - 4, 2, ['#ffb0b8', '#fff'], 1.6, 10); }
}
function shot(s, q, cx) {
  const x = q.x - cx; if (q.k === 'wave') { const h = 9 + Math.sin(q.l * .8) * 3; shadow(x, q.y, 9, .2); ctx.fillStyle = '#ff9d3c'; for (let i = -8; i <= 8; i += 3) ctx.fillRect(Math.round(x + i), Math.round(q.y - h * (1 - Math.abs(i) / 11)), 3, Math.round(h * (1 - Math.abs(i) / 11))); ctx.fillStyle = '#fff3b0'; ctx.fillRect(Math.round(x) - 3, Math.round(q.y - h * .6), 6, Math.round(h * .6)); return; }
  shadow(x, q.y, q.k === 'candy' ? 4 + (200 - q.z) / 26 : 5, q.k === 'candy' ? .45 : .25); const y = q.y - q.z;
  if (q.k === 'ki') { const r = 7 + (V.t % 4 < 2 ? 1 : 0); for (const [k, c] of [[r + 3, 'rgba(255,214,74,.4)'], [r, '#ffe27a'], [r - 3, '#fff']]) { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(Math.round(x), Math.round(y), k, 0, 7); ctx.fill(); } return; }
  if (q.k === 'gift') { spr('item.bomb.0', x, y, 1, q.f < 24 && V.t % 6 < 3 ? 'w' : ''); return; } spr(`shot.${q.k}.0`, x, y + (q.k === 'candy' ? 0 : 12), q.vx < 0 ? -1 : 1);
}
function snow(s, cx, on) { if (!on) return; for (let i = 0; i < 60; i++) { const sp = .35 + (i % 5) * .14, x = ((i * 71.3 + V.t * sp * .5 - cx * (.4 + (i % 3) * .3)) % 262 + 262) % 262 - 3, y = (i * 37.7 + V.t * sp) % 230 - 4; ctx.fillStyle = i % 5 > 2 ? '#fff' : 'rgba(255,255,255,.6)'; ctx.fillRect(Math.round(x), Math.round(y), i % 5 > 3 ? 2 : 1, i % 5 > 3 ? 2 : 1); } }
function pole(x, m, label) {
  x = Math.round(x); if (x < -44 || x > VW + 44) return; if (!pole.c) { pole.c = canvas(10, 176); const g = pole.c.getContext('2d'); g.fillStyle = '#120a1c'; g.fillRect(0, 0, 10, 176); for (let y = 1; y < 175; y++) for (let i = -4; i < 4; i++) { g.fillStyle = (y + i + 440) % 14 < 7 ? (i > 1 ? '#a81c3a' : '#e2304a') : i > 1 ? '#c9d0e8' : '#fff'; g.fillRect(i + 5, y, 1, 1); } } ctx.drawImage(pole.c, x - 5, 40);
  if (label) { box(x - 30, 46, 60, 17, '#1d6b45', '#ffe27a'); text(label, x, 51, '#fff', { c: 1 }); } else { ctx.fillStyle = '#ffe27a'; ctx.fillRect(x - 5, 36, 10, 6); }
}
export function draw(s, view = {}) {
  let cx = Math.round(clamp(s.cam + (V.off.get('cam')?.x || 0), 0, LEN - VW)); const sh = V.shake ? Math.round((R() - .5) * V.shake) : 0, sv = V.shake ? Math.round((R() - .5) * V.shake * .7) : 0;
  ctx.fillStyle = '#0b0a18'; ctx.fillRect(0, 0, VW, VH); ctx.save(); ctx.translate(sh, sv);
  const here = SCENES.filter(q => q.x < cx + VW && q.x + q.w > cx); for (const q of here) scene(q.n, cx - q.x, q.x - cx, q.x + q.w - cx);
  for (const q of here) { for (const [who, ox, dy = 0] of q.cam) { const x = q.x + ox - cx; if (x < -20 || x > VW + 20) continue; shadow(x, 149 + dy, 9, .22); const n = nearestP(s, q.x + ox); const k = `${who}.${s.lk ? 'cheer.' + ((V.t + ox * 3) / 12 % 2 | 0) : 'idle.' + ((V.t + ox * 5) / 26 % 2 | 0)}`, f = n.x >= q.x + ox ? 1 : -1; spr(k, x, 149 + dy, f); if (q === PARK) ears(k, x, 149 + dy, f); } for (const [t, ox] of q.lab) { const x = q.x + ox - cx, w = tw(t) + 8; if (x > -60 && x < VW + 60) { box(x - w / 2, 79, w, 11, '#c22a44', '#ffe27a'); text(t, x, 81, '#fff', { c: 1 }); } } }
  // everything on the street, back to front
  const L = []; for (const p of s.pl) L.push([p.y, () => player(s, p, cx)]); for (const e of s.en) L.push([e.y - (e.st === 'dead' ? 1 : 0), () => foe(s, e, cx)]); for (const q of s.sh) L.push([q.y + .5, () => shot(s, q, cx)]);
  for (const i of s.it) L.push([i.y, () => { if (i.l < 180 && i.l % 10 < 4) return; const y = i.y - i.z - 2 - Math.sin(V.t * .08 + i.id) * 2; shadow(i.x - cx, i.y, 8); if (V.t % 50 < 6) spr(`item.${i.k}.0`, i.x - cx, y, 1, 'w'); else spr(`item.${i.k}.0`, i.x - cx, y); }]);
  if (s.pr) L.push([s.pr.y, () => { shadow(s.pr.x - cx, s.pr.y, 12); if (s.pr.t > 120 || s.pr.t % 8 < 5) spr('item.printer.0', s.pr.x - cx, s.pr.y - (V.t % 8 < 4 ? 0 : 1)); }]);
  for (const h of s.hp) L.push([h.y, () => { const x = h.x - cx; shadow(x, h.y, 10); spr(`${h.k}.${h.st === 'throw' ? 'throw.' + (h.tm > 14 ? 0 : 1) : h.st === 'cheer' ? 'cheer.' + (V.t / 12 % 2 | 0) : h.st === 'walk' ? 'walk.' + (h.s / 7 % 4 | 0) : 'idle.' + (V.t / 26 % 2 | 0)}`, x, h.y, h.f); }]);
  L.sort((a, b) => a[0] - b[0]); for (const q of L) q[1]();
  if (s.fly) { spr('fx.sleigh.0', s.fly.x - cx, 74 + Math.sin(s.fly.t * .08) * 5, 1); if (V.t % 2) V.parts.push({ x: s.fly.x - 34, y: 80, vx: -1, vy: R() - .5, l: 26, m: 26, c: R() < .5 ? '#ffe27a' : '#ff5d6c', g: .02, s: 2 }); }
  for (const p of V.parts) { const x = p.x - cx; if (p.star) { const r = p.star * (p.l / p.m + .4); ctx.fillStyle = '#fff'; ctx.fillRect(Math.round(x - r), Math.round(p.y) - 1, Math.round(r * 2), 3); ctx.fillRect(Math.round(x) - 1, Math.round(p.y - r), 3, Math.round(r * 2)); ctx.fillStyle = '#ffe27a'; ctx.fillRect(Math.round(x - r * .5), Math.round(p.y - r * .5), Math.round(r), Math.round(r)); } else if (p.plus) { ctx.fillStyle = '#6fe08a'; ctx.fillRect(Math.round(x) - 3, Math.round(p.y) - 1, 7, 3); ctx.fillRect(Math.round(x) - 1, Math.round(p.y) - 3, 3, 7); } else { ctx.globalAlpha = Math.min(1, p.l / 8); ctx.fillStyle = p.c; ctx.fillRect(Math.round(x), Math.round(p.y), p.s, p.s); ctx.globalAlpha = 1; } }
  for (const q of here) if (q.x > 0) { const pm = SCENES[q.i - 1].m; pole(q.x - cx, q.m, q.m !== pm ? (q.m < 12 ? MONTHS[q.m].slice(0, 9) : 'THE END?') : null); }
  snow(s, cx, here.some(q => ['jan', 'dec', 'boss'].includes(q.n))); ctx.restore();
  const talk = V.says.filter(q => !s.en.some(e => e.id === q.id)).slice(-1).concat(V.says.filter(q => s.en.some(e => e.id === q.id))); for (const q of talk) { const p = [...s.pl, ...s.en, ...s.hp].find(o => o.id === q.id); if (!p) continue; const x = p.x - cx; if (x > -10 && x < VW + 10) bubble(q.lines, x, p.y - (p.z || 0) - (p.k === 'boss' ? 104 : p.id === 3 ? 48 : 57)); }
  if (V.flash) { ctx.globalAlpha = Math.min(.8, V.flash / 14); ctx.fillStyle = V.fcol; ctx.fillRect(0, 0, VW, VH); ctx.globalAlpha = 1; }
  hud(s, view);
}
const nearestP = (s, x) => s.pl.reduce((a, b) => Math.abs(b.x - x) < Math.abs(a.x - x) ? b : a);
const NAME = ['RHETT', 'MARY', 'CHELINA'], COL = ['#ff5d6c', '#c58cff', '#ff9d3c'];
export function face(c, x, y, ss, g = ctx) { g.save(); g.beginPath(); g.rect(x, y, 20, 20); g.clip(); const n = CH[c] + (ss ? 'S' : '') + '.idle.0', m = S[n]; spr(n, x + (c === 2 ? -m[2] + m[4] + 25 : 10), y + m[5] - (c === 2 ? 1 : ss ? 3 : 0) + (c === 2 ? 1 : 1), 1, '', 1, g); g.restore(); }
function hud(s, view) {
  ctx.fillStyle = 'rgba(10,8,24,.82)'; ctx.fillRect(0, 0, VW, 27); ctx.fillStyle = '#ffe27a'; ctx.fillRect(0, 27, VW, 1);
  s.pl.forEach((p, i) => {
    const x = 2 + i * 85, me = p.c === V.me; ctx.fillStyle = me ? '#ffe27a' : '#4a4670'; ctx.fillRect(x, 2, 22, 22); ctx.fillStyle = me ? '#6a3a55' : '#2a2748'; ctx.fillRect(x + 1, 3, 20, 20); face(p.c, x + 1, 3, p.ss); if (p.st === 'ko') { ctx.fillStyle = 'rgba(10,8,24,.65)'; ctx.fillRect(x + 1, 3, 20, 20); if (!s.wo) text(Math.max(1, Math.ceil((KOT(s) - p.s) / 60)), x + 11, 9, '#fff', { c: 1 }); }
    text(NAME[i], x + 25, 2, me ? '#ffe27a' : '#fff'); const tag = p.h ? (p.idle >= 720 ? 'ZZZ' : me ? 'YOU' : 'P' + (view.num?.[i] || '')) : 'CPU'; if (i !== 2 || p.h && !me) text(tag, x + 81, 2, me ? '#6fe08a' : '#8e89b8', { r: 1 });
    ctx.fillStyle = '#06060e'; ctx.fillRect(x + 24, 11, 58, 6); ctx.fillStyle = '#5a1030'; ctx.fillRect(x + 25, 12, 56, 4); const h = clamp(p.hp / 100, 0, 1); ctx.fillStyle = h > .5 ? '#4ed67a' : h > .25 ? '#ffc93c' : V.t % 16 < 8 ? '#ff5d6c' : '#fff'; ctx.fillRect(x + 25, 12, Math.round(56 * h), 4); ctx.fillStyle = 'rgba(255,255,255,.4)'; ctx.fillRect(x + 25, 12, Math.round(56 * h), 1); if (p.st === 'ko' && !s.wo) { ctx.fillStyle = '#7d78b8'; ctx.fillRect(x + 25, 12, Math.round(56 * clamp(p.s / KOT(s), 0, 1)), 4); }
    const full = p.mp >= 100; ctx.fillStyle = '#06060e'; ctx.fillRect(x + 24, 18, 58, 5); ctx.fillStyle = full ? V.t % 12 < 6 ? '#fff' : '#ffe27a' : '#3aa0ff'; ctx.fillRect(x + 25, 19, Math.round(56 * p.mp / 100), 3);
    if (p.ss) { ctx.fillStyle = p.ss < 180 && V.t % 12 < 6 ? '#fff' : '#ffb020'; ctx.fillRect(x + 25, 24, Math.ceil(56 * p.ss / SST), 2); }
  });
  const b = s.en.find(e => e.k === 'boss'); if (b && s.mode === 'play' && b.st !== 'intro') { text('DOOM CLAUS', 128, 213, '#fff', { c: 1, o: '#06060e' }); ctx.fillStyle = '#06060e'; ctx.fillRect(27, 204, 202, 8); ctx.fillStyle = '#4a1024'; ctx.fillRect(28, 205, 200, 6); const h = b.hp / b.mh; ctx.fillStyle = h > .68 ? '#4ed67a' : h > .34 ? '#ffc93c' : '#ff5d6c'; ctx.fillRect(28, 205, Math.round(200 * h), 6); ctx.fillStyle = '#fff'; ctx.fillRect(28 + 136, 205, 1, 6); ctx.fillRect(28 + 68, 205, 1, 6); }
  if (s.mode === 'play' && !s.ez) {
    const me = s.pl[V.me], band = (y, h) => { ctx.fillStyle = 'rgba(12,9,34,.78)'; ctx.fillRect(0, y, VW, h); ctx.fillStyle = '#ff5d6c'; ctx.fillRect(0, y, VW, 1); ctx.fillRect(0, y + h - 1, VW, 1); };
    if (s.wo) { ctx.fillStyle = `rgba(8,5,20,${Math.min(.6, (240 - s.wo) / 60)})`; ctx.fillRect(0, 28, VW, VH - 28); band(84, 44); text("EVERYONE'S DOWN!", 128, 90, '#fff', { s: 2, c: 1, o: '#8c1230', ow: 2 }); text('CATCH YOUR BREATH...', 128, 113, '#ffe27a', { c: 1 }); }
    else if (me?.st === 'ko' && !V.month) { band(40, 36); text('KNOCKED OUT!', 128, 45, '#fff', { s: 2, c: 1, o: '#8c1230', ow: 2 }); text(s.lk ? 'BACK IN ' + Math.max(1, Math.ceil((KOT(s) - me.s) / 60)) + '. YOUR CREW FIGHTS ON!' : 'YOUR CREW IS HELPING YOU UP', 128, 65, '#ffe27a', { c: 1 }); }
  }
  if (V.month) { const t = V.month.t, k = t > 170 ? (190 - t) / 20 : t < 20 ? t / 20 : 1, y = 44 - (1 - k) * 50; ctx.globalAlpha = k; const m = MONTHS[V.month.m]; ctx.fillStyle = 'rgba(12,9,34,.72)'; ctx.fillRect(0, y - 7, VW, 36); ctx.fillStyle = '#ffe27a'; ctx.fillRect(0, y - 7, VW, 1); ctx.fillRect(0, y + 28, VW, 1); text(m, 128, y, '#fff', { s: 3, c: 1, o: '#8c1230', ow: 2 }); ctx.globalAlpha = 1; }
  if (V.card) { const t = V.card.t, k = t > 190 ? (210 - t) / 20 : t < 20 ? t / 20 : 1, y = VH - 60 * k * 1.55 + 0; box(78, y, 100, 88, '#fff', '#fff'); ctx.drawImage(thumb(MSCENE[V.card.m]), 80, Math.round(y) + 2); text('MEMORY SAVED!', 128, y + 70, '#c22a44', { c: 1 }); text(`${V.card.m + 1} OF 12`, 128, y + 79, '#5b5470', { c: 1 }); }
  if (V.tip && !V.month && !(s.pl[V.me]?.st === 'ko' && !s.ez)) { const a = Math.min(1, V.tip.t / 14); ctx.globalAlpha = a; { const w = tw(V.tip.s) + 12; ctx.fillStyle = 'rgba(12,9,34,.72)'; ctx.fillRect(Math.round(128 - w / 2), 31, w, 13); } text(V.tip.s, 128, 34, V.tip.g ? V.t % 8 < 4 ? '#fff' : '#ffd54a' : '#fff', { c: 1, o: V.tip.g ? '#a04a00' : '#1a1330' }); ctx.globalAlpha = 1; }
  if (V.go && V.go % 30 > 9 && !s.lk) { text('GO', 206, 92, '#ffe27a', { s: 2, o: '#8c1230' }); const x = 232 + (V.go % 30 > 20 ? 2 : 0); ctx.fillStyle = '#8c1230'; for (let i = 0; i < 12; i++) ctx.fillRect(x + i - 1, 88 + i, 3, 24 - i * 2); ctx.fillStyle = '#ffe27a'; for (let i = 0; i < 9; i++) ctx.fillRect(x + i, 91 + i, 2, 18 - i * 2); }
  if (V.intro > 0 && V.intro < 280 && s.mode === 'play' && s.t < 600) { const L = V.intro > 130 ? ['DOOM CLAUS STOLE OUR', 'MEMORIES OF 2026!'] : ["LET'S GO GET", 'THEM BACK!']; const p = s.pl[V.intro > 130 ? 0 : 1]; bubble(L, p.x - s.cam, p.y - p.z - 57); }
}
