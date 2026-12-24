// Serves the game and runs the online rooms. One process, everything in memory.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import crypto from 'node:crypto'; import { fileURLToPath } from 'node:url'; import { WebSocketServer } from 'ws';
import { newGame, step, pack, setSS } from './public/js/sim.js';
const PORT = +process.env.PORT || 3000, ROOT = fileURLToPath(new URL('./public/', import.meta.url)), DEV = process.env.NODE_ENV !== 'production';
const TYPE = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
const files = new Map();
function load(dir = '') { for (const f of fs.readdirSync(path.join(ROOT, dir), { withFileTypes: true })) { const p = dir + '/' + f.name; if (f.isDirectory()) load(p); else { const b = fs.readFileSync(path.join(ROOT, p)), e = path.extname(p); files.set(p, { b, z: e === '.png' ? null : zlib.gzipSync(b, { level: 9 }), type: TYPE[e] || 'application/octet-stream', tag: '"' + crypto.createHash('sha1').update(b).digest('base64url') + '"' }); } } }
load();
// Every build gets its own folder, /b/<id>/..., which browsers and Cloudflare may keep forever. Pages are never kept, so nobody can mix old code with new art.
const BUILD = crypto.createHash('sha1').update([...files].sort((a, b) => a[0] < b[0] ? -1 : 1).map(([p, f]) => p + f.tag).join()).digest('hex').slice(0, 10);
function page(f) { f.b = Buffer.from(f.b.toString().replaceAll('%B%', BUILD)); f.z = zlib.gzipSync(f.b, { level: 9 }); return f; }
page(files.get('/index.html'));
function fresh(p) { if (p === '/test/gallery.js') return { b: fs.readFileSync(path.join(ROOT, '../test/gallery.js')), z: null, type: TYPE['.js'], tag: '"' + Date.now() + '"' }; const f = files.get(p); if (f) { f.b = fs.readFileSync(path.join(ROOT, p)); f.z = null; f.tag = '"' + crypto.createHash('sha1').update(f.b).digest('base64url') + '"'; if (p === '/index.html') page(f); } return f; }      // local edits show up on refresh
const server = http.createServer((q, r) => {
  let p; try { p = decodeURIComponent(new URL(q.url, 'http://x').pathname); } catch { r.writeHead(400).end(); return; }
  if (p === '/healthz') { r.writeHead(200, { 'content-type': 'application/json', 'cache-control': 'no-store' }).end(JSON.stringify({ ok: true, rooms: rooms.size, b: BUILD })); return; }
  if (q.method !== 'GET' && q.method !== 'HEAD') { r.writeHead(405).end(); return; } if (p === '/') p = '/index.html'; if (p === '/boot') p = '/boot.js';
  const v = /^\/b\/([0-9a-f]+)(?:~\d+)?(\/.+)$/.exec(p); if (v) { p = v[2]; if (!DEV && v[1] !== BUILD) { r.writeHead(503, { 'content-type': 'text/plain', 'cache-control': 'no-store' }).end('Updating'); return; } }
  const f = DEV ? fresh(p) : files.get(p); if (!f) { r.writeHead(404, { 'content-type': 'text/plain', 'cache-control': 'no-store' }).end('Not found'); return; }
  const h = { 'content-type': f.type, etag: f.tag, 'cache-control': DEV || p === '/index.html' || p === '/boot.js' ? 'no-store' : v ? 'public, max-age=31536000, immutable' : p.endsWith('.png') ? 'public, max-age=3600' : 'no-cache', 'x-content-type-options': 'nosniff', 'referrer-policy': 'no-referrer', vary: 'accept-encoding', 'content-security-policy': "default-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self' ws: wss:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'" };
  if (q.headers['if-none-match'] === f.tag) { r.writeHead(304, h).end(); return; } const gz = f.z && /\bgzip\b/.test(q.headers['accept-encoding'] || ''); if (gz) h['content-encoding'] = 'gzip'; const b = gz ? f.z : f.b; h['content-length'] = b.length; r.writeHead(200, h).end(q.method === 'HEAD' ? undefined : b);
});

