// Menus, rooms, the game loop and the ending.
import * as gfx from './gfx.js'; import { spr, text, tw, box, scene, shadow, wrap, canvas, VW, VH, ears } from './gfx.js';
import { newGame, step, setSS, CH } from './sim.js'; import { SCENES, MONTHS, MSUB } from './level.js';
import { V, resetView, events, viewTick, draw, smooth, face, MSCENE } from './world.js'; import { initAudio, music, sfx, toggleSound, soundOn } from './audio.js';
import { BTN as K, bits, clearKeys, initPad, measure, hooks } from './pad.js'; import { Net } from './net.js';
const $ = id => document.getElementById(id), cv = $('c'), Q = new URLSearchParams(location.search), CONS = 'BCDFGHJKLMNPQRSTVWXZ';
const G = { scr: 'load', sel: 0, t: 0, sim: null, me: 0, ss: false, paused: false, room: null, err: '', errT: 0, prog: 0, kb: 0, code: '', rooms: [], seq: 0, pend: [], out: [], end: 0, page: 0, touch: false, back: 0 };
window.__G = G; const SET = { easy: false, snd: true }; try { Object.assign(SET, JSON.parse(localStorage.getItem('xmas26set'))); } catch { }
const keep = () => { try { localStorage.setItem('xmas26set', JSON.stringify(SET)); } catch { } }, snd = () => { SET.snd = toggleSound(); keep(); }, MODE = z => z ? 'EASY' : 'NORMAL';
const easy = () => { SET.easy = !SET.easy; keep(); if (G.sim && !G.room) G.sim.ez = +SET.easy; }; if (!SET.snd) toggleSound();
 let hits = [], ctx, menuItems = [];
const go = (s, sel = 0) => { G.scr = s; G.sel = sel; G.t = 0; hits = []; }, fail = m => { G.err = m; G.errT = 260; sfx('no'); };

// ---------------- layout: Game Boy on phones, big screen on desktop ----------------
function layout() {
  const W = innerWidth, H = innerHeight, fine = matchMedia('(hover:hover) and (pointer:fine)').matches, mode = Q.get('pad') ? 'port' : fine && W >= 640 ? 'desk' : W > H * 1.15 ? 'land' : 'port'; document.body.className = mode; G.touch = mode !== 'desk';
  let w = mode === 'port' ? Math.min(W - 26, (H * .52 - 46) * 8 / 7) : mode === 'land' ? Math.min((H - 22) * 8 / 7, W - 340) : Math.min(W - 60, (H - 118) * 8 / 7); const d = devicePixelRatio || 1, i = Math.floor(w * d / 256) * 256 / d; if (mode === 'desk' || i > w * .94) w = Math.max(i, 256 / d);
  document.documentElement.style.setProperty('--cw', w + 'px'); document.documentElement.style.setProperty('--ch', w * .875 + 'px'); measure(); requestAnimationFrame(measure);
}

// ---------------- network ----------------
let tries = 0; const save = o => { try { o ? sessionStorage.setItem('xmas26', JSON.stringify(o)) : sessionStorage.removeItem('xmas26'); } catch { } }, saved = () => { try { return JSON.parse(sessionStorage.getItem('xmas26')); } catch { return null; } };
const net = new Net(m => {
  if (m.t === 'room') { const was = G.room?.st; if (G.back) { G.pend = []; G.out = []; } G.room = m; if (G.ss && !was) net.send({ t: 'ss', on: true }); tries = 0; G.back = 0; G.me = m.you; save({ code: m.code, token: m.token }); history.replaceState(null, '', '?room=' + m.code); if (m.st === 'lobby') { if (G.scr !== 'lobby') { go('lobby'); music('deck'); } G.sim = null; } else if (was !== 'play' || G.scr !== 'play' && G.scr !== 'end') { startView(m.you); G.ss = false; G.sim = null; G.seq = 0; G.pend = []; G.out = []; go('play'); G.paused = false; } V.me = m.you; }
  else if (m.t === 's') snapshot(m); else if (m.t === 'list') { G.rooms = m.r; } else if (m.t === 'err') { fail(m.m); if (m.x) { save(null); G.room = null; history.replaceState(null, '', location.pathname); go('online'); } }
  else if (m.t === 'closed') { if (G.room && tries < 8) { G.back = 1; tries++; setTimeout(() => { if (G.room) net.connect({ t: 'join', code: G.room.code, token: saved()?.token }); }, 500 + tries * 500); } else if (G.room) { quit(); fail('LOST CONNECTION'); } else if (['online', 'code'].includes(G.scr)) fail("CAN'T REACH THE NORTH POLE. TRY AGAIN."); }
});
function snapshot(m) {
  if (G.scr !== 'play' || !G.room) return; const base = m.g, old = G.sim; events(base); G.pend = G.pend.filter(q => q[0] > m.a); if (G.pend.length > 90) G.pend.splice(0, G.pend.length - 12);
  if (base.mode === 'play') for (const [, b] of G.pend) { const inp = base.pl.map(p => p.b); inp[G.me] = b; step(base, inp); } if (old) smooth(old, base); G.sim = base;
}
const online = first => { G.err = ''; if (net.open) net.send(first); else net.connect(first); };
async function invite() { if (navigator.userActivation && !navigator.userActivation.isActive) { G.wantInvite = 1; return; } G.wantInvite = 0; if (!G.room) return; const url = location.origin + '/?room=' + G.room.code; try { if (G.touch && navigator.share) { await navigator.share({ title: 'Sleigh the Year 2026', text: `Help us fight Doom Claus! Room ${G.room.code}`, url }); return; } } catch (e) { if (e.name === 'AbortError') return; } try { await navigator.clipboard.writeText(url); G.toast = 'INVITE LINK COPIED!'; G.toastT = 140; sfx('coin'); } catch { G.toast = location.host + '/?room=' + G.room.code; G.toastT = 400; } }

