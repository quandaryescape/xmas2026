// Plays the whole year with bots and reports pacing. Fails if anyone gets stuck.
import { newGame, step, pack, B, FOE, SST } from '../public/js/sim.js';
import { SCENES, LEN, ZONES } from '../public/js/level.js';
import fs from 'node:fs'; import assert from 'node:assert';
const meta = JSON.parse(fs.readFileSync(new URL('../public/assets/meta.json', import.meta.url)));
for (const s of SCENES) assert.equal(meta.scenes[s.n][0], s.w, 'scene width ' + s.n);
for (const k in FOE) for (const f of k === 'boss' ? ['idle.0', 'slam.0', 'fly.3'] : ['walk.3', 'wind.0', 'atk.0', 'hurt.0', 'down.0']) assert(meta.sprites[`${k}.${f}`], `sprite ${k}.${f}`);
for (const s of SCENES) { for (const [w] of s.cam) for (const f of ['idle.1', 'cheer.1']) assert(meta.sprites[`${w}.${f}`], `sprite ${w}.${f}`); for (const w of s.h) for (const f of ['idle.1', 'cheer.1', 'throw.1', 'walk.3']) assert(meta.sprites[`${w}.${f}`], `sprite ${w}.${f}`); }
for (const k of ['drpepper', 'cocoa', 'pizza', 'greenie']) assert(meta.sprites[`item.${k}.0`], k);
function play(seed, humans, skill, easy) {
  const s = newGame(seed, humans, easy); let kos = 0, big = 0, sec = {}, ouch = 0;
  while (s.mode === 'play' && s.t < 60 * 60 * 40) {
    const inp = [0, 0, 0];
    humans.forEach((h, c) => { if (!h) return; const p = s.pl[c], e = s.en.filter(q => q.st !== 'dead' && q.x > s.cam && q.x < s.cam + 256).sort((a, b) => Math.abs(a.x - p.x) - Math.abs(b.x - p.x))[0];
      let b = 0; if (e) { const dx = e.x - p.x, dy = e.y - p.y; if (Math.abs(dx) > 24) b |= dx > 0 ? B.R : B.L; else if ((dx > 0 ? 1 : -1) !== p.f) b |= dx > 0 ? B.R : B.L; if (Math.abs(dy) > 5) b |= dy > 0 ? B.D : B.U; if (Math.abs(dx) < 34 && s.t % skill < 3) b |= B.A; if (p.mp >= 100 && s.t % 30 === 0) b |= B.S; } else b = B.R; inp[c] = b; });
    step(s, inp); for (const e of s.ev) if (e.t === s.t) { if (e.k === 'ko') kos++; if (e.k === 'ouch') ouch++; if (e.k === 'scene') sec[SCENES[e.a].n] = Math.round(s.t / 60); }
    if (s.t % 300 === 0) big = Math.max(big, pack(s).length); for (const p of s.pl) assert(Number.isFinite(p.x + p.y + p.z + p.hp));
  }
  return { mode: s.mode, min: +(s.t / 3600).toFixed(1), kos, ouch, big, zi: s.zi, sec, score: s.pl.map(p => p.ko).join('/') };
}
const t0 = Date.now(); let ticks = 0;
for (const easy of [true, false]) for (const [n, h, sk] of [['solo, slow masher', [1, 0, 0], 34], ['solo, quick', [0, 1, 0], 16], ['solo dog', [0, 0, 1], 24], ['two players', [1, 1, 0], 24], ['three players', [1, 1, 1], 24]]) { const r = play(n.length * 77, h, sk, easy); console.log(easy ? 'EASY  ' : 'NORMAL', n, JSON.stringify(r)); assert.equal(r.mode, 'won', n); ticks += r.min * 3600; }
console.log('us/tick', ((Date.now() - t0) * 1000 / ticks).toFixed(1), 'level', LEN, 'fights', ZONES.length);
// Konami code
const s = newGame(5); for (const k of [4, 4, 8, 8, 1, 2, 1, 2, 32, 16]) { step(s, [k, 0, 0]); step(s, [0, 0, 0]); } assert(s.pl[0].ss > 0); let left = 0; while (s.pl[0].ss) { step(s, [left % 50 < 25 ? B.R : B.L, 0, 0]); left++; } assert(Math.abs(left - SST) < 4, 'lasts 10 seconds'); assert(s.ev.some(e => e.k === 'ssoff')); console.log('konami ok, lasts', (left / 60).toFixed(1), 's');
// an abandoned pad must not stall the party
const q = newGame(9, [1, 0, 0]); for (let i = 0; i < 60 * 60 * 25 && q.mode === 'play'; i++) step(q, [0, 0, 0]); assert.equal(q.mode, 'won'); console.log('idle player finishes at', (q.t / 3600).toFixed(1), 'min');
