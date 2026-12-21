# Tín hiệu theo cách đã chọn: cổ tức tiền ≥ 5% giá, mua khi đã có lịch (từ 10 phiên trước GDKHQ), bán ngay phiên GDKHQ.
# Lấy lịch GDKHQ cổ tức tiền toàn thị trường (VNDirect) + giá, thanh khoản 20 phiên (FireAnt) -> data/signals.json
import json, os, sys, time, datetime, urllib.request, statistics
from concurrent.futures import ThreadPoolExecutor
from groups import SYMS, UA
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40))
        except Exception: time.sleep(2 + 2 * i)
    return None
a, b = (today - datetime.timedelta(days=3)).isoformat(), (today + datetime.timedelta(days=45)).isoformat()
ev = get(f"https://api-finfo.vndirect.com.vn/v4/events?q=type:DIVIDEND~locale:VN~effectiveDate:gte:{a}~effectiveDate:lte:{b}&size=2000&sort=effectiveDate:asc")["data"]
ev = [e for e in ev if e.get("dividend") and len(e["code"]) == 3]
flags = {}
try: flags = json.load(open("data/screen.json")).get("flags", {})
except Exception: pass
def hist(s):
    st = (today - datetime.timedelta(days=45)).isoformat()
    d = get(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={st}&endDate={today.isoformat()}")
    if not isinstance(d, list) or not d: return s, None
    q = sorted((r["Date"][:10], r["Close"], r.get("Volume") or 0) for r in d)
    return s, {"px": q[-1][1], "val": round(statistics.mean(c * v for _, c, v in q[-20:]) / 1e9, 2)}
with ThreadPoolExecutor(8) as ex: H = dict(ex.map(hist, sorted({e["code"] for e in ev})))
seen, out = set(), []
for e in ev:
    k = (e["code"], e["effectiveDate"])
    if k in seen: continue
    seen.add(k); h = H.get(e["code"])
    if not h or not h["px"]: continue
    out.append({"s": e["code"], "ex": e["effectiveDate"], "pub": (e.get("disclosureDate") or "")[:10], "pay": (e.get("expiredDate") or "")[:10],
                "d": e["dividend"], "px": h["px"], "dy": round(e["dividend"] / h["px"] * 100, 2), "val": h["val"],
                "fl": flags.get(e["code"]), "board": e["code"] in SYMS})
json.dump({"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
           "rule": {"dy": 5, "val": 0.5, "flags": 1, "win": 10}, "ev": out},
          open(sys.argv[1] if len(sys.argv) > 1 else "data/signals.json", "w"), ensure_ascii=False, separators=(",", ":"))
ok = [x for x in out if x["dy"] >= 5 and x["val"] >= 0.5]
print(len(out), "sự kiện,", len(ok), "đạt:", [(x["s"], x["ex"], x["dy"]) for x in ok])
