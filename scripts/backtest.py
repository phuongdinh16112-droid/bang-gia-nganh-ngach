# Backtest 3 cách đánh quanh GDKHQ cổ tức tiền -> data/backtest.json
# Dữ liệu: giá điều chỉnh FireAnt (đã gồm cổ tức), lịch cổ tức VNDirect (ngày công bố, ngày GDKHQ, đ/cp).
# Lệnh vào: giá đóng cửa phiên đầu tiên SAU ngày công bố, nhưng không sớm hơn 10 phiên trước GDKHQ.
#   A  Chạy trước: bán ở phiên liền trước GDKHQ (không nhận cổ tức).
#   B  Giữ qua: bán sau GDKHQ 10 phiên (nhận cổ tức, trừ 5% thuế).
#   C  Kết hợp: tới phiên liền trước GDKHQ, nếu đang lãi >= 3% thì bán như A, chưa thì giữ như B.
# Phí: mua 0,15%; bán 0,15% + thuế bán 0,1%.
import json, sys, time, datetime, urllib.request, statistics
from concurrent.futures import ThreadPoolExecutor
from groups import SYMS, SECTOR, UA
FEE_BUY, FEE_SELL, DIV_TAX, TAKE = 0.0015, 0.0025, 0.05, 0.03
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
start = (today - datetime.timedelta(days=3 * 365 + 60)).isoformat()
def get(s):
    u = f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={start}&endDate={today.isoformat()}"
    for i in range(3):
        try: return s, json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
        except Exception: time.sleep(2)
    return s, []
with ThreadPoolExecutor(8) as ex: px = dict(ex.map(get, SYMS + ["VNINDEX"]))
ev = []
for i in range(0, len(SYMS), 15):
    u = ("https://api-finfo.vndirect.com.vn/v4/events?q=code:" + ",".join(SYMS[i:i+15]) +
         "~type:DIVIDEND~locale:VN~effectiveDate:gte:" + (today - datetime.timedelta(days=3 * 365)).isoformat() + "&size=1000&sort=effectiveDate:asc")
    ev += json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30)).get("data", [])
series = lambda s: sorted((r["Date"][:10], r["Close"]) for r in px.get(s) or [] if r["Date"][:10] < today.isoformat())
V = dict(series("VNINDEX"))
trades = []
for s in SYMS:
    q = series(s); ds = [d for d, _ in q]; cs = [c for _, c in q]
    done = set()
    for e in ev:
        if e["code"] != s or not e.get("dividend") or e["effectiveDate"] in done: continue
        done.add(e["effectiveDate"])
        k = next((i for i, d in enumerate(ds) if d >= e["effectiveDate"]), None)
        if k is None or k + 10 >= len(cs) or k < 12: continue
        j = next((i for i, d in enumerate(ds) if d > (e.get("disclosureDate") or "")), None)
        if j is None: continue
        b = max(j, k - 11)
        if b > k - 2: continue
        buy, pre, post = cs[b], cs[k-1], cs[k+10]
        tax = DIV_TAX * e["dividend"] / pre if pre else 0
        net = lambda sell, t=0: (sell * (1 - FEE_SELL)) / (buy * (1 + FEE_BUY)) - 1 - t
        rA, rB = net(pre), net(post, tax)
        rC = rA if pre / buy - 1 >= TAKE else rB
        vni = lambda a, z: (V.get(ds[z]) / V.get(ds[a]) - 1) if V.get(ds[a]) and V.get(ds[z]) else None
        ma20 = sum(cs[b-19:b+1]) / 20 if b >= 19 else None; ma50 = sum(cs[b-49:b+1]) / 50 if b >= 49 else None
        up = bool(ma20 and ma50 and buy > ma20 > ma50)
        prev = [t for t in trades if t["s"] == s and t["ex"] < ds[b]]
        vi = [d for d in sorted(V) if d <= ds[b]][-50:]
        weak = None
        if len(vi) == 50:
            m20 = sum(V[d] for d in vi[-20:]) / 20; m50 = sum(V[d] for d in vi) / 50
            weak = V[vi[-1]] < m50 or m20 < m50
        trades.append({"weak": weak, "up": up, "pA": round(statistics.mean([t["A"] for t in prev]), 2) if prev else None, "s": s, "sec": SECTOR[s], "ex": e["effectiveDate"], "in": ds[b], "dv": e["dividend"], "dy": round(e["dividend"] / pre * 100, 2),
                       "A": round(rA * 100, 2), "B": round(rB * 100, 2), "C": round(rC * 100, 2), "Cx": "A" if rC == rA else "B",
                       "vA": round(vni(b, k - 1) * 100, 2) if vni(b, k - 1) is not None else None,
                       "vB": round(vni(b, k + 10) * 100, 2) if vni(b, k + 10) is not None else None,
                       "dA": k - 1 - b, "dB": k + 10 - b})
def summ(key, rows):
    r = [t[key] for t in rows]
    if not r: return None
    vk = "vA" if key == "A" else "vB"
    vx = [t[key] - t[vk] for t in rows if t[vk] is not None] if key != "C" else [t["C"] - (t["vA"] if t["Cx"] == "A" else t["vB"]) for t in rows if t["vA"] is not None and t["vB"] is not None]
    down = [t[key] for t in rows if (t["vA"] if key == "A" or (key == "C" and t["Cx"] == "A") else t["vB"]) is not None and (t["vA"] if key == "A" or (key == "C" and t["Cx"] == "A") else t["vB"]) < -1]
    return {"n": len(r), "avg": round(statistics.mean(r), 2), "med": round(statistics.median(r), 2), "win": round(100 * sum(x > 0 for x in r) / len(r)),
            "best": max(r), "worst": min(r), "ex": round(statistics.mean(vx), 2) if vx else None,
            "down_n": len(down), "down_avg": round(statistics.mean(down), 2) if down else None,
            "days": round(statistics.mean([t["dA"] if key == "A" or (key == "C" and t["Cx"] == "A") else t["dB"] for t in rows]), 1)}
