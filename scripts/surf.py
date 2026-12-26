# Lướt phần mua thêm trên mã lãi đột biến đang cầm (từ 26/12/2026) -> data/surf.json. Phần gốc KHÔNG bán giữa chừng, cầm tới ngày bán của đợt.
# Hàng về (phiên thứ 3 sau khi mua): mỗi phiên đặt chờ mua thêm −6% tham chiếu, bằng số cổ đang giữ. Khớp thì từ phiên sau đặt chờ bán đúng số đó ở +8% giá mua thêm;
# sau 10 phiên chưa tới (hoặc 1 phiên trước ngày bán của đợt) thì bán cuối phiên. Bán xong nghỉ 3 phiên cho hàng về rồi chờ tiếp.
# Kiểm định 2016–2026 (vốn 1 tỷ, phí 0,15% + thuế 0,1%): tài khoản 16,3 -> 19,3%/năm, sụt 16,1 -> 14,2%; đạt ở mọi cột phí/vốn. Bán phần gốc rồi chờ mua lại: lỗ ở mọi mức thử.
# Từ 26/12/2026 quay thêm cả mã cổ tức (PP1), cuối quý, mua lúc sập đang cầm (out["y"]), kèm luật cầm: mã đang chạy mạnh hoặc còn 4 phiên tới ngày bán thì không mua thêm.
# Kiểm định 2016–2026 (vốn 1 tỷ): 24,1 -> 24,9%/năm, từ 2022 20,8 -> 22,2%, sụt không đổi. Quay ngay trong ngày hoặc bán trước mua lại: lỗ.
# Tính lại từ đầu mỗi lượt theo giá từng phiên (CafeF) và giá hôm nay (VPS) nên không lệ thuộc lượt chạy trước.
import json, os, datetime, urllib.request
DN, UP, MAX = 0.06, 0.08, 10
FROM = os.environ.get("SURF_FROM", "2026-12-28")   # mã cổ tức, cuối quý, mua lúc sập: chỉ tính từ phiên đầu tiên có luật, không điền lùi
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
def walk(B, sx, buy, sell, day, now=None, keep=False):   # trạng thái phần lướt tới hôm nay
    """B: phiên đã đóng cửa; now: (tham chiếu, mở, cao, thấp, đóng) hôm nay hoặc None"""
    B = {d: v for d, v in B.items() if d < day and v[0] > 0 and v[4] > 0}; ds = sorted(d for d in B if d > buy)
    f = {d: (B[d][5] or B[d][4]) / B[d][4] for d in B}   # hệ số điều chỉnh cổ tức, chia tách
    if now and now[0]:
        p = B[max(B)] if B else None; g = now[0] / p[4] if p and sx != "UPCOM" and abs(now[0] / p[4] - 1) > 0.003 else 1
        f[day] = (f[max(B)] if B else 1) / g; B[day] = (*now[:5], 0); ds.append(day)
    A = sorted(B); K = {d: i for i, d in enumerate(A)}; cl_ = [B[d][4] * f[d] for d in A]; hi_ = [B[d][2] * f[d] for d in A]
    def run(d):   # chạy mạnh, xét tới hết phiên trước: phiên trước tăng ≥3%, hoặc 5 phiên tăng ≥7%, hoặc cách đỉnh 20 phiên không quá 2%
        i = K.get(d, len(A))
        if i < 21: return None   # thiếu dữ liệu: coi như không được mua thêm
        y = cl_[i - 1]
        return y / cl_[i - 2] - 1 >= 0.03 or y / cl_[i - 6] - 1 >= 0.07 or y >= 0.98 * max(hi_[i - 20:i])
    first, last, end = max(add(buy, 3), FROM) if keep else add(buy, 3), add(sell, -5 if keep else -2), add(sell, -1); pos = None; free = first; done = []
    for d in ds:
        ref, op, hi, lo, cl = B[d][:5]
        if d < buy: continue
        if pos is None and free <= d <= last and not (keep and run(d) is not False):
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
    elif keep and max(free, first) <= day < sell and B and (day > last or run(day) is not False):
        r.update(st="goc", tu=None, why="gan" if day > last else "manh" if run(day) else "thieu")
    elif max(free, first) <= day <= last and B:
        ref = B[day][0] if day in B else B[max(B)][4]
        r.update(st="cho", ref=round(ref), lim=dn(ref * (1 - DN), sx))
    else: r.update(st="goc", tu=max(free, first) if max(free, first) <= last else None)
    return r
