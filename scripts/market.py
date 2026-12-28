# Thị trường yếu hay khoẻ (từ 26/12/2026): VN-Index đóng cửa dưới trung bình 50 phiên = yếu -> data/market.json {"h": {ngày: 1 yếu / 0 khoẻ}}
# Lệnh cổ tức mua ngày nào thì xét phiên đóng cửa ngay trước ngày đó: yếu thì không mua (từ 27/12/2026), khoẻ 12,5% vốn mỗi mã (alert.py và trang cùng đọc file này).
# Kiểm định thật 2016–2026: lãi/năm 16,3 → 16,4%, sụt tối đa −16,1 → −12,0%; trung bình 20 tới 100 phiên đều cho kết quả tương tự.
import json, sys, os, re, datetime, urllib.request
from groups import UA
from chot import chot
OUT = "data/market.json"; D = datetime.date
now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)
HOL = set(re.findall(r"'(20\d\d-\d\d-\d\d)'", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alert.py")).read().split("D = datetime.date")[0]))
last = now.date() if now.hour * 100 + now.minute >= 1520 else now.date() - datetime.timedelta(days=1)   # phiên đã đóng cửa gần nhất
while last.weekday() > 4 or last.isoformat() in HOL: last -= datetime.timedelta(days=1)
last = last.isoformat()
try: P = json.load(open(OUT))
except Exception: P = {}
if P.get("day") == last: print("đã tính", last); sys.exit()
def fa():
    u = f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol=VNINDEX&startDate={(D.fromisoformat(last) - datetime.timedelta(days=200)).isoformat()}&endDate={last}"
    return {r["Date"][:10]: float(r["Close"]) for r in json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()) if r.get("Close")}
def cf():   # dự phòng: CafeF, mỗi trang tối đa 20 phiên
    o = {}; a = D.fromisoformat(last)
    for pg in range(1, 7):
        u = f"https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol=VNINDEX&StartDate={a - datetime.timedelta(days=130):%m/%d/%Y}&EndDate={a:%m/%d/%Y}&PageIndex={pg}&PageSize=20"
        q = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read())["Data"]["Data"] or []
        o.update({datetime.datetime.strptime(r["Ngay"], "%d/%m/%Y").date().isoformat(): float(r["GiaDongCua"]) for r in q if r.get("GiaDongCua")})
        if len(q) < 20: break
    return o
V = {}
for f in (fa, cf):
    try: V = {d: c for d, c in f().items() if d <= last}
    except Exception as e: print(f.__name__, "lỗi", e); V = {}
    if len(V) >= 60 and max(V) == last and chot(last, V[last]): break
else: print("chưa có VN-Index phiên", last); sys.exit(1)
k = sorted(V); c = [V[d] for d in k]; m = lambda i: sum(c[i - 49:i + 1]) / 50
h = {k[i]: int(c[i] < m(i)) for i in range(max(49, len(k) - 40), len(k))}
json.dump({"at": now.strftime("%Y-%m-%dT%H:%M:%S"), "day": last, "px": round(c[-1], 2), "ma50": round(m(len(k) - 1), 2), "h": h}, open(OUT, "w"), separators=(",", ":"))
print(last, "VN-Index", c[-1], "TB50", round(m(len(k) - 1), 1), "YẾU" if h[last] else "KHOẺ")
