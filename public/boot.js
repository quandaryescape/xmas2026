// Loads the game from its own numbered folder, so code and art always come from the same update.
// If an update is landing at this very moment, wait a little and try again under a new address (a failed one may be remembered).
(() => {
  const el = document.currentScript, keep = v => { try { v ? sessionStorage.setItem('try', v) : sessionStorage.removeItem('try'); } catch { } };
  let n = 0; try { n = +sessionStorage.getItem('try') || 0; } catch { }
  el.dataset.n = n; import('/b/' + el.dataset.b + (n ? '~' + n : '') + '/js/main.js').then(() => keep(0), e => { console.error(e); if (e instanceof SyntaxError || n >= 8) { keep(0); return; } keep(n + 1); setTimeout(() => location.reload(), 1200 + n * 600); });
})();
