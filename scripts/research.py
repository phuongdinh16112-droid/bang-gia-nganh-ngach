# Backtest mở rộng ~12 năm quanh GDKHQ cổ tức tiền -> data/research.json
# Nguồn: giá lịch sử VNDirect (giá thật + giá điều chỉnh). Ngày GDKHQ và số tiền cổ tức suy ra từ hệ số điều chỉnh:
#   phiên có hệ số đổi, số tiền tròn trăm đồng và < 20% giá  => chia cổ tức tiền (đã đối chiếu khớp lịch VNDirect 2022-2026).
#   Cổ tức cổ phiếu, phát hành thêm, gộp tiền + cổ phiếu bị loại.
# Lệnh: mua giá đóng cửa phiên k-E (k = phiên GDKHQ), bán giá đóng cửa phiên k+X. X >= 0 thì nhận cổ tức (trừ 5% thuế).
# Phí: mua 0,15%; bán 0,15% + thuế bán 0,1%.
import json, os, sys, time, datetime, urllib.request, statistics, random
from concurrent.futures import ThreadPoolExecutor
from groups import SYMS, SECTOR, UA
FB, FS, TAX = 0.0015, 0.0025, 0.05
START = "2014-01-01"
CACHE = os.environ.get("BT_CACHE")
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date().isoformat()

def fetch(s):
    if CACHE and os.path.exists(f"{CACHE}/{s}.json"): return s, json.load(open(f"{CACHE}/{s}.json"))
    d = []
    for pg in range(1, 8):
        u = f"https://api-finfo.vndirect.com.vn/v4/stock_prices?sort=date&q=code:{s}~date:gte:{START}&size=1000&page={pg}"
        for i in range(3):
            try: r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))["data"]; break
            except Exception: time.sleep(3); r = None
        if r is None: break
        d += [[x["date"], x["close"], x["adClose"], x.get("nmValue") or 0] for x in r]
        if len(r) < 1000: break
    d = sorted({x[0]: x for x in d}.values())
    if CACHE: json.dump(d, open(f"{CACHE}/{s}.json", "w"))
    return s, d

def fetch_vni():
    if CACHE and os.path.exists(f"{CACHE}/VNINDEX.json"): return json.load(open(f"{CACHE}/VNINDEX.json"))
    u = f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol=VNINDEX&startDate={START}&endDate={today}"
    d = sorted([r["Date"][:10], r["Close"]] for r in json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60)))
    if CACHE: json.dump(d, open(f"{CACHE}/VNINDEX.json", "w"))
    return d

with ThreadPoolExecutor(6) as ex: P = dict(ex.map(fetch, SYMS))
V = {d: c for d, c in fetch_vni() if d < today}
VD = sorted(V); VI = {d: i for i, d in enumerate(VD)}
def vweak(d):  # thị trường yếu: VNI dưới MA50 hoặc MA20 dưới MA50 (tính tới phiên d)
    i = VI.get(d)
    if i is None or i < 50: return None
    w = [V[x] for x in VD[i - 49:i + 1]]; m50 = sum(w) / 50; m20 = sum(w[-20:]) / 20
    return w[-1] < m50 or m20 < m50
def vret(a, b): return (V[b] / V[a] - 1) * 100 if a in V and b in V else None
# Rổ đều 94 mã (giá điều chỉnh): mức chuẩn để loại phần lãi chỉ do chọn mã tốt
_px = {s: {x[0]: x[2] for x in d if x[2]} for s, d in P.items()}
BI = {}; lvl = 1.0
for i, d in enumerate(VD):
    if i:
        p0 = VD[i - 1]; g = [_px[s][d] / _px[s][p0] for s in SYMS if d in _px[s] and p0 in _px[s]]
        g = [x for x in g if 0.5 < x < 1.5]
        if g: lvl *= sum(g) / len(g)
    BI[d] = lvl
def bret(a, b): return (BI[b] / BI[a] - 1) * 100 if a in BI and b in BI else None