def today_ok(): return D.fromisoformat(today).weekday() < 5 and today not in HOL   # ngày nghỉ: bảng giá VPS vẫn trả phiên cũ, không coi là phiên hôm nay
def main():
    E = json.load(open("data/earn.json")); out = {"day": today, "x": {}, "y": {}}; pk = E.get("picks") or []
    if pk and E.get("buy", "9") <= today < E.get("sell", "0"):
        Q = {q["sym"]: q for q in get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(x["s"] for x in pk))}
        for x in pk:
            s = x["s"]; buy = x.get("d") if x.get("d") and x["d"] > E["buy"] else E["buy"]
            if buy > today: continue
            q = Q.get(s) or {}; sx = {"10": "HOSE", "02": "HNX", "03": "UPCOM"}.get(q.get("mc"), "HOSE"); n = lambda k: float(q.get(k) or 0) * 1000
            now = (n("r"), n("openPrice"), n("highPrice"), n("lowPrice"), n("lastPrice")) if q.get("r") else None
            try: out["x"][s] = {**walk(bars(s, buy, today), sx, buy, E["sell"], today, now), "sx": sx}
            except Exception as e: print("lướt: không tính được", s, e)
    rd = lambda f: json.load(open(f)) if os.path.exists(f) else {}
    try: bk = {f"{b[0]}:{b[1]}": b[2] for b in rd("data/book.json").get("buys") or []}
    except Exception: bk = {}
    G = [("P", v[0], v[9], bk.get(k, v[2])) for k, v in (rd("data/live.json").get("t") or {}).items() if len(v) == 11 and v[8] == "khớp" and v[9]]   # cổ tức: tính từ ngày khớp thật
    q, z = rd("data/qend.json"), rd("data/crash.json")
    if q.get("picks"): G += [("Q", x["s"], q["buy"], q["qe"]) for x in q["picks"]]
    if z.get("picks") and z.get("buy") and f"sap-buy:{z['sig']}" in rd("data/alert_state.json"): G += [("Z", x["s"], z["buy"], z["sell"]) for x in z["picks"]]
    x6 = rd("data/six.json"); G += [("S", x["s"], x["d"], x6["sell"]) for x in x6.get("picks") or [] if x.get("ok")]   # mã 6/6; mã dẫn chỉ số không lướt
    G = [g for g in G if g[2] and g[3] and g[2] < today < g[3]]
    if G:
        Q = {q["sym"]: q for q in get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(sorted({g[1] for g in G})))}
        for k, s, buy, sell in G:
            q = Q.get(s) or {}; sx = {"10": "HOSE", "02": "HNX", "03": "UPCOM"}.get(q.get("mc"), "HOSE"); n = lambda c: float(q.get(c) or 0) * 1000
            now = (n("r"), n("openPrice"), n("highPrice"), n("lowPrice"), n("lastPrice")) if q.get("r") and today_ok() else None
            try: out["y"][f"{k}:{s}"] = {**walk(bars(s, add(buy, -30), today), sx, buy, sell, today, now, True), "sx": sx, "k": k, "s": s, "sell": sell}
            except Exception as e: print("lướt: không tính được", s, e)
    json.dump(out, open("data/surf.json", "w"), ensure_ascii=False); print("lướt:", {s: v["st"] + (" " + v["why"] if v.get("why") else "") for s, v in {**out["x"], **out["y"]}.items()})
if __name__ == "__main__": main()
