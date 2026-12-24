// Deterministic beat-'em-up simulation. State is plain JSON, so the server can send it and the browser can predict from it.
import { ZONES, ITEMS, SCENES, LEN, FLYBY, sceneAt } from './level.js';
export const VW = 256, Y0 = 152, Y1 = 212;
export const B = { L: 1, R: 2, U: 4, D: 8, A: 16, J: 32, S: 64 };
export const CH = ['rhett', 'mary', 'chelina'];
export const HERO = [
  { sp: 1.35, dmg: 10, r: 30, combo: ['p1', 'p2', 'p1', 'up'], jz: 3.7 },
  { sp: 1.45, dmg: 9, r: 32, combo: ['p1', 'p2', 'kick', 'kick'], jz: 3.8 },
  { sp: 1.95, dmg: 8, r: 40, combo: ['p1', 'p2', 'p1', 'up'], jz: 3.9 },
];
const ATK = { p1: [15, 3, 8, 1, 1.2], p2: [16, 3, 8, 1, 1.6], up: [26, 6, 13, 2, 3.4], kick: [25, 5, 12, 2, 3.2] };   // length, active from/to, power, knock
export const FOE = {
  elf: { b: 'throw', hp: 22, sp: .75, d: 5, r: 24, shot: 'snow' }, crown: { b: 'melee', hp: 28, sp: .6, d: 6, r: 34 }, peanut: { b: 'melee', hp: 24, sp: .85, d: 5, r: 26 },
  gull: { b: 'fly', hp: 15, sp: 1.1, d: 5 }, boxbot: { b: 'melee', hp: 36, sp: .5, d: 6, r: 28 }, ninja: { b: 'melee', hp: 26, sp: 1.05, d: 6, r: 38 }, pizza: { b: 'melee', hp: 26, sp: .8, d: 5, r: 26 },
  statue: { b: 'melee', hp: 62, sp: .42, d: 9, r: 40, big: 1 }, raccoon: { b: 'charge', hp: 22, sp: 1, d: 6 }, mosq: { b: 'fly', hp: 13, sp: 1.3, d: 4 }, cone: { b: 'melee', hp: 26, sp: .7, d: 5, r: 26 },
  cake: { b: 'melee', hp: 74, sp: .36, d: 8, r: 34, big: 1 }, caps: { b: 'melee', hp: 26, sp: .85, d: 5, r: 26 }, rex: { b: 'melee', hp: 88, sp: .55, d: 10, r: 42, big: 1 }, plane: { b: 'fly', hp: 20, sp: 1.45, d: 6 },
  knight: { b: 'melee', hp: 72, sp: .46, d: 9, r: 42, big: 1 }, chef: { b: 'throw', hp: 32, sp: .6, d: 6, r: 32, shot: 'plate' }, ghost: { b: 'melee', hp: 26, sp: .8, d: 5, r: 30 }, goose: { b: 'charge', hp: 28, sp: 1.1, d: 7 },
  barrel: { b: 'charge', hp: 40, sp: .8, d: 8 }, popcorn: { b: 'throw', hp: 28, sp: .6, d: 4, r: 28, shot: 'kernel' }, turkey: { b: 'charge', hp: 30, sp: 1, d: 6 }, ginger: { b: 'melee', hp: 30, sp: .9, d: 5, r: 26 },
  nutc: { b: 'melee', hp: 46, sp: .62, d: 7, r: 44 }, boss: { b: 'boss', hp: 1500, sp: .55, d: 11, r: 52, big: 1 },
};
// the two difficulty settings: s.ez picks NORMAL (0) or EASY (1)
const DIF = [
  { hp: 2, boss: 1.4, dmg: 3.6, wind: .8, cd: .2, bcd: 1.8, gang: 3, ai: .32, drop: .05, rest: 0, sp: 1.35, more: 2, crowd: 3, arm: 0, aim: .85, soft: .5, ko: 720, up: 75 },
  { hp: 1.12, boss: 1, dmg: 1, wind: 1, cd: 1, bcd: 1, gang: 6, ai: .5, drop: .16, rest: 20, sp: 1, more: 0, crowd: 0, arm: 99, aim: 0, soft: .6, ko: 200, up: 60 },
];
// more: extra foes per wave, crowd: extra attackers at once, arm: ticks into a wind-up after which light hits no longer stop it, aim: how often foes pick a real player, ko: ticks spent knocked out
export const KOT = s => DIF[s.ez].ko;
const mercy = s => Math.max(.5, 1 - .16 * s.wp);          // every party wipe on the same wave softens it a little
export const SST = 600;          // Super Saiyan lasts 10 seconds
export const rnd = s => { s.seed = (Math.imul(s.seed, 1664525) + 1013904223) >>> 0; return s.seed / 4294967296; };
const hash = (a, b) => { let h = Math.imul(a ^ 0x9e37, 0x85ebca6b) ^ Math.imul(b + 77, 0xc2b2ae35); h ^= h >>> 13; h = Math.imul(h, 0x27d4eb2f); return ((h ^ h >>> 15) >>> 0) / 4294967296; };
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, sgn = v => v < 0 ? -1 : 1;
function ev(s, k, o, a) { s.ev.push({ t: s.t, k, e: o ? o.id | 0 : 0, x: o ? o.x : 0, y: o ? o.y : 0, z: o ? o.z | 0 : 0, a }); }

export function newGame(seed = 1, humans = [1, 0, 0], easy = false) {
  const s = { t: 0, ez: easy ? 1 : 0, seed: seed >>> 0 || 1, nid: 10, cam: 0, pl: [], en: [], it: [], sh: [], hp: [], ev: [], zi: 0, lk: null, ni: 0, fb: 0, fly: null, sc: -1, mem: 0, mode: 'play', wt: 0, pr: null, wo: 0, wp: 0 };
  for (let c = 0; c < 3; c++) s.pl.push({ id: c + 1, c, h: humans[c] ? 1 : 0, x: 60 - c * 22, y: 176 + (c - 1) * 18, z: 0, vx: 0, vz: 0, f: 1, hp: 100, mp: 30, st: 'idle', s: 0, cb: 0, ct: 0, inv: 0, b: 0, idle: 0, ko: 0, sc: 0, sk: 0, gn: 0, md: 0, ss: 0, kb: 0, hl: [], hs: 0, tx: 0, pa: 1, hn: 0, ht: 0 });
  return s;
}
const live = p => p.st !== 'ko';
const ctrl = p => p.h && p.idle < 720;          // a human who walked away gets an AI stand-in until they touch a button