# ---- Tìm sự kiện cổ tức tiền ----
EV = []
for s, d in P.items():
    d = [x for x in d if x[0] < today and x[1] and x[2]]
    for k in range(1, len(d)):
        a, b = d[k - 1], d[k]
        adj = (b[2] / b[1]) / (a[2] / a[1])
        if adj < 1.002: continue
        D = a[1] * 1000 * (1 - 1 / adj); r = round(D / 100) * 100
        if r <= 0 or abs(D - r) > 12 or r / (a[1] * 1000) > 0.2: continue
        EV.append((s, k, r))
EV.sort(key=lambda e: P[e[0]][e[1]][0])

E_LIST = [20, 15, 10, 7, 5, 3, 2]
X_LIST = [-1, 0, 1, 3, 5, 10, 20]
rows = []
for s, k, D in EV:
    d = [x for x in P[s] if x[0] < today and x[1] and x[2]]
    if k < 60 or k + 20 >= len(d): continue
    u = [x[1] * 1000 for x in d]; c = [x[2] for x in d]; ds = [x[0] for x in d]  # c: giá điều chỉnh (gồm cổ tức), chỉ dùng tỷ lệ
    pre = u[k - 1]; dy = D / pre * 100
    val20 = statistics.mean(x[3] for x in d[k - 30:k - 10]) / 1e9
    r = {"s": s, "ex": ds[k], "dy": round(dy, 2), "liq": round(val20, 2), "R": {}, "V": {}}
    for E in E_LIST:
        b = k - E; buy = c[b]
        ma20 = sum(c[b - 19:b + 1]) / 20; ma50 = sum(c[b - 49:b + 1]) / 50
        r.setdefault("weak", {})[E] = vweak(ds[b]); r.setdefault("up", {})[E] = buy > ma20 > ma50
        for X in X_LIST:
            z = k + X; tax = TAX * D / pre if X >= 0 else 0
            r["R"][f"{E},{X}"] = ((c[z] * (1 - FS)) / (buy * (1 + FB)) - 1 - tax) * 100
            r["V"][f"{E},{X}"] = vret(ds[b], ds[z]); r.setdefault("BB", {})[f"{E},{X}"] = bret(ds[b], ds[z])
        # cắt lỗ 5% / 7% cho cách bán trước GDKHQ (đóng cửa chạm thì bán phiên đó)
        for sl in (5, 7):
            z = next((i for i in range(b + 1, k) if c[i] / buy - 1 <= -sl / 100), k - 1)
            r["R"][f"{E},-1,sl{sl}"] = ((c[z] * (1 - FS)) / (buy * (1 + FB)) - 1) * 100
    # mua sau GDKHQ (bắt đáy sau khi giá giảm do chia cổ tức)
    for X in (5, 10, 20):
        r["R"][f"post,{X}"] = ((c[k + X] * (1 - FS)) / (c[k] * (1 + FB)) - 1) * 100
        r["V"][f"post,{X}"] = vret(ds[k], ds[k + X])
    r["wk"] = vweak(ds[k])
    rows.append(r)

def stat(vals, vs=None):
    v = [x for x in vals if x is not None]
    if not v: return None
    o = {"n": len(v), "avg": round(statistics.mean(v), 2), "med": round(statistics.median(v), 2), "win": round(100 * sum(x > 0 for x in v) / len(v))}
    if vs:
        e = [a - b for a, b in vs if a is not None and b is not None]
        if e: o["ex"] = round(statistics.mean(e), 2); o["beat"] = round(100 * sum(x > 0 for x in e) / len(e))
    # độ tin cậy thô: lãi TB / sai số chuẩn
    if len(v) > 2 and statistics.pstdev(v) > 0: o["t"] = round(statistics.mean(v) / (statistics.stdev(v) / len(v) ** .5), 1)
    return o
def cell(rs, key, E=None):
    o = stat([r["R"][key] for r in rs], [(r["R"][key], r["V"].get(key.split(",sl")[0])) for r in rs])
    e = [r["R"][key] - r["BB"][key] for r in rs if r.get("BB", {}).get(key) is not None]
    if o and e: o["eb"] = round(statistics.mean(e), 2)
    return o

