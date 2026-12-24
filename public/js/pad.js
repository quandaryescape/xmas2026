// Input: the on-screen Game Boy buttons and the keyboard both end up as one set of bits.
export const BTN = { L: 1, R: 2, U: 4, D: 8, A: 16, J: 32, S: 64, ST: 128, SE: 256 };
const KEYS = { ArrowLeft: 1, ArrowRight: 2, ArrowUp: 4, ArrowDown: 8, KeyA: 1, KeyD: 2, KeyW: 4, KeyS: 8, KeyZ: 16, KeyJ: 16, KeyX: 32, KeyK: 32, Space: 32, KeyB: 32, KeyC: 64, KeyL: 64, Enter: 128, KeyP: 128, Escape: 128, KeyM: 256 };
let keys = new Set(), touch = new Map(), R = {}, q = [], now = 0;      // q: every change in order, one per tick, so fast taps are never lost
export const hooks = { type: null, first: null, kb9: () => false };
const $ = id => document.getElementById(id);
const held = () => { let b = 0; for (const k of keys) b |= typeof k === 'number' ? k : KEYS[k] || 0; for (const v of touch.values()) b |= v.b; return b; };
const changed = () => { const b = held(); if (b !== (q.length ? q[q.length - 1] : now)) { q.push(b); if (q.length > 24) q.shift(); } };
export function bits() { if (q.length) now = q.shift(); return now; }
export function clearKeys() { keys.clear(); touch.clear(); q = []; now = 0; paint(); }
export function measure() { for (const k of ['dpad', 'bA', 'bB', 'bS', 'bSt', 'bSe']) { const r = $(k).getBoundingClientRect(); R[k] = { x: r.left + r.width / 2, y: r.top + r.height / 2, r: Math.max(r.width, r.height) / 2, w: r.width }; } }
function at(x, y, zone) {
  const d = R.dpad, dx = x - d.x, dy = y - d.y, dist = Math.hypot(dx, dy);
  if (zone === 'd' || !zone && dist < d.r * 1.35) { if (dist < d.r * .16) return ['d', 0]; const a = Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) & 7; return ['d', [2, 10, 8, 9, 1, 5, 4, 6][a]]; }
  let best = null, bd = 1e9; for (const [k, b] of [['bA', 16], ['bB', 32], ['bS', 64], ['bSt', 128], ['bSe', 256]]) { const small = b > 64; if (zone === 'b' && small || zone === 's' && !small) continue; const q = Math.hypot(x - R[k].x, y - R[k].y) / R[k].r; if (q < bd) bd = q, best = [small ? 's' : 'b', b]; }
  return best && bd < (zone ? 3 : 1.75) ? best : [zone || null, 0];
}
let shown = -1; function paint() { let b = 0; for (const v of touch.values()) b |= v.b; if (b === shown) return; shown = b; for (const [k, m] of [['bA', 16], ['bB', 32], ['bS', 64], ['bSt', 128], ['bSe', 256]]) $(k).classList.toggle('on', !!(b & m)); $('dpad').dataset.d = (b & 1 ? 'l' : '') + (b & 2 ? 'r' : '') + (b & 4 ? 'u' : '') + (b & 8 ? 'd' : ''); }
export function initPad() {
  const pad = $('pad'), upd = (e, down) => { const o = touch.get(e.pointerId); if (!down && !o) return; const [z, b] = at(e.clientX, e.clientY, o?.z); if (!z) return; if (b & ~(o?.b || 0) && navigator.userActivation?.hasBeenActive) navigator.vibrate?.(7); touch.set(e.pointerId, { z, b }); changed(); paint(); };
  pad.addEventListener('pointerdown', e => { if (e.target.closest('a')) return; e.preventDefault(); hooks.first?.(); try { pad.setPointerCapture(e.pointerId); } catch { } upd(e, true); });
  pad.addEventListener('pointermove', e => upd(e, false)); for (const k of ['pointerup', 'pointercancel', 'lostpointercapture']) pad.addEventListener(k, e => { touch.delete(e.pointerId); changed(); paint(); });
  for (const k of ['touchstart', 'touchmove', 'touchend']) document.addEventListener(k, e => { if (!e.target.closest?.('a')) e.preventDefault(); }, { passive: false });      // no scroll, zoom or callouts
  for (const k of ['contextmenu', 'gesturestart', 'dblclick', 'selectstart']) document.addEventListener(k, e => e.preventDefault());
  addEventListener('touchend', () => hooks.first?.()); addEventListener('pointerup', () => hooks.first?.());
  addEventListener('keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey) return; hooks.first?.(); if (hooks.type && !e.repeat && hooks.type(e)) { e.preventDefault(); return; }
    if (KEYS[e.code]) { e.preventDefault(); const lit = e.code === 'KeyA' && hooks.kb9(); if (!e.repeat) { keys.add(lit ? 16 : e.code); changed(); if (lit) { keys.delete(16); changed(); } } }
  });
  addEventListener('keyup', e => { keys.delete(e.code); changed(); }); addEventListener('blur', clearKeys);
}