// ---------------- players ----------------
const KON = [4, 4, 8, 8, 1, 2, 1, 2, 32, 16];
function konami(s, p, edge) {
  for (const k of [4, 8, 1, 2, 32, 16]) if (edge & k) {
    if (KON[p.kb] === k) p.kb++; else p.kb = k === 4 ? (p.kb === 2 ? 2 : 1) : 0;
    if (p.kb === 10) { p.kb = 0; if (!p.ss) setSS(s, p, true); }
  }
}
export function setSS(s, p, on) { p.ss = on ? SST : 0; if (on) { p.hp = 100; p.mp = 100; p.inv = 90; } ev(s, on ? 'ss' : 'ssoff', p); }
function setSt(p, st) { p.st = st; p.s = 0; p.hl = []; }
function stepPlayer(s, p, inp) {
  if (p.h) { p.idle = inp || !s.ez && p.st === 'ko' ? 0 : p.idle + 1; }
  p.pa = 1; const b = ctrl(p) ? inp : aiPad(s, p), edge = b & ~p.b; p.b = b;
  if (ctrl(p) && p.h) konami(s, p, edge);
  if (p.ss && s.mode === 'play' && !--p.ss) ev(s, 'ssoff', p);
  if (p.hs > 0) { p.hs--; return; }
  p.s++; if (p.inv) p.inv--; if (p.sk) p.sk--; if (p.gn) p.gn--; if (p.md) p.md--; if (p.ct) p.ct--;
  if (p.ss && s.t % 9 === 0) p.mp = Math.min(100, p.mp + 1); else if (s.t % 40 === 0) p.mp = Math.min(100, p.mp + 1);
  const H = HERO[p.c], fast = (p.sk ? 1.55 : 1) * (p.ss ? 1.25 : 1), air = p.z > 0 || p.vz > 0;
  let mx = (b & B.R ? 1 : 0) - (b & B.L ? 1 : 0), my = (b & B.D ? 1 : 0) - (b & B.U ? 1 : 0);
  switch (p.st) {
    case 'idle': case 'walk': {
      if (edge & B.S && p.mp >= 100) { special(s, p); break; }
      if (edge & B.J) { setSt(p, 'jump'); p.vz = H.jz; p.vx = mx * H.sp * fast; ev(s, 'jump', p); break; }
      if (edge & B.A || (b & B.A && p.s > 8)) { attack(s, p); break; }
      if (mx) p.f = mx;
      if (mx || my) { if (p.st !== 'walk') setSt(p, 'walk'); const d = (mx && my ? .78 : 1) * p.pa; p.x += mx * H.sp * fast * d; p.y += my * H.sp * .72 * fast * d; }
      else if (p.st !== 'idle') setSt(p, 'idle');
      if (p.sk && (mx || my)) sweep(s, p, 16, 8, 2, 20, 26);            // roller derby
      break;
    }
    case 'jump': case 'jk':
      p.x += p.vx + mx * .35; p.y += my * .7; if (mx && p.st === 'jump') p.f = mx;
      if (edge & B.A && p.st === 'jump') { setSt(p, 'jk'); ev(s, 'swing', p); }
      if (p.st === 'jk') sweep(s, p, 26, H.dmg * 1.3, 2.6, 99, 34);
      break;
    case 'p1': case 'p2': case 'up': case 'kick': {
      const a = ATK[p.st]; if (p.s < 8) p.x += p.f * (p.st === 'up' ? .9 : .5);
      if (p.s >= a[1] && p.s <= a[2]) hitFoes(s, p, H.r, H.dmg * (a[3] === 2 ? 1.9 : 1), a[4], a[3] === 2);
      if (p.s === a[1] && a[3] === 2 && p.ss) s.sh.push({ id: s.nid++, k: 'ki', o: p.id, x: p.x + p.f * 20, y: p.y, z: 22, vx: p.f * 4.5, vz: 0, g: 0, d: 22, l: 70, hl: [] }), ev(s, 'ki', p);
      if (edge & B.A) p.q = 1; if (edge & B.J && p.s > a[2]) { p.q = 0; setSt(p, 'jump'); p.vz = H.jz; p.vx = mx * H.sp; break; }
      if (edge & B.S && p.mp >= 100) { special(s, p); break; }
      if (p.s >= a[0] - 5 && (p.q || b & B.A && p.s >= a[0] - 1) && p.cb) { if (mx) p.f = mx; attack(s, p); }
      else if (p.s >= a[0]) { setSt(p, 'idle'); }
      break;
    }
    case 'sp': spTick(s, p); break;
    case 'hurt': p.x += p.vx; p.vx *= .8; if (p.s > 16) setSt(p, 'idle'); break;
    case 'fall': p.x += p.vx; if (p.z <= 0 && p.vz <= 0 && p.s > 4) { setSt(p, p.hp <= 0 ? 'ko' : 'down'); ev(s, 'thud', p); if (p.hp <= 0) ev(s, 'ko', p); } break;
    case 'down': if (p.s > 24) setSt(p, 'getup'); break;
    case 'getup': if (p.s > 14) { setSt(p, 'idle'); p.inv = 60; } break;
    case 'ko': if (!s.ez && !s.lk && !s.wo) p.s += 2; if (p.s > DIF[s.ez].ko && !s.wo) revive(s, p, DIF[s.ez].up); break;
    case 'win': break;
  }
  if (air || p.vz) { p.z += p.vz; p.vz -= .2; if (p.z <= 0) { p.z = 0; p.vz = 0; if (p.st === 'jump' || p.st === 'jk') { setSt(p, 'idle'); ev(s, 'land', p); } } }
  p.x = clamp(p.x, s.cam + 12, s.cam + VW - 12); p.y = clamp(p.y, Y0, Y1);
}
function revive(s, p, hp) { setSt(p, 'getup'); p.hp = Math.max(p.hp, hp); p.inv = 120; ev(s, 'revive', p); }
function attack(s, p) { const c = HERO[p.c].combo; if (!p.ct) p.cb = 0; const m = c[p.cb % c.length]; p.cb = (p.cb + 1) % c.length; p.ct = 45; p.q = 0; setSt(p, m); ev(s, 'swing', p, m === 'up' || m === 'kick' ? 1 : 0); }
function special(s, p) { p.mp = 0; setSt(p, 'sp'); p.inv = 150; p.z = 0; p.vz = 0; p.tx = 0; ev(s, 'special', p, [Math.floor(rnd(s) * 6), 0, 0][p.c]); }
const foesOn = s => s.en.filter(e => e.st !== 'dead' && e.x > s.cam - 10 && e.x < s.cam + VW + 10);
function spTick(s, p) {
  if (p.c === 0) {                                   // "Did I mention I ran a marathon?"
    if (p.s === 70) for (const e of foesOn(s)) { hurt(s, e, p, 14 * (p.ss ? 2 : 1), 0, false, true); if (e.st !== 'dead' && e.hp > 0) { if (e.k === 'boss') { if (bossOpen(e)) { e.st = 'sleep'; e.s = 0; e.tm = 110; } } else { e.st = 'sleep'; e.s = 0; e.tm = 270; e.z = Math.min(e.z, 8); } } }
    if (p.s > 130) setSt(p, 'idle');
  } else if (p.c === 1) {                            // Nurse Mode
    if (p.s === 40) { for (const q of s.pl) { if (q.st === 'ko') revive(s, q, 60); q.hp = Math.min(100, q.hp + 45); ev(s, 'heal', q); } ev(s, 'zap', p); for (const e of foesOn(s)) if (Math.abs(e.x - p.x) < 110) hurt(s, e, p, 30 * (p.ss ? 2 : 1), sgn(e.x - p.x) * 3, true); }
    if (p.s > 80) setSt(p, 'idle');
  } else {                                           // ZOOMIES
    if (p.s > 22) {
      p.x += p.f * 5.6; if (p.x > s.cam + VW - 16) p.f = -1, p.x = s.cam + VW - 16, p.hl = [], p.tx++; if (p.x < s.cam + 16) p.f = 1, p.x = s.cam + 16, p.hl = [], p.tx++;
      const t = nearest(foesOn(s), p.x + p.f * 40, p.y); if (t) p.y += clamp(t.y - p.y, -2, 2);
      sweep(s, p, 22, 11 * (p.ss ? 2 : 1), 3, 99, 30);
    }
    if (p.s > 190 || p.tx >= 5) setSt(p, 'idle');
  }
}
const inLane = (a, b, d = 12) => Math.abs(a.y - b.y) <= d;
function hitFoes(s, p, r, dmg, kb, big) {
  for (const e of s.en) {
    if (e.st === 'dead' || p.hl.includes(e.id) || !inLane(p, e)) continue;
    const w = e.k === 'boss' ? 22 : FOE[e.k].big ? 13 : 9, dx = (e.x - p.x) * p.f;
    if (dx < -8 - w || dx > r + w || Math.abs((e.z || 0) - p.z) > 44) continue;
    p.hl.push(e.id); hurt(s, e, p, dmg * (p.ss ? 1.9 : 1) * (p.gn ? 1.8 : 1), p.f * kb, big || !!p.gn); p.hs = 3;
  }
}
function sweep(s, p, r, dmg, kb, cd, zr) {
  for (const e of s.en) if (e.st !== 'dead' && !p.hl.includes(e.id) && inLane(p, e, 13) && Math.abs(e.x - p.x) < r + (e.k === 'boss' ? 18 : 6) && Math.abs((e.z || 0) - p.z) < zr + 14) { if (cd === 99) p.hl.push(e.id); else if ((e.ri || 0) > s.t) continue; e.ri = s.t + cd; hurt(s, e, p, dmg * (p.ss ? 1.9 : 1) * (p.gn ? 1.5 : 1), sgn(e.x - p.x) * kb, true); }
}