FILTERS = {
    "all": ("Tất cả", lambda r, E: True),
    "dy3": ("Cổ tức ≥ 3% giá", lambda r, E: r["dy"] >= 3),
    "dy5": ("Cổ tức ≥ 5% giá", lambda r, E: r["dy"] >= 5),
    "weak": ("Thị trường yếu lúc vào", lambda r, E: r["weak"][E]),
    "strong": ("Thị trường mạnh lúc vào", lambda r, E: r["weak"][E] is False),
    "weak_dy3": ("Thị trường yếu + cổ tức ≥ 3%", lambda r, E: r["weak"][E] and r["dy"] >= 3),
    "weak_dy5": ("Thị trường yếu + cổ tức ≥ 5%", lambda r, E: r["weak"][E] and r["dy"] >= 5),
    "up": ("Mã đang xu hướng tăng", lambda r, E: r["up"][E]),
    "liq": ("Thanh khoản ≥ 5 tỷ/phiên", lambda r, E: r["liq"] >= 5),
}
years = sorted({r["ex"][:4] for r in rows})
out = {"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
       "n": len(rows), "from": rows[0]["ex"] if rows else None, "years": years, "E": E_LIST, "X": X_LIST,
       "rules": {"fee_buy": FB, "fee_sell": FS, "div_tax": TAX}, "filters": {k: v[0] for k, v in FILTERS.items()}, "grid": {}}
for fk, (_, f) in FILTERS.items():
    out["grid"][fk] = {f"{E},{X}": cell([r for r in rows if f(r, E)], f"{E},{X}") for E in E_LIST for X in X_LIST}
# Bảng dy theo bậc (cách A chuẩn: E=10, X=-1 và giữ nhận cổ tức X=+5)
bins = [(0, 2), (2, 3), (3, 5), (5, 8), (8, 99)]
out["dybins"] = [{"name": f"{a}–{b}%" if b < 99 else f"≥ {a}%", "A": cell([r for r in rows if a <= r["dy"] < b], "10,-1"),
                  "H": cell([r for r in rows if a <= r["dy"] < b], "10,5")} for a, b in bins]
out["byyear"] = [{"y": y, "A": cell([r for r in rows if r["ex"][:4] == y], "10,-1"),
                  "D": cell([r for r in rows if r["ex"][:4] == y and r["weak"][10] and r["dy"] >= 3], "10,-1"),
                  "H": cell([r for r in rows if r["ex"][:4] == y], "10,5"),
                  "vni": round((V[[d for d in VD if d[:4] == y][-1]] / V[[d for d in VD if d[:4] == y][0]] - 1) * 100, 1)} for y in years]
out["bysec"] = sorted([{"sec": sec, "A": cell([r for r in rows if SECTOR[r["s"]] == sec], "10,-1"),
                        "D": cell([r for r in rows if SECTOR[r["s"]] == sec and r["weak"][10] and r["dy"] >= 3], "10,-1")}
                       for sec in sorted({SECTOR[r["s"]] for r in rows})], key=lambda x: -(x["A"]["avg"] if x["A"] else -99))
out["stops"] = {k: cell(rows, k) for k in ("10,-1", "10,-1,sl5", "10,-1,sl7", "7,-1", "7,-1,sl5")}
out["stops_weak"] = {k: cell([r for r in rows if r["weak"][10] and r["dy"] >= 3], k) for k in ("10,-1", "10,-1,sl5", "10,-1,sl7")}
out["post"] = {f"{X}": cell(rows, f"post,{X}") for X in (5, 10, 20)}
out["post_weak"] = {f"{X}": cell([r for r in rows if r["wk"]], f"post,{X}") for X in (5, 10, 20)}
# Ổn định theo thời gian: lấy E,X tốt nhất ở giai đoạn đầu (đến hết 2020), thử ở giai đoạn sau (2021 trở đi)
def best(rs, fk, need=30):
    f = FILTERS[fk][1]; sc = []
    for E in E_LIST:
        for X in X_LIST:
            c = cell([r for r in rs if f(r, E)], f"{E},{X}")
            if c and c["n"] >= need: sc.append((c["avg"], E, X))
    return max(sc) if sc else None
