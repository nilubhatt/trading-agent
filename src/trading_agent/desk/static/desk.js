/* Trading desk (paper). Plain JavaScript, no build step. All page text is set with textContent,
   never as HTML, so nothing from the market or the agent can run as code here. */
"use strict";

const SYMBOLS = ["SPY", "QQQ", "IWM", "XLK", "XLF", "XLE", "UNG", "GLD"];
const TFS = { "1Min": 60, "5Min": 300, "15Min": 900, "1Hour": 3600, "1Day": 86400 };
const POLL_MS = 2000;
const params = new URLSearchParams(location.search);
const SOLO = params.get("view");          // a pop-out window shows one view
const state = { live: null, liveAt: 0, symbol: params.get("symbol") || "SPY", views: {}, decFilter: "", blockedOnly: false };
const bc = "BroadcastChannel" in window ? new BroadcastChannel("desk") : null;

// ---------- small helpers ----------------------------------------------------------------------
function h(tag, props, ...kids) {
  const el = document.createElement(tag);
  if (props) for (const [k, v] of Object.entries(props)) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2), v);
    else if (k === "value") el.value = v;
    else el.setAttribute(k, v === true ? "" : String(v));
  }
  for (const kid of kids.flat(Infinity)) {
    if (kid == null || kid === false) continue;
    el.append(kid instanceof Node ? kid : String(kid));
  }
  return el;
}
const $ = (id) => document.getElementById(id);
const num = (x) => (x == null || x === "" || isNaN(+x)) ? null : +x;
function money(x, sign) {
  x = num(x); if (x == null) return "–";
  const s = Math.abs(x).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  return (x < 0 ? "-$" : (sign && x > 0 ? "+$" : "$")) + s;
}
const px = (x) => { x = num(x); return x == null ? "–" : x.toFixed(2); };
const pct = (x, d = 2) => { x = num(x); return x == null ? "–" : (x >= 0 ? "+" : "") + (x * 100).toFixed(d) + "%"; };
const cls = (x) => { x = num(x); return x == null || x === 0 ? "" : (x > 0 ? "up" : "down"); };
const fmtTime = (iso, tz = "America/New_York", sec = true) => {
  if (!iso) return "";
  const d = typeof iso === "number" ? new Date(iso * 1000) : new Date(iso);
  if (isNaN(d)) return String(iso);
  return d.toLocaleTimeString("en-US", { timeZone: tz, hour: "2-digit", minute: "2-digit", second: sec ? "2-digit" : undefined, hour12: false });
};
const short = (v, n = 140) => { const s = typeof v === "string" ? v : JSON.stringify(v); return s && s.length > n ? s.slice(0, n) + "…" : (s || ""); };
function toast(msg, kind) {
  const t = $("toast"); t.textContent = msg; t.className = "toast " + (kind || "");
  clearTimeout(toast.timer); toast.timer = setTimeout(() => t.classList.add("hidden"), kind === "bad" ? 9000 : 5000);
}
function kv(obj) {
  const box = h("div", { class: "kv" });
  for (const [k, v] of Object.entries(obj || {})) {
    if (v == null || v === "") continue;
    box.append(h("div", { class: "k" }, k.replace(/_/g, " ")),
      h("div", { class: "v" }, typeof v === "object" ? JSON.stringify(v, null, 1) : String(v)));
  }
  return box;
}
function modal(title, body) {
  $("modal-title").textContent = title;
  const b = $("modal-body"); b.replaceChildren(body);
  $("modal").classList.remove("hidden");
}
const closeModal = () => $("modal").classList.add("hidden");
function confirmBox(title, text, okLabel, danger) {
  return new Promise((resolve) => {
    const ok = h("button", { class: "btn " + (danger ? "danger" : "buy"), onclick: () => { closeModal(); resolve(true); } }, okLabel);
    const no = h("button", { class: "btn ghost", onclick: () => { closeModal(); resolve(false); } }, "Back");
    modal(title, h("div", null, h("p", null, text), h("div", { class: "seg" }, no, ok)));
  });
}

// ---------- demo mode (/?demo=1): made-up numbers, no server calls, nothing can be sent -------------
const DEMO = params.get("demo") === "1";
function demoData(path) {
  const now = Date.now(), base = { SPY: 600, QQQ: 520, IWM: 230, XLK: 240, XLF: 50, XLE: 90, UNG: 14, GLD: 250 };
  const wig = (s, t) => base[s] * (1 + 0.004 * Math.sin(t / 9e5 + s.charCodeAt(0)) + 0.001 * Math.sin(t / 6e4 + s.charCodeAt(1)));
  if (path.startsWith("/api/bars")) {
    const q = new URLSearchParams(path.split("?")[1]), s = q.get("symbol"), tf = TFS[q.get("tf")] || 300, bars = [];
    let t = Math.floor(now / 1000 / tf) * tf - 150 * tf;
    for (let i = 0; i < 150; i++, t += tf) { const o = wig(s, t * 1000), c = wig(s, (t + tf) * 1000); bars.push({ t, o, c, h: Math.max(o, c) * 1.0007, l: Math.min(o, c) * 0.9993, v: 1e5 + 5e4 * Math.sin(i) }); }
    return { symbol: s, tf: q.get("tf"), bars };
  }
  if (path.startsWith("/api/trade")) return { symbol: "QQQ", side: "short", qty: 40, net_pnl: 112.4, entry_reason: "demo", exit_reason: "trailing stop", decision: { rule: "demo" } };
  if (path.startsWith("/api/reports")) return { days: ["demo"] };
  if (path.startsWith("/api/report")) return { day: "demo", email: { sent: true }, text: "# Evening report (demo)\n\n**Net:** +$42 after costs.\n\n## Trades\n- SPY long: +$60\n- UNG short: -$18\n" };
  if (path.startsWith("/api/decisions")) return { decisions: [{ t: new Date(now).toISOString(), s: "SPY", rule: "demo record" }] };
  const iso = (m) => new Date(now - m * 60000).toISOString(), quotes = {}, symbols = {};
  for (const s of SYMBOLS) {
    const last = wig(s, now);
    quotes[s] = { last, prev_close: base[s], change_pct: last / base[s] - 1, bid: last - 0.01, ask: last + 0.01 };
    symbols[s] = { last, atr: base[s] * 0.0012, vwap: base[s] * 1.0005, regime: s < "M" ? "trend" : "range", moving: s !== "UNG", movement: "demo", desk_on: ["SPY", "QQQ", "IWM"].includes(s), strategies: ["orb_placeholder"] };
  }
  const spy = quotes.SPY.last;
  return {
    now: new Date(now).toISOString(), day: "demo", paper: true, clock: { is_open: true },
    account: { equity: 100245.5, last_equity: 100000 }, positions: [{ symbol: "SPY", qty: "20" }], broker_orders: [{}], quotes,
    agent: { ready: true, day: "demo", log: ["demo: tick ok"], alerts: [], trades_today: 3, open_risk_usd: 96,
      guard: { day_start_equity: 100000, high_water_mark: 100300, daily_limit_usd: 1000 },
      limits: { risk_per_trade_usd: 100, max_positions: 3, max_trades: 12, no_new_entries_after: "15:30", flatten_by: "15:55" },
      symbols, pending: [],
      open: [{ symbol: "SPY", side: "long", qty: 20, entry_price: spy - 1.2, entry_ts: iso(40), stop: spy - 4.4, initial_stop: spy - 6, strategy: "orb_placeholder", reason: "demo breakout", best_price: spy + 0.3, locked_in: false, risk_usd: 96, held: false, stop_moves: [], inputs: { atr: 0.7 }, sizing: { qty: 20 } }],
      closed: [{ i: 0, symbol: "QQQ", side: "short", qty: 40, entry_ts: iso(150), exit_ts: iso(110), entry_price: 521, exit_price: 518.1, net_pnl: 112.4, strategy: "orb_placeholder", exit_reason: "trailing stop" },
        { i: 1, symbol: "XLF", side: "long", qty: 300, entry_ts: iso(100), exit_ts: iso(70), entry_price: 50.1, exit_price: 49.8, net_pnl: -93.1, strategy: "orb_placeholder", exit_reason: "stop" }],
      rejections: [{ ts: iso(20), symbol: "UNG", strategy: "orb_placeholder", why: "not moving enough to trade" }],
      decisions: [{ i: 0, t: iso(40), s: "SPY", sig: "breakout above opening range", act: "enter long 20", rule: "orb", ok: true }] },
    risk: { equity: 100245.5, day_pnl: 245.5, daily_limit_usd: 1000, daily_used_pct: 0, room_today_usd: 1149, drawdown_pct: 0.0005, drawdown_used_pct: 0.005,
      drawdown_floor: 90270, positions: 1, max_positions: 3, trades_today: 3, max_trades: 12, open_risk_usd: 96 },
    desk_orders: [{ id: "100000-abcdef", created: iso(15), symbol: "QQQ", kind: "enter", side: "long", trigger: "above", price: quotes.QQQ.last + 0.8, stop: quotes.QQQ.last - 1, status: "working", history: [{ at: iso(15), status: "working" }] }],
    holds: [], pause: null,
  };
}

