# Sổ lệnh thật: giữ mọi lệnh PP1 máy đã lập (data/book.json chỉ giữ 60 ngày) -> data/live.json, kèm giá bán thật (giá đóng cửa ngày bán, CafeF)
# để so kết quả thực tế với backtest. Dòng: [mã, ngày mua, ngày bán, GDKHQ, mua sớm, giá đặt mua, % vốn, giá bán]
import json, datetime, urllib.request
VN = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date(); today = VN.isoformat()
B = (json.load(open("data/book.json")) or {}).get("buys") or []
try: T = json.load(open("data/live.json")).get("t") or {}
except Exception: T = {}
for b in B:
    k = f"{b[0]}:{b[1]}"; o = T.get(k)
    T[k] = list(b[:7]) + [o[7] if o and len(o) > 7 and o[2] == b[2] else None]
def close(s, d):   # giá đóng cửa thật (chưa điều chỉnh) ngày d
    e = datetime.date.fromisoformat(d)
    u = f"https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol={s}&StartDate={e:%m/%d/%Y}&EndDate={e:%m/%d/%Y}&PageIndex=1&PageSize=5"
    try:
        a = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["Data"]["Data"]
        x = [r for r in a if datetime.datetime.strptime(r["Ngay"], "%d/%m/%Y").date() == e]
        return round(x[0]["GiaDongCua"] * 1000) if x else None
    except Exception as er: print("live: không lấy được giá", s, d, er); return None
for k, v in T.items():
    if v[7] is None and v[2] and v[2] < today: v[7] = close(v[0], v[2])
json.dump({"at": today, "from": min((v[1] for v in T.values()), default=today), "t": dict(sorted(T.items(), key=lambda z: z[1][1]))}, open("data/live.json", "w"), ensure_ascii=False, indent=0)
print("sổ lệnh thật:", [(v[0], v[1], v[2], v[5], v[7]) for v in T.values()])
