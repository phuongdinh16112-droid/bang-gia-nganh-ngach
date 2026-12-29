# Mức tham khảo mỗi ngày từ giá lịch sử FireAnt -> data/base.json
# base[mã] = [ngành, GTGD TB20 (tỷ), xu hướng, điểm mua, cắt lỗ, TP1, TP2, giá đóng cửa, % phiên, GTGD (tỷ), giá phiên trước]
# dfn[mã] = độ phòng thủ so với VN-Index trong 250 phiên gần nhất:
#   b: beta, c: tương quan, dc: % mức giảm của VNI mà mã chịu theo (TB các phiên VNI giảm),
#   up: % số phiên VNI giảm mà mã vẫn tăng, rs3: hơn/kém VNI 3 tháng (điểm %),
#   dv: cổ tức tiền 12 tháng (đ/cp), dy: lợi suất cổ tức 12 tháng (%), nx: [ngày GDKHQ sắp tới, đ/cp, loại], s: điểm phòng thủ 0–100
import json, sys, time, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
from groups import G, SYMS, SECTOR, UA
HNX = set("TVD NBC THT HLC MDC CST TMB CDN LAS TNG SLS NTP IDC PVS PVC PVB CLM".split())   # dự phòng khi không lấy được sàn
UPCOM = set("DRI SGP MPC QNS MML VLB PHP VGR VCP ACV PCB VEC AMS".split())
EXL = {}   # sàn hiện tại lấy trực tiếp mỗi ngày (VPS), để mã chuyển sàn tự cập nhật bước giá
try:
    for i in range(0, len(SYMS), 80):
        for q in json.load(urllib.request.urlopen(urllib.request.Request("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(SYMS[i:i + 80]), headers=UA), timeout=30)):
            m = {"STO": "HOSE", "STX": "HNX", "UPX": "UPCoM"}.get(q.get("marketId"))
            if m: EXL[q["sym"]] = m
except Exception as e: print("sàn lỗi", e)
def tick(p, ex): return 100 if ex != "HOSE" else 10 if p < 10000 else 50 if p < 50000 else 100
def get(s):
    end = (datetime.date.today() + datetime.timedelta(days=1)).isoformat(); start = (datetime.date.today() - datetime.timedelta(days=1150)).isoformat()
    u = f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={start}&endDate={end}"
    for i in range(3):
        try: return s, json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
        except Exception: time.sleep(2)
    return s, None
with ThreadPoolExecutor(8) as ex: res = dict(ex.map(get, SYMS + ["VNINDEX"]))
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date().isoformat()
def real(s):   # giá trị khớp thật từng phiên (giá chưa điều chỉnh × khối lượng khớp). Giá điều chỉnh × khối lượng thật làm mã vừa chia thưởng ra số quá thấp (28/12/2026: TMB 1,13 tỷ, thật 2,87 tỷ)
    u = f"https://www.fireant.vn/api/Data/Companies/HistoricalQuotes?symbol={s}&startDate={(datetime.date.today() - datetime.timedelta(days=60)).isoformat()}&endDate={today}"
    for i in range(3):
        try: return s, {r["Date"][:10]: r["PriceClose"] * r["DealVolume"] / 1e9 for r in json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30)) if r.get("PriceClose") and r.get("DealVolume") is not None}
        except Exception: time.sleep(2)
    return s, {}
with ThreadPoolExecutor(8) as ex: RV = dict(ex.map(real, SYMS))
base = {}
for s in SYMS:
    q = sorted(res.get(s) or [], key=lambda r: r["Date"])
    q = [r for r in q if r["Date"][:10] < today]  # chỉ phiên đã đóng cửa
    if len(q) < 55: continue
    c = [r["Close"] for r in q]; v = [r["Volume"] for r in q]
    hi = [r.get("High") or r["Close"] for r in q]; lo = [r.get("Low") or r["Close"] for r in q]
    ex = EXL.get(s) or ("HNX" if s in HNX else "UPCoM" if s in UPCOM else "HOSE")
    val = [RV.get(s, {}).get(r["Date"][:10], a * b / 1e9) for r, a, b in zip(q, c, v)]
    av20 = sum(val[-20:]) / 20
    ma20 = sum(c[-20:]) / 20; ma50 = sum(c[-50:]) / 50
    atr = sum(max(hi[i] - lo[i], abs(hi[i] - c[i-1]), abs(lo[i] - c[i-1])) for i in range(len(c) - 14, len(c))) / 14
    r20 = max(hi[-20:])
    trend = "Tăng" if ma20 > ma50 and c[-1] > ma50 else "Giảm" if ma20 < ma50 and c[-1] < ma50 else "Đi ngang"
    tk = tick(c[-1], ex); rd = lambda x: int(round(x / tk) * tk)
    buy = rd(ma20) if trend == "Tăng" else rd(r20)
    sl = rd(max(buy - 2 * atr, buy * 0.92))
    if sl >= buy: sl = buy - tk
    risk = buy - sl
    base[s] = [SECTOR[s], round(av20, 2), trend, buy, sl, rd(buy + 1.5 * risk), rd(buy + 3 * risk), round(c[-1]), round((c[-1] / c[-2] - 1) * 100, 2), round(val[-1], 2), round(c[-2]), round((max(c[-40:]) / min(c[-40:]) - 1) * 100, 1)]
if len(base) < 80: sys.exit("Thiếu mã: %d" % len(base))

# ---------- Độ phòng thủ so với VN-Index ----------
def closes(s):
    return {r["Date"][:10]: r["Close"] for r in (res.get(s) or []) if r["Date"][:10] < today}
vni = closes("VNINDEX")
dates = sorted(vni)[-251:]
vr = [vni[dates[i]] / vni[dates[i-1]] - 1 for i in range(1, len(dates))]
def mean(a): return sum(a) / len(a) if a else 0
# Cổ tức (VNDirect): tiền mặt 12 tháng qua và sự kiện quyền sắp tới
y1 = (datetime.date.fromisoformat(today) - datetime.timedelta(days=365)).isoformat()
y3 = (datetime.date.fromisoformat(today) - datetime.timedelta(days=3 * 365)).isoformat()
ev = []
for i in range(0, len(SYMS), 15):
    u = ("https://api-finfo.vndirect.com.vn/v4/events?q=code:" + ",".join(SYMS[i:i+15]) +
         "~type:DIVIDEND,KINDDIV,STOCKDIV~locale:VN~effectiveDate:gte:" + y3 + "&size=1000&sort=effectiveDate:asc")
    try: ev += json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30)).get("data", [])
    except Exception as e: print("cổ tức lỗi", e)