// ---------- sign-in and the API ------------------------------------------------------------------
const token = () => {
  if (DEMO) return "demo";
  const t = localStorage.getItem("desk.token"), exp = +localStorage.getItem("desk.exp");
  return t && exp * 1000 > Date.now() ? t : null;
};
async function api(path, opts = {}) {
  if (DEMO) {
    if ((opts.method || "GET") !== "GET") throw new Error("This is the demo: nothing is sent. Open the desk without ?demo=1 to trade.");
    return demoData(path);
  }
  const headers = { "X-Desk": "1" };
  const tok = token(); if (tok) headers.Authorization = "Bearer " + tok;
  if (opts.body) headers["Content-Type"] = "application/json";
  const r = await fetch(path, { method: opts.method || "GET", headers, cache: "no-store",
    body: opts.body ? JSON.stringify(opts.body) : undefined });
  let data = {}; try { data = await r.json(); } catch (e) { /* not JSON */ }
  if (r.status === 401 && !opts.noAuth) { signedOut("Please sign in again."); throw new Error("please sign in"); }
  if (!r.ok) throw new Error(data.error || "the desk server answered " + r.status);
  return data;
}
function signedOut(msg) {
  localStorage.removeItem("desk.token"); localStorage.removeItem("desk.exp");
  $("desk").classList.add("hidden"); $("signin").classList.remove("hidden");
  $("signin-msg").textContent = msg || "";
  startSignIn();
}
async function startSignIn() {
  let cfg;
  try { cfg = await api("/api/config", { noAuth: true }); } catch (e) { $("signin-msg").textContent = "Can't reach the desk server."; return; }
  if (!cfg.ready) { $("signin-msg").textContent = "Google sign-in isn't set up for the desk yet."; return; }
  for (let i = 0; i < 100 && !(window.google && google.accounts && google.accounts.id); i++) await new Promise((r) => setTimeout(r, 100));
  if (!(window.google && google.accounts)) { $("signin-msg").textContent = "Google's sign-in button didn't load. Check the connection and reload."; return; }
  google.accounts.id.initialize({ client_id: cfg.client_id, callback: onGoogle, auto_select: true, ux_mode: "popup", itp_support: true });
  $("gsi").replaceChildren();
  google.accounts.id.renderButton($("gsi"), { theme: "filled_black", size: "large", shape: "pill", text: "signin_with" });
}
async function onGoogle(resp) {
  $("signin-msg").textContent = "Checking…";
  try {
    const s = await api("/api/session", { method: "POST", body: { credential: resp.credential }, noAuth: true });
    localStorage.setItem("desk.token", s.token); localStorage.setItem("desk.exp", String(Math.floor(s.expires)));
    $("signin-msg").textContent = "";
    bc && bc.postMessage({ type: "signedin" });
    showDesk();
  } catch (e) { $("signin-msg").textContent = e.message; }
}
async function signOut() {
  try { await api("/api/session", { method: "DELETE" }); } catch (e) { /* already gone */ }
  try { google.accounts.id.disableAutoSelect(); } catch (e) { /* not loaded */ }
  bc && bc.postMessage({ type: "signedout" });
  signedOut("Signed out.");
}

// ---------- live data: one window polls, the others listen ---------------------------------------
let polling = false;
async function pollOnce() {
  if (!token()) return;
  try {
    const live = await api("/api/live");
    applyLive(live);
    bc && bc.postMessage({ type: "live", live });
  } catch (e) { $("conn").className = "dot"; $("conn").title = e.message; }
}
function pollLoop() {
  if (polling) return; polling = true;
  const loop = async () => {
    if (!document.hidden || !isPhone()) await pollOnce();
    setTimeout(loop, document.hidden ? 10000 : POLL_MS);
  };
  loop();
}
function startLive() {
  if (navigator.locks && bc) navigator.locks.request("desk-poller", () => new Promise(() => pollLoop()));
  else pollLoop();
  // a window that is not the poller takes over if the poller goes quiet (minimised, closed, asleep)
  setInterval(() => { if (!polling && Date.now() - state.liveAt > 6000 && !document.hidden) pollOnce(); }, 2000);
}
const isPhone = () => matchMedia("(max-width: 820px)").matches;
if (bc) bc.onmessage = (e) => {
  const m = e.data || {};
  if (m.type === "live") applyLive(m.live);
  else if (m.type === "select" && SYMBOLS.includes(m.symbol)) selectSymbol(m.symbol, false);
  else if (m.type === "signedout") signedOut("Signed out in another window.");
  else if (m.type === "signedin" && $("desk").classList.contains("hidden")) showDesk();
};
document.addEventListener("visibilitychange", () => { if (!document.hidden && Date.now() - state.liveAt > 3000) pollOnce(); });

