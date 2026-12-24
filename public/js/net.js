// Room connection. Messages are small JSON objects; see server.js for the other half.
export class Net {
  constructor(on) { this.on = on; this.ws = null; this.open = false; this.want = null; this.tries = 0; }
  connect(first) {
    this.want = first; const ws = this.ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws');
    const to = setTimeout(() => { if (ws === this.ws && !this.open) ws.close(); }, 9000);
    ws.onopen = () => { clearTimeout(to); this.open = true; this.tries = 0; if (this.want) this.send(this.want); };
    ws.onmessage = e => { if (ws !== this.ws) return; let m; try { m = JSON.parse(e.data); } catch { return; } this.on(m); };
    ws.onclose = () => { clearTimeout(to); if (ws !== this.ws) return; this.open = false; this.on({ t: 'closed' }); };
  }
  send(m) { if (this.ws && this.ws.readyState === 1) this.ws.send(JSON.stringify(m)); }
  close() { const w = this.ws; this.ws = null; this.open = false; if (w) try { w.close(); } catch { } }
}
