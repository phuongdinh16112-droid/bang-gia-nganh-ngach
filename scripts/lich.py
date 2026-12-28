# Lịch chia cổ tức tiền 6 lần gần nhất của từng mã -> data/cal.json (trang dùng để đoán lần chia tới khi chưa công bố)
# Giá VNDirect (giá thật + giá điều chỉnh): phiên có hệ số đổi, số tiền tròn trăm đồng và < 20% giá là cổ tức tiền; cổ tức cổ phiếu, phát hành thêm bị loại.
import json, sys, time, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
from groups import SYMS, UA
START = "2018-01-01"
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date().isoformat()

def fetch(s):
    d = []
    for pg in range(1, 5):
        u = f"https://api-finfo.vndirect.com.vn/v4/stock_prices?sort=date&q=code:{s}~date:gte:{START}&size=1000&page={pg}"
        for i in range(3):
            try: r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))["data"]; break
            except Exception: time.sleep(3); r = None
        if r is None: break
        d += [[x["date"], x["close"], x["adClose"]] for x in r]
        if len(r) < 1000: break
    return s, sorted({x[0]: x for x in d}.values())
def lich(P):
    cal = {}
    for s, d in P.items():
        d = [x for x in d if x[0] < today and x[1] and x[2]]
        for a, b in zip(d, d[1:]):
            adj = (b[2] / b[1]) / (a[2] / a[1])
            if adj < 1.002: continue
            D = a[1] * 1000 * (1 - 1 / adj); r = round(D / 100) * 100
            if r <= 0 or abs(D - r) > 12 or r / (a[1] * 1000) > 0.2: continue
            cal.setdefault(s, []).append([b[0], r, round(r / (a[1] * 1000) * 100, 2)])
    return {s: v[-6:] for s, v in cal.items()}
if __name__ == "__main__":
    with ThreadPoolExecutor(6) as ex: P = dict(ex.map(fetch, SYMS))
    n = sum(len(v) > 200 for v in P.values())
    if n < .8 * len(SYMS): print(f"chỉ lấy được giá {n}/{len(SYMS)} mã, giữ bản cũ"); sys.exit(1)
    c = lich(P); json.dump({"at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "cal": c}, open(sys.argv[1] if len(sys.argv) > 1 else "data/cal.json", "w"), separators=(",", ":"))
    print(len(c), "mã có lịch chia tiền")