function applyLive(live) {
  state.live = live; state.liveAt = Date.now();
  $("conn").className = "dot ok"; $("conn").title = "live " + fmtTime(live.now);
  renderTop(live);
  for (const [name, v] of Object.entries(state.views)) {
    try { v.update && v.update(live); } catch (e) { console.error(name, e); }
  }
}
setInterval(() => { if (state.liveAt && Date.now() - state.liveAt > 8000) $("conn").className = "dot stale"; }, 2000);

// ---------- top bar ------------------------------------------------------------------------------
function stat(label, value, klass) { return h("div", { class: "stat" }, h("small", null, label), h("b", { class: klass || "" }, value)); }
function lastPrice(sym) {
  const q = state.live && state.live.quotes && state.live.quotes[sym];
  const a = state.live && state.live.agent && state.live.agent.symbols && state.live.agent.symbols[sym];
  return num(q && q.last) ?? num(a && a.last);
}
function openPnl(t) {
  const last = lastPrice(t.symbol); if (last == null) return num(t.open_pnl);
  return (last - t.entry_price) * t.qty * (t.side === "long" ? 1 : -1);
}
function renderTop(live) {
  const a = live.agent || {}, r = live.risk || {}, acct = live.account || {};
  const open = (a.open || []).reduce((s, t) => s + (openPnl(t) || 0), 0);
  const market = live.clock ? (live.clock.is_open ? "OPEN" : "CLOSED") : "–";
  $("top-stats").replaceChildren(
    stat("Equity", money(acct.equity)),
    stat("Day P&L", money(r.day_pnl, true), cls(r.day_pnl)),
    stat("Open P&L", money(open, true), cls(open)),
    stat("Positions", (r.positions ?? "–") + " / " + (r.max_positions ?? "–")),
    stat("Trades", (a.trades_today ?? "–") + " / " + ((a.limits || {}).max_trades ?? "–")),
    stat("Market", market, market === "OPEN" ? "up" : "muted"),
    stat("New York", fmtTime(live.now, "America/New_York", false)),
    stat("Chicago", fmtTime(live.now, "America/Chicago", false)),
  );
  const g = a.guard || {}, banners = [];
  if (DEMO) banners.push(["warn", "Demo with made-up numbers. Nothing here is real and nothing can be sent."]);
  if (g.halted) banners.push(["", "Trading is stopped: " + (g.halt_reason || "10% drawdown limit") + ". Only you can reset it, on your laptop."]);
  else if (g.day_halted) banners.push(["", "No new trades today: " + (g.day_halt_reason || "1% daily loss limit")]);
  if (live.pause) banners.push(["warn", "New trades are paused (" + (live.pause.reason || "by you") + "). Exits and stops still run."]);
  if (a.ready && a.day && a.day !== live.day) banners.push(["warn", "The agent hasn't started today's session yet (last session " + a.day + ")."]);
  if (!a.ready) banners.push(["warn", a.note || "The agent's state isn't available yet."]);
  for (const al of (a.alerts || []).slice(-2)) banners.push(["warn", short(al.message || al, 200)]);
  let box = $("banners");
  if (!box) { box = h("div", { id: "banners" }); $("grid").before(box); }
  box.replaceChildren(...banners.map(([k, t]) => h("div", { class: "banner " + k }, t)));
  const pb = $("pause-btn");
  pb.textContent = live.pause ? "Resume new trades" : "Pause new trades";
  pb.className = "btn" + (live.pause ? " on" : "");
}

// ---------- views ----------------------------------------------------------------------------------
const VIEWS = {};

VIEWS.watch = {
  title: "Watchlist", tab: "Watch",
  mount(body) { this.body = body; },
  update(live) {
    const a = live.agent || {}, rows = [];
    for (const s of SYMBOLS) {
      const q = (live.quotes || {})[s] || {}, as = (a.symbols || {})[s] || {};
      const pos = (a.open || []).find((t) => t.symbol === s);
      rows.push(h("tr", { class: "click" + (s === state.symbol ? " sel" : ""), onclick: () => selectSymbol(s, true) },
        h("td", null, h("b", null, s), " ", pos ? h("span", { class: "tag " + pos.side }, pos.side) : null),
        h("td", { class: "num" }, px(q.last ?? as.last)),
        h("td", { class: "num " + cls(q.change_pct) }, pct(q.change_pct)),
        h("td", { class: "num muted" }, q.bid ? px(q.bid) + " × " + px(q.ask) : ""),
        h("td", null, as.regime || ""),
        h("td", { title: as.movement || "" }, as.moving === true ? h("span", { class: "up" }, "moving") : as.moving === false ? h("span", { class: "muted" }, "quiet") : ""),
        h("td", null, h("span", { class: "tag " + (as.desk_on ? "on" : "off"), title: "Desk orders allowed for this ETF" }, as.desk_on ? "desk on" : "desk off"))));
    }
    this.body.replaceChildren(h("table", null,
      h("thead", null, h("tr", null, ["ETF", "Last", "Chg", "Bid × Ask", "Regime", "Moving", "Desk"].map((x, i) => h("th", { class: i && i < 4 ? "num" : "" }, x)))),
      h("tbody", null, rows)));
  },
};

VIEWS.blotter = {
  title: "Positions", tab: "Positions",
  mount(body) { this.body = body; },
  update(live) {
    const a = live.agent || {}, kids = [];
    const rows = (a.open || []).map((t) => {
      const pnl = openPnl(t);
      return h("tr", null,
        h("td", { class: "click", onclick: () => showOpenTrade(t) }, h("b", null, t.symbol), " ", h("span", { class: "tag " + t.side }, t.side),
          t.held ? h("span", { class: "tag hold" }, "held") : null),
        h("td", { class: "num" }, t.qty), h("td", { class: "num" }, px(t.entry_price)), h("td", { class: "num" }, px(lastPrice(t.symbol))),
        h("td", { class: "num" }, px(t.stop)), h("td", { class: "num " + cls(pnl) }, money(pnl, true)),
        h("td", { class: "num muted" }, money(t.risk_usd)), h("td", { class: "muted" }, t.strategy),
        h("td", null,
          h("button", { class: "btn small" + (t.held ? " on" : ""), title: "Keep it open when its strategy wants out (stops still apply)", onclick: () => setHold(t.symbol, !t.held) }, t.held ? "Release" : "Hold"), " ",
          h("button", { class: "btn small", onclick: () => exitWhen(t) }, "Exit when…"), " ",
          h("button", { class: "btn small danger", onclick: () => closeNow(t.symbol) }, "Close")));
    });
    for (const p of a.pending || []) rows.push(h("tr", null, h("td", null, h("b", null, p.symbol), " ", h("span", { class: "tag " + p.side }, p.side)),
      h("td", { class: "num" }, p.qty), h("td", { class: "muted", colspan: 6 }, "waiting for the fill · " + p.strategy),
      h("td", null, h("button", { class: "btn small danger", onclick: () => closeNow(p.symbol) }, "Cancel"))));
    kids.push(h("table", null, h("thead", null, h("tr", null,
      ["ETF", "Qty", "Entry", "Last", "Stop", "Open P&L", "Risk", "Strategy", ""].map((x, i) => h("th", { class: i && i < 7 ? "num" : "" }, x)))),
      h("tbody", null, rows.length ? rows : h("tr", null, h("td", { colspan: 9, class: "muted" }, "No open positions.")))));
    const known = new Set((a.open || []).map((t) => t.symbol).concat((a.pending || []).map((p) => p.symbol)));
    const odd = (live.positions || []).filter((p) => !known.has(p.symbol));
    if (odd.length) kids.push(h("p", { class: "warn" }, "Alpaca also shows positions the agent isn't tracking: " +
      odd.map((p) => p.symbol + " " + p.qty).join(", ") + ". The agent closes these at the end of the day."));
    const stops = (live.broker_orders || []).length;
    kids.push(h("p", { class: "muted" }, stops + " working order(s) at Alpaca (protective stops)."));
    this.body.replaceChildren(...kids);
  },
};