// ---------------- starting and leaving ----------------
function startView(me) { G.toastT = 0; resetView(me); V.showMe = true; clearKeys(); wake(); }
function solo(c) { G.room = null; G.me = c; startView(c); G.sim = newGame(Date.now() & 0xffffff, [0, 1, 2].map(i => +(i === c)), SET.easy); if (G.ss) setSS(G.sim, G.sim.pl[c], true); G.ss = false; G.paused = false; go('play'); }
function quit() { if (G.room) net.send({ t: 'leave' }); net.close(); G.room = null; G.sim = null; G.paused = false; save(null); history.replaceState(null, '', location.pathname); V.off.clear(); go('title'); music('deck'); }
let wl; async function wake() { try { wl = await navigator.wakeLock?.request('screen'); } catch { } }

// ---------------- menus ----------------
const TITLE = () => [...(G.link ? [['JOIN ROOM ' + G.link, () => { online({ t: 'join', code: G.link, token: saved()?.code === G.link ? saved().token : undefined }); G.link = null; go('online'); }]] : []), ['1 PLAYER', () => go('select', 0)], ['PLAY ONLINE', () => { go('online'); G.rooms = []; online({ t: 'list' }); }], ['HOW TO PLAY', () => { go('how'); G.page = 0; }], ['SETTINGS', () => go('settings')]];
const SETUP = () => [['DIFFICULTY: ' + MODE(SET.easy), easy], ['SOUND: ' + (soundOn() ? 'ON' : 'OFF'), snd], ['BACK', () => go('title')]];
const ONLINE = () => [['CREATE A ROOM', () => online({ t: 'create', easy: SET.easy })], ['ENTER A ROOM CODE', () => { G.code = ''; go('code'); }], ...G.rooms.slice(0, 5).map(r => [`JOIN ${r.c}  ${r.n}/3 ${r.p ? 'PLAYING' : 'WAITING'}`, () => online({ t: 'join', code: r.c })])];
const PAUSE = () => [['KEEP PLAYING', () => { G.paused = false; }], ...(G.room ? [['INVITE FRIENDS', invite]] : [['DIFFICULTY: ' + MODE(SET.easy), easy]]), ['SOUND: ' + (soundOn() ? 'ON' : 'OFF'), snd], ['HOW TO PLAY', () => { G.how = true; G.page = 0; }], [G.room ? 'LEAVE ROOM' : 'QUIT TO TITLE', quit]];
const KON = [4, 4, 8, 8, 1, 2, 1, 2, 32, 16];
function menuKonami(e) { let hit = false; for (const k of [4, 8, 1, 2, 32, 16]) if (e & k) { if (KON[G.kb] === k) G.kb++; else G.kb = k === 4 ? (G.kb === 2 ? 2 : 1) : 0; if (G.kb === 10) { G.kb = 0; hit = true; G.ss = !G.ss; sfx(G.ss ? 'ss' : 'no'); G.flash = 24; G.toast = G.ss ? 'SUPER SAIYAN MODE!' : 'BACK TO NORMAL'; G.toastT = 150; if (G.room) net.send({ t: 'ss', on: G.ss }); } } return hit; }
function list(e) { const n = menuItems.length; if (!n) return; G.sel = (G.sel + n) % n; if (e & K.D) { G.sel = (G.sel + 1) % n; sfx('move'); } if (e & K.U) { G.sel = (G.sel + n - 1) % n; sfx('move'); } if (e & (K.A | K.ST)) { sfx('sel'); menuItems[G.sel][1](); } }
function menuTick(e) {
  if (menuKonami(e)) return; if (e & K.SE && G.scr !== 'lobby') { snd(); G.toast = soundOn() ? 'SOUND ON' : 'SOUND OFF'; G.toastT = 80; return; } const back = e & K.J && G.kb !== 9;
  switch (G.scr) {
    case 'title': menuItems = TITLE(); list(e); break;
    case 'online': menuItems = ONLINE(); if (back) { net.close(); go('title'); return; } if (G.t % 180 === 0 && net.open) net.send({ t: 'list' }); list(e); break;
    case 'settings': menuItems = SETUP(); if (back) { go('title'); return; } if (e & (K.L | K.R) && G.sel < 2) { sfx('sel'); menuItems[G.sel][1](); } else list(e); break;
    case 'how': if (back) go('title'); else if (e & (K.A | K.ST | K.R)) { sfx('sel'); if (++G.page > 3) go('title'); } else if (e & K.L && G.page) G.page--; break;
    case 'select': if (back) go('title', 0); if (e & K.R) { G.sel = (G.sel + 1) % 3; sfx('move'); } if (e & K.L) { G.sel = (G.sel + 2) % 3; sfx('move'); } if (e & (K.A | K.ST)) { sfx('sel'); solo(G.sel); } break;
    case 'code': { if (back) { if (G.code) G.code = G.code.slice(0, -1); else go('online'); } if (e & K.R) G.sel = G.sel % 5 === 4 ? G.sel - 4 : G.sel + 1; if (e & K.L) G.sel = G.sel % 5 ? G.sel - 1 : G.sel + 4; if (e & K.D) G.sel = (G.sel + 5) % 20; if (e & K.U) G.sel = (G.sel + 15) % 20; if (e & 15) sfx('move'); if (e & K.A) addLetter(CONS[G.sel]); break; }
    case 'lobby': { const r = G.room; if (!r) break; if (back) return quit(); const d = e & K.R ? 1 : e & K.L ? 2 : 0; if (d) pick([1, 2].map(i => (r.you + d * i) % 3).find(c => !r.pl[c])); if (e & (K.U | K.D)) hostEasy(); if (e & (K.S | K.SE)) invite(); if (e & (K.A | K.ST)) startRoom(); break; }
    case 'end': if (e & (K.A | K.ST) && G.t > 240) { if (G.room) { if (G.room.host) net.send({ t: 'again' }); else { G.toast = 'WAITING FOR THE HOST'; G.toastT = 90; } } else quit(); } break;
  }
}
const pick = c => { if (c === undefined) return sfx('no'); sfx('move'); net.send({ t: 'pick', c }); }, hostEasy = () => { if (!G.room.host) return sfx('no'); sfx('move'); net.send({ t: 'easy', on: !G.room.ez }); }, startRoom = () => { if (G.room.host) { sfx('sel'); net.send({ t: 'start' }); } else sfx('no'); };
function addLetter(l) { if (G.code.length < 4) { G.code += l; sfx('move'); } if (G.code.length === 4) { sfx('sel'); online({ t: 'join', code: G.code }); G.code = ''; } }
hooks.type = e => { if (G.scr !== 'code') return false; const l = e.key.toUpperCase(); if (e.key === 'Backspace') { G.code = G.code.slice(0, -1); return true; } if (l.length === 1 && CONS.includes(l)) { addLetter(l); return true; } return /^[A-Z]$/.test(l); };
hooks.kb9 = () => (G.scr === 'play' && !G.paused ? G.sim?.pl[G.me]?.kb : G.kb) === 9;