// ---------------- foes ----------------
const bossOpen = e => !['fly', 'land', 'dead', 'intro'].includes(e.st);
function pick(s) { const r = rnd(s), H = s.pl.filter(p => ctrl(p) && live(p)); return H.length && DIF[s.ez].aim && rnd(s) < DIF[s.ez].aim ? H[Math.floor(r * H.length)].c : Math.floor(r * 3); }      // who to go after
function spawn(s, k, side) {
  const F = FOE[k], n = s.pl.filter(p => p.h).length, hp = Math.round(F.hp * (1 + (s.ez ? .22 : .45) * Math.max(0, n - 1)) * (k === 'boss' ? DIF[s.ez].boss : DIF[s.ez].hp * mercy(s)));
  const e = { id: s.nid++, k, x: side > 0 ? s.cam + VW + 18 + rnd(s) * 26 : s.cam - 18 - rnd(s) * 26, y: Y0 + 4 + rnd(s) * (Y1 - Y0 - 8), z: F.b === 'fly' ? 30 : 0, vx: 0, vz: 0, f: -side, hp, mh: hp, st: 'walk', s: 0, cd: 40 + rnd(s) * 60 | 0, tg: pick(s), hl: [], ar: 0, hs: 0, tm: 0 };
  if (k === 'boss') { e.x = s.cam + 196; e.y = 182; e.z = 190; e.st = 'intro'; e.f = -1; e.ph = 0; e.cd = 100; }
  s.en.push(e); return e;
}
function hurt(s, e, p, dmg, kb, knock, quiet) {
  if (e.st === 'dead' || (e.k === 'boss' && !bossOpen(e))) return;
  if (e.st === 'sleep' || e.st === 'lock') dmg *= 1.5;
  if (p && p.c !== undefined && !ctrl(p)) dmg *= s.ez || s.pl.some(ctrl) ? DIF[s.ez].ai : .8;                     // buddies help, the player is the hero
  e.hp -= dmg; if (p && p.c !== undefined) { p.sc += Math.round(dmg) * 10; if (p.st !== 'sp') p.mp = Math.min(100, p.mp + 4); }
  if (!quiet) { ev(s, 'hit', e, knock ? 1 : 0); e.hs = 4; }
  if (e.hp <= 0) {
    if (e.k === 'boss') { if (p && p.ko !== undefined) { p.ko++; p.sc += 5000; } e.hp = 0; e.st = 'dead'; e.s = 0; s.mode = 'won'; s.wt = 0; ev(s, 'bossdead', e); for (const o of s.en) if (o !== e) { o.hp = 0; o.st = 'dead'; o.s = 0; } return; }
    e.st = 'dead'; e.s = 0; e.vx = kb || 1; e.vz = 2.4; ev(s, 'die', e); if (p && p.ko !== undefined) { p.ko++; p.sc += 100; }
    if (rnd(s) < DIF[s.ez].drop) drop(s, ['cocoa', 'greenie', 'cocoa', 'pizza', 'drpepper'][Math.floor(rnd(s) * 5)], e.x, e.y); return;
  }
  if (e.st === 'sleep' || e.st === 'lock') return;
  if (e.k === 'boss') return;
  if (!knock && (e.st === 'wind' || e.st === 'atk') && e.s > DIF[s.ez].arm) return;      // too late to talk them out of it: get out of the way
  const big = FOE[e.k].big; e.ar += knock ? 2 : 1;
  if (knock && (!big || e.ar >= 4)) { e.st = 'fall'; e.s = 0; e.vx = kb; e.vz = 2.6; e.ar = 0; ev(s, 'launch', e); }
  else if (!big || e.ar >= 3) { e.st = 'hurt'; e.s = 0; e.vx = kb; if (big) e.ar = 0; }
}
export function hitPlayer(s, p, e, dmg, knock) {
  if (p.inv || p.md || p.st === 'ko' || p.st === 'fall' || p.st === 'down' || p.st === 'sp' || s.mode !== 'play') return false;
  if (!s.ez) { p.hn = s.t - p.ht < 100 ? p.hn + 1 : 1; p.ht = s.t; if (p.hn >= 3) { knock = true; p.hn = 0; } }      // swarmed: the third quick hit floors you, which buys a moment of safety
  const ai = !ctrl(p); p.hp -= Math.min(40, dmg * DIF[s.ez].dmg) * (s.ez ? 1 : mercy(s)) * (p.ss ? .5 : 1) * (ai ? DIF[s.ez].soft : 1); p.hs = 4; const d = sgn(p.x - e.x); ev(s, 'ouch', p, knock ? 1 : 0); p.vx = d * (knock ? 1.8 : 1.4); p.f = -d;
  if (p.hp <= 0 || knock || p.z > 0) { if (p.hp < 0) p.hp = 0; setSt(p, 'fall'); p.vz = 2.5; p.z = Math.max(p.z, .1); } else setSt(p, 'hurt');
  p.inv = 24; return true;
}
const nearest = (L, x, y) => { let b = null, d = 1e9; for (const q of L) { const k = Math.abs(q.x - x) + Math.abs(q.y - y) * 1.6; if (k < d) d = k, b = q; } return b; };
function stepFoe(s, e) {
  if (e.hs > 0) { e.hs--; return; }
  e.s++; const F = FOE[e.k];
  if (e.k === 'boss') return stepBoss(s, e);
  const tg = live(s.pl[e.tg]) ? s.pl[e.tg] : nearest(s.pl.filter(live), e.x, e.y) || s.pl[0], dx = tg.x - e.x, dy = tg.y - e.y, slow = s.t % 240 < 1;
  if (slow && rnd(s) < .4) e.tg = pick(s);
  if (e.cd > 0) e.cd--;
  const busy = s.en.filter(o => o.st === 'wind' || o.st === 'atk').length, ok = busy < (s.zi > DIF[s.ez].gang ? 3 : 2) + DIF[s.ez].crowd && !s.wo && e.cd <= 0 && s.mode === 'play' && e.x > s.cam + 4 && e.x < s.cam + VW - 4;
  switch (e.st) {
    case 'walk': {
      e.f = sgn(dx); const want = F.b === 'melee' ? F.r - 8 : F.b === 'throw' ? 96 : F.b === 'charge' ? 84 : 56;
      const cir = Math.sin(s.t * .02 + e.id * 1.7), tx = tg.x - sgn(dx) * (ok || F.b !== 'melee' ? want : want + 26 + cir * 12), ty = tg.y + (ok ? 0 : cir * 22);
      const ax = clamp(tx, s.cam + 16, s.cam + VW - 16) - e.x, ay = clamp(ty, Y0 + 2, Y1 - 2) - e.y; if (Math.abs(ax) > 3) e.x += clamp(ax, -1, 1) * F.sp * DIF[s.ez].sp; if (Math.abs(ay) > 2) e.y += clamp(ay, -1, 1) * F.sp * .65 * DIF[s.ez].sp;
      if (F.b === 'fly') e.z = 30 + Math.sin(s.t * .07 + e.id) * 6;
      for (const o of s.en) if (o !== e && o.st === 'walk' && Math.abs(o.x - e.x) < 16 && Math.abs(o.y - e.y) < 8) { e.y += o.id < e.id ? .5 : -.5; }
      if (ok && Math.abs(dy) < 8) {
        const adx = Math.abs(dx);
        if (adx < F.r + 2 && (F.b === 'melee' || F.b === 'throw') || F.b === 'throw' && adx > 40 && adx < 150 || F.b === 'charge' && adx < 130 || F.b === 'fly' && adx < 80) { e.st = 'wind'; e.s = 0; e.f = sgn(dx); e.rg = F.b === 'throw' && adx > F.r + 2 ? 1 : 0; ev(s, 'wind', e); }
      } break;
    }
    case 'wind': if (e.s > (F.big ? 38 : 28) * DIF[s.ez].wind) { e.st = 'atk'; e.s = 0; e.hl = []; ev(s, 'foeatk', e); if (F.b === 'fly') { e.vx = clamp(dx / 26, -3, 3); e.vy = clamp(dy / 26, -1, 1); } if (e.rg) s.sh.push({ id: s.nid++, k: F.shot, o: 0, x: e.x + e.f * 14, y: e.y, z: 22, vx: e.f * 2.1, vz: 1.1, g: .035, d: F.d, l: 120, hl: [] }); } break;
    case 'atk': {
      let dur = 14, hit = !e.rg && e.s < 9;
      if (F.b === 'charge') { dur = 48; e.x += e.f * 3.1; hit = true; } else if (F.b === 'fly') { dur = 52; e.x += e.vx; e.y = clamp(e.y + e.vy, Y0, Y1); e.z = 30 - Math.sin(Math.min(1, e.s / 52) * Math.PI) * 24; hit = e.s > 10; } else if (F.big) e.x += e.f * .6;
      if (hit) for (const p of s.pl) { const r = F.b === 'melee' || F.b === 'throw' ? F.r + 4 : 17, d = (p.x - e.x) * e.f; if (!e.hl.includes(p.id) && inLane(p, e, 11) && d > -10 && d < r && Math.abs(p.z - (F.b === 'fly' ? e.z - 8 : 0)) < 24) { e.hl.push(p.id); if (hitPlayer(s, p, e, F.d, F.big || F.b === 'charge')) e.hs = 4; } }
      if (e.s > dur) { e.st = 'rec'; e.s = 0; e.cd = (50 + rnd(s) * 70) * DIF[s.ez].cd | 0; } break;
    }
    case 'rec': if (F.b === 'fly') e.z += (30 - e.z) * .1; if (e.s > 26) { e.st = 'walk'; e.s = 0; } break;
    case 'hurt': e.x += e.vx; e.vx *= .82; if (F.b === 'fly') e.z += (30 - e.z) * .05; if (e.s > 20) { e.st = 'walk'; e.s = 0; e.ar = 0; } break;
    case 'fall': e.x += e.vx; e.z += e.vz; e.vz -= .2; if (e.z <= 0 && e.vz < 0) { e.z = 0; e.st = 'down'; e.s = 0; ev(s, 'thud', e); } break;
    case 'down': if (e.s > 34) { e.st = 'walk'; e.s = 0; e.cd = Math.max(e.cd, 40); if (F.b === 'fly') e.z = 4; } break;
    case 'sleep': case 'lock': if (F.b === 'fly') e.z = Math.max(0, e.z - 1.2); if (e.s > e.tm) { e.st = 'walk'; e.s = 0; ev(s, 'wake', e); } break;
    case 'dead': e.x += e.vx * .8; e.z += e.vz; e.vz -= .2; if (e.z < 0) { e.z = 0; e.vz = 0; e.vx *= .6; } break;
  }
  e.x = clamp(e.x, s.cam - 46, s.cam + VW + 46); e.y = clamp(e.y, Y0, Y1);
}
function gift(s, x, y, z, vx, o = 0) { s.sh.push({ id: s.nid++, k: 'gift', o, x, y, z, vx, vz: 1.5, g: .09, d: 10, l: 260, hl: [] }); }
function stepBoss(s, e) {
  const tg = live(s.pl[e.tg]) ? s.pl[e.tg] : nearest(s.pl.filter(live), e.x, e.y) || s.pl[0], dx = tg.x - e.x, dy = tg.y - e.y, rage = e.hp < e.mh * .5, go = st => { e.st = st; e.s = 0; e.hl = []; };
  if (s.mode !== 'play' && e.st !== 'dead') return;
  if (bossOpen(e) && e.st !== 'sleep' && e.ph < 2 && e.hp < e.mh * [.68, .34][e.ph]) { e.ph++; go('fly'); ev(s, 'bossfly', e); }
  switch (e.st) {
    case 'intro': if (e.z > 0) { e.z = Math.max(0, e.z - 4); if (!e.z) { ev(s, 'slam', e); ev(s, 'bosstalk', e, 0); } } else if (e.s > 170) go('walk'); break;
    case 'walk': {
      e.f = sgn(dx); if (Math.abs(dx) > 44) e.x += e.f * FOE.boss.sp * (rage ? 1.5 : 1); if (Math.abs(dy) > 3) e.y += clamp(dy, -1, 1) * .5;
      if ((e.cd -= DIF[s.ez].bcd) <= 0) { const r = rnd(s), near = Math.abs(dx) < 62 && Math.abs(dy) < 14; e.tg = Math.floor(rnd(s) * 3); if (near && r < .7) go('slamup'); else if (r < .36) go('throwup'); else if (r < .72) { go('aim'); e.ly = tg.y; } else go('cast'); ev(s, 'wind', e); } break;
    }
    case 'slamup': if (e.s > (rage ? 30 : 42)) { go('slam'); ev(s, 'slam', e); for (const d of [-1, 1]) s.sh.push({ id: s.nid++, k: 'wave', o: 0, x: e.x + e.f * 30, y: e.y, z: 0, vx: d * 2.3, vz: 0, g: 0, d: 8, l: 60, hl: [] }); } break;
    case 'slam': if (e.s < 7) for (const p of s.pl) if (!e.hl.includes(p.id) && Math.abs(p.x - e.x - e.f * 26) < 34 && inLane(p, e, 17) && p.z < 22) { e.hl.push(p.id); hitPlayer(s, p, e, 13, true); } if (e.s > 34) { go('walk'); e.cd = rage ? 60 : 95; } break;
    case 'throwup': e.f = sgn(dx); if (e.s % 26 === 24) { gift(s, e.x + e.f * 24, tg.y, 74, clamp(dx / 58, -3, 3)); ev(s, 'foeatk', e); } if (e.s > (rage ? 104 : 78)) { go('walk'); e.cd = rage ? 70 : 100; } break;
    case 'aim': e.f = sgn(dx); if (e.s < 40) { e.ly += clamp(tg.y - e.ly, -.8, .8); e.y += clamp(e.ly - e.y, -1.4, 1.4); } if (e.s > 58) { go('laser'); ev(s, 'laser', e); } break;
    case 'laser': for (const p of s.pl) if (!e.hl.includes(p.id) && (p.x - e.x) * e.f > 6 && Math.abs(p.y - e.ly) < 9 && p.z < 26 && e.s < 34) { e.hl.push(p.id); hitPlayer(s, p, e, 12, true); } if (e.s > 44) { go('walk'); e.cd = rage ? 60 : 100; } break;
    case 'cast': if (e.s === 44) { ev(s, 'summon', e); const n = s.en.filter(o => o !== e && o.st !== 'dead').length; for (let i = n; i < 2; i++) { const q = spawn(s, rnd(s) < .5 ? 'ginger' : 'elf', i % 2 ? 1 : -1); q.sm = 1; } } if (e.s > 74) { go('walk'); e.cd = 110; } break;
    case 'fly':                                   // candy cane storm from above
      e.z = Math.min(150, e.z + 3.2); if (e.s > 60 && e.s < 400 && e.s % (e.ph > 1 ? 13 : 18) === 0) { const q = s.pl[Math.floor(rnd(s) * 3)]; s.sh.push({ id: s.nid++, k: 'candy', o: 0, x: clamp(rnd(s) < .5 ? q.x + rnd(s) * 20 - 10 : s.cam + 20 + rnd(s) * (VW - 40), s.cam + 14, s.cam + VW - 14), y: rnd(s) < .5 ? q.y : Y0 + rnd(s) * (Y1 - Y0), z: 200, vx: 0, vz: -2.7, g: 0, d: 8, l: 120, hl: [] }); }
      if (e.s === 60) drop(s, 'cocoa', s.cam + 60, 184), ev(s, 'bosstalk', e, e.ph); if (e.s === 200) drop(s, 'pizza', s.cam + 190, 190); if (e.s > 440) { go('land'); e.x = clamp(tg.x, s.cam + 50, s.cam + VW - 50); e.y = tg.y; } break;
    case 'land': if (e.s > 34) e.z = Math.max(0, e.z - 6.5); if (e.z === 0 && e.s > 34) { ev(s, 'slam', e); for (const p of s.pl) if (Math.abs(p.x - e.x) < 34 && inLane(p, e, 17) && p.z < 20) hitPlayer(s, p, e, 12, true); go('walk'); e.cd = 80; } break;
    case 'sleep': if (e.s > e.tm) { ev(s, 'wake', e); go('walk'); e.cd = 50; } break;
    case 'dead': break;
  }
  e.x = clamp(e.x, s.cam + 26, s.cam + VW - 26); e.y = clamp(e.y, Y0 + 4, Y1);
}