tr = [r for r in rows if r["ex"] < "2021-01-01"]; te = [r for r in rows if r["ex"] >= "2021-01-01"]
out["wf"] = []
for fk in ("all", "dy3", "weak", "weak_dy3", "weak_dy5"):
    b = best(tr, fk)
    if not b: continue
    f = FILTERS[fk][1]
    out["wf"].append({"f": fk, "name": FILTERS[fk][0], "E": b[1], "X": b[2], "train": cell([r for r in tr if f(r, b[1])], f"{b[1]},{b[2]}"),
                      "test": cell([r for r in te if f(r, b[1])], f"{b[1]},{b[2]}")})

# ---- Đoán trước theo lịch năm ngoái (không cần biết công bố): mua ~30 ngày trước ngày GDKHQ năm ngoái + 1 năm ----
# Nếu năm nay có GDKHQ trong khoảng [-40, +60] ngày quanh ngày dự đoán: bán phiên trước GDKHQ (A) hoặc ngay phiên GDKHQ (nhận cổ tức).
# Nếu không có: bán sau ngày dự đoán 30 ngày (lệnh trượt, vẫn tính vào kết quả).
D0 = lambda s: datetime.date.fromisoformat(s)
SEAS = []
for s in SYMS:
    d = [x for x in P[s] if x[0] < today and x[1] and x[2]]
    if len(d) < 300: continue
    ds = [x[0] for x in d]; c = [x[2] for x in d]; u = [x[1] * 1000 for x in d]
    evs = [(ds[k], k, D) for s2, k, D in EV if s2 == s]
    used = set()
    for ed, k0, D0_ in evs:
        pdt = D0(ed) + datetime.timedelta(days=364)
        ent = (pdt - datetime.timedelta(days=30)).isoformat()
        b = next((i for i, x in enumerate(ds) if x >= ent), None)
        if b is None or b < 50: continue
        hit = [(x, k, D) for x, k, D in evs if (pdt - datetime.timedelta(days=40)).isoformat() <= x <= (pdt + datetime.timedelta(days=60)).isoformat() and k >= b + 3 and k not in used]
        if hit:
            x, k, D = hit[0]
            if k + 1 >= len(c): continue
            used.add(k)
            rA = (c[k - 1] * (1 - FS)) / (c[b] * (1 + FB)) * 100 - 100
            r0 = (c[k] * (1 - FS)) / (c[b] * (1 + FB)) * 100 - 100 - TAX * D / u[k - 1] * 100
            z = k - 1; hitflag = True; z0 = k
        else:
            z = next((i for i, x in enumerate(ds) if x >= (pdt + datetime.timedelta(days=30)).isoformat()), None)
            if z is None: continue
            rA = r0 = (c[z] * (1 - FS)) / (c[b] * (1 + FB)) * 100 - 100; hitflag = False; z0 = z
        SEAS.append({"s": s, "in": ds[b], "hit": hitflag, "A": rA, "A0": r0, "v": vret(ds[b], ds[z]), "bb": bret(ds[b], ds[z0]), "weak": vweak(ds[b]),
                     "dy": D0_ / u[k0 - 1] * 100, "days": z - b, "out0": ds[z0]})
def sstat(rs, key):
    o = stat([r[key] for r in rs], [(r[key], r["v"]) for r in rs])
    e = [r[key] - r["bb"] for r in rs if r["bb"] is not None]
    if o and e: o["eb"] = round(statistics.mean(e), 2)
    return o
out["seas"] = {"n": len(SEAS), "hit": round(100 * sum(r["hit"] for r in SEAS) / max(1, len(SEAS))),
               "days": round(statistics.mean(r["days"] for r in SEAS), 1) if SEAS else None, "rows": [
    {"name": name, "A": sstat(rs, "A"), "A0": sstat(rs, "A0")} for name, rs in [
        ("Tất cả", SEAS), ("Cổ tức năm ngoái ≥ 3%", [r for r in SEAS if r["dy"] >= 3]), ("Cổ tức năm ngoái ≥ 5%", [r for r in SEAS if r["dy"] >= 5]),
        ("Thị trường yếu lúc vào", [r for r in SEAS if r["weak"]]), ("Thị trường mạnh lúc vào", [r for r in SEAS if r["weak"] is False]),
        ("Yếu + cổ tức ≥ 3%", [r for r in SEAS if r["weak"] and r["dy"] >= 3]),
        ("Trước 2021", [r for r in SEAS if r["in"] < "2021"]), ("Từ 2021", [r for r in SEAS if r["in"] >= "2021"]),
        ("Lệnh trượt (năm đó không chia đúng hẹn)", [r for r in SEAS if not r["hit"]])]]}