// ---------------- one tick ----------------
let prev = 0;
function tick() {
  G.t++; if (G.errT) G.errT--; if (G.toastT) G.toastT--; if (G.flash) G.flash--; const b = bits(), e = b & ~prev; prev = b; if (G.scr === 'load') return; if (G.scr !== 'play') { if (G.lit) { G.lit = false; $('bS').classList.remove('full'); } menuTick(e); return; }
  let inp = b & 127;
  if (G.paused) { inp = 0; if (G.how) { if (e & (K.A | K.ST | K.R | K.J)) { if (e & K.J || ++G.page > 3) G.how = false; } } else if (e & K.J) G.paused = false; else { menuItems = PAUSE(); list(e); } if (!G.sim) return; if (!G.room) return; }
  else if (e & K.ST) { G.paused = true; G.sel = 0; G.how = false; sfx('sel'); if (!G.room) return; inp = 0; } else if (e & K.SE) { snd(); G.toast = soundOn() ? 'SOUND ON' : 'SOUND OFF'; G.toastT = 80; }
  if (!G.sim) return; const s = G.sim;
  if (G.room) { if (G.back) return; G.seq++; G.pend.push([G.seq, inp]); G.out.push(inp); if (G.out.length >= 3) { net.send({ t: 'i', s: G.seq - G.out.length + 1, b: G.out }); G.out = []; } const all = s.pl.map(p => p.b); all[G.me] = inp; if (G.pend.length < 60) step(s, all); } else { const all = [0, 0, 0]; all[G.me] = inp; step(s, all); }
  events(s); viewTick(s); { const f = s.pl[G.me].mp >= 100; if (f !== !!G.lit) { G.lit = f; $('bS').classList.toggle('full', f); } } if (s.mode === 'won' && s.wt > 290) { G.stats = s.pl.map(p => [p.ko, p.sc, p.ss]); G.time = s.t - s.wt; go('end'); music('wish'); sfx('win'); clearKeys(); }
}

