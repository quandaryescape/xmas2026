// Chip-tune carols (all public domain) and synthesized sound effects.
let ac, master, mus, sfxB, noise, timer, song = null, pos = 0, next = 0, p25, p12, on = true, mOn = true;
const SONGS = {
  deck: { bpm: 152, m: 'C56 A#42 A44 G44 F44 G44 A44 F44 G42 A42 A#42 G42 A46 G42 F44 E44 F48 C56 A#42 A44 G44 F44 G44 A44 F44 G42 A42 A#42 G42 A46 G42 F44 E44 F48 G46 A42 A#44 G44 A46 A#42 C54 G44 A42 B42 C54 D52 E52 F54 E54 D54 C58 C56 A#42 A44 G44 F44 G44 A44 F44 D52 D52 D52 D52 C56 A#42 A44 G44 F48',
    c: 'F F F F C F F/C F F F F F C F F/C F C C F C F F G C F F F F A# F F/C F' },
  jingle: { bpm: 184, m: 'B44 B44 B48 B44 B44 B48 B44 D54 G46 A42 B416 C54 C54 C56 C52 C54 B44 B44 B42 B42 B44 A44 A44 B44 A48 D58 B44 B44 B48 B44 B44 B48 B44 D54 G46 A42 B416 C54 C54 C56 C52 C54 B44 B44 B42 B42 D54 D54 C54 A44 G416 D44 B44 A44 G44 D412 D42 D42 D44 B44 A44 G44 E416 E44 C54 B44 A44 F#416 D54 D54 C54 A44 B416 D44 B44 A44 G44 D416 D44 B44 A44 G44 E412 E44 E44 C54 B44 A44 D54 D54 D54 D54 E54 D54 C54 A44 G48 D58',
    c: 'G G G G G G G G C C G G A A D D G G G G G G G G C C G G D D G G G G G G G G C C C C D D D D G G G G G G G G C C C C D D D D G D' },
  godrest: { bpm: 164, m: 'R12 E44 E44 B44 B44 A44 G44 F#44 E44 D44 E44 F#44 G44 A44 B412 E44 E44 B44 B44 A44 G44 F#44 E44 D44 E44 F#44 G44 A44 B412 B44 C54 A44 B44 C54 D54 E54 B44 A44 G44 E44 F#44 G44 A48 G44 A44 B48 C54 B44 B44 A44 G44 F#44 E48 G42 F#42 E44 A48 G44 A44 B44 C54 D54 E54 B44 A44 G44 F#44 E416',
    c: 'Em Em Em Em Em Bm Em C B B Em Em Em Bm Em C B B Am Am G G Em D D D G G B B Em Em Am Am G G B B Em Em' },
  joy: { bpm: 150, m: 'D58 C#56 B42 A412 G44 F#48 E48 D412 A44 B412 B44 C#512 C#54 D512 D54 D54 C#54 B44 A44 A46 G42 F#44 D54 D54 C#54 B44 A44 A46 G42 F#44 F#44 F#44 F#44 F#44 F#42 G42 A412 G42 F#42 E44 E44 E44 E42 F#42 G412 F#42 E42 D44 D58 B44 A46 G42 F#44 G44 F#48 E48 D416',
    c: 'D D D D D A D D G G A A D D D D D D D D D D D D D D A A A A D G D D D A D D' },
  wences: { bpm: 168, m: 'G44 G44 G44 A44 G44 G44 D48 E44 D44 E44 F#44 G48 G48 G44 G44 G44 A44 G44 G44 D48 E44 D44 E44 F#44 G48 G48 D54 C54 B44 A44 B44 A44 G48 E44 D44 E44 F#44 G48 G48 D44 D44 E44 F#44 G44 G44 A48 D54 C54 B44 A44 G48 C58 G416',
    c: 'G G G D C D G G G G G D C D G G G G G G C D G G D D G D G D G C G G' },
  carol: { bpm: 196, bar: 12, m: 'A#44 A42 A#42 G44 A#44 A42 A#42 G44 A#44 A42 A#42 G44 A#44 A42 A#42 G44 A#44 A42 A#42 G44 A#44 A42 A#42 G44 A#44 A42 A#42 G44 A#44 A42 A#42 G44 D54 C52 D52 A#44 D54 C52 D52 A#44 D54 C52 D52 A#44 D54 C52 D52 A#44 G54 G52 F52 D#52 D52 C54 C52 D52 D#52 D52 C54 C52 A#42 A42 G42 D44 D42 E42 F#42 G42 A44 A#42 A42 G44 A#44 A42 A#42 G44 A#44 A42 A#42 G44 D42 E42 F#42 G42 A42 A#42 C52 D52 C54 A#44 D42 E42 F#42 G42 A42 A#42 C52 D52 C54 A#44 A#44 A42 A#42 G44 A#44 A42 A#42 G44',
    c: 'Gm Gm F F D# D# D D Gm Gm F F D# D# D D Gm Gm F F D# D# D D C C Cm Cm Cm Cm D D D D Gm Gm Gm Gm D D Gm Gm D D Gm Gm Gm Gm D D' },
  wish: { bpm: 176, bar: 12, m: 'R8 D44 G44 G42 A42 G42 F#42 E44 E44 E44 A44 A42 B42 A42 G42 F#44 D44 D44 B44 B42 C52 B42 A42 G44 E44 D42 D42 E44 A44 F#44 G48 D44 G44 G44 G44 F#48 F#44 G44 F#44 E44 D48 A44 B44 A44 G44 D54 D44 D42 D42 E44 A44 F#44 G412',
    c: 'G G G G C C A A D D B B Em Em C D G G G G D D A A D D G G D D C D G G' },
};
const STEP = { C: 0, 'C#': 1, D: 2, 'D#': 3, E: 4, F: 5, 'F#': 6, G: 7, 'G#': 8, A: 9, 'A#': 10, B: 11 };
const hz = n => 440 * 2 ** ((n - 69) / 12);
for (const s of Object.values(SONGS)) {
  s.notes = new Map(); let t = 0; for (const q of s.m.split(' ')) { const m = /^([A-GR]#?)([1-7])?(\d+)$/.exec(q[0] === 'R' ? 'R' + q.slice(1) : q); if (q[0] === 'R') { t += +q.slice(1); continue; } s.notes.set(t, [STEP[m[1]] + 12 * (+m[2] + 1), +m[3]]); t += +m[3]; }
  s.len = t; s.half = (s.bar || 16) / 2; s.ch = s.c.split(' ').map(c => c.split('/').map(k => { const min = k.endsWith('m'); return [STEP[min ? k.slice(0, -1) : k], min ? 3 : 4]; }));
}
export function initAudio() {
  if (ac) { if (ac.state !== 'running') ac.resume().catch(() => { }); return; }
  const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return; ac = new AC({ latencyHint: 'interactive' });
  const cp = ac.createDynamicsCompressor(); cp.threshold.value = -14; cp.connect(ac.destination); master = ac.createGain(); master.gain.value = on ? .9 : 0; master.connect(cp);
  mus = ac.createGain(); mus.gain.value = .34; mus.connect(master); sfxB = ac.createGain(); sfxB.gain.value = .55; sfxB.connect(master);
  const pulse = d => { const n = 24, re = new Float32Array(n), im = new Float32Array(n); for (let k = 1; k < n; k++) { re[k] = Math.sin(2 * Math.PI * k * d) / (k * Math.PI); im[k] = (1 - Math.cos(2 * Math.PI * k * d)) / (k * Math.PI); } return ac.createPeriodicWave(re, im); };
  p25 = pulse(.25); p12 = pulse(.125); noise = ac.createBuffer(1, ac.sampleRate, ac.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  ac.resume().catch(() => { }); timer = setInterval(sched, 40);
  document.addEventListener('visibilitychange', () => { if (document.hidden) ac.suspend(); else ac.resume().catch(() => { }); });
}
function tone(f, t, d, v, w, out = mus, f2) { const o = ac.createOscillator(), g = ac.createGain(); if (typeof w === 'string') o.type = w; else o.setPeriodicWave(w); o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + d); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + .006); g.gain.setValueAtTime(v * .8, t + d * .6); g.gain.exponentialRampToValueAtTime(.0008, t + d); o.connect(g).connect(out); o.start(t); o.stop(t + d + .02); }
function hiss(t, d, v, hp, out = mus, lp) { const s = ac.createBufferSource(), g = ac.createGain(), f = ac.createBiquadFilter(); s.buffer = noise; f.type = lp ? 'lowpass' : 'highpass'; f.frequency.setValueAtTime(hp, t); if (lp) f.frequency.exponentialRampToValueAtTime(lp, t + d); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.0008, t + d); s.connect(f).connect(g).connect(out); s.start(t, Math.random() * .5, d + .02); }
function sched() {
  if (!song || !mOn || ac.state !== 'running') { if (ac.currentTime > next) next = ac.currentTime + .05; return; }
  const s = SONGS[song], six = 60 / s.bpm / 4 * 1.0; if (next < ac.currentTime) next = ac.currentTime + .03;
  while (next < ac.currentTime + .16) {
    const p = pos % s.len, n = s.notes.get(p), hi = Math.floor(p / s.half), hs = p % s.half, cs = s.ch[hi % s.ch.length], [root, th] = cs[cs.length > 1 && hs >= s.half / 2 ? 1 : 0], alt = Math.floor(pos / s.len) % 2, hard = song === 'carol' || song === 'godrest';
    if (n) { tone(hz(n[0] + (alt && song !== 'carol' ? 0 : 0)), next, six * n[1] * .92, .34, p25); tone(hz(n[0] + (alt ? 12 : 0)), next + six * 1.5, six * n[1] * .7, .07, p12); if (alt) tone(hz(n[0] - 12), next, six * n[1] * .9, .1, p25); }
    if (hs % 4 === 0) tone(hz(36 + root + (hs % 8 === 4 ? 7 : 0) - (root > 7 ? 12 : 0)), next, six * 3.4, .5, 'triangle'); else if (hard && hs % 2 === 0) tone(hz(48 + root - (root > 7 ? 12 : 0)), next, six * 1.6, .34, 'triangle');
    if (p % 2 === 0) tone(hz(60 + root + [0, th, 7, 12][(p / 2) % 4]), next, six * 1.7, .075, p12);
    const beat = p % (s.half * 2); if (s.bar === 12 ? beat === 0 : beat % 8 === 0) tone(130, next, .11, .7, 'sine', mus, 42); if (s.bar === 12 ? beat === 4 || beat === 8 : beat % 8 === 4) hiss(next, .1, .2, 1600); if (p % 2 === 0) hiss(next, .03, p % 4 === 2 ? .09 : .045, 8000);
    if (!hard && p % 4 === 0) tone(4200, next, .05, .025, 'square');      // sleigh bells
    pos++; next += six;
  }
}
export function music(k) { if (song === k) return; song = k; pos = 0; if (ac) next = ac.currentTime + .08; }
export function toggleSound() { on = !on; if (master) master.gain.value = on ? .9 : 0; return on; }
export const soundOn = () => on;
const seq = (a, d, v = .3, w = p25) => a.forEach((n, i) => n && tone(hz(n), ac.currentTime + i * d, d * 1.5, v, w, sfxB));
export function sfx(k, a) {
  if (!ac || !on || ac.state !== 'running') return; const t = ac.currentTime, T = (f, d, v, w, f2, dt = 0) => tone(f, t + dt, d, v, w, sfxB, f2), H = (d, v, f, lp, dt = 0) => hiss(t + dt, d, v, f, sfxB, lp);
  switch (k) {
    case 'swing': H(.08, .16, 1800); break;
    case 'hit': a ? (T(190, .16, .6, 'square', 50), H(.16, .6, 2600, 300)) : (T(260, .08, .4, 'square', 90), H(.08, .45, 3200, 700)); break;
    case 'die': T(420, .22, .25, p25, 90); break; case 'launch': T(240, .2, .2, p25, 620); break;
    case 'ouch': T(200, .16, .4, 'sawtooth', 80); H(.1, .3, 1800, 400); break;
    case 'jump': T(260, .15, .22, p25, 640); break; case 'land': H(.05, .16, 500, 200); break; case 'thud': T(90, .13, .5, 'sine', 40); H(.08, .2, 600, 150); break;
    case 'item': seq([76, 81, 88], .06); break; case 'heal': seq([72, 76, 79, 84], .06, .2, 'triangle'); break; case 'coin': seq([83, 88], .07, .2); break;
    case 'special': seq([60, 64, 67, 72, 76, 79], .05); break; case 'zap': for (let i = 0; i < 5; i++) T(900 + (i % 2) * 700, .05, .3, 'sawtooth', 200, i * .05); H(.3, .4, 3000); break;
    case 'zoom': T(200, .5, .25, 'sawtooth', 1400); break; case 'yip': T(680, .07, .3, p25, 1100); T(900, .09, .3, p25, 500, .07); break;
    case 'slam': T(120, .5, .9, 'sine', 28); H(.45, .8, 1200, 90); break; case 'boom': T(140, .32, .7, 'sine', 35); H(.3, .6, 2400, 150); break;
    case 'laser': T(1500, .6, .3, 'sawtooth', 240); T(1480, .6, .3, 'square', 200); break; case 'wind': T(520, .07, .1, 'square'); break; case 'print': T(1100, .04, .12, 'square'); T(1400, .05, .12, 'square', 0, .05); break;
    case 'ki': T(1300, .22, .3, p12, 300); break; case 'ss': T(90, 1.1, .5, 'sawtooth', 700); H(1.1, .35, 900); seq([60, 67, 72, 76, 79, 84, 88, 91], .09, .24); break;
    case 'memory': seq([67, 72, 76, 79, 76, 79, 84], .09, .28); break; case 'go': seq([79, 0, 79, 84], .08, .22); break; case 'sel': seq([79, 84], .05, .25); break; case 'move': T(640, .04, .16, 'square'); break; case 'no': T(160, .16, .3, 'square', 110); break;
    case 'revive': seq([60, 67, 72], .08, .25); break; case 'lock': T(700, .05, .3, 'square'); T(350, .08, .35, 'square', 200, .07); break; case 'snore': T(110, .35, .16, 'sawtooth', 70); break; case 'pop': H(.06, .25, 2200, 600); break;
    case 'ho': for (let i = 0; i < 3; i++) { T(150, .2, .5, 'sawtooth', 95, i * .28); T(75, .2, .5, 'square', 50, i * .28); } break; case 'win': seq([67, 67, 67, 72, 0, 79, 0, 84], .11, .3); break;
  }
}