function showOpenTrade(t) {
  modal(t.symbol + " " + t.side + " · " + t.strategy, h("div", null,
    kv({ entry: px(t.entry_price) + " at " + fmtTime(t.entry_ts), qty: t.qty, stop: px(t.stop), first_stop: px(t.initial_stop),
      best_price: px(t.best_price), locked_in: t.locked_in ? "yes" : "no", risk: money(t.risk_usd), reason: t.reason, source: t.source, held: t.held ? "yes" : "" }),
    h("div", { class: "section" }, "What drove the entry"), kv(t.inputs), kv({ signal: t.signal }),
    h("div", { class: "section" }, "Sizing"), kv(t.sizing),
    h("div", { class: "section" }, "Stop moves"),
    (t.stop_moves || []).length ? h("div", { class: "feed" }, t.stop_moves.map((m) => h("div", null, short(m, 300)))) : h("p", { class: "muted" }, "None yet.")));
}

async function setHold(symbol, on) {
  try { await api("/api/hold", { method: "POST", body: { symbol, on } }); toast(on ? symbol + " is held: its strategy won't close it; stops still do." : symbol + " released.", "good"); pollOnce(); }
  catch (e) { toast(e.message, "bad"); }
}
async function closeNow(symbol) {
  if (!(await confirmBox("Close " + symbol + "?", "This sends a market order to close the " + symbol + " position now (or cancels its waiting entry). Paper account.", "Close " + symbol, true))) return;
  try { await api("/api/close", { method: "POST", body: { symbol } }); toast("Close order for " + symbol + " sent to the agent.", "good"); pollOnce(); }
  catch (e) { toast(e.message, "bad"); }
}
function exitWhen(t) {
  const isLong = t.side === "long", last = lastPrice(t.symbol);
  const trig = h("select", null, h("option", { value: "above" }, "trades at or above"), h("option", { value: "below" }, "trades at or below"));
  trig.value = isLong ? "above" : "below";
  const price = h("input", { type: "number", step: "0.01", inputmode: "decimal", value: last ? last.toFixed(2) : "" });
  const go = h("button", { class: "btn buy", onclick: async () => {
    try {
      await api("/api/orders", { method: "POST", body: { kind: "exit_when", symbol: t.symbol, trigger: trig.value, price: price.value } });
      closeModal(); toast("Exit order for " + t.symbol + " is working.", "good"); pollOnce();
    } catch (e) { toast(e.message, "bad"); }
  } }, "Set exit");
  modal("Exit " + t.symbol + " when…", h("div", null,
    h("p", { class: "muted" }, "Closes the position at market once the price trades at your level. Last " + px(last) + ". Stops and the end-of-day close still apply."),
    h("div", { class: "form" }, h("label", null, "When it"), trig, h("label", null, "Price"), price), h("p"), go));
}

VIEWS.chart = {
  title: "Chart", tab: "Chart",
  mount(body) {
    body.classList.add("flush");
    this.tf = params.get("tf") || "5Min";
    const sel = h("select", { onchange: (e) => selectSymbol(e.target.value, true) }, SYMBOLS.map((s) => h("option", { value: s }, s)));
    sel.value = state.symbol;
    const tfs = h("div", { class: "seg" }, Object.keys(TFS).map((tf) => h("button", { class: "btn small" + (tf === this.tf ? " sel" : ""), onclick: (e) => {
      this.tf = tf; [...tfs.children].forEach((b) => b.classList.toggle("sel", b === e.target)); this.load(); } }, tf.replace("Min", "m").replace("1Hour", "1h").replace("1Day", "1D"))));
    this.info = h("span", { class: "muted mono" });
    this.sel = sel;
    this.area = h("div", { class: "chart-area" });
    body.append(h("div", { class: "chart-wrap" }, h("div", { class: "chart-tools" }, sel, tfs, this.info), this.area));
    this.chart = makeChart(this.area, false);
    this.candles = this.chart.addCandlestickSeries({ upColor: "#26d07c", downColor: "#f04a5a", borderVisible: false, wickUpColor: "#26d07c", wickDownColor: "#f04a5a" });
    this.vol = this.chart.addHistogramSeries({ priceFormat: { type: "volume" }, priceScaleId: "vol", color: "#1b2a3d" });
    this.chart.priceScale("vol").applyOptions({ scaleMargins: { top: 0.82, bottom: 0 } });
    this.lines = [];
    this.load();
    this.timer = setInterval(() => this.load(true), 30000);
  },
  onSymbol() { this.sel.value = state.symbol; this.load(); },
  async load(quiet) {
    const sym = state.symbol, tf = this.tf;
    try {
      const d = await api("/api/bars?symbol=" + sym + "&tf=" + tf);
      if (sym !== state.symbol || tf !== this.tf) return;
      this.bars = d.bars.map((b) => ({ time: b.t, open: b.o, high: b.h, low: b.l, close: b.c }));
      this.candles.setData(this.bars);
      this.vol.setData(d.bars.map((b) => ({ time: b.t, value: b.v, color: b.c >= b.o ? "#12382a" : "#3a1820" })));
      if (!quiet) this.chart.timeScale().fitContent();
      this.decorate();
    } catch (e) { if (!quiet) toast("Chart: " + e.message, "bad"); }
  },
  decorate() {
    const live = state.live; if (!live || !this.candles) return;
    const sym = state.symbol, a = live.agent || {};
    for (const l of this.lines) this.candles.removePriceLine(l);
    this.lines = [];
    const add = (price, color, title, style) => { if (num(price) != null) this.lines.push(this.candles.createPriceLine({ price: +price, color, lineWidth: 1, lineStyle: style ?? 0, axisLabelVisible: true, title })); };
    const t = (a.open || []).find((x) => x.symbol === sym);
    if (t) { add(t.entry_price, "#4fa0ff", "entry " + t.side); add(t.stop, "#f04a5a", "stop", 2); }
    for (const o of live.desk_orders || []) if (o.symbol === sym && o.status === "working" && o.price) add(o.price, "#f2b33d", (o.kind === "enter" ? (o.side === "long" ? "buy " : "sell ") : "exit ") + o.trigger, 1);
    const as = (a.symbols || {})[sym] || {};
    if (as.vwap) add(as.vwap, "#7d8a9a", "vwap", 3);
    const marks = [];
    const tfs = TFS[this.tf];
    for (const c of a.closed || []) if (c.symbol === sym) {
      const long = c.side === "long";
      marks.push({ time: Math.floor(Date.parse(c.entry_ts) / 1000 / tfs) * tfs, position: long ? "belowBar" : "aboveBar", color: "#4fa0ff", shape: long ? "arrowUp" : "arrowDown", text: (long ? "B " : "S ") + c.qty });
      marks.push({ time: Math.floor(Date.parse(c.exit_ts) / 1000 / tfs) * tfs, position: long ? "aboveBar" : "belowBar", color: c.net_pnl >= 0 ? "#26d07c" : "#f04a5a", shape: "circle", text: money(c.net_pnl, true) });
    }
    if (t) marks.push({ time: Math.floor(Date.parse(t.entry_ts) / 1000 / tfs) * tfs, position: t.side === "long" ? "belowBar" : "aboveBar", color: "#4fa0ff", shape: t.side === "long" ? "arrowUp" : "arrowDown", text: "open " + t.qty });
    const have = new Set((this.bars || []).map((b) => b.time));
    this.candles.setMarkers(this.tf === "1Day" ? [] : marks.filter((m) => have.has(m.time)).sort((x, y) => x.time - y.time));
  },
  update(live) {
    const q = (live.quotes || {})[state.symbol] || {};
    this.info.textContent = state.symbol + " " + px(q.last) + " " + pct(q.change_pct);
    this.info.className = "mono " + cls(q.change_pct);
    tickBar(this, q.last);
    this.decorate();
  },
};