out["seas"]["byyear"] = [{"y": y, **(sstat([r for r in SEAS if r["in"][:4] == y], "A0") or {})} for y in sorted({r["in"][:4] for r in SEAS})]

# ---- Danh mục: mặc định giữ VN-Index, có tín hiệu thì rút 1 phần (1/5) sang lệnh cổ tức, xong trả về VNI ----
def portfolio(f, E, X, slots=5):
    sig = sorted([r for r in rows if f(r, E)], key=lambda r: r["ex"])
    by_in = {}
    for r in sig:
        d = [x for x in P[r["s"]] if x[0] < today and x[1] and x[2]]; ds = [x[0] for x in d]; k = ds.index(r["ex"])
        by_in.setdefault(ds[k - E], []).append((ds[k + X], r["R"][f"{E},{X}"]))
    return sim(by_in, slots)
def sim(by_in, slots=5):
    first = rows[0]["ex"]; days = [x for x in VD if x >= first]
    vni_part = [1.0] * slots; busy = [None] * slots; eq = []; only = [1.0] * slots; obusy = [None] * slots
    for i, d in enumerate(days):
        if i: g = V[d] / V[days[i - 1]]
        for j in range(slots):
            if i and busy[j] is None: vni_part[j] *= g
            if busy[j] and busy[j][0] <= d: vni_part[j] *= 1 + busy[j][1] / 100; busy[j] = None
            if obusy[j] and obusy[j][0] <= d: only[j] *= 1 + obusy[j][1] / 100; obusy[j] = None
        for z, ret in by_in.get(d, []):
            j = next((j for j in range(slots) if busy[j] is None), None)
            if j is not None: busy[j] = (z, ret)
            j = next((j for j in range(slots) if obusy[j] is None), None)
            if j is not None: obusy[j] = (z, ret)
        if i % 5 == 0 or i == len(days) - 1: eq.append([d, round(sum(vni_part) / slots, 4), round(sum(only) / slots, 4), round(V[d] / V[days[0]], 4), round(BI[d] / BI[days[0]], 4)])
    return {"mix": round((eq[-1][1] - 1) * 100, 1), "only": round((eq[-1][2] - 1) * 100, 1), "vni": round((eq[-1][3] - 1) * 100, 1), "basket": round((eq[-1][4] - 1) * 100, 1), "curve": eq}
def _seas_in(mdy):
    m = {}
    for r in SEAS:
        if r["dy"] >= mdy: m.setdefault(r["in"], []).append((r["out0"], r["A0"]))
    return m
out["port"] = {
    "A": {"name": "A: mua 10 phiên trước, bán trước GDKHQ (mọi lần)", **portfolio(FILTERS["all"][1], 10, -1)},
    "D": {"name": "D: như A nhưng chỉ khi thị trường yếu + cổ tức ≥ 3%", **portfolio(FILTERS["weak_dy3"][1], 10, -1)},
    "D5": {"name": "D5: thị trường yếu + cổ tức ≥ 5%", **portfolio(FILTERS["weak_dy5"][1], 10, -1)},
    "S": {"name": "S: đoán theo lịch năm ngoái, cổ tức ≥ 3%, bán phiên GDKHQ", **sim({k: v for k, v in _seas_in(3).items()})},
}
# Bỏ đường vốn chi tiết bớt điểm
for v in out["port"].values():
    st = max(1, len(v["curve"]) // 150); v["curve"] = v["curve"][::st] + [v["curve"][-1]]
# Lịch năm ngoái của từng mã: lần chia tiền gần nhất (để đoán lần tới khi chưa công bố)
out["cal"] = {}
for s, k, D in EV:
    d = [x for x in P[s] if x[0] < today and x[1] and x[2]]
    if k < len(d): out["cal"].setdefault(s, []).append([d[k][0], D, round(D / (d[k - 1][1] * 1000) * 100, 2)])
out["cal"] = {s: v[-6:] for s, v in out["cal"].items()}
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "data/research.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(EV), "sự kiện,", len(rows), "dùng được, từ", out["from"])