// ---------------- items, shots, helpers ----------------
function drop(s, k, x, y) { s.it.push({ id: s.nid++, k, x: clamp(x, s.cam + 16, s.cam + VW - 16), y: clamp(y, Y0 + 2, Y1), z: 40, vz: 0, l: 900 }); }
function take(s, p, k) {
  const heal = n => { p.hp = Math.min(100, p.hp + n); ev(s, 'heal', p); };
  if (k === 'pizza') heal(60); else if (k === 'cocoa') heal(35); else if (k === 'greenie') { if (p.c === 2) { heal(100); p.mp = 100; } else heal(25); }
  else if (k === 'drpepper') p.mp = 100; else if (k === 'skates') p.sk = 780; else if (k === 'medal') p.md = 600; else if (k === 'gaunt') p.gn = 840;
  else if (k === 'printer') s.pr = { id: s.nid++, x: p.x + p.f * 18, y: clamp(p.y - 6, Y0, Y1), t: 900, o: p.id };
  else if (k === 'lock') { for (const e of foesOn(s)) if (e.k !== 'boss') { e.st = 'lock'; e.s = 0; e.tm = 420; e.z = 0; } else if (bossOpen(e)) { e.st = 'sleep'; e.s = 0; e.tm = 120; } }
  else if (k === 'bomb') { for (const e of foesOn(s)) hurt(s, e, p, 45, sgn(e.x - p.x) * 3, true); }
  p.sc += 50; ev(s, 'item', p, k);
}
function stepShot(s, q) {
  q.l--; q.x += q.vx; if (q.k !== 'candy' || q.z > 0) { q.z += q.vz; q.vz -= q.g; }
  if (q.o) { for (const e of s.en) if (q.l > 0 && e.st !== 'dead' && !q.hl.includes(e.id) && inLane(q, e, 14) && Math.abs(e.x - q.x) < (e.k === 'boss' ? 24 : 14) && Math.abs(e.z + 18 - q.z) < 34) { q.hl.push(e.id); const p = s.pl[q.o - 1]; hurt(s, e, p || null, q.d, sgn(q.vx) * 2.4, q.k === 'ki' || q.k === 'gift'); if (q.k !== 'ki') q.l = 0; } }
  else if (q.k !== 'gift' && !(q.k === 'candy' && q.z > 26)) for (const p of s.pl) if (q.l > 0 && !q.hl.includes(p.id) && inLane(q, p, q.k === 'wave' ? 15 : 10) && Math.abs(p.x - q.x) < 11 && (q.k === 'wave' ? p.z < 9 : q.k === 'candy' ? true : Math.abs(p.z + 20 - q.z) < 22)) { q.hl.push(p.id); if (hitPlayer(s, p, { x: q.x - q.vx * 9 }, q.d, q.k === 'wave' || q.k === 'candy') && q.k !== 'wave') { q.l = 0; ev(s, 'pop', q); } }
  if (q.z <= 0 && q.k !== 'wave' && q.k !== 'ki') {
    if (q.k === 'gift') { q.z = 0; q.vx = 0; q.vz = 0; q.g = 0; if (q.f === undefined) q.f = 40; if (--q.f <= 0) { q.l = 0; ev(s, 'boom', q); for (const p of s.pl) if (Math.hypot(p.x - q.x, (p.y - q.y) * 1.6) < 30 && p.z < 24) hitPlayer(s, p, q, q.d, true); } }
    else if (q.k === 'candy') { if (q.z !== 0) { q.z = 0; q.l = 16; ev(s, 'pop', q); } } else if (q.l > 0) { q.l = 0; ev(s, 'pop', q); }
  }
}
function throwAt(s, h, k, d) { const e = nearest(foesOn(s), h.x, h.y); if (!e) return null; const t = 24; s.sh.push({ id: s.nid++, k, o: 9, x: h.x, y: e.y, z: 26, vx: clamp((e.x - h.x) / t, -5, 5) || .1, vz: .9 + (e.z > 10 ? .6 : 0), g: .06, d, l: 70, hl: [] }); return e; }
function stepHelp(s, h, i) {
  h.s++; const lead = s.pl[0], tx = clamp(s.cam + (i ? 200 : 46), s.cam, h.xe - 30); h.st = 'walk';
  if (h.out) { h.x -= 1.4; h.f = -1; return; }
  if (Math.abs(tx - h.x) > 5) { h.x += clamp(tx - h.x, -1.5, 1.5); h.f = sgn(tx - h.x); } else { h.st = s.lk ? 'cheer' : 'idle'; const e = nearest(foesOn(s), h.x, h.y); h.f = e ? sgn(e.x - h.x) : 1; }
  if (h.tm > 0) { h.tm--; h.st = 'throw'; }
  if (--h.cd <= 0 && s.lk) { if (h.n++ % 4 === 3) { const p = s.pl.reduce((a, b) => b.hp < a.hp ? b : a); if (p.hp < 75) { drop(s, i ? 'pizza' : 'cocoa', (h.x + p.x) / 2, p.y); ev(s, 'gift', h); } } else throwAt(s, h, h.k === 'steverun' || h.k === 'stevee' ? 'shoe' : h.k === 'pirate' ? 'plate' : h.k === 'piper' ? 'icecream' : 'snow', 9); h.tm = 26; h.cd = 170; }
}