// ---------------- drawing the menus ----------------
const hit = (x, y, w, h, fn) => hits.push({ x, y, w, h, fn });
function menu(items, y, w = 150, rh = 17) { const h = items.length * rh + 6, x = 128 - w / 2; box(x, y, w, h, 'rgba(18,14,44,.94)', '#ffe27a'); items.forEach(([t, fn], i) => { const Y = y + 3 + i * rh, on = i === G.sel; if (on) { ctx.fillStyle = '#c22a44'; ctx.fillRect(x + 3, Y, w - 6, rh); } text(t, 128, Y + (rh - 7) / 2, on ? '#fff' : '#d9d4ff', { c: 1 }); if (on) { const o = G.t % 30 < 15 ? 0 : 1; text('>', x + 7 + o, Y + (rh - 7) / 2, '#ffe27a'); text('<', x + w - 12 - o, Y + (rh - 7) / 2, '#ffe27a'); } hit(x, Y, w, rh, () => { G.sel = i; sfx('sel'); fn(); }); }); }
function flakes(n = 70) { for (let i = 0; i < n; i++) { const v = .3 + (i % 5) * .14; ctx.fillStyle = i % 5 > 2 ? '#fff' : 'rgba(255,255,255,.6)'; ctx.fillRect(Math.round((i * 71.3 + G.t * v * .5) % 260) - 2, Math.round((i * 37.7 + G.t * v) % 230) - 4, i % 5 > 3 ? 2 : 1, i % 5 > 3 ? 2 : 1); } }
function logo(y) {
  for (const [t, s, Y, a, b] of [['SLEIGH', 4, y, '#fff', '#ff6b78'], ['THE YEAR', 3, y + 33, '#fff', '#6fe08a']]) { const w = tw(t, s); text(t, 128, Y + 2, '#06060e', { s, c: 1, o: '#06060e', ow: 3 }); text(t, 128, Y, '#8c1230', { s, c: 1, o: '#5a0a22', ow: 2 }); const c = logo[t] || (logo[t] = canvas(w, 8 * s)), g = c.getContext('2d'); if (!c.done) { c.done = 1; text(t, 0, 0, '#fff', { s, g }); g.globalCompositeOperation = 'source-in'; const q = g.createLinearGradient(0, 0, 0, 7 * s); q.addColorStop(0, a); q.addColorStop(.45, a); q.addColorStop(.46, b); q.addColorStop(1, t === 'SLEIGH' ? '#d11d3c' : '#1d8a4c'); g.fillStyle = q; g.fillRect(0, 0, w, 8 * s); } ctx.drawImage(c, Math.round(128 - w / 2), Y); }
  box(98, y + 59, 60, 11, '#ffe27a', '#ffe27a'); text('2026', 128, y + 61, '#8c1230', { c: 1 });
}
const hero = (c, x, y, a, f = 1) => { shadow(x, y, c === 2 ? 20 : 11); spr(CH[c] + (G.ss ? 'S' : '') + '.' + a, x, y, f); };
const idle = (c = 0) => 'idle.' + (Math.floor((G.t + c * 9) / 14) % 4);
function back(dim = .0) { scene('dec', 120 + Math.sin(G.t * .004) * 90); if (dim) { ctx.fillStyle = `rgba(12,9,34,${dim})`; ctx.fillRect(0, 0, VW, VH); } }
const DESC = [['MARATHON MAN', 'SPECIAL: BORES FOES TO SLEEP WITH MARATHON STORIES'], ['ROLLER SKATING NURSE', 'SPECIAL: NURSE MODE HEALS THE TEAM, ZAPS FOES'], ['FASTEST GREYHOUND', 'SPECIAL: ZOOMIES! AND SHE LOVES GREENIES']], NM = ['RHETT', 'MARY', 'CHELINA'];
function panels(y, sel, tag) { for (let c = 0; c < 3; c++) { const x = 6 + c * 83, on = c === sel; box(x, y, 78, 92, on ? '#3b2a6e' : '#1b1740', on ? (G.t % 20 < 10 ? '#ffe27a' : '#fff') : '#5b56a0'); ctx.fillStyle = on ? '#5a45a0' : '#262154'; ctx.fillRect(x + 4, y + 62, 70, 12); hero(c, x + (c === 2 ? 35 : 38), y + 72, on ? (c === 2 ? 'win.' : 'win.') + (Math.floor(G.t / 18) % 2) : idle(c)); text(NM[c], x + 39, y + 79, on ? '#ffe27a' : '#cfcaff', { c: 1 }); const t = tag?.(c); if (t) { box(x + 20, y + 3, 38, 11, t[1], '#fff'); text(t[0], x + 39, y + 5, '#fff', { c: 1 }); } } }
function drawHow() {
  back(.72); const P = G.page, T = G.touch; text(['HOW TO PLAY', 'POWER-UPS', 'POWER-UPS', 'THE STORY'][P], 128, 12, '#ffe27a', { s: 2, c: 1, o: '#5a0a22' });
  if (P === 0) [[T ? 'D-PAD' : 'ARROWS', 'WALK AROUND'], [T ? 'A' : 'Z OR J', 'ATTACK. KEEP HITTING FOR COMBOS'], [T ? 'B' : 'X OR SPACE', 'JUMP. JUMP + ATTACK = AIR KICK'], [T ? 'STAR' : 'C OR L', 'SPECIAL, WHEN YOUR BLUE BAR IS FULL'], [T ? 'START' : 'ENTER', 'PAUSE'], [T ? 'SELECT' : 'M', 'SOUND ON / OFF'], ['!', 'A FOE IS ABOUT TO HIT. MOVE!']].forEach(([a, b], i) => { const y = 36 + i * 24; box(10, y, 64, 14, '#c22a44', '#fff'); text(a, 42, y + 4, '#fff', { c: 1 }); wrap(b, 160).forEach((l, j, L) => text(l, 84, y + (L.length > 1 ? j * 9 - 1 : 4), '#fff')); });
  if (P === 1 || P === 2) [['pizza', 'DEEP DISH: BIG HEAL'], ['cocoa', 'COCOA: HEAL'], ['greenie', 'GREENIE: CHELINA GOES WILD'], ['drpepper', 'DR PEPPER: FILLS SPECIAL'], ['skates', 'SKATES: ROLLER DERBY SPEED'], ['medal', 'MARATHON MEDAL: INVINCIBLE'], ['printer', '3D PRINTER: PRINTS BOATS AT FOES'], ['lock', 'ESCAPE ROOM: LOCKS FOES UP'], ['gaunt', 'GAUNTLET: BIG DAMAGE'], ['bomb', 'JINGLE BOMB: KABOOM']].slice(P * 5 - 5, P * 5).forEach(([k, d], i) => { const y = 38 + i * 33; box(14, y, 30, 27, '#262154', '#5b56a0'); spr(`item.${k}.0`, 29, y + 23, 1); text(d, 54, y + 10, '#fff'); });
  if (P === 3) wrap('DOOM CLAUS, THE EVIL ROBOT SANTA, STOLE ALL OF OUR 2026 MEMORIES! BATTLE THROUGH THE WHOLE YEAR, MONTH BY MONTH, AND WIN THEM BACK. IF YOU GET KNOCKED OUT YOU ARE OUT FOR A WHILE, BUT YOU ALWAYS GET BACK UP. FRIENDS CAN JOIN ONLINE. EMPTY SPOTS ARE PLAYED BY THE COMPUTER.', 220).forEach((l, i) => text(l, 128, 44 + i * 13, '#fff', { c: 1 }));
  text(`${P + 1}/4   ${T ? 'A' : 'ENTER'}: NEXT`, 128, 210, '#ffe27a', { c: 1 }); hit(0, 0, VW, VH, () => { sfx('sel'); if (++G.page > 3) { if (G.scr === 'how') go('title'); else G.how = false; } });
}
// ---- the album at the end: the drawn postcards with everybody in them ----
const WHO = [{}, { a: [['mom', 'sis2', 'mb2w', 'capguy'], ['bro', 'sis', 'mb2']], k: ['girl', 'boy', 'teen'] }, { a: [['stevee', 'piper']] }, {}, {}, { a: [['mom2', 'dad', 'blonde2', 'sis2', 'capguy'], ['bride', 'groom']] }, { a: [['matt', 'shelise']], k: ['kida', 'kidb'] }, { a: [['pirate']] }, { a: [['stevee', 'piper']] }, { a: [['steverun', 'mmom', 'mdad']] }, { a: [['joe', 'dal']] },
  { a: [['mbro', 'mbrow', 'msis', 'msish'], ['mdad2', 'mmom2', 'mom2', 'dad', 'blonde'], ['sisb', 'stache', 'apron', 'capguy', 'bro2', 'navy']], k: ['girl', 'boy', 'teen'] }], CAMX = [60, 170, 80, 110, 90, 90, 100, 90, 110, 500, 60, 150], cards = [];
