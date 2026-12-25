# Sổ lệnh thật: giữ mọi lệnh PP1 máy đã lập (data/book.json chỉ giữ 60 ngày) -> data/live.json, kèm trạng thái khớp và giá bán thật (CafeF)
# để so kết quả thực tế với backtest.
# Dòng: [mã, ngày báo mua, ngày bán, GDKHQ, mua sớm, giá tham chiếu lúc báo, % vốn, giá bán, trạng thái, ngày khớp, giá khớp]
# Trạng thái (từ 25/12/2026, theo thanh tra của não gốc): "chờ" = đã báo, chưa khớp; "khớp" = giá thấp nhất phiên đã chạm mức đặt;
# "không khớp" = hết hạn mua mà giá chưa chạm. Mức đặt: −2% tham chiếu, từ 5 phiên trước hạn mua là giá tham chiếu (như lệnh máy báo).
import json, datetime, urllib.request
VN = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date(); today = VN.isoformat()
B = (json.load(open("data/book.json")) or {}).get("buys") or []
try: T = json.load(open("data/live.json")).get("t") or {}
except Exception: T = {}
WIN = {}
for b in B:
    k = f"{b[0]}:{b[1]}"; o = T.get(k) or []
    T[k] = list(b[:7]) + [o[7] if len(o) > 7 and o[2] == b[2] else None] + (o[8:11] if len(o) > 10 else ["chờ", None, None])
    if len(b) > 8: WIN[k] = (b[7], b[8])
def hist(s, a, b):   # giá thật (chưa điều chỉnh) từ a tới b: {ngày: (tham chiếu, mở, thấp, đóng)} theo đồng
    e0, e1 = datetime.date.fromisoformat(a), datetime.date.fromisoformat(b)
    u = f"https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol={s}&StartDate={e0:%m/%d/%Y}&EndDate={e1:%m/%d/%Y}&PageIndex=1&PageSize=60"
    try:
        a_ = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["Data"]["Data"]
        return {datetime.datetime.strptime(r["Ngay"], "%d/%m/%Y").date().isoformat(): tuple(round((r[f] or 0) * 1000) for f in ("GiaThamChieu", "GiaMoCua", "GiaThapNhat", "GiaDongCua")) for r in a_}
    except Exception as er: print("live: không lấy được giá", s, a, b, er); return None
def wd(d, n):   # cộng n phiên (chỉ bỏ thứ 7, chủ nhật): ước hạn mua cho lệnh cũ chưa lưu hạn
    x = datetime.date.fromisoformat(d); st = 1 if n > 0 else -1
    while n:
        x += datetime.timedelta(days=st)
        if x.weekday() < 5: n -= st
    return x.isoformat()
for k, v in T.items():
    if v[8] == "chờ":   # đối chiếu giá thấp nhất từng phiên với mức đặt
        end, ref_from = WIN.get(k, (None, None))
        if not end:   # lệnh cũ: lệnh thường hạn mua ~5 phiên trước GDKHQ; lệnh theo lịch không rõ hạn thì coi như chờ giá tham chiếu cả kỳ (dễ khớp hơn thật)
            if v[3]: end = wd(v[3], -5); ref_from = wd(end, -5)
            elif v[2] >= today: continue   # lệnh theo lịch chưa lưu hạn mua: chờ alert.py ghi hạn rồi mới đối chiếu
            else: end, ref_from = wd(v[2], -1), v[1]   # đã quá ngày bán mà vẫn không rõ hạn: coi như chờ giá tham chiếu cả kỳ (dễ khớp hơn thật)
        last = min(today, end or v[2])
        H = hist(v[0], v[1], last)
        if H is None: continue
        for d in sorted(H):
            if d < v[1] or d > last: continue
            ref, op, lo, cl = H[d]
            if not ref or not lo: continue
            lim = ref if (ref_from and d >= ref_from) else ref * 0.98
            if lo <= lim: v[8], v[9], v[10] = "khớp", d, round(min(op, lim) if op else lim); break
        else:
            if end < today: v[8] = "không khớp"
    if v[8] == "khớp" and v[7] is None and v[2] and v[2] < today:
        H = hist(v[0], v[2], v[2]); v[7] = (H or {}).get(v[2], (0, 0, 0, None))[3]
json.dump({"at": today, "from": min((v[1] for v in T.values()), default=today), "t": dict(sorted(T.items(), key=lambda z: z[1][1]))}, open("data/live.json", "w"), ensure_ascii=False, indent=0)
print("sổ lệnh thật:", [(v[0], v[1], v[8], v[9], v[10], v[7]) for v in T.values()])
