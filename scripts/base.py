# Mức tham khảo mỗi ngày từ giá lịch sử FireAnt -> data/base.json
# base[mã] = [ngành, GTGD TB20 (tỷ), xu hướng, điểm mua, cắt lỗ, TP1, TP2, giá đóng cửa, % phiên, GTGD (tỷ), giá phiên trước]
import json, sys, time, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
from groups import G, SYMS, SECTOR, UA
HNX = set("TVD NBC THT HLC MDC CST TMB CDN PHP LAS TNG SLS NTP IDC PVS PVC PVB".split())
UPCOM = set("DRI SGP MPC QNS MML VLB".split())
def tick(p, ex): return 100 if ex != "HOSE" else 10 if p < 10000 else 50 if p < 50000 else 100
def get(s):
    end = (datetime.date.today() + datetime.timedelta(days=1)).isoformat(); start = (datetime.date.today() - datetime.timedelta(days=200)).isoformat()
    u = f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={start}&endDate={end}"
    for i in range(3):
        try: return s, json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
        except Exception: time.sleep(2)
    return s, None
with ThreadPoolExecutor(8) as ex: res = dict(ex.map(get, SYMS))
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date().isoformat()
base = {}
for s in SYMS:
    q = sorted(res.get(s) or [], key=lambda r: r["Date"])
    q = [r for r in q if r["Date"][:10] < today]  # chỉ phiên đã đóng cửa
    if len(q) < 55: continue
    c = [r["Close"] for r in q]; v = [r["Volume"] for r in q]
    hi = [r.get("High") or r["Close"] for r in q]; lo = [r.get("Low") or r["Close"] for r in q]
    ex = "HNX" if s in HNX else "UPCoM" if s in UPCOM else "HOSE"
    val = [a * b / 1e9 for a, b in zip(c, v)]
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
    base[s] = [SECTOR[s], round(av20, 2), trend, buy, sl, rd(buy + 1.5 * risk), rd(buy + 3 * risk), round(c[-1]), round((c[-1] / c[-2] - 1) * 100, 2), round(val[-1], 2), round(c[-2])]
if len(base) < 80: sys.exit("Thiếu mã: %d" % len(base))
json.dump({"asof": today, "groups": G, "base": base}, open(sys.argv[1], "w"), ensure_ascii=False, separators=(",", ":"))
print("base", len(base))