// ---------------- rooms ----------------
const rooms = new Map(), CONS = 'BCDFGHJKLMNPQRSTVWXZ', MAXROOMS = 150, GRACE = 45000;
const wss = new WebSocketServer({ noServer: true, maxPayload: 1024, perMessageDeflate: { threshold: 256, zlibDeflateOptions: { level: 3, memLevel: 7 }, concurrencyLimit: 10 } });
server.on('upgrade', (q, s, head) => { let ok = q.url === '/ws' && wss.clients.size < 400; try { if (q.headers.origin && new URL(q.headers.origin).host !== q.headers.host) ok = false; } catch { ok = false; } if (!ok) { s.end('HTTP/1.1 403 Forbidden\r\n\r\n'); return; } wss.handleUpgrade(q, s, head, ws => wss.emit('connection', ws)); });
const send = (ws, m) => { if (ws && ws.readyState === 1) ws.send(typeof m === 'string' ? m : JSON.stringify(m)); };
const code = () => { for (; ;) { let c = ''; for (let i = 0; i < 4; i++) c += CONS[crypto.randomInt(20)]; if (!rooms.has(c)) return c; } };
const here = r => r.pl.filter(Boolean), online = r => here(r).filter(p => p.ws);
function tell(r) { const on = online(r); if (!on.includes(r.host)) r.host = on[0] || null; for (const p of on) send(p.ws, { t: 'room', code: r.code, you: p.c, token: p.token, st: r.st, host: r.host === p, ez: r.ez, pl: r.pl.map(q => q ? q.n : 0) }); }
function seat(r, p) { p.q = []; p.last = 0; p.seq = 0; p.heard = Date.now(); if (r.sim) { const h = r.sim.pl[p.c]; h.h = p.ws ? 1 : 0; h.idle = 0; if (p.ws && p.ss) { p.ss = false; if (!h.ss) setSS(r.sim, h, true); } } }
function join(ws, r, token) {
  let p = token && here(r).find(q => q.token === token); if (p) { if (p.ws && p.ws !== ws) { const old = p.ws; p.ws = null; old.room = null; old.close(); } }
  else { let c = r.pl.findIndex(q => !q); if (c < 0) c = r.pl.findIndex(q => !q.ws); if (c < 0) return send(ws, { t: 'err', m: 'That room is full.', x: 1 }); p = { c, token: crypto.randomBytes(12).toString('base64url'), n: [1, 2, 3].find(n => !here(r).some(q => q.n === n && q.c !== c)), ss: false }; r.pl[c] = p; }
  p.ws = ws; p.gone = 0; ws.room = r; ws.me = p; r.empty = 0; seat(r, p); tell(r); if (r.sim) shot(r);
}
function drop(ws, forGood) { const r = ws.room, p = ws.me; ws.room = ws.me = null; if (!r || !p || p.ws !== ws) return; p.ws = null; p.gone = Date.now(); if (forGood) r.pl[p.c] = null; if (r.sim) r.sim.pl[p.c].h = 0; if (!online(r).length) r.empty = Date.now(); tell(r); }
function begin(r) { r.st = 'play'; r.sim = newGame(crypto.randomInt(1, 1e9), r.pl.map(p => +!!p?.ws), r.ez); for (const p of here(r)) seat(r, p); r.acc = 0; tell(r); shot(r); }
function shot(r) { const g = pack(r.sim); for (const p of online(r)) if (p.ws.bufferedAmount < 60000) p.ws.send(`{"t":"s","a":${p.seq},"g":${g}}`); }
function tickRoom(r) {
  const inp = [0, 0, 0], now = Date.now(); for (const p of here(r)) { if (!p.ws) continue; if (p.q.length > 9) { const a = p.q.shift(); if (p.q[0]) p.q[0][1] |= a[1] & ~p.last & 112; } const n = p.q.shift(); if (n) { p.seq = n[0]; p.last = n[1]; } else if (now - p.heard > 500) p.last = 0; inp[p.c] = p.last; }
  step(r.sim, inp); if (r.sim.t % 4 === 0 && (r.sim.mode === 'play' || r.sim.wt < 420)) shot(r);
}
const on = {
  list(ws) { send(ws, { t: 'list', r: [...rooms.values()].filter(r => online(r).length && online(r).length < 3 && (r.st === 'lobby' || r.sim.mode === 'play')).slice(-5).reverse().map(r => ({ c: r.code, n: online(r).length, p: +(r.st === 'play') })) }); },
  create(ws, m) { if (ws.room) drop(ws, true); if (rooms.size >= MAXROOMS) return send(ws, { t: 'err', m: 'The North Pole is full. Try again soon!' }); const r = { code: code(), pl: [null, null, null], host: null, st: 'lobby', ez: m.easy === true, sim: null, acc: 0, empty: 0 }; rooms.set(r.code, r); join(ws, r); },
  join(ws, m) { if (ws.room) drop(ws, true); const r = rooms.get(String(m.code || '').toUpperCase().slice(0, 4)); if (!r) return send(ws, { t: 'err', m: "Can't find that room. It may have closed.", x: 1 }); join(ws, r, typeof m.token === 'string' ? m.token : null); },
  pick(ws, m, r, p) { const c = m.c | 0; if (r.st !== 'lobby' || c < 0 || c > 2 || r.pl[c]?.ws) return; r.pl[p.c] = null; p.c = c; r.pl[c] = p; tell(r); },
  start(ws, m, r, p) { if (r.st === 'lobby' && r.host === p) begin(r); }, again(ws, m, r, p) { if (r.host === p && r.sim?.mode === 'won') { r.st = 'lobby'; r.sim = null; for (let c = 0; c < 3; c++) if (r.pl[c] && !r.pl[c].ws) r.pl[c] = null; tell(r); } },
  easy(ws, m, r, p) { if (r.st === 'lobby' && r.host === p) { r.ez = m.on === true; tell(r); } },
  ss(ws, m, r, p) { p.ss = !!m.on; if (p.ss && r.sim?.mode === 'play') { p.ss = false; if (!r.sim.pl[p.c].ss) setSS(r.sim, r.sim.pl[p.c], true); } }, leave(ws) { drop(ws, true); },
  i(ws, m, r, p) { if (!r.sim || !Array.isArray(m.b) || m.b.length > 12) return; p.heard = Date.now(); let s = m.s | 0; for (const b of m.b) { if (s > (p.top || 0) || s === 1) { p.top = s; if (p.q.length < 60) p.q.push([s, b & 127]); } s++; } },
};
wss.on('connection', ws => {
  ws.alive = true; ws.n = 0; ws.on('pong', () => { ws.alive = true; }); ws.on('error', () => { }); ws.on('close', () => drop(ws, false));
  ws.on('message', d => { if (++ws.n > 90) { if (ws.n > 400) ws.terminate(); return; } let m; try { m = JSON.parse(d); } catch { return; } if (!m || typeof m !== 'object' || !Object.hasOwn(on, m.t)) return; const r = ws.room; if (!r && !['list', 'create', 'join'].includes(m.t)) return; try { on[m.t](ws, m, r, ws.me); } catch (e) { console.error(m.t, e); } });
});
let lastT = performance.now(); setInterval(() => { const n = performance.now(), dt = Math.min(250, n - lastT); lastT = n; for (const r of rooms.values()) if (r.st === 'play' && r.sim && !r.empty) { r.acc += dt; while (r.acc >= 1000 / 60) { r.acc -= 1000 / 60; try { tickRoom(r); } catch (e) { console.error('room', r.code, e); rooms.delete(r.code); for (const p of online(r)) p.ws.close(); break; } } } }, 8);
setInterval(() => { for (const ws of wss.clients) ws.n = 0; const now = Date.now(); for (const r of rooms.values()) { if (r.empty && now - r.empty > 60000) { rooms.delete(r.code); continue; } let ch = false; r.pl.forEach((p, c) => { if (p && !p.ws && now - p.gone > (r.st === 'lobby' ? 12000 : GRACE)) { r.pl[c] = null; ch = true; } }); if (ch) tell(r); } }, 1000).unref();
setInterval(() => { for (const ws of wss.clients) { if (!ws.alive) { ws.terminate(); continue; } ws.alive = false; ws.ping(); } }, 25000).unref();
server.listen(PORT, () => console.log('Sleigh the Year on http://localhost:' + PORT));
for (const s of ['SIGTERM', 'SIGINT']) process.on(s, () => { for (const ws of wss.clients) ws.close(1012); server.close(); setTimeout(() => process.exit(0), 300); });
