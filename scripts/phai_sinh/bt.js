// Chạy lại bot thật (live_core.step) trên dữ liệu 1 phút lịch sử. node bt.js [from] [to] [cfgJSONoverride]
const E = require('./paper_engine.js'), {liveCore} = require('./live_core.js'), core = liveCore(E), fs = require('fs');
const FROM = process.argv[2] || '2020-07-01', TO = process.argv[3] || '2099', OV = JSON.parse(process.argv[4] || '{}'), STEP = +(process.env.STEP || 2);
const cfg = Object.assign(JSON.parse(fs.readFileSync('config.json')).plan, {resetOn: null}, OV);
if (OV.noRegime) cfg.regimeOff = '';
if (OV.delay) for (const k of Object.keys(E.SIG)) { const f = E.SIG[k]; E.SIG[k] = (d, ...a) => { const s = f(d, ...a); if (!s || s.ei + OV.delay >= d.b.length) return s; return Object.assign({}, s, {ei: s.ei + OV.delay}); }; }
if (OV.minStop || OV.stopMul) for (const k of Object.keys(E.SIG)) { const f = E.SIG[k]; E.SIG[k] = (d, ...a) => { const s = f(d, ...a); if (!s) return s; return Object.assign({}, s, {stop: Math.max(OV.minStop || 0, s.stop * (OV.stopMul || 1))}); }; }
const vn = t => { const d = new Date((t + 7 * 3600) * 1000); return [d.toISOString().slice(0, 10), d.toISOString().slice(11, 16)]; };
global.CACHE = global.CACHE || {};
function load() {
  const m1 = JSON.parse(fs.readFileSync('m1.json')), P = {T: [], O: [], H: [], L: [], C: [], V: []}, byDay = new Map();
  for (const r of m1) { P.T.push(r[0]); P.O.push(r[1]); P.H.push(r[2]); P.L.push(r[3]); P.C.push(r[4]); P.V.push(r[5]);
    const [d, hm] = vn(r[0]); if (hm >= '09:00' && hm <= '14:45') { if (!byDay.has(d)) byDay.set(d, []); byDay.get(d).push({hm, o: r[1], h: r[2], l: r[3], c: r[4], v: r[5]}); } }
  const days = E.prepATC(E.prepDays(P, 40));
  const ix = new Map(); for (const r of JSON.parse(fs.readFileSync('ix5.json'))) { const [d, hm] = vn(r[0]); if (!ix.has(d)) ix.set(d, []); ix.get(d).push({m: +hm.slice(0, 2) * 60 + +hm.slice(3), h: r[2], l: r[3], c: r[4], v: r[5]}); }
  const f2 = new Map(); for (const r of JSON.parse(fs.readFileSync('f2.json'))) { const [d, hm] = vn(r[0]); if (!f2.has(d)) f2.set(d, []); f2.get(d).push({m: +hm.slice(0, 2) * 60 + +hm.slice(3), c: r[4]}); }
  return {days, byDay, ix, f2, td: JSON.parse(fs.readFileSync('td-hist.json'))};
}
const D = load();
function regimeOf(c) { const J = c.length - 1; if (J < 251) return null; let path = 0; for (let k = J - 19; k <= J; k++) path += Math.abs(c[k] - c[k - 1]);
  const er = path ? Math.abs(c[J] - c[J - 20]) / path : 0;
  const rv = k0 => { let s = 0, q = 0; for (let k = k0 - 19; k <= k0; k++) { const r = Math.log(c[k] / c[k - 1]); s += r; q += r * r; } return Math.sqrt(Math.max(0, q / 20 - (s / 20) ** 2)); };
  const v = rv(J); let b = 0, t = 0; for (let k = J - 230; k < J; k += 5) { t++; if (rv(k) < v) b++; } const vp = b / t; return {er, vp, xu: er > 0.3, bd: vp > 0.6}; }
function tdSig(prev) { const H = D.td; const v = H[prev]; if (v == null) return null; const past = Object.keys(H).filter(k => k < prev).sort().slice(-60).map(k => H[k]);
  const qt = f => { const a = [...past].sort((x, y) => x - y); return a[Math.floor(f * (a.length - 1))]; }; return {v, lo: past.length >= 40 ? qt(0.3) : -476, hi: past.length >= 40 ? qt(0.7) : 1176, date: prev}; }
const pad = n => String(n).padStart(2, '0');
let st = null; const daily = [], trades = [];
for (let i = 1; i < D.days.length; i++) {
  const date = D.days[i].date; if (date < FROM || date > TO) continue;
  const hist = D.days.slice(Math.max(0, i - 300), i); let bars = D.byDay.get(date); if (!bars) continue;
  if (bars[bars.length - 1].hm < '14:45') { const z = bars[bars.length - 1]; bars = bars.concat([{hm: '14:45', o: z.c, h: z.c, l: z.c, c: z.c, v: 0}]); }   // thiếu nến ATC: đóng ở giá cuối
  if (!st) st = core.newState(cfg, hist);
  const eq0 = st.eq;
  const ext = {sp: null, spFail: false, f2: OV.noF2 ? [] : (D.f2.get(date) || []), td: cfg.td ? tdSig(hist[hist.length - 1].date) : null, regime: cfg.regimeOff ? regimeOf(hist.map(x => x.close)) : null};
  const ix = D.ix.get(date) || [];
  let msgs = [];
  for (let m = 9 * 60; m <= 14 * 60 + 50; m += STEP) { const hm = pad(Math.floor(m / 60)) + ':' + pad(m % 60);
    msgs = msgs.concat(core.step(cfg, st, hist, bars.filter(x => x.hm <= hm), hm, date, ix, ext)); }
  for (const p of (st.day && st.day.pos) || []) trades.push({date, k: p.k, side: p.side, q: p.q, add: p.add ? p.add.q : 0, pts: p.pts, pnl: p.pnl, R: p.stop});
  daily.push({date, eq: st.eq, d: st.eq - eq0, ixn: ix.length});
  if (st.stopped && !OV.noKill) { st.stopped = false; st.killed = (st.killed || 0) + 1; st.peak = st.eq; }   // ghi nhận nhưng chạy tiếp để xem cả giai đoạn
}
fs.writeFileSync(process.env.OUT || 'res.json', JSON.stringify({cfg, daily, trades, killed: st.killed || 0}));
// tóm tắt
const y = {}; let pk = cfg.capital, mdd = 0;
for (const x of daily) { pk = Math.max(pk, x.eq); mdd = Math.min(mdd, x.eq / pk - 1); const k = x.date.slice(0, 4); y[k] = y[k] || {s: null, e: 0, n: 0}; if (y[k].s == null) y[k].s = x.eq - x.d; y[k].e = x.eq; }
const yrs = (new Date(daily[daily.length - 1].date) - new Date(daily[0].date)) / 365.25 / 864e5, cagr = (daily[daily.length - 1].eq / cfg.capital) ** (1 / yrs) - 1;
const w = trades.filter(t => t.pnl > 0).length;
console.log(`${daily[0].date}→${daily[daily.length - 1].date} CAGR ${(cagr * 100).toFixed(1)}% maxDD ${(mdd * 100).toFixed(1)}% lệnh ${trades.length} thắng ${(w / trades.length * 100).toFixed(0)}% kill ${st.killed || 0}`);
console.log(Object.entries(y).map(([k, v]) => `${k}:${((v.e / v.s - 1) * 100).toFixed(0)}%`).join(' '));
