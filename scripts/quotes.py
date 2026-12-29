# Giá trực tiếp từ FireAnt Quotes -> data/quotes.json
import json, sys, urllib.request, datetime
from groups import SYMS, UA, gia_that
try: SYMS = list(SYMS) + [x["s"] for x in json.load(open("data/nao.json"))["t"] if x["st"] in ("canh", "giữ") and x["s"] not in SYMS]   # mã Não đang canh hoặc giữ mà ngoài các ngành trên bảng
except Exception as e: print("nao.json lỗi", e)
req = urllib.request.Request("https://www.fireant.vn/api/Data/Markets/Quotes?symbols=" + ",".join(SYMS), headers=UA)
L = json.load(urllib.request.urlopen(req, timeout=30))
n = lambda v: round(v or 0)
q = {x["Symbol"]: [n(x["PriceBasic"]), n(x["PriceCeiling"]), n(x["PriceFloor"]), n(x["PriceCurrent"] or x["PriceLast"]), n(x["TotalVolume"]), n(x["TotalValue"]),
     n(x["TotalActiveBuyVolume"]), n(x["TotalActiveSellVolume"]), n(x["BuyForeignValue"]), n(x["SellForeignValue"])] for x in L if x["Symbol"] in SYMS}
try:   # khớp lẻ vài trăm cổ ở giá không ai mua thì không lấy làm giá
    it = [s for s, v in q.items() if 0 < v[4] < 1000 and v[3] != v[0]]
    if it:
        for x in json.load(urllib.request.urlopen(urllib.request.Request("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(it), headers=UA), timeout=20)):
            if x.get("r"): q[x["sym"]][3] = round(gia_that(x) * 1000)
except Exception as e: print("soát giá khớp lẻ lỗi", e)
if len(q) < 80: sys.exit("Thiếu mã: %d" % len(q))
out = sys.argv[1]
try: old = json.load(open(out)).get("q")
except Exception: old = None
if old == q: print("không đổi"); sys.exit(0)
json.dump({"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"), "q": q}, open(out, "w"), separators=(",", ":"))
print("ghi", len(q))
