# Bối cảnh vĩ mô: giá dầu Brent, VN-Index so với MA50, sức mạnh nhóm ngách, mùa vụ, nhóm hưởng lợi → data/macro.json
import json, sys, csv, io, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
from groups import G, UA
OUT = sys.argv[1] if len(sys.argv) > 1 else "data/macro.json"
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
def url(u, t=40): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
def hist(s, days=150):
    st = (today - datetime.timedelta(days=days)).isoformat()
    u = f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={st}&endDate={today.isoformat()}"
    for _ in range(3):
        try:
            q = sorted(json.loads(url(u)), key=lambda r: r["Date"])
            return s, [(r["Date"][:10], r["Close"], r["Close"] * r["Volume"]) for r in q if r["Close"]]
        except Exception: pass
    return s, []
out = {"asof": today.isoformat()}
# Brent
try:
    rows = [r for r in csv.DictReader(io.StringIO(url("https://raw.githubusercontent.com/datasets/oil-prices/main/data/brent-daily.csv", 60).decode())) if r["Price"]]
    p = [float(r["Price"]) for r in rows[-60:]]
    out["brent"] = {"d": rows[-1]["Date"], "px": p[-1], "c20": round((p[-1] / p[-21] - 1) * 100, 1), "ma50": p[-1] > sum(p[-50:]) / 50}
except Exception as e: print("brent lỗi", e)
syms = sorted({s for k, v in G.items() if k != "Danh mục theo dõi" for s in v})
with ThreadPoolExecutor(8) as ex: H = dict(ex.map(hist, syms + ["VNINDEX"]))
v = H.get("VNINDEX") or []
v = [x for x in v if x[0] < today.isoformat()] or v
if len(v) > 50:
    c = [x[1] for x in v]
    out["vni"] = {"px": c[-1], "c20": round((c[-1] / c[-21] - 1) * 100, 1), "ma50": round(sum(c[-50:]) / 50, 1), "up": c[-1] > sum(c[-50:]) / 50}
grp, stk = [], []
for k, ss in G.items():
    if k == "Danh mục theo dõi": continue
    r = []
    for s in ss:
        q = [x for x in H.get(s) or [] if x[0] < today.isoformat()]
        if len(q) < 25: continue
        liq = sum(x[2] for x in q[-20:]) / 20 / 1e9
        r10, r20 = q[-1][1] / q[-11][1] - 1, q[-1][1] / q[-21][1] - 1
        ma20 = q[-1][1] >= sum(x[1] for x in q[-20:]) / 20
        if liq >= 1: r.append(r10); stk.append({"s": s, "g": k, "r20": round(r20 * 100, 1), "liq": round(liq, 1), "ma20": ma20})
    if len(r) >= 2: grp.append({"g": k, "r10": round(sum(r) / len(r) * 100, 1), "n": len(r)})
grp.sort(key=lambda x: -x["r10"]); out["groups"] = grp
stk = [x for x in stk if x["r20"] > 0 and x["ma20"]]; stk.sort(key=lambda x: -x["r20"]); out["top"] = stk[:5]
# Mùa vụ: cặp nhóm–tháng mạnh 2016–2021 và vẫn vượt VN-Index 2022–2026 (backtest scripts/season_bt.py)
SEA = {2: [("Đường mía", "+2,4%")], 3: [("Phân bón & hóa chất", "+2,5%"), ("Chăn nuôi", "+1,7%")], 6: [("Thủy sản", "+3,5%"), ("Dịch vụ hàng không", "+3,0%")], 9: [("Dầu khí thượng nguồn", "+3,5%")]}
out["season"] = SEA.get(today.month, [])
json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False)[:800])
