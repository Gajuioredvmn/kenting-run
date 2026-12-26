// ===================== online: up to 8 cars on the same road, over WebRTC, met through the PeerJS cloud =====================
// One player opens a room and gets a six-letter code; the others join with it. The host's browser relays everyone's
// position to everyone else a dozen times a second over unreliable data channels; the lobby, the start and the
// results go over a reliable one. Only the signalling (the handshake) touches a server — the PeerJS public one,
// spoken to directly over its WebSocket protocol — after that the phones talk to each other.
const NET_CFG = Object.assign({ host: '0.peerjs.com', port: 443, path: '/', secure: true, key: 'peerjs' }, window.__krPeerCfg || {});
const NET_CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const NET = {
  forks: {}, on: false, host: false, code: '', id: '', ws: null, hb: 0, peers: new Map(), phase: 'idle', err: '', status: '',
  me: { name: '', avatar: '', avatarKind: 'face', car: 0, img: null }, results: [], startAt: 0, lastSend: 0, seq: 0, onLobby: null, joinT: 0,
};
function netCode() { let c = ''; for (let i = 0; i < 6; i++) c += NET_CODE_CHARS[Math.floor(Math.random() * NET_CODE_CHARS.length)]; return c; }
function netToken() { return Math.random().toString(36).slice(2, 12); }
function netMe() { NET.me.name = (SET.name || '').trim() || ('車手' + Math.floor(Math.random() * 90 + 10)); NET.me.avatar = SET.avatar || ''; NET.me.avatarKind = SET.avatarKind || 'face'; NET.me.car = UI.sel; }
// ---------- signalling ----------
function netSignal(id, cb) {
  const url = (NET_CFG.secure ? 'wss' : 'ws') + '://' + NET_CFG.host + ':' + NET_CFG.port + NET_CFG.path + 'peerjs?key=' + NET_CFG.key + '&id=' + encodeURIComponent(id) + '&token=' + netToken() + '&version=1.5.4';
  let ws;
  try { ws = new WebSocket(url); } catch (e) { cb.error('連不上配對伺服器'); return null; }
  NET.ws = ws; NET.id = id;
  ws.onopen = () => { NET.hb = setInterval(() => { if (ws.readyState === 1) ws.send(JSON.stringify({ type: 'HEARTBEAT' })); }, 5000); };
  ws.onmessage = (ev) => { let m; try { m = JSON.parse(ev.data); } catch (e) { return; } if (m.type === 'OPEN') cb.open(); else if (m.type === 'ID-TAKEN') cb.taken(); else if (m.type === 'ERROR') cb.error((m.payload && m.payload.msg) || 'signalling error'); else if (m.type === 'LEAVE' || m.type === 'EXPIRE') cb.leave(m.src); else if (m.type === 'OFFER' || m.type === 'ANSWER' || m.type === 'CANDIDATE') cb.sig(m); };
  ws.onerror = () => cb.error('配對伺服器連線失敗');
  ws.onclose = () => { clearInterval(NET.hb); if (NET.on && NET.phase === 'lobby') cb.error('配對伺服器斷線'); };
  return ws;
}
function netSend(msg) { if (NET.ws && NET.ws.readyState === 1) NET.ws.send(JSON.stringify(msg)); }
// STUN to find each other, and a public relay for the phones whose carriers hide them behind symmetric NAT
const RTC_CFG = { iceServers: [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun1.l.google.com:19302'] }, { urls: ['turn:openrelay.metered.ca:80', 'turn:openrelay.metered.ca:443', 'turns:openrelay.metered.ca:443'], username: 'openrelayproject', credential: 'openrelayproject' }] };
// ---------- peers ----------
function netPeer(id) {
  let P = NET.peers.get(id);
  if (P) return P;
  P = { id, pc: null, ctl: null, st: null, name: '', avatar: '', avatarKind: 'face', img: null, car: 0, host: false, ready: false, state: null, prev: null, rt: 0, fx: null, wasAhead: false, fin: null, spr: null, conn: 'new' };
  NET.peers.set(id, P);
  return P;
}
function netDrop(id) { const P = NET.peers.get(id); if (!P) return; try { if (P.pc) P.pc.close(); } catch (e) { /* gone */ } NET.peers.delete(id); netLobbyChanged(); }
function netWire(P, pc, connId) {
  P.pc = pc; P.connId = connId;
  pc.onicecandidate = (e) => { if (e.candidate) netSend({ type: 'CANDIDATE', dst: P.id, payload: { candidate: e.candidate, type: 'data', connectionId: connId } }); };
  // 'disconnected' is often a passing thing on a phone (a network change, a tab put aside for a moment): wait before
  // giving up on it; 'failed' and 'closed' are final
  pc.onconnectionstatechange = () => {
    const st = pc.connectionState; P.conn = st;
    // never got through at all: that is the network between the two phones, not a drop
    const gone = () => { if (NET.host || P.host) netDrop(P.id); if (P.host) { NET.err = P.opened ? '和房主斷線了（房主的手機要保持亮著、頁面在前面）' : '連不上房主：兩邊的網路擋住了直連。兩台連同一個 Wi-Fi 最穩；用行動網路的話換一台開房間試試'; NET.lost = true; NET.status = ''; netLobbyChanged(); } };
    clearTimeout(P.discTO);
    if (st === 'failed' || st === 'closed') gone();
    else if (st === 'disconnected') { P.discTO = setTimeout(() => { if (P.pc === pc && pc.connectionState === 'disconnected') gone(); }, 8000); if (P.host) { NET.status = '和房主的連線不穩，等一下…'; netLobbyChanged(); } }
    else if (st === 'connected' && P.host) { NET.status = ''; netLobbyChanged(); }
  };
  pc.ondatachannel = (e) => netChannel(P, e.channel);
}
const NET_PART = 12000;   // a photo does not fit one data-channel message: it goes in parts, reassembled on the other side
function netChannel(P, ch) {
  if (ch.label === 'ctl') P.ctl = ch; else P.st = ch;
  ch.onmessage = (e) => {
    let m; try { m = JSON.parse(e.data); } catch (err) { return; }
    if (m.t === 'part') {
      const q = P.parts || (P.parts = {}), r = q[m.id] || (q[m.id] = { n: m.n, got: 0, d: new Array(m.n) });
      if (m.i >= 0 && m.i < r.n && r.d[m.i] == null) { r.d[m.i] = String(m.d); r.got++; }
      if (r.got === r.n) { delete q[m.id]; try { m = JSON.parse(r.d.join('')); } catch (err) { return; } } else return;
    }
    netOnMsg(P, m);
  };
  ch.onopen = () => { if (ch.label === 'ctl') P.opened = true; if (ch.label === 'ctl' && !NET.host) { netMe(); netCtl(P, { t: 'hello', name: NET.me.name, avatar: NET.me.avatar, avatarKind: NET.me.avatarKind, car: NET.me.car, look: netLook() }); } };
}
// the colours and the plate a car wears, sent along so the others see it as its owner painted it
function netLook() { const L = carLook(CARS[NET.me.car].id); return { c1: L.c1, c2: L.c2, plate: L.plate, neon: L.neon }; }
function netLookIn(L) { if (!L || typeof L !== 'object') return null; const n = (v) => (Number.isFinite(v) ? clamp(v | 0, 0, 0xffffff) : 0x808080); return { c1: n(L.c1), c2: n(L.c2), plate: String(L.plate || '').slice(0, 8), neon: n(L.neon || 0) }; }
function netCtl(P, m) {
  try {
    if (!P.ctl || P.ctl.readyState !== 'open') return;
    const s = JSON.stringify(m);
    if (s.length <= NET_PART) { P.ctl.send(s); return; }
    const id = Math.random().toString(36).slice(2, 8), n = Math.ceil(s.length / NET_PART);
    for (let i = 0; i < n; i++) P.ctl.send(JSON.stringify({ t: 'part', id, i, n, d: s.slice(i * NET_PART, (i + 1) * NET_PART) }));
  } catch (e) { /* dropped */ }
}
function netSt(P, m) { try { if (P.st && P.st.readyState === 'open') P.st.send(JSON.stringify(m)); } catch (e) { /* dropped */ } }
function netAll(m, except) { for (const P of NET.peers.values()) if (P !== except) netCtl(P, m); }
// ---------- host ----------
function netHost() {
  netLeave(); netMe();
  NET.on = true; NET.host = true; NET.phase = 'lobby'; NET.err = ''; NET.code = netCode(); NET.status = '開房間中…'; netWake(true);
  const open = () => netSignal('kr-' + NET.code, {
    open() { NET.status = ''; netLobbyChanged(); },
    taken() { NET.code = netCode(); try { NET.ws.close(); } catch (e) { /* retry */ } open(); },
    error(msg) { NET.err = msg; netLobbyChanged(); },
    leave(src) { netDrop(src); },
    sig(m) {
      const P = netPeer(m.src);
      if (m.type === 'OFFER') {
        const pc = new RTCPeerConnection(RTC_CFG); netWire(P, pc, m.payload.connectionId);
        pc.setRemoteDescription(m.payload.sdp).then(() => pc.createAnswer()).then((a) => pc.setLocalDescription(a).then(() => a)).then((a) => netSend({ type: 'ANSWER', dst: P.id, payload: { sdp: a, type: 'data', connectionId: m.payload.connectionId, browser: 'kr' } })).catch(() => netDrop(P.id));
      } else if (m.type === 'CANDIDATE' && P.pc) P.pc.addIceCandidate(m.payload.candidate).catch(() => { /* late */ });
    },
  });
  open();
  netLobbyChanged();
}
// ---------- joining ----------
function netJoin(code) {
  netLeave(); netMe();
  code = (code || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
  if (code.length !== 6) { NET.err = '房號是 6 個字'; netLobbyChanged(); return; }
  NET.on = true; NET.host = false; NET.phase = 'lobby'; NET.err = ''; NET.code = code; NET.status = '連線中…'; NET.joinT = G.t; netWake(true);
  clearTimeout(NET.joinTO); NET.joinTO = setTimeout(() => { const P = [...NET.peers.values()].find((q) => q.host); if (NET.on && !NET.host && !(P && P.ctl && P.ctl.readyState === 'open')) { NET.err = '連不上房主：房號打錯，或是兩邊的網路擋住了直連（兩台連同一個 Wi-Fi 最穩）'; NET.status = ''; NET.lost = true; netLobbyChanged(); } }, 15000);
  const hostId = 'kr-' + code, P = netPeer(hostId); P.host = true;
  netSignal('krp-' + netToken(), {
    open() {
      const pc = new RTCPeerConnection(RTC_CFG), connId = 'dc_' + netToken(); netWire(P, pc, connId);
      netChannel(P, pc.createDataChannel('ctl', { ordered: true }));
      netChannel(P, pc.createDataChannel('st', { ordered: false, maxRetransmits: 0 }));
      pc.createOffer().then((o) => pc.setLocalDescription(o).then(() => o)).then((o) => netSend({ type: 'OFFER', dst: hostId, payload: { sdp: o, type: 'data', connectionId: connId, label: 'kr', serialization: 'json', reliable: true, browser: 'kr' } })).catch(() => { NET.err = '建立連線失敗'; netLobbyChanged(); });
    },
    taken() { NET.err = '請再試一次'; netLobbyChanged(); },
    error(msg) { NET.err = /Could not connect|not found|does not exist/i.test(msg) ? '找不到這個房號' : msg; netLobbyChanged(); },
    leave(src) { if (src === hostId) { NET.err = '房主離開了'; NET.phase = 'idle'; netLobbyChanged(); } },
    sig(m) {
      if (m.src !== hostId || !P.pc) return;
      if (m.type === 'ANSWER') P.pc.setRemoteDescription(m.payload.sdp).catch(() => { NET.err = '連線失敗'; netLobbyChanged(); });
      else if (m.type === 'CANDIDATE') P.pc.addIceCandidate(m.payload.candidate).catch(() => { /* late */ });
    },
  });
  netLobbyChanged();
}
// the screen stays on while online: a phone that locks drops the connection for everyone
function netWake(on) {
  if (!navigator.wakeLock) return;
  if (!on) { if (NET.wake) { NET.wake.release().catch(() => {}); NET.wake = null; } return; }
  if (NET.wake) return;
  navigator.wakeLock.request('screen').then((w) => { NET.wake = w; w.addEventListener('release', () => { NET.wake = null; }); }).catch(() => {});
}
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && NET.on) netWake(true); });
function netLeave() {
  clearTimeout(NET.joinTO); netWake(false); NET.lost = false;
  if (NET.ws) { try { NET.ws.close(); } catch (e) { /* closing */ } }
  clearInterval(NET.hb);
  for (const P of NET.peers.values()) { try { if (P.pc) P.pc.close(); } catch (e) { /* gone */ } }
  NET.peers.clear(); NET.on = false; NET.host = false; NET.phase = 'idle'; NET.ws = null; NET.err = ''; NET.status = ''; NET.results = []; NET.code = '';
}
// ---------- the lobby: who is here ----------
// the grid: everyone sorts the same ids the same way, so each phone puts itself in its own slot (the host, 'kr-…', first)
function netSlot() { const ids = [NET.id || 'me', ...NET.peers.keys()].sort(); const i = ids.indexOf(NET.id || 'me'); return i < 0 ? 0 : i; }
// where everyone is along the whole road: stage depth plus the share of this stage, for the running order
function netProgress(p, s) { const n = courseLayout().nodes[p.id]; return (n ? n.row : 0) + clamp(s / p.L, 0, 1); }
function netRank() { if (!NET.on || NET.phase !== 'race') return null; const me = netProgress(PC.piece, PC.s); let r = 1, n = 1; for (const P of NET.peers.values()) { if (!P.name) continue; n++; if (P.fin && P.fin.time != null && !(NET.myFin && NET.myFin.time != null)) { r++; continue; } if (P.dp && netProgress(P.dp, P.ds) > me) r++; } return [r, n]; }
function netPlayers() {
  const list = [{ id: NET.id || 'me', me: true, name: NET.me.name, avatar: NET.me.avatar, avatarKind: NET.me.avatarKind, car: NET.me.car, look: netLook(), host: NET.host, fin: NET.myFin || null }];
  for (const P of NET.peers.values()) if (P.name) list.push({ id: P.id, me: false, name: P.name, avatar: P.avatar, avatarKind: P.avatarKind, car: P.car, look: P.look, host: P.host, fin: P.fin });
  return list;
}
function netLobbyChanged() { if (NET.onLobby) NET.onLobby(); if (NET.host) netAll({ t: 'lobby', players: netPlayers().map((q) => ({ id: q.id, name: q.name, avatar: q.avatar, avatarKind: q.avatarKind, car: q.car, look: q.look, host: q.host, fin: q.fin })) }); }
function netSetCar(i) { NET.me.car = i; carArt(CARS[i].id); if (NET.host) netLobbyChanged(); else for (const P of NET.peers.values()) netCtl(P, { t: 'car', car: i, look: netLook() }); }
// ---------- messages ----------
function netOnMsg(P, m) {
  if (m.t === 'hello') { P.name = String(m.name || '').slice(0, 10); P.avatar = typeof m.avatar === 'string' && m.avatar.length < 600000 && /^data:image\/(png|jpeg);base64,/.test(m.avatar) ? m.avatar : ''; P.avatarKind = m.avatarKind === 'thing' ? 'thing' : 'face'; P.car = clamp(m.car | 0, 0, CARS.length - 1); P.look = netLookIn(m.look); avatarDecode(P.avatar, (im) => { P.img = im; }); P.spr = 1; netLobbyChanged(); if (NET.phase === 'race' || NET.phase === 'countdown') netCtl(P, { t: 'start', in: 0, late: true }); }
  else if (m.t === 'car') { P.car = clamp(m.car | 0, 0, CARS.length - 1); P.look = netLookIn(m.look); P.spr = 1; netLobbyChanged(); }
  else if (m.t === 'lobby' && !NET.host) {
    // the host's roster: everyone else, so we can draw them; the host itself is P
    const seen = new Set();
    for (const q of m.players || []) {
      if (q.id === NET.id) continue;
      seen.add(q.id);
      const Q = q.id === P.id ? P : netPeer(q.id);
      if (Q.name !== q.name || Q.avatar !== q.avatar) { Q.name = q.name; Q.avatar = q.avatar; Q.avatarKind = q.avatarKind; avatarDecode(Q.avatar, (im) => { Q.img = im; }); }
      Q.host = !!q.host; Q.fin = q.fin || null; Q.look = netLookIn(q.look); if (Q.car !== q.car || !Q.spr) { Q.car = clamp(q.car | 0, 0, CARS.length - 1); Q.spr = 1; }
    }
    for (const id of [...NET.peers.keys()]) if (!seen.has(id) && id !== P.id) NET.peers.delete(id);
    if (NET.onLobby) NET.onLobby();
  }
  else if (m.t === 'start') { netStartRace(m.in || 0, !!m.late); }
  else if (m.t === 'st') {
    // a position: from a player (to the host), or relayed by the host (from someone else)
    const from = NET.host ? P : netPeer(m.id || P.id);
    if (m.id && !NET.host && m.id === NET.id) return;
    from.prev = from.state; from.state = m; from.rt = G.t;
    if (NET.host) { const out = Object.assign({}, m, { id: P.id }); for (const Q of NET.peers.values()) if (Q !== P) netSt(Q, out); }
  }
  // the first through a fork decides it for the room: the others are steered down the same road
  else if (m.t === 'fork') { if (!NET.forks[m.p]) { NET.forks[m.p] = m.c; if (NET.host) netAll({ t: 'fork', p: m.p, c: m.c }, P); if (PC.piece && PC.piece.id === m.p) hudMsg('路線已定', (m.who || '前面的車') + ' 選了 ' + (STAGES[m.c] ? STAGES[m.c].name : ''), '#ffd23a', 2.6, false); } }
  else if (m.t === 'fin') { const from = NET.host ? P : netPeer(m.id || P.id); from.fin = { time: m.time, route: m.route, car: m.car }; if (NET.host) netLobbyChanged(); else if (NET.onLobby) NET.onLobby(); }
}
// ---------- the race ----------
function netStartRace(delay, late) {
  if (NET.phase === 'race') return;
  NET.phase = 'race'; NET.myFin = null; NET.forks = {}; for (const P of NET.peers.values()) { P.fin = null; P.state = null; P.prev = null; }
  if (NET.host) netAll({ t: 'start', in: delay });
  ROGUE.on = false; startPlay();
  if (late) { RACE.state = 'run'; RACE.countdown = 0; }
}
function netHostStart() { if (NET.host && NET.phase === 'lobby') netStartRace(0, false); }
function netUpdate(dt) {
  if (!NET.on || NET.phase !== 'race' || G.mode !== 'play') return;
  // send where we are, a dozen times a second
  if (G.t - NET.lastSend > 1 / 12) {
    NET.lastSend = G.t;
    const m = { t: 'st', q: NET.seq++, p: ROUTE.pieces.indexOf(PC.piece), s: Math.round(PC.s * 10) / 10, x: Math.round(PC.x * 100) / 100, v: Math.round(PC.v * 10) / 10, y: Math.round(PC.showYaw || 0), b: PC.brake > 0.1 ? 1 : 0, c: PC.crash ? 1 : 0, d: PC.drift ? 1 : 0, r: +(FX.roll || 0).toFixed(2) };
    if (NET.host) { const out = Object.assign({}, m, { id: NET.id }); for (const Q of NET.peers.values()) netSt(Q, out); }
    else for (const Q of NET.peers.values()) if (Q.host) netSt(Q, m);
  }
  // the others: advance each one by its speed between packets, and gasp when one goes past us
  for (const P of NET.peers.values()) {
    const S = P.state; if (!S) continue;
    const age = G.t - P.rt, p = ROUTE.pieces[S.p];
    P.vis = !!p && age < 4;
    if (!P.vis) continue;
    P.dp = p; P.ds = S.s + S.v * WORLD_K * Math.min(age, 1); P.dx = S.x;
    const ahead = P.dp === PC.piece ? P.ds > PC.s + 10 : (P.dp === PC.piece.next || PC.piece.children.includes(P.dp));
    const near = P.dp === PC.piece && Math.abs(P.ds - PC.s) < 14 && Math.abs(P.dx - PC.x) < 6;
    if (!ahead && P.wasAhead && RACE.elapsed > 3 && near) { badgeSurprise(P, 'gasp'); sfxPass(0.8, clamp((P.dx - PC.x) / 4, -1, 1)); }     // we went past: a gasp
    if (ahead && !P.wasAhead && RACE.elapsed > 3 && near) { badgeSurprise(P, 'gasp'); sfxPass(0.7, clamp((P.dx - PC.x) / 4, -1, 1)); }     // they went past: the same
    P.wasAhead = ahead;
    if (P.fx) { P.fx.t += dt; if (P.fx.t > P.fx.dur) P.fx = null; }
  }
  // finished: tell the room
  if ((RACE.state === 'goal' || RACE.state === 'timeup') && !NET.myFin) {
    NET.myFin = { time: RACE.state === 'goal' ? Math.round(RACE.elapsed * 100) / 100 : null, route: RACE.route.join('>'), car: CARS[RACE.carIdx].id };
    const m = { t: 'fin', time: NET.myFin.time, route: NET.myFin.route, car: NET.myFin.car };
    if (NET.host) netLobbyChanged(); else for (const Q of NET.peers.values()) if (Q.host) netCtl(Q, m);
    if (NET.onLobby) NET.onLobby();
  }
}
// somebody else's car, with the portrait on its pole
function drawRival(P) { const st = P.state; if (!st) return; const v = drawOther(CARS[P.car || 0].id, P.look || null, P.dp, P.ds, P.dx, { yaw: st.c ? (G.t * 420) % 360 : st.y || 0, roll: st.r || 0, brake: st.b ? 1 : 0, ph: Math.floor(G.t * 8) % 3, pose: st.c ? 'scared' : 'idle', spin: st.v }); if (v) drawBadge(v.x, v.y - 1.5 * v.k, v.k, P.name || '?', P.img, P.fx); }
// we went through a fork first: tell the room which way
function netFork(pid, cid) {
  if (!NET.on || NET.phase !== 'race' || NET.forks[pid]) return;
  NET.forks[pid] = cid; netMe();
  const m = { t: 'fork', p: pid, c: cid, who: NET.me.name };
  if (NET.host) netAll(m); else for (const Q of NET.peers.values()) if (Q.host) netCtl(Q, m);
}