dfn = {}
for s in base:
    sc = closes(s)
    if len(dates) < 120 or vr == []: break
    sr = []; xr = []
    for i in range(1, len(dates)):
        a, b = sc.get(dates[i-1]), sc.get(dates[i])
        if a and b: sr.append(b / a - 1); xr.append(vr[i-1])
    if len(sr) < 60: continue
    mx, ms = mean(xr), mean(sr)
    cov = mean([(x - mx) * (y - ms) for x, y in zip(xr, sr)]); vx = mean([(x - mx) ** 2 for x in xr]); vy = mean([(y - ms) ** 2 for y in sr])
    down = [(x, y) for x, y in zip(xr, sr) if x < 0]
    dc = mean([y for x, y in down]) / mean([x for x, y in down]) * 100 if down else None
    last = base[s][7]
    d3 = dates[-64] if len(dates) > 64 else dates[0]
    rs3 = ((last / sc[d3] - 1) - (vni[dates[-1]] / vni[d3] - 1)) * 100 if sc.get(d3) else None
    cash = [e for e in ev if e["code"] == s and e["type"] == "DIVIDEND" and y1 < e["effectiveDate"] <= today and e.get("dividend")]
    dv = sum(e["dividend"] for e in cash)
    nxt = [e for e in ev if e["code"] == s and e["effectiveDate"] > today]
    nx = [nxt[0]["effectiveDate"], round(nxt[0].get("dividend") or 0), nxt[0].get("note") or ""] if nxt else None
    dfn[s] = {"b": round(cov / vx, 2) if vx else None, "c": round(cov / (vx * vy) ** 0.5, 2) if vx and vy else None,
              "dc": round(dc) if dc is not None else None, "up": round(100 * sum(1 for x, y in down if y > 0) / len(down)) if down else None,
              "rs3": round(rs3, 1) if rs3 is not None else None, "dv": round(dv), "dy": round(dv / last * 100, 1) if last else 0, "nx": nx}