// Keep pace with the leader: same speed when close, a bit quicker when behind, and once stopped stay stopped until there is a real gap.
function follow(p, L, dx, dy) {
  const go = p.st === 'walk', lv = L.st === 'walk' ? (L.b & B.R ? 1 : 0) - (L.b & B.L ? 1 : 0) : 0, own = HERO[p.c].sp, lead = HERO[L.c].sp * (L.sk ? 1.55 : 1) * (L.ss ? 1.25 : 1) / own; let b = 0;
  if (lv && dx * lv > -30 && dx * lv < 60) { b |= lv > 0 ? B.R : B.L; p.pa = clamp(lead * (1 + dx * lv / 50), .3, 1.15); }
  else if (Math.abs(dx) > (go ? 3 : 20)) { b |= dx > 0 ? B.R : B.L; p.pa = clamp(Math.abs(dx) / 40, .45, 1); }
  if (Math.abs(dy) > (go && p.b & (B.U | B.D) ? 2 : 11)) b |= dy > 0 ? B.D : B.U; if (b && p.pa === 1 && !(b & (B.L | B.R))) p.pa = .6; return b;
}

// ---------------- AI buddies: they press the same buttons a player would ----------------
function aiPad(s, p) {
  if (p.st === 'ko' || s.mode !== 'play') return 0;
  const T = s.t + p.id * 37, R = HERO[p.c].r, foes = foesOn(s).filter(e => !(e.k === 'boss' && !bossOpen(e))); let b = 0, tx, ty, act = 0;
  for (const q of s.sh) if (!q.o && (q.k === 'wave' && Math.abs(q.x - p.x) < 34 && (p.x - q.x) * q.vx > 0 && inLane(q, p, 15)) && hash(q.id, p.id) < .6) return p.b & B.J ? 0 : B.J;
  const danger = s.sh.find(q => !q.o && (q.k === 'candy' || q.k === 'gift') && Math.abs(q.x - p.x) < 30 && Math.abs(q.y - p.y) < 22) || s.en.find(e => e.k === 'boss' && (e.st === 'aim' && Math.abs(e.ly - p.y) < 14 || e.st === 'slamup' && Math.abs(e.x - p.x) < 60));
  if (danger && hash(danger.id, p.id) < .75) { const dy = p.y >= (danger.ly || danger.y) ? 1 : -1; const up = p.y + dy * 20 > Y1 ? -1 : p.y + dy * 20 < Y0 ? 1 : dy; return (up > 0 ? B.D : B.U) | (danger.k === 'boss' ? 0 : p.x > danger.x ? B.R : B.L); }
  const food = s.it.filter(i => ['pizza', 'cocoa', 'greenie'].includes(i.k)), h0 = s.pl.filter(q => q !== p && q.h && q.hp < p.hp + 5);
  if (p.hp < 45 && food.length && !h0.length) { const f = nearest(food, p.x, p.y); if (Math.abs(f.x - p.x) < 170) { tx = f.x; ty = f.y; } }
  if (tx === undefined && foes.length) {
    let best = null, bd = 1e9; for (const e of foes) { let d = Math.abs(e.x - p.x) + Math.abs(e.y - p.y) * 1.5 + (e.st === 'down' || e.st === 'fall' ? 60 : 0) + (e.st === 'wind' ? -10 : 0); for (const q of s.pl) if (q !== p && Math.abs(q.x - e.x) < 44 && Math.abs(q.y - e.y) < 16) d += 40; if (d < bd) bd = d, best = e; }
    const e = best, side = p.x < e.x ? -1 : 1; tx = e.x + side * (R - 6); ty = e.y; const dx = Math.abs(e.x - p.x), dy = Math.abs(e.y - p.y);
    if (p.mp >= 100 && T % 50 === 0 && (foes.length >= 3 || e.k === 'boss' || p.c === 1 && s.pl.some(q => q.hp < 45))) return B.S;
    if (dx < R + 5 && dy < 10) { act = 1; const face = e.x > p.x ? 1 : -1; if (p.f !== face && (p.st === 'idle' || p.st === 'walk')) return face > 0 ? B.R : B.L; const beat = e.st === 'wind' ? 14 : 22; if (T % beat < 3 && hash(T / beat | 0, p.id) < .72) b |= B.A; if (e.z > 20 && T % 60 < 3) b |= B.J; return b; }
    if (hash(T / 90 | 0, p.id) < .18) { tx = p.x; ty = p.y; }                // hesitates now and then
  }
  if (tx === undefined) { const L = s.pl.find(q => ctrl(q) && q !== p) || s.pl.find(q => q.h) || s.pl[0], k = p.c === 2 ? 34 : -26 - p.c * 8; if (L === p) return B.R; tx = L.x + k * (L.f > 0 ? 1 : -1); ty = clamp(L.y + (p.c - 1) * 16 + (p.c === 2 ? 6 : 0), Y0, Y1); return follow(p, L, tx - p.x, ty - p.y); }
  if (tx - p.x > 3) b |= B.R; else if (tx - p.x < -3) b |= B.L; if (ty - p.y > 3) b |= B.D; else if (ty - p.y < -3) b |= B.U; return b;
}