function tickBar(v, last) {
  last = num(last); const tf = TFS[v.tf]; if (last == null || !v.bars || !v.bars.length || v.tf === "1Day") return;
  const now = Math.floor(Date.now() / 1000), t = Math.floor(now / tf) * tf, b = v.bars[v.bars.length - 1];
  if (t === b.time) { b.high = Math.max(b.high, last); b.low = Math.min(b.low, last); b.close = last; v.candles.update(b); }
  else if (t > b.time && state.live && state.live.clock && state.live.clock.is_open) { const nb = { time: t, open: last, high: last, low: last, close: last }; v.bars.push(nb); v.candles.update(nb); }
}

function makeChart(el, mini) {
  return LightweightCharts.createChart(el, {
    autoSize: true,
    layout: { background: { type: "solid", color: mini ? "#10161f" : "#0b0f15" }, textColor: "#7d8a9a", fontSize: mini ? 10 : 11 },
    grid: { vertLines: { color: "#121922" }, horzLines: { color: "#121922" } },
    rightPriceScale: { borderColor: "#1b2430" },
    timeScale: { borderColor: "#1b2430", timeVisible: true, secondsVisible: false,
      tickMarkFormatter: (t, type) => type <= 2 ? new Date(t * 1000).toLocaleDateString("en-US", { timeZone: "America/New_York", month: "short", day: "numeric" }) : fmtTime(t, "America/New_York", false) },
    localization: { timeFormatter: (t) => new Date(t * 1000).toLocaleString("en-US", { timeZone: "America/New_York", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit", hour12: false }) + " ET" },
    crosshair: { mode: 0 },
    handleScroll: !mini, handleScale: !mini,
  });
}

VIEWS.charts = {
  title: "All charts", tab: null,
  mount(body) {
    body.classList.add("flush");
    const wrap = h("div", { class: "charts" }); body.append(wrap);
    this.minis = SYMBOLS.map((s) => {
      const head = h("div", { class: "mini-head", onclick: () => selectSymbol(s, true) }, h("b", null, s), h("span", { class: "mono" }));
      const area = h("div", { class: "mini-chart" });
      wrap.append(h("div", { class: "mini" }, head, area));
      const chart = makeChart(area, true);
      const m = { s, head, chart, tf: "5Min", candles: chart.addCandlestickSeries({ upColor: "#26d07c", downColor: "#f04a5a", borderVisible: false, wickUpColor: "#26d07c", wickDownColor: "#f04a5a", priceLineVisible: false }) };
      return m;
    });
    this.load();
    this.timer = setInterval(() => this.load(), 60000);
  },
  async load() {
    for (const m of this.minis) {
      try {
        const d = await api("/api/bars?symbol=" + m.s + "&tf=5Min");
        m.bars = d.bars.slice(-120).map((b) => ({ time: b.t, open: b.o, high: b.h, low: b.l, close: b.c }));
        m.candles.setData(m.bars); m.chart.timeScale().fitContent();
      } catch (e) { /* shown elsewhere */ }
    }
  },
  update(live) {
    for (const m of this.minis) {
      const q = (live.quotes || {})[m.s] || {}, pos = ((live.agent || {}).open || []).find((t) => t.symbol === m.s);
      m.head.lastChild.textContent = px(q.last) + " " + pct(q.change_pct) + (pos ? " · " + pos.side + " " + pos.qty : "");
      m.head.lastChild.className = "mono " + cls(q.change_pct);
      tickBar(m, q.last);
    }
  },
};

VIEWS.ticket = {
  title: "Order ticket", tab: "Ticket",
  mount(body) {
    this.side = "long"; this.trigger = "now";
    const f = {};
    f.symbol = h("select", { onchange: () => { selectSymbol(f.symbol.value, true); this.preview(); } }, SYMBOLS.map((s) => h("option", { value: s }, s)));
    f.symbol.value = state.symbol;
    const segBtn = (key, opts) => {
      const seg = h("div", { class: "seg" });
      for (const [val, label, klass] of opts) seg.append(h("button", { class: "btn " + (val === this[key] ? "sel " : "") + (klass || ""), onclick: (e) => {
        this[key] = val; [...seg.children].forEach((b) => b.classList.toggle("sel", b === e.currentTarget)); this.preview(); } }, label));
      return seg;
    };
    f.side = segBtn("side", [["long", "Buy (long)", "buy"], ["short", "Sell (short)", "sell"]]);
    f.trigger = segBtn("trigger", [["now", "Now"], ["above", "At or above"], ["below", "At or below"]]);
    for (const k of ["price", "stop", "take_profit", "max_qty"]) f[k] = h("input", { type: "number", step: k === "max_qty" ? "1" : "0.01", inputmode: "decimal", oninput: () => this.preview() });
    f.price.placeholder = "trigger price"; f.stop.placeholder = "default 1.5 × ATR"; f.take_profit.placeholder = "optional"; f.max_qty.placeholder = "optional cap";
    f.note = h("input", { type: "text", maxlength: "200", placeholder: "why (goes in the evening report)" });
    this.f = f;
    this.pv = h("div", { class: "preview" });
    this.send = h("button", { class: "btn buy", onclick: () => this.submit() }, "Review order");
    this.orders = h("div");
    body.append(h("div", { class: "form" },
      h("label", null, "ETF"), f.symbol, h("label", null, "Side"), f.side, h("label", null, "Enter"), f.trigger,
      h("label", null, "Trigger price"), f.price, h("label", null, "Stop"), f.stop, h("label", null, "Take-profit"), f.take_profit,
      h("label", null, "Max shares"), f.max_qty, h("label", null, "Note"), f.note),
      this.pv, h("p", null, this.send),
      h("div", { class: "section" }, "Desk orders today"), this.orders);
    this.preview();
  },
  onSymbol() { this.f.symbol.value = state.symbol; this.preview(); },
  order() {
    const f = this.f;
    return { kind: "enter", symbol: f.symbol.value, side: this.side, trigger: this.trigger,
      price: this.trigger === "now" ? null : f.price.value || null, stop: f.stop.value || null,
      take_profit: f.take_profit.value || null, max_qty: f.max_qty.value || null, note: f.note.value };
  },
  preview() {
    const o = this.order(), live = state.live, f = this.f;
    f.price.disabled = o.trigger === "now";
    if (!live || !live.agent || !live.agent.ready) { this.pv.textContent = "Waiting for live data…"; return; }
    const a = live.agent, as = a.symbols[o.symbol] || {}, last = lastPrice(o.symbol);
    const ref = o.trigger === "now" ? last : num(o.price);
    const lines = [];
    if (!as.desk_on) lines.push(h("div", { class: "warn" }, "Desk trading isn't switched on for " + o.symbol + " yet, so the agent will refuse this entry."));
    if (live.pause) lines.push(h("div", { class: "warn" }, "New trades are paused."));
    if (ref == null) { lines.push(h("div", { class: "muted" }, "Enter a trigger price.")); this.pv.replaceChildren(...lines); return; }
    const atr = num(as.atr), sign = o.side === "long" ? 1 : -1;
    const stop = num(o.stop) ?? (atr ? ref - sign * 1.5 * atr : null);
    const budget = num((a.limits || {}).risk_per_trade_usd) || 100;
    lines.push(h("div", null, (o.side === "long" ? "Buy " : "Sell short ") + o.symbol + (o.trigger === "now" ? " at market now (last " + px(last) + ")" : " when it trades at or " + o.trigger + " " + px(ref))));
    if (stop != null) {
      const dist = Math.abs(ref - stop);
      if ((stop - ref) * sign >= 0) lines.push(h("div", { class: "down" }, "The stop is on the wrong side of the entry."));
      else {
        let qty = Math.floor(budget / dist); const cap = num(o.max_qty); if (cap) qty = Math.min(qty, cap);
        lines.push(h("div", null, "Stop " + px(stop) + (o.stop ? "" : " (1.5 × ATR)") + " · about " + qty + " shares · about " + money(qty * ref) + " notional"));
        lines.push(h("div", null, "If the stop is hit you lose about " + money(qty * dist) + " plus costs (limit " + money(budget) + " a trade)."));
        const tp = num(o.take_profit);
        if (tp) lines.push(h("div", { class: "up" }, "Take-profit " + px(tp) + " would make about " + money(Math.abs(tp - ref) * qty) + "."));
      }
    } else lines.push(h("div", { class: "muted" }, "The agent sets the stop at 1.5 × ATR once it has enough bars."));
    lines.push(h("div", { class: "muted" }, "The agent sizes the trade and runs it through the same risk limits as its own trades; these numbers are estimates."));
    this.pv.replaceChildren(...lines);
  },
  async submit() {
    const o = this.order();
    const what = (o.side === "long" ? "Buy " : "Sell short ") + o.symbol + (o.trigger === "now" ? " at market now" : " when it trades at or " + o.trigger + " " + o.price);
    if (!(await confirmBox("Send this order?", what + ". Paper account, through the agent's risk limits.", o.side === "long" ? "Send buy" : "Send sell", false))) return;
    try {
      const r = await api("/api/orders", { method: "POST", body: o });
      toast(r.warning || ("Order sent to the agent: " + what + "."), r.warning ? "bad" : "good");
      this.f.note.value = ""; pollOnce();
    } catch (e) { toast(e.message, "bad"); }
  },
  update(live) {
    if (!this.pvAt || Date.now() - this.pvAt > 4000) { this.pvAt = Date.now(); this.preview(); }
    const rows = (live.desk_orders || []).slice().reverse().map((o) => h("tr", { class: "click", onclick: () => modal("Desk order " + o.id, kv(o)) },
      h("td", { class: "mono muted" }, fmtTime(o.created)), h("td", null, h("b", null, o.symbol)),
      h("td", null, describeOrder(o)), h("td", { class: o.status === "working" || o.status === "active" ? "warn" : o.status === "sent" || o.status === "done" ? "up" : "muted", title: o.reason || "" }, o.status),
      h("td", null, o.status === "working" ? h("button", { class: "btn small", onclick: (e) => { e.stopPropagation(); cancelOrder(o.id); } }, "Cancel") : (o.reason ? h("span", { class: "muted" }, short(o.reason, 40)) : ""))));
    this.orders.replaceChildren(rows.length ? h("table", null, h("tbody", null, rows)) : h("p", { class: "muted" }, "None yet today."));
  },
};
function describeOrder(o) {
  if (o.kind === "enter") return (o.side === "long" ? "buy" : "sell") + (o.trigger === "now" ? " now" : " " + o.trigger + " " + px(o.price)) + (o.stop ? " stop " + px(o.stop) : "") + (o.take_profit ? " tp " + px(o.take_profit) : "");
  if (o.kind === "exit_when") return "exit " + o.trigger + " " + px(o.price);
  if (o.kind === "hold") return o.on ? "hold" : "release hold";
  return o.kind;
}
async function cancelOrder(id) {
  try { await api("/api/orders/" + id + "/cancel", { method: "POST" }); toast("Order cancelled.", "good"); pollOnce(); }
  catch (e) { toast(e.message, "bad"); }
}

VIEWS.risk = {
  title: "Risk limits", tab: "Risk",
  mount(body) { this.body = body; },
  update(live) {
    const r = live.risk || {}, a = live.agent || {}, g = a.guard || {}, l = a.limits || {};
    const gauge = (label, used, text) => {
      used = Math.max(0, Math.min(1, num(used) || 0));
      return h("div", { class: "gauge" }, h("div", { class: "label" }, h("span", null, label), h("span", { class: "mono" }, text)),
        h("div", { class: "bar " + (used > 0.8 ? "high" : used > 0.5 ? "mid" : "") }, h("i", { style: "width:" + (used * 100).toFixed(1) + "%" })));
    };
    this.body.replaceChildren(
      gauge("Daily loss limit (1%)", r.daily_used_pct, money(Math.min(0, r.day_pnl || 0)) + " of " + money(-(r.daily_limit_usd || 0))),
      gauge("Drawdown limit (10%)", r.drawdown_used_pct, pct(-(r.drawdown_pct || 0)) + " · floor " + money(r.drawdown_floor)),
      gauge("Positions", (r.positions || 0) / (r.max_positions || 1), (r.positions ?? 0) + " of " + (r.max_positions ?? "–")),
      gauge("Trades today", (r.trades_today || 0) / (r.max_trades || 1), (r.trades_today ?? 0) + " of " + (r.max_trades ?? "–")),
      kv({ "open risk now": money(r.open_risk_usd), "room left today": money(r.room_today_usd), "risk per trade": money(l.risk_per_trade_usd),
        "no new entries after": l.no_new_entries_after ? l.no_new_entries_after + " ET" : null, "everything closed by": l.flatten_by ? l.flatten_by + " ET" : null,
        "daily stop": g.day_halted ? "HIT: " + g.day_halt_reason : "not hit", "drawdown stop": g.halted ? "HIT: " + g.halt_reason : "not hit",
        "new trades": live.pause ? "paused by you" : "allowed", "settings version": a.params_version }),
      h("p", { class: "muted" }, "These limits are fixed in code. The desk can pause new trades, but it can't loosen a limit or reset a stop."));
  },
};

VIEWS.decisions = {
  title: "Agent decisions", tab: "Agent",
  mount(body) {
    const sel = h("select", { onchange: (e) => { state.decFilter = e.target.value; this.update(state.live); } }, h("option", { value: "" }, "All ETFs"), SYMBOLS.map((s) => h("option", { value: s }, s)));
    const only = h("label", { class: "muted" }, h("input", { type: "checkbox", onchange: (e) => { state.blockedOnly = e.target.checked; this.update(state.live); } }), " blocked only");
    this.feed = h("div", { class: "feed" });
    body.append(h("div", { class: "chart-tools" }, sel, only), this.feed);
  },
  update(live) {
    if (!live) return;
    const a = live.agent || {}, items = [];
    for (const r of a.rejections || []) items.push({ ts: r.ts, s: r.symbol, blocked: true, text: (r.strategy ? r.strategy + ": " : "") + r.why, rec: r });
    if (!state.blockedOnly) for (const d of a.decisions || []) {
      const parts = [d.sig && "signal " + short(d.sig, 80), d.act && "→ " + short(d.act, 80), d.rule && (d.rule + (d.ok === false ? " ✗" : ""))].filter(Boolean);
      if (parts.length) items.push({ ts: d.t, s: d.s, text: parts.join(" · "), i: d.i });
    }
    const f = state.decFilter;
    const shown = items.filter((x) => !f || x.s === f).sort((x, y) => String(y.ts).localeCompare(String(x.ts))).slice(0, 200);
    this.feed.replaceChildren(...(shown.length ? shown.map((x) => h("div", { class: "row", onclick: () => showDecision(x) },
      h("span", { class: "t" }, fmtTime(x.ts)), h("span", { class: "s" }, x.s || ""), h("span", { class: "w " + (x.blocked ? "warn" : "") }, x.text)))
      : [h("p", { class: "muted" }, "Nothing yet today.")]));
  },
};
async function showDecision(x) {
  if (x.i == null) { modal("Blocked signal · " + (x.s || ""), kv(x.rec)); return; }
  try { const d = await api("/api/decisions?start=" + x.i + "&limit=1"); modal("Decision · " + (x.s || ""), kv(d.decisions[0])); }
  catch (e) { toast(e.message, "bad"); }
}

VIEWS.trades = {
  title: "Trades today", tab: "Trades",
  mount(body) { this.body = body; },
  update(live) {
    const closed = ((live.agent || {}).closed || []).slice().reverse();
    const total = closed.reduce((s, t) => s + (t.net_pnl || 0), 0);
    const rows = closed.map((t) => h("tr", { class: "click", onclick: () => showTrade(t.i) },
      h("td", { class: "mono muted" }, fmtTime(t.entry_ts, undefined, false) + "–" + fmtTime(t.exit_ts, undefined, false)),
      h("td", null, h("b", null, t.symbol), " ", h("span", { class: "tag " + t.side }, t.side)), h("td", { class: "num" }, t.qty),
      h("td", { class: "num" }, px(t.entry_price)), h("td", { class: "num" }, px(t.exit_price)), h("td", { class: "num " + cls(t.net_pnl) }, money(t.net_pnl, true)),
      h("td", { class: "muted" }, t.strategy), h("td", { class: "muted" }, short(t.exit_reason, 40))));
    this.body.replaceChildren(h("p", null, closed.length + " closed today · net ", h("b", { class: cls(total) }, money(total, true))),
      h("table", null, h("thead", null, h("tr", null, ["Time", "ETF", "Qty", "Entry", "Exit", "Net", "Strategy", "Exit reason"].map((x, i) => h("th", { class: i > 1 && i < 6 ? "num" : "" }, x)))), h("tbody", null, rows)));
  },
};
async function showTrade(i) {
  try {
    const t = await api("/api/trade?i=" + i);
    const dec = t.decision || {}; delete t.decision;
    modal(t.symbol + " " + t.side + " · " + money(t.net_pnl, true), h("div", null, kv(t), h("div", { class: "section" }, "Decision record"), kv(dec)));
  } catch (e) { toast(e.message, "bad"); }
}

VIEWS.log = {
  title: "Log", tab: "Log",
  mount(body) { this.body = body; body.classList.add("feed"); },
  update(live) {
    const a = live.agent || {}, lines = [];
    for (const al of a.alerts || []) lines.push(h("div", { class: "warn" }, "ALERT " + short(al, 400)));
    for (const o of (live.desk_orders || []).slice().reverse()) for (const s of (o.history || []).slice().reverse())
      lines.push(h("div", null, h("span", { class: "t" }, fmtTime(s.at)), " desk " + o.symbol + " " + describeOrder(o) + ": " + s.status + (s.reason ? " (" + s.reason + ")" : "")));
    for (const l of (a.log || []).slice().reverse()) lines.push(h("div", { class: "muted" }, short(l, 400)));
    this.body.replaceChildren(...(lines.length ? lines : [h("p", { class: "muted" }, "Quiet so far.")]));
  },
};

VIEWS.reports = {
  title: "Evening reports", tab: "Reports",
  mount(body) {
    this.days = h("select", { onchange: (e) => this.load(e.target.value) });
    this.out = h("div", { class: "report" }, h("p", { class: "muted" }, "Loading…"));
    body.append(h("div", { class: "chart-tools" }, this.days, h("button", { class: "btn small ghost", onclick: () => this.list() }, "Refresh")), this.out);
    this.list();
  },
  update() {},
  async list() {
    try {
      const d = await api("/api/reports");
      const days = d.days || [];
      this.days.replaceChildren(...days.map((x) => h("option", { value: x }, x)));
      if (days.length) this.load(days[0]); else this.out.replaceChildren(h("p", { class: "muted" }, "No evening report yet."));
    } catch (e) { this.out.replaceChildren(h("p", { class: "warn" }, e.message)); }
  },
  async load(day) {
    try {
      const r = await api("/api/report?day=" + encodeURIComponent(day));
      const sent = r.email ? (r.email.sent ? "Emailed " + fmtTime(r.email.at, undefined, false) + " ET" : "Email not sent" + (r.email.error ? ": " + short(r.email.error, 120) : "")) : "";
      this.out.replaceChildren(...(sent ? [h("p", { class: "muted" }, sent)] : []), ...renderReport(r.text || ""));
    } catch (e) { this.out.replaceChildren(h("p", { class: "warn" }, e.message)); }
  },
};
// A small Markdown reader for the report: headings, bullets, tables and **bold**, built with
// textContent only, so nothing in a report can run as code.
function inline(text) {
  return String(text).split("**").map((part, i) => (i % 2 ? h("b", null, part) : part));
}
function renderReport(md) {
  const out = []; let list = null, table = null;
  const flush = () => { list = null; table = null; };
  for (const raw of md.split("\n")) {
    const line = raw.replace(/\s+$/, "");
    const hm = line.match(/^(#{1,4})\s+(.*)$/);
    if (hm) { flush(); out.push(h(hm[1].length <= 2 ? "h3" : "h4", null, inline(hm[2]))); continue; }
    const lm = line.match(/^\s*[-*]\s+(.*)$/);
    if (lm) { table = null; if (!list) { list = h("ul"); out.push(list); } list.append(h("li", null, inline(lm[1]))); continue; }
    if (/^\s*\|/.test(line)) {
      list = null;
      const cells = line.trim().replace(/^\||\|$/g, "").split("|").map((c) => c.trim());
      if (cells.every((c) => /^:?-{2,}:?$/.test(c))) continue;
      if (!table) { table = h("tbody"); out.push(h("table", null, table)); }
      table.append(h("tr", null, cells.map((c) => h("td", null, inline(c))))); continue;
    }
    flush();
    if (line.trim()) out.push(h("p", null, inline(line)));
  }
  return out.length ? out : [h("p", { class: "muted" }, "This report is empty.")];
}

// ---------- layout ---------------------------------------------------------------------------------
const LAYOUTS = {
  "Full desk": [["watch", 3, 3], ["chart", 6, 3], ["ticket", 3, 3], ["blotter", 6, 2], ["risk", 3, 2], ["trades", 3, 2], ["decisions", 6, 2], ["log", 6, 2], ["reports", 12, 3]],
  "Trading": [["chart", 8, 4], ["ticket", 4, 4], ["blotter", 8, 2], ["risk", 4, 2]],
  "Charts wall": [["charts", 12, 6]],
  "Agent watch": [["decisions", 7, 4], ["watch", 5, 2], ["risk", 5, 2], ["trades", 7, 2], ["log", 5, 2]],
  "Reports": [["reports", 8, 6], ["trades", 4, 3], ["risk", 4, 3]],
};

function selectSymbol(sym, broadcast) {
  if (!SYMBOLS.includes(sym)) return;
  state.symbol = sym;
  for (const v of Object.values(state.views)) v.onSymbol && v.onSymbol();
  const w = state.views.watch; if (w && state.live) w.update(state.live);
  if (broadcast && bc) bc.postMessage({ type: "select", symbol: sym });
}

function panel(name, span) {
  const v = VIEWS[name];
  const pop = h("button", { class: "btn small ghost pop", title: "Open in its own window (drag it to another monitor)", onclick: () =>
    window.open("/?view=" + name + "&symbol=" + state.symbol + (DEMO ? "&demo=1" : ""), "desk-" + name + "-" + Date.now(), "popup,width=1100,height=720") }, "⧉");
  const body = h("div", { class: "panel-body" });
  const el = h("section", { class: "panel", "data-view": name }, h("div", { class: "panel-head" }, h("span", { class: "title" }, v.title), pop), body);
  if (span) el.style.cssText = "grid-column: span " + span[0] + "; grid-row: span " + span[1];
  return { el, body };
}

function build(layoutName) {
  for (const v of Object.values(state.views)) { if (v.timer) clearInterval(v.timer); if (v.chart) v.chart.remove(); if (v.minis) v.minis.forEach((m) => m.chart.remove()); }
  state.views = {};
  const grid = $("grid"); grid.replaceChildren();
  let list;
  if (SOLO && VIEWS[SOLO]) { document.body.classList.add("single"); list = [[SOLO]]; document.title = VIEWS[SOLO].title + " · Trading Desk"; }
  else if (isPhone()) list = ["watch", "blotter", "chart", "ticket", "risk", "decisions", "trades", "log"].map((n) => [n]);
  else list = LAYOUTS[layoutName] || LAYOUTS["Full desk"];
  for (const [name, ...span] of list) {
    const p = panel(name, span.length ? span : null);
    grid.append(p.el);
    const v = Object.create(VIEWS[name]);
    state.views[name] = v;
    v.mount(p.body);
  }
  // phone: one view at a time with tabs at the bottom
  const tabs = $("tabs"); tabs.replaceChildren();
  if (isPhone() && !SOLO) {
    const show = (name) => {
      for (const el of grid.children) el.classList.toggle("active", el.dataset.view === name);
      for (const b of tabs.children) b.classList.toggle("sel", b.dataset.view === name);
      sessionStorage.setItem("desk.tab", name);
      window.dispatchEvent(new Event("resize"));
    };
    for (const [name] of list) tabs.append(h("button", { "data-view": name, onclick: () => show(name) }, VIEWS[name].tab || VIEWS[name].title));
    show(sessionStorage.getItem("desk.tab") || "watch");
  } else for (const el of grid.children) el.classList.add("active");
  if (state.live) applyLive(state.live);
}

function setupLayoutPicker() {
  const sel = $("layout"); sel.replaceChildren(...Object.keys(LAYOUTS).map((k) => h("option", { value: k }, k)));
  sel.value = localStorage.getItem("desk.layout") || "Full desk";
  sel.onchange = () => { localStorage.setItem("desk.layout", sel.value); build(sel.value); };
}

let built = false;
function showDesk() {
  $("signin").classList.add("hidden"); $("desk").classList.remove("hidden");
  if (!built) {
    built = true;
    setupLayoutPicker();
    build($("layout").value);
    let wasPhone = isPhone();
    addEventListener("resize", () => { if (isPhone() !== wasPhone) { wasPhone = isPhone(); build($("layout").value); } });
    startLive();
  }
  pollOnce();
}

$("signout").onclick = signOut;
$("modal-close").onclick = closeModal;
$("modal").onclick = (e) => { if (e.target === $("modal")) closeModal(); };
document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeModal(); });
$("pause-btn").onclick = async () => {
  const paused = !!(state.live && state.live.pause);
  const ok = await confirmBox(paused ? "Resume new trades?" : "Pause new trades?",
    paused ? "The agent and your desk orders can open trades again." : "No new trades open until you resume, from the agent or the desk. Open trades keep their stops and still close by the end of the day.",
    paused ? "Resume" : "Pause", !paused);
  if (!ok) return;
  try { await api("/api/pause", { method: "POST", body: { paused: !paused, reason: paused ? "" : "paused on the trading desk" } }); pollOnce(); }
  catch (e) { toast(e.message, "bad"); }
};
if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});
if (token()) showDesk(); else startSignIn();
