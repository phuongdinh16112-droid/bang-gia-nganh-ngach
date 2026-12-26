# Lướt phần mua thêm trên mã lãi đột biến đang cầm (từ 26/12/2026) -> data/surf.json. Phần gốc KHÔNG bán giữa chừng, cầm tới ngày bán của đợt.
# Hàng về (phiên thứ 3 sau khi mua): mỗi phiên đặt chờ mua thêm −6% tham chiếu, bằng số cổ đang giữ. Khớp thì từ phiên sau đặt chờ bán đúng số đó ở +8% giá mua thêm;
# sau 10 phiên chưa tới (hoặc 1 phiên trước ngày bán của đợt) thì bán cuối phiên. Bán xong nghỉ 3 phiên cho hàng về rồi chờ tiếp.
# Kiểm định 2016–2026 (vốn 1 tỷ, phí 0,15% + thuế 0,1%): tài khoản 16,3 -> 19,3%/năm, sụt 16,1 -> 14,2%; đạt ở mọi cột phí/vốn. Bán phần gốc rồi chờ mua lại: lỗ ở mọi mức thử.
# Tính lại từ đầu mỗi lượt theo giá từng phiên (CafeF) và giá hôm nay (VPS) nên không lệ thuộc lượt chạy trước.
import json, os, datetime, urllib.request
DN, UP, MAX = 0.06, 0.08, 10
VN = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7); today = os.environ.get("SURF_DAY") or VN.date().isoformat()
D = datetime.date
HOL = {'2027-01-01', '2027-02-04', '2027-02-05', '2027-02-08', '2027-02-09', '2027-02-10', '2027-04-16', '2027-04-30', '2027-05-03', '2027-07-27', '2027-09-02', '2027-09-03', '2027-11-24'}   # như alert.py
def add(a, k):
    d = D.fromisoformat(a); s = 1 if k > 0 else -1; n = 0
    while n != k:
        d += datetime.timedelta(days=s)
        if d.weekday() < 5 and d.isoformat() not in HOL: n += s
    return d.isoformat()
def tick(p, sx): return 100 if sx != "HOSE" else 10 if p < 10000 else 50 if p < 50000 else 100
def dn(p, sx): t = tick(p, sx); return int(p // t * t)
def up(p, sx): t = tick(p, sx); return int(-(-p // t) * t)
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))
def bars(s, a, b):   # {ngày: (tham chiếu, mở, cao, thấp, đóng, đóng điều chỉnh)}
    e0, e1 = D.fromisoformat(a), D.fromisoformat(b); out = {}
    for pg in range(1, 5):
        r_ = get(f"https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol={s}&StartDate={e0:%m/%d/%Y}&EndDate={e1:%m/%d/%Y}&PageIndex={pg}&PageSize=30")["Data"]["Data"] or []
        n = len(out)
        for r in r_: out[datetime.datetime.strptime(r["Ngay"], "%d/%m/%Y").date().isoformat()] = tuple(float(r.get(f) or 0) * 1000 for f in ("GiaThamChieu", "GiaMoCua", "GiaCaoNhat", "GiaThapNhat", "GiaDongCua", "GiaDieuChinh"))
        if len(r_) < 30 or len(out) == n: break
    return out
def walk(B, sx, buy, sell, day, now=None):   # trạng thái phần lướt tới hôm nay
    """B: phiên đã đóng cửa; now: (tham chiếu, mở, cao, thấp, đóng) hôm nay hoặc None"""
    B = {d: v for d, v in B.items() if d < day and v[0] > 0 and v[4] > 0}; ds = sorted(d for d in B if d > buy)
    f = {d: (B[d][5] or B[d][4]) / B[d][4] for d in B}   # hệ số điều chỉnh cổ tức, chia tách
    if now and now[0]:
        p = B[max(B)] if B else None; g = now[0] / p[4] if p and sx != "UPCOM" and abs(now[0] / p[4] - 1) > 0.003 else 1
        f[day] = (f[max(B)] if B else 1) / g; B[day] = (*now[:5], 0); ds.append(day)
    first, last, end = add(buy, 3), add(sell, -2), add(sell, -1); pos = None; free = first; done = []
    for d in ds:
        ref, op, hi, lo, cl = B[d][:5]
        if pos is None and free <= d <= last:
            lim = dn(ref * (1 - DN), sx)
            if lo and lo < lim:   # thủng hẳn mức đặt mới coi là khớp
                px = min(op, lim) if op else lim
                pos = {"got": d, "px": round(px), "t": px * (1 + UP), "f": f[d], "by": min(add(d, MAX), end)}
        elif pos and d > pos["got"]:
            t = up(pos["t"] * pos["f"] / f[d], sx); out = None
            if hi > t: out = ("chạm", t)
            elif d >= pos["by"] and d < day: out = ("hết hạn", cl)
            if out: done.append([pos["got"], pos["px"], d, round(max(out[1], op) if out[0] == "chạm" else out[1]), out[0]]); pos = None; free = add(d, 3)
    r = {"done": done}
    if pos:
        r.update(st="cam", got=pos["got"], px=pos["px"], tgt=up(pos["t"] * pos["f"] / f[max(f)], sx), by=pos["by"])
    elif max(free, first) <= day <= last and B:
        ref = B[day][0] if day in B else B[max(B)][4]
        r.update(st="cho", ref=round(ref), lim=dn(ref * (1 - DN), sx))
    else: r.update(st="goc", tu=max(free, first) if max(free, first) <= last else None)
    return r
def main():
    E = json.load(open("data/earn.json")); out = {"day": today, "x": {}}; pk = E.get("picks") or []
    if pk and E.get("buy", "9") <= today < E.get("sell", "0"):
        Q = {q["sym"]: q for q in get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(x["s"] for x in pk))}
        for x in pk:
            s = x["s"]; buy = x.get("d") if x.get("d") and x["d"] > E["buy"] else E["buy"]
            if buy > today: continue
            q = Q.get(s) or {}; sx = {"10": "HOSE", "02": "HNX", "03": "UPCOM"}.get(q.get("mc"), "HOSE"); n = lambda k: float(q.get(k) or 0) * 1000
            now = (n("r"), n("openPrice"), n("highPrice"), n("lowPrice"), n("lastPrice")) if q.get("r") else None
            try: out["x"][s] = {**walk(bars(s, buy, today), sx, buy, E["sell"], today, now), "sx": sx}
            except Exception as e: print("lướt: không tính được", s, e)
    json.dump(out, open("data/surf.json", "w"), ensure_ascii=False); print("lướt:", {s: v["st"] for s, v in out["x"].items()})
if __name__ == "__main__": main()