// ---------------- one tick (1/60 s) ----------------
export function step(s, inputs) {
  s.t++;
  for (const p of s.pl) stepPlayer(s, p, inputs[p.c] | 0);
  for (const e of s.en) stepFoe(s, e);
  s.en = s.en.filter(e => e.k === 'boss' || e.st !== 'dead' || e.s < 44);
  for (const q of s.sh) stepShot(s, q); s.sh = s.sh.filter(q => q.l > 0 && q.x > s.cam - 40 && q.x < s.cam + VW + 40);
  for (const i of s.it) { if (i.z > 0) { i.vz -= .15; i.z += i.vz; if (i.z < 0) { i.z = 0; i.vz = 0; } } if (i.l < 9000) i.l--; for (const p of s.pl) if (i.l > 0 && i.z < 20 && live(p) && Math.abs(p.x - i.x) < 14 && Math.abs(p.y - i.y) < 12 && (ctrl(p) || i.l < 9000 && p.hp < 60 && i.k !== 'drpepper' || !s.pl.some(ctrl))) { i.l = 0; take(s, p, i.k); } }
  s.it = s.it.filter(i => i.l > 0 && i.x > s.cam - 30);
  if (s.pr) { s.pr.t--; if (s.pr.t % 42 === 0 && throwAt(s, s.pr, 'benchy', 13)) ev(s, 'print', s.pr); if (s.pr.t <= 0) { ev(s, 'pop', { ...s.pr, z: 10 }); s.pr = null; } }
  // scenery, helpers, monthly memories
  const sc = sceneAt(s.cam + 110);
  if (sc.i !== s.sc) {
    const old = s.sc < 0 ? -1 : SCENES[s.sc].m; s.sc = sc.i; ev(s, 'scene', null, sc.i);
    if (sc.m !== old) { if (old >= 0) { s.mem = sc.m; ev(s, 'memory', null, sc.m - 1); for (const p of s.pl) p.hp = Math.min(100, p.hp + DIF[s.ez].rest); } if (sc.m < 12) ev(s, 'month', null, sc.m); }
    for (const h of s.hp) h.out = sc.h.includes(h.k) ? 0 : 1;
    sc.h.forEach((k, i) => { const o = s.hp.find(h => h.k === k); if (o) { o.xe = sc.x + sc.w; return; } s.hp.push({ id: s.nid++, k, x: s.cam - 20 - i * 24, y: 149, z: 0, f: 1, st: 'walk', s: 0, cd: 100 + i * 80, tm: 0, n: 0, out: 0, xe: sc.x + sc.w }); });
  }
  s.hp.forEach((h, i) => stepHelp(s, h, i)); s.hp = s.hp.filter(h => !(h.out && h.x < s.cam - 30));
  while (s.ni < ITEMS.length && ITEMS[s.ni].x < s.cam + VW + 20) { const i = ITEMS[s.ni++]; s.it.push({ id: s.nid++, k: i.k, x: i.x, y: i.y, z: 0, vz: 0, l: 9000 }); }
  if (s.fb < FLYBY.length && s.cam > FLYBY[s.fb]) { s.fb++; s.fly = { id: s.nid++, x: s.cam - 60, t: 0, n: 0 }; ev(s, 'sleigh', null, s.fb - 1); }
  if (s.fly) { s.fly.t++; s.fly.x += 1.9; if (s.fly.t % 34 === 20) { const q = s.pl[s.fly.n++ % 3]; gift(s, s.fly.x, q.y, 100, .4); } if (s.fly.x > s.cam + VW + 90) s.fly = null; }
  // fights lock the camera until every wave is beaten
  const z = ZONES[s.zi];
  if (z && !s.lk && s.cam >= z.x) { s.cam = z.x; s.lk = { w: 0, d: 20 }; ev(s, 'lock', null, z.waves[0][0] === 'boss' ? 1 : 0); }
  if (s.lk && z) {
    const alive = s.en.filter(e => e.st !== 'dead' && !e.sm).length;
    if (s.lk.d > 0) { if (--s.lk.d === 0) { const w = z.waves[s.lk.w], n = s.pl.filter(p => p.h).length; const ex = w[0] === 'boss' ? 0 : (n > 1 && w.length < 4 ? 1 : 0) + (DIF[s.ez].more && w.length < 5 ? DIF[s.ez].more + (s.zi > 12 ? 1 : 0) : 0), sm = s.ez ? w : w.filter(k => !FOE[k].big); [...w, ...Array.from({ length: ex }, (_, i) => sm.length ? sm[sm.length - 1 - i % sm.length] : 'elf')].forEach((k, i) => spawn(s, k, i % 3 === 1 ? -1 : 1)); }; }
    else if (alive <= (s.lk.w < z.waves.length - 1 ? 1 : 0) && s.mode === 'play') { s.wp = 0; if (++s.lk.w < z.waves.length) s.lk.d = 40; else { s.lk = null; s.zi++; ev(s, 'go'); } }
  }
  // everybody down at once: catch your breath, then the same wave comes again
  if (s.mode === 'play' && !s.wo && DIF[s.ez].ko > 300 && s.pl.every(p => p.st === 'ko')) { s.wo = 240; ev(s, 'wipe'); }
  else if (s.wo && !--s.wo) {
    s.wp++; s.sh = []; for (const p of s.pl) { p.hp = 0; revive(s, p, 100); p.mp = Math.max(p.mp, 50); p.inv = 180; } ev(s, 'retry');
    const b = s.en.find(e => e.k === 'boss'); s.en = b ? [b] : []; if (b) { b.hp = Math.min(b.mh * [1, .68, .34][Math.min(2, b.ph)], b.hp + b.mh * .1); if (bossOpen(b)) { b.st = 'walk'; b.s = 0; b.cd = 150; } } else if (s.lk) s.lk.d = 70;
  }
  if (!s.lk) {
    const act = s.pl.filter(ctrl), L = act.length ? act : s.pl.filter(p => p.h).length ? s.pl.filter(p => p.h) : [s.pl[0]];
    const lim = z ? z.x : LEN - VW, t = L.reduce((a, p) => a + p.x, 0) / L.length - 112, mn = Math.min(...L.map(p => p.x)) - 14;
    s.cam = clamp(Math.min(t, mn), s.cam, Math.min(lim, s.cam + 3));
    for (const p of s.pl) p.x = clamp(p.x, s.cam + 12, s.cam + VW - 12);
  }
  if (s.mode === 'won') { s.wt++; if (s.wt === 150) for (const p of s.pl) { p.hp = 100; p.z = 0; p.vz = 0; setSt(p, 'win'); } if (s.wt < 140 && s.wt % 11 === 0) { const e = s.en.find(q => q.k === 'boss'); if (e) ev(s, 'boom', { id: s.wt, x: e.x + rnd(s) * 60 - 30, y: e.y + 2, z: rnd(s) * 80 }); } }
  s.ev = s.ev.filter(e => s.t - e.t < 16);
  return s;
}
export const pack = s => JSON.stringify(s, (k, v) => typeof v === 'number' && v % 1 ? Math.round(v * 100) / 100 : v);