# Thời điểm vào/ra quanh GDKHQ cổ tức tiền (3 năm, giá điều chỉnh nên đã gồm cổ tức):
#   p10/p20: lãi TB nếu mua 10/20 phiên trước GDKHQ và bán phiên liền trước GDKHQ (không nhận cổ tức)
#   h: lãi TB nếu mua 10 phiên trước, giữ qua GDKHQ, bán 10 phiên sau (có cổ tức, trước thuế)
#   a10: lãi TB nếu mua đúng ngày GDKHQ và bán 10 phiên sau; w: tỷ lệ lần p10 có lãi
for s, d in dfn.items():
    q = sorted((r["Date"][:10], r["Close"]) for r in (res.get(s) or []) if r["Date"][:10] < today)
    ds = [x[0] for x in q]; cs = [x[1] for x in q]
    P10 = []; P20 = []; H = []; A10 = []
    seen_ex = set()
    for e in ev:
        if e["code"] != s or e["type"] != "DIVIDEND" or not e.get("dividend") or e["effectiveDate"] in seen_ex: continue
        seen_ex.add(e["effectiveDate"])
        k = next((i for i, x in enumerate(ds) if x >= e["effectiveDate"]), None)
        if k is None or k < 21 or k + 10 >= len(cs): continue
        P10.append(cs[k-1] / cs[k-11] - 1); P20.append(cs[k-1] / cs[k-21] - 1)
        H.append(cs[k+10] / cs[k-11] - 1); A10.append(cs[k+10] / cs[k] - 1)
    if P10:
        pc = lambda a: round(100 * sum(a) / len(a), 1)
        d["dt"] = {"n": len(P10), "p10": pc(P10), "p20": pc(P20), "h": pc(H), "a10": pc(A10), "w": round(100 * sum(1 for x in P10 if x > 0) / len(P10))}
# Điểm phòng thủ: trung bình thứ hạng (beta thấp, ít giảm theo VNI, hay tăng khi VNI giảm, cổ tức cao, mạnh hơn VNI 3 tháng)
def rank(key, good_high):
    v = sorted((d[key], s) for s, d in dfn.items() if d[key] is not None)
    n = max(len(v) - 1, 1)
    return {s: (i / n if good_high else 1 - i / n) for i, (_, s) in enumerate(v)}
R = [rank("b", False), rank("dc", False), rank("up", True), rank("dy", True), rank("rs3", True)]
for s, d in dfn.items():
    p = [r[s] for r in R if s in r]
    d["s"] = round(100 * sum(p) / len(p)) if p else None

_vc = [vni[d] for d in sorted(vni)]
VNI = {"up": _vc[-1] > sum(_vc[-50:]) / 50} if len(_vc) >= 50 else None
# Mã Sở cảnh báo, hạn chế hoặc lỗ 2 năm liền: bảng giá không nêu tên khi đang lọc. Nguồn lỗi thì giữ danh sách cũ
try:
    from risk import risk
    RK = {s: v[1] for s, v in risk(SYMS).items()}
except Exception as e:
    print("nguy cơ lỗi", e)
    try: RK = json.load(open(sys.argv[1])).get("rk") or {}
    except Exception: RK = {}
json.dump({"asof": today, "groups": G, "rk": RK, "base": base, "dfn": dfn,
           "vni": {"close": round(vni[dates[-1]], 2), "up": VNI["up"] if VNI else None, "rs_note": "VNI 3 tháng %.1f%%" % ((vni[dates[-1]] / vni[dates[-64]] - 1) * 100)}}, open(sys.argv[1], "w"), ensure_ascii=False, separators=(",", ":"))
print("base", len(base))