function postcard(m) {
  if (cards[m]) return cards[m]; const c = canvas(VW, VH), g = c.getContext('2d'); g.imageSmoothingEnabled = false; const n = m === 5 ? 'wedding' : MSCENE[m]; scene(n, CAMX[m], 0, VW, g); const { a: rows = [], k: kids = [] } = WHO[m], W = [];      // adults in rows, kids between the heroes
  const holds = k => /^(bro|stache|capguy|mb2)$/.test(k);      // carrying a toddler: drawn in front of the neighbours
  rows.forEach((r, j) => r.map((k, i) => [k, i]).sort((a, b) => holds(a[0]) - holds(b[0])).forEach(([k, i]) => W.push([k, 128 + (i - (r.length - 1) / 2) * (r.length > 5 ? 31 : 34), 166 - (rows.length - 1 - j) * 20]))); kids.forEach((k, i) => W.push([k, [106, 156, 212][i], 188]));
  const sh = (x, y, r) => { g.fillStyle = 'rgba(10,8,30,.28)'; g.fillRect(x - r, y - 1, r * 2, 3); }; W.forEach(([k, x, y]) => { sh(x, y, 10); spr(k + '.cheer.0', x, y, x > 128 ? -1 : 1, '', 1, g); if (m === 1) ears(k + '.cheer.0', x, y, x > 128 ? -1 : 1, 1, g); }); [[0, 84], [1, 128], [2, 182]].forEach(([q, x]) => { sh(x, 200, q === 2 ? 20 : 11); const k = CH[q] + (G.ss && q === G.me ? 'S' : '') + '.win.' + (m % 2); spr(k, x, 200, q === 2 ? -1 : 1, '', 1, g); if (m === 1) ears(k, x, 200, q === 2 ? -1 : 1, 1, g); }); return cards[m] = c;
}
function drawEnd() {
  back(.45); flakes(); const t = G.t;
  if (t < 330) { text('DOOM CLAUS', 128, 14, '#fff', { s: 3, c: 1, o: '#8c1230', ow: 2 }); text('DEFEATED!', 128, 42, '#ffe27a', { s: 3, c: 1, o: '#8c1230', ow: 2 }); G.stats.forEach(([ko, sc], c) => { const x = 6 + c * 83; box(x, 76, 78, 100, '#1b1740', c === G.me ? '#ffe27a' : '#5b56a0'); hero(c, x + (c === 2 ? 35 : 38), 140, 'win.' + (Math.floor(t / 18) % 2)); text(NM[c], x + 39, 146, '#ffe27a', { c: 1 }); const k = Math.min(1, t / 90); text(Math.round(ko * k) + ' KOS', x + 39, 156, '#fff', { c: 1 }); text(Math.round(sc * k), x + 39, 166, '#8fd0ff', { c: 1 }); }); const s = Math.round(G.time / 60); text(`TIME ${s / 60 | 0}:${String(s % 60).padStart(2, '0')}   ALL 12 MEMORIES SAVED!`, 128, 192, '#fff', { c: 1, o: '#1a1330' }); }
  else {
    const T = t - 330, D = 170, i = Math.floor(T / D), u = T % D, card = j => { const m = j % 12, c = postcard(m); return [m, c]; }, put = (j, dx, rot) => { const [m, c] = card(j); ctx.save(); ctx.translate(128 + dx, 118); ctx.rotate(rot); ctx.fillStyle = 'rgba(6,4,20,.5)'; ctx.fillRect(-98, -87, 202, 180); ctx.fillStyle = '#fff'; ctx.fillRect(-101, -90, 202, 180); ctx.drawImage(c, 32, 44, 192, 160, -96, -85, 192, 160); text(`${MONTHS[m]}: ${MSUB[m]}`.length > 32 ? MSUB[m] : `${MONTHS[m]}: ${MSUB[m]}`, 0, 79, '#8c1230', { c: 1 }); ctx.restore(); };
    if (i > 0) put(i - 1, 0, 0); const k = Math.min(1, u / 22); put(i, (1 - k) ** 2 * 260, 0); text('MERRY CHRISTMAS!', 128, 5, G.t % 60 < 30 ? '#fff' : '#ffe27a', { s: 2, c: 1, o: '#8c1230', ow: 2 }); text('LOVE, RHETT, MARY + CHELINA', 128, 213, '#fff', { c: 1, o: '#1d6b45', ow: 2 });
  }
  hit(0, 0, VW, VH, () => { if (G.t > 240) menuTick(K.A); });
}
function drawScreen() {
  hits = [];
  switch (G.scr) {
    case 'load': ctx.fillStyle = '#0b0a18'; ctx.fillRect(0, 0, VW, VH); ctx.fillStyle = '#fff'; ctx.fillRect(48, 108, 160, 10); ctx.fillStyle = '#c22a44'; ctx.fillRect(50, 110, 156 * G.prog, 6); if (G.err) { ctx.fillStyle = '#fff'; ctx.font = '10px monospace'; ctx.fillText('Could not load. Please refresh.', 40, 140); } break;
    case 'title': { back(); menuItems = TITLE(); const my = 213 - menuItems.length * 13; spr('boss.idle.' + Math.floor(G.t / 14) % 4, 217, my - 5, -1); ctx.fillStyle = 'rgba(12,9,34,.28)'; ctx.fillRect(0, 0, VW, VH); hero(0, 40, my - 9, idle(0)); hero(1, 78, my - 6, idle(1)); hero(2, 128, my - 4, idle(2)); flakes(); logo(6); menu(menuItems, my, 150, 13); break; }
    case 'settings': back(.6); text('SETTINGS', 128, 14, '#fff', { s: 2, c: 1, o: '#8c1230', ow: 2 }); menuItems = SETUP(); menu(menuItems, 50, 176, 21); wrap(SET.easy ? 'EASY: A RELAXED TRIP THROUGH THE YEAR.' : 'NORMAL: TOUGH! GET KNOCKED OUT AND YOU SIT OUT A WHILE. UNLIMITED LIVES.', 200).forEach((l, i) => text(l, 128, 134 + i * 11, '#ffe27a', { c: 1 })); wrap("ONLINE ROOMS USE THE HOST'S DIFFICULTY.", 200).forEach((l, i) => text(l, 128, 166 + i * 11, '#cfcaff', { c: 1 })); text(G.touch ? 'A: CHANGE   B: BACK' : 'Z: CHANGE   X: BACK', 128, 208, '#ffe27a', { c: 1 }); break;
    case 'select': back(.55); text('CHOOSE YOUR HERO', 128, 14, '#fff', { s: 2, c: 1, o: '#8c1230', ow: 2 }); panels(40, G.sel); for (let c = 0; c < 3; c++) hit(6 + c * 83, 40, 78, 92, () => { if (G.sel === c) { sfx('sel'); solo(c); } else { G.sel = c; sfx('move'); } }); box(6, 142, 244, 40, '#1b1740', '#5b56a0'); text(DESC[G.sel][0], 128, 147, '#ffe27a', { c: 1 }); wrap(DESC[G.sel][1], 230).forEach((l, i) => text(l, 128, 159 + i * 10, '#fff', { c: 1 })); text('THE OTHER TWO FIGHT BESIDE YOU', 128, 187, '#cfcaff', { c: 1 }); text(MODE(SET.easy) + ' MODE. CHANGE IT IN SETTINGS.', 128, 197, '#cfcaff', { c: 1 }); text(G.touch ? 'A: START   B: BACK' : 'Z: START   X: BACK', 128, 210, '#ffe27a', { c: 1 }); break;
    case 'online': back(.6); text('PLAY ONLINE', 128, 14, '#fff', { s: 2, c: 1, o: '#8c1230', ow: 2 }); text('UP TO 3 PLAYERS. EVERYONE PICKS', 128, 38, '#fff', { c: 1 }); text('A DIFFERENT HERO.', 128, 48, '#fff', { c: 1 }); menuItems = ONLINE(); menu(menuItems, 66, 190, 18); text(!net.open ? 'CONNECTING...' : G.rooms.length ? '' : 'NO OPEN ROOMS YET. MAKE ONE!', 128, 192, '#cfcaff', { c: 1 }); text(G.touch ? 'B: BACK' : 'X: BACK', 128, 208, '#ffe27a', { c: 1 }); break;
    case 'code': back(.7); text('ROOM CODE', 128, 12, '#fff', { s: 2, c: 1, o: '#8c1230', ow: 2 }); for (let i = 0; i < 4; i++) { box(62 + i * 34, 36, 28, 28, '#1b1740', i === G.code.length ? '#ffe27a' : '#5b56a0'); if (G.code[i]) text(G.code[i], 76 + i * 34, 40, '#fff', { s: 3, c: 1 }); } [...CONS].forEach((l, i) => { const x = 38 + (i % 5) * 38, y = 76 + (i / 5 | 0) * 30, on = i === G.sel; box(x, y, 30, 23, on ? '#c22a44' : '#262154', on ? '#ffe27a' : '#5b56a0'); text(l, x + 15, y + 5, '#fff', { s: 2, c: 1 }); hit(x - 4, y - 3, 38, 30, () => { G.sel = i; addLetter(l); }); }); text(G.touch ? 'A: PICK   B: ERASE / BACK' : 'TYPE THE CODE.  X: BACK', 128, 208, '#ffe27a', { c: 1 }); break;
    case 'lobby': { const r = G.room; if (!r) break; back(.6); text('ROOM', 60, 12, '#cfcaff'); text(r.code, 128, 8, '#ffe27a', { s: 3, c: 1, o: '#5a0a22', ow: 2 }); panels(38, r.you, c => r.pl[c] ? c === r.you ? ['YOU', '#1d8a4c'] : ['P' + r.pl[c], '#c22a44'] : null); for (let c = 0; c < 3; c++) hit(6 + c * 83, 38, 78, 92, () => { if (c !== r.you && !r.pl[c]) pick(c); }); const n = r.pl.filter(Boolean).length; text(n < 3 ? `${n} OF 3 HERE. EMPTY HEROES ARE CPU.` : 'FULL HOUSE!', 128, 138, '#fff', { c: 1 }); menuItems = [['INVITE FRIENDS', invite], ['DIFFICULTY: ' + MODE(r.ez), hostEasy], [r.host ? 'START THE GAME' : 'WAITING FOR THE HOST', startRoom]]; G.sel = 2; menu(menuItems, 147, 170, 17); text(G.touch ? 'D-PAD: SWAP   STAR: INVITE   B: LEAVE' : 'ARROWS: SWAP   C: INVITE   X: LEAVE', 128, r.host ? 206 : 210, '#ffe27a', { c: 1 }); if (r.host) text('UP / DOWN: DIFFICULTY', 128, 215, '#ffe27a', { c: 1 }); break; }
    case 'how': drawHow(); break; case 'end': drawEnd(); break;
    case 'play': if (!G.sim) { back(.7); text('CONNECTING...', 128, 104, '#fff', { c: 1 }); break; } draw(G.sim, { num: G.room?.pl }); if (G.back) { box(58, 100, 140, 18, '#8c1230', '#fff'); text('RECONNECTING...', 128, 105, '#fff', { c: 1 }); } if (G.paused) { if (G.how) drawHow(); else { ctx.fillStyle = 'rgba(12,9,34,.6)'; ctx.fillRect(0, 28, VW, VH); text(G.room ? 'MENU' : 'PAUSED', 128, 48, '#fff', { s: 3, c: 1, o: '#8c1230', ow: 2 }); menuItems = PAUSE(); menu(menuItems, 82, 160, 19); if (G.room) text(`ROOM ${G.room.code}, ${MODE(G.sim.ez)}. THE GAME KEEPS GOING!`, 128, 200, '#ffe27a', { c: 1 }); } } break;
  }
  if (G.flash) { ctx.globalAlpha = Math.min(.8, G.flash / 14); ctx.fillStyle = '#fff3b0'; ctx.fillRect(0, 0, VW, VH); ctx.globalAlpha = 1; }
  if (G.toastT) { const w = tw(G.toast) + 14; box(128 - w / 2, 100, w, 16, '#1d6b45', '#ffe27a'); text(G.toast, 128, 105, '#fff', { c: 1 }); } if (G.errT) { const L = wrap(G.err, 200); box(20, 92, 216, L.length * 11 + 12, '#8c1230', '#fff'); L.forEach((l, i) => text(l, 128, 99 + i * 11, '#fff', { c: 1 })); }
}

