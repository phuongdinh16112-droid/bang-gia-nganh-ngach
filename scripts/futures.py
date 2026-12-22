"""Giá VN30F1M (hợp đồng tháng gần) từ DNSE: nến 5 phút trong ngày + 30 phiên ngày. Ghi data/futures.json."""
import json, sys, time, urllib.request
out = sys.argv[1] if len(sys.argv) > 1 else "data/futures.json"
U = "https://services.entrade.com.vn/chart-api/v2/ohlcs/derivative?from={}&to={}&symbol=VN30F1M&resolution={}"
def get(res, days):
    now = int(time.time())
    r = urllib.request.Request(U.format(now - days * 86400, now, res), headers={"User-Agent": "Mozilla/5.0"})
    d = json.load(urllib.request.urlopen(r, timeout=20))
    return [[d["t"][i], d["o"][i], d["h"][i], d["l"][i], d["c"][i], d["v"][i]] for i in range(len(d.get("t", [])))]
day, m5 = get("1D", 45), get("5", 4)
if not day: sys.exit("không có dữ liệu")
new = {"day": day[-30:], "m5": [x for x in m5 if time.strftime("%Y-%m-%d", time.gmtime(x[0] + 7 * 3600)) == time.strftime("%Y-%m-%d", time.gmtime(m5[-1][0] + 7 * 3600))] if m5 else []}
try: old = json.load(open(out))
except Exception: old = {}
if {k: old.get(k) for k in new} == new: print("không đổi"); sys.exit(0)
new["at"] = int(time.time()); json.dump(new, open(out, "w"), separators=(",", ":"))
print("VN30F1M", day[-1], len(new["m5"]), "nến 5 phút")