# Mô phỏng danh mục: 5 phần vốn bằng nhau, vào lệnh theo thứ tự thời gian khi còn phần trống, lãi kép
def port(key, slots=5, rows=None):
    cap = [1.0] * slots; free = [""] * slots; eq = []
    for t in sorted(trades if rows is None else rows, key=lambda t: t["in"]):
        hold = t["dA"] if key == "A" or (key == "C" and t["Cx"] == "A") else t["dB"]
        i = next((i for i in range(slots) if free[i] <= t["in"]), None)
        if i is None: continue
        cap[i] *= 1 + t[key] / 100
        exit_d = (datetime.date.fromisoformat(t["in"]) + datetime.timedelta(days=int(hold * 1.45) + 1)).isoformat()
        free[i] = exit_d; eq.append([exit_d, round(sum(cap) / slots, 4)])
    return {"total": round((sum(cap) / slots - 1) * 100, 1), "curve": sorted(eq)}
# D = kết hợp: chỉ đánh cách A khi lúc vào thị trường đang yếu và cổ tức ≥ 3% giá
DY = 3
D = [t for t in trades if t["weak"] and t["dy"] >= DY]
years = sorted({t["ex"][:4] for t in trades})
first = min((t["in"] for t in trades), default=None)
vd = sorted(V)
vstart = next((d for d in vd if d >= (first or vd[0])), vd[0])
out = {"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
       "rules": {"fee_buy": FEE_BUY, "fee_sell": FEE_SELL, "div_tax": DIV_TAX, "take": TAKE},
       "all": {k: summ(k, trades) for k in "ABC"},
       "years": {y: {k: summ(k, [t for t in trades if t["ex"][:4] == y]) for k in "ABC"} for y in years},
       "port": {**{k: port(k) for k in "ABC"}, "D": port("A", rows=D)},
       "vni": {"from": vstart, "total": round((V[vd[-1]] / V[vstart] - 1) * 100, 1)},
       "bySym": {}, "trades": sorted(trades, key=lambda t: t["ex"], reverse=True)}
# Một số nhóm lệnh để so sánh
G2 = [("Tất cả", lambda t: True), ("Cổ tức ≥ 5% giá", lambda t: t["dy"] >= 5),
      ("Thị trường yếu lúc vào (VNI dưới MA50)", lambda t: t["weak"]), ("Mã đang xu hướng tăng lúc vào", lambda t: t["up"]),
      ("Lần trước của mã có lãi (cách A)", lambda t: t["pA"] is not None and t["pA"] > 0)]
out["groups"] = [{"name": n, **{k: summ(k, [t for t in trades if f(t)]) for k in "ABC"}} for n, f in G2]
def regime(lo, hi):
    rows = [t for t in trades if t["vA"] is not None and lo <= t["vA"] < hi]
    return {"n": len(rows), "A": round(statistics.mean(t["A"] for t in rows), 2) if rows else None,
            "v": round(statistics.mean(t["vA"] for t in rows), 2) if rows else None,
            "beat": round(100 * sum(t["A"] > t["vA"] for t in rows) / len(rows)) if rows else None}
out["regime"] = [{"name": "VNI giảm hơn 3%", **regime(-99, -3)}, {"name": "VNI giảm 1–3%", **regime(-3, -1)},
                 {"name": "VNI đi ngang (±1%)", **regime(-1, 1)}, {"name": "VNI tăng hơn 1%", **regime(1, 99)}]
# Thu gọn đường vốn (tối đa ~120 điểm) và VN-Index cùng mốc
for k in "ABC":
    c = out["port"][k]["curve"]; step = max(1, len(c) // 120)
    out["port"][k]["curve"] = c[::step] + ([c[-1]] if c and c[-1] not in c[::step] else [])
vw = [d for d in vd if d >= vstart][::5]
out["vcurve"] = [[d, round(V[d] / V[vstart], 4)] for d in vw]
out["all"]["D"] = summ("A", D); out["rules"]["d_dy"] = DY
for y in years: out["years"][y]["D"] = summ("A", [t for t in D if t["ex"][:4] == y])
c = out["port"]["D"]["curve"]; step = max(1, len(c) // 120); out["port"]["D"]["curve"] = c[::step] + ([c[-1]] if c and c[-1] not in c[::step] else [])
out["recent"] = [{k: t[k] for k in ("s", "ex", "in", "dy", "A", "B", "C", "vA", "weak")} for t in out["trades"][:40]]
out.pop("trades")
vl = vd[-50:]; m20 = sum(V[d] for d in vl[-20:]) / 20; m50 = sum(V[d] for d in vl) / 50
out["now"] = {"date": vd[-1], "vni": round(V[vd[-1]], 2), "m20": round(m20, 2), "m50": round(m50, 2), "weak": V[vd[-1]] < m50 or m20 < m50}
for s in SYMS:
    rows = [t for t in trades if t["s"] == s]
    if rows: out["bySym"][s] = {k: summ(k, rows) for k in "ABC"}
json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, separators=(",", ":"))
print(len(trades), "lệnh")
for k in "ABCD": print(k, out["all"][k], "danh mục", out["port"][k]["total"])
for y in years: print(y, {k: (out["years"][y][k]["n"], out["years"][y][k]["avg"], out["years"][y][k]["win"]) for k in "ABC"})
print("VNI", out["vni"])