// ---------------- go ----------------
let last = 0, acc = 0;
function frame(t) { requestAnimationFrame(frame); const dt = Math.min(100, t - last || 0); last = t; acc += dt; let n = 0; while (acc >= 16.6 && n++ < 6) { acc -= 1000 / 60; tick(); } if (acc > 50) acc = 0; if (ctx) drawScreen(); }
async function main() {
  layout(); addEventListener('resize', layout); addEventListener('orientationchange', () => setTimeout(layout, 250)); initPad(); hooks.first = () => { initAudio(); if (G.wantInvite) invite(); };      // sharing has to wait until the finger lifts
  const c = cv.getContext('2d', { alpha: false }); ctx = c; c.imageSmoothingEnabled = false; requestAnimationFrame(frame);
  let down = null; cv.addEventListener('pointerdown', e => { hooks.first(); down = [e.clientX, e.clientY]; }); cv.addEventListener('pointerup', e => { if (!down) return; const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * VW, y = (e.clientY - r.top) / r.height * VH; down = null; if (G.scr === 'play' && !G.paused) return; const h = [...hits].reverse().find(q => x >= q.x && x <= q.x + q.w && y >= q.y && y <= q.y + q.h); if (h) h.fn(); });
  document.addEventListener('visibilitychange', () => { if (document.hidden) { clearKeys(); if (G.scr === 'play' && !G.room && !G.paused && G.sim?.mode === 'play') { G.paused = true; G.sel = 0; G.how = false; } } else if (G.scr === 'play') wake(); else if (!G.room) fetch('/healthz', { cache: 'no-store' }).then(r => r.json()).then(h => { if (h.b && h.b !== document.querySelector('[data-b]').dataset.b && G.scr !== 'play' && !G.room) location.reload(); }).catch(() => { }); });      // back on the menu after an update: pick it up
  try { await gfx.load(cv, p => { G.prog = p; }); } catch (e) { console.error(e); G.err = 'load'; return; }
  const code = (Q.get('room') || '').toUpperCase(); if (/^[A-Z]{4}$/.test(code)) G.link = code; music('deck'); go('title');
}
main();
