# Siêu cổ phiếu (chỉ theo dõi, không phải lệnh) -> data/super.json
# Mã vượt đỉnh 55 phiên khi đang trên MA200 và MA50 > MA200, GTGD TB20 >= 3 tỷ, mạnh hơn VN-Index >= 80 điểm % trong 120 phiên
# (dấu hiệu rõ nhất của siêu cổ phiếu: tỷ lệ thành sóng >= +50% gấp đôi mã thường; lọc theo lãi DN không giúp), trong 60 phiên gần đây,
# và chưa thủng mức gồng lãi (đỉnh kể từ lúc vượt − 3 ATR). Xếp theo mức tăng 120 phiên.
# Backtest 2016–2026, 8 mã: +17%/năm, sụt tối đa −22% (không lọc sức mạnh: sụt −44%). Quy tắc này bắt được VIC, VVS, GEE, VHM, GEX... nhưng chỉ ~30–35% lần vượt đỉnh thành công,
# nên dùng để theo dõi, tự chọn mã hiểu doanh nghiệp, không mua đồng loạt.
import json, sys, time, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
UA = {"User-Agent": "Mozilla/5.0"}
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
        except Exception: time.sleep(2)
lst = get("https://api-finfo.vndirect.com.vn/v4/stocks?q=type:STOCK~status:LISTED~floor:HOSE,HNX&fields=code,floor,companyNameVi,shortName&size=3000")["data"]
NAME = {x["code"]: x.get("shortName") or x.get("companyNameVi") or "" for x in lst if len(x["code"]) == 3}
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
start = (today - datetime.timedelta(days=400)).isoformat(); end = (today + datetime.timedelta(days=1)).isoformat()
def hist(s):
    q = get(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={start}&endDate={end}") or []
    return s, sorted([r for r in q if r["Date"][:10] < today.isoformat() and r.get("Close")], key=lambda r: r["Date"])
t0 = time.time()
with ThreadPoolExecutor(16) as ex: H = dict(ex.map(hist, list(NAME) + ["VNINDEX"]))
ma = lambda a, i, n: sum(a[i - n + 1:i + 1]) / n
VQ = {r['Date'][:10]: r['Close'] for r in H.get('VNINDEX') or []}
out = []
for s, q in H.items():
    if s == "VNINDEX" or len(q) < 262: continue
    c = [r["Close"] for r in q]; hi = [r.get("High") or r["Close"] for r in q]; lo = [r.get("Low") or r["Close"] for r in q]
    val = [r["Close"] * r["Volume"] / 1e9 for r in q]; n = len(c)
    if sum(val[-20:]) / 20 < 3: continue
    atr = lambda i: sum(max(hi[k] - lo[k], abs(hi[k] - c[k - 1]), abs(lo[k] - c[k - 1])) for k in range(i - 13, i + 1)) / 14
    # tìm lần vượt đỉnh gần nhất trong 60 phiên mà chuỗi gồng lãi chưa gãy
    for i in range(n - 60, n):
        lvl = max(c[i - 55:i])
        if not (lvl < c[i] <= lvl * 1.05 and c[i] > ma(c, i, 200) and ma(c, i, 50) > ma(c, i, 200)): continue
        b = c[i]; top = b; sl0 = max(b - 2 * atr(i), b * 0.92); ok = True
        for j in range(i + 1, n):
            top = max(top, c[j])
            if c[j] <= sl0 or c[j] < top - 3 * atr(j): ok = False; break
        if not ok: continue
        d0, d1 = q[i - 120]["Date"][:10], q[i]["Date"][:10]
        if d0 not in VQ or d1 not in VQ: continue
        rs = (c[i] / c[i - 120] - 1) - (VQ[d1] / VQ[d0] - 1)
        if rs < 0.8: continue
        trail = max(sl0, top - 3 * atr(n - 1))
        out.append({"s": s, "name": NAME.get(s, ""), "px": round(c[-1]), "d": q[i]["Date"][:10], "ago": n - 1 - i, "b": round(b),
                    "gain": round((c[-1] / b - 1) * 100, 1), "top": round((top / b - 1) * 100, 1), "trail": round(trail),
                    "room": round((c[-1] / trail - 1) * 100, 1), "mom": round((c[-1] / c[-121] - 1) * 100, 1),
                    "liq": round(sum(val[-20:]) / 20, 1), "rs": round(rs * 100), "new": n - 1 - i <= 2})
        break
out.sort(key=lambda x: -x["mom"])
v = [r["Close"] for r in H.get("VNINDEX") or []]
vni = {"up": v[-1] > sum(v[-50:]) / 50} if len(v) >= 50 else None
json.dump({"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"), "vni": vni, "list": out[:20]},
          open(sys.argv[1] if len(sys.argv) > 1 else "data/super.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(f"{time.time() - t0:.0f}s, {len(H)} mã, siêu cổ phiếu:", [(x["s"], x["mom"], x["gain"]) for x in out[:20]])
