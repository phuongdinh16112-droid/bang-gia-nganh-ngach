# Giá trực tiếp từ FireAnt Quotes -> data/quotes.json
import json, sys, urllib.request, datetime
from groups import SYMS, UA
try: SYMS = list(SYMS) + [x["s"] for x in json.load(open("data/nao.json"))["t"] if x["st"] in ("canh", "giữ") and x["s"] not in SYMS]   # mã Não đang canh hoặc giữ mà ngoài các ngành trên bảng
except Exception as e: print("nao.json lỗi", e)
req = urllib.request.Request("https://www.fireant.vn/api/Data/Markets/Quotes?symbols=" + ",".join(SYMS), headers=UA)
L = json.load(urllib.request.urlopen(req, timeout=30))
n = lambda v: round(v or 0)
q = {x["Symbol"]: [n(x["PriceBasic"]), n(x["PriceCeiling"]), n(x["PriceFloor"]), n(x["PriceCurrent"] or x["PriceLast"]), n(x["TotalVolume"]), n(x["TotalValue"]),
     n(x["TotalActiveBuyVolume"]), n(x["TotalActiveSellVolume"]), n(x["BuyForeignValue"]), n(x["SellForeignValue"])] for x in L if x["Symbol"] in SYMS}
if len(q) < 80: sys.exit("Thiếu mã: %d" % len(q))
out = sys.argv[1]
try: old = json.load(open(out)).get("q")
except Exception: old = None
if old == q: print("không đổi"); sys.exit(0)
json.dump({"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"), "q": q}, open(out, "w"), separators=(",", ":"))
print("ghi", len(q))
