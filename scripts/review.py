# Chấm một mã có tin bằng báo cáo tài chính, không cộng điểm theo tin. 6 câu, kiểm trên 1.193 lần lãi quý tăng gấp đôi (2016–2026, thanh khoản ≥ 2 tỷ),
# lãi hơn VN-Index sau ~35 phiên: đạt đủ 6 câu +13,0 điểm (2016–21) và +4,2 (2022+); trượt câu 1 hoặc 2: +0,1 và −1,1.
# 1 lãi tăng mạnh và đến từ kinh doanh chính · 2 giá < 20 lần lãi chính sau lãi vay · 3 cách đỉnh năm < 30% · 4 lãi chính hơn quý liền trước · 5 không in thêm cổ phiếu > 20%/năm · 6 khách trả trước < 10% tài sản
import json, time, datetime, urllib.request
from groups import UA
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40))
        except Exception: time.sleep(1 + 2 * i)
    return None
def vn(x, k=0):
    t = f"{x:,.{k}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    return t[:-2] if k == 1 and t.endswith(",0") else t
def prev(k, n=1):
    y, q = k
    for _ in range(n): y, q = (y, q - 1) if q > 1 else (y - 1, 4)
    return y, q
def last(today):   # quý gần nhất đã kết thúc
    q = (today.month - 1) // 3
    return (today.year, q) if q else (today.year - 1, 4)
def rows(s, ty, k, n):
    d = get(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={s}&type={ty}&year={k[0]}&quarter={k[1]}&count={n}")
    if not isinstance(d, list): return None
    return {str(r.get("ID")): {(v["Year"], v["Quarter"]): v["Value"] for v in r.get("Values") or [] if v.get("Value") is not None} for r in d}, {str(r.get("ID")): r.get("Name") or "" for r in d}
def judge(I, B, C, shares):
    """I, B: kết quả kinh doanh, cân đối theo quý; C: giá đóng cửa điều chỉnh ~1 năm (đồng); shares: số cổ phiếu. Trả {ok:[6], ly:[lý do trượt], tot:[lý do đạt], ...} hoặc None nếu không chấm được"""
    pbt = I.get("15") or {}
    if not pbt or not I.get("5"): return None   # ngân hàng, mẫu báo cáo khác
    P = max(pbt); P0, P1 = prev(P, 4), prev(P)
    g = lambda k, p: (I.get(k) or {}).get(p)
    def core(p):   # lãi chính = lãi gộp − chi phí bán hàng − chi phí quản lý
        if g("5", p) is None: return None
        return g("5", p) - (g("9", p) or 0) - (g("10", p) or 0)
    c, c0, c1 = core(P), core(P0), core(P1)
    if None in (c, c0, c1) or P0 not in pbt or len(C) < 60 or not shares: return None
    t = 1e9; cn = c - (g("7", P) or 0); n0, n4 = (I.get("21") or I.get("19") or {}).get(P), (I.get("21") or I.get("19") or {}).get(P0)
    up = n0 is not None and n4 is not None and n0 >= 5e9 and (n4 <= 0 or n0 / n4 >= 1.5); dp = pbt[P] - pbt[P0]; sh = (c - c0) / dp if dp > 0 else 0; mc = C[-1] * shares
    pe = mc / (cn * 3.2) if cn > 0 else 999; hi = C[-1] / max(C) - 1
    cap = (B or {}).get("3020101") or {}; ks = [k for k in sorted(cap) if k <= P and cap[k]]
    dil = cap[ks[-1]] / cap[ks[-5]] - 1 if len(ks) >= 5 else 0
    ta = sum(((B or {}).get(k) or {}).get(P) or 0 for k in ("101", "102")); adv = (((B or {}).get("3010104") or {}).get(P) or 0) / ta if ta else 0
    ok = [up and dp > 0 and sh >= .5 and c >= .7 * pbt[P], pe < 20, hi > -.3, c > c1, dil < .2, adv < .1]
    ly, tot = [], []
    if not ok[0]:
        if dp <= 0: ly.append(f"lãi trước thuế quý {P[1]} giảm {vn(-dp / t)} tỷ so cùng kỳ")
        elif c <= 0: ly.append(f"lãi tăng {vn(dp / t)} tỷ nhưng kinh doanh chính lỗ {vn(-c / t)} tỷ")
        elif c <= c0: ly.append(f"lãi tăng {vn(dp / t)} tỷ nhưng kinh doanh chính không tăng ({vn(c0 / t)} → {vn(c / t)} tỷ)")
        elif not up: ly.append(f"lãi quý chưa tăng mạnh ({vn((n4 or 0) / t)} → {vn((n0 or 0) / t)} tỷ)")
        elif sh >= .5: ly.append(f"lãi chính chỉ {vn(c / t)} trong {vn(pbt[P] / t)} tỷ lãi quý")
        else: ly.append(f"lãi tăng {vn(dp / t)} tỷ, kinh doanh chính chỉ góp {vn((c - c0) / t)} tỷ")
    else: tot.append(f"lãi chính {vn(c0 / t)} → {vn(c / t)} tỷ")
    if cn > 0: (tot if ok[1] else ly).append(f"giá gấp {vn(pe, 1)} lần lãi chính" + ("" if ok[1] else ", đắt"))
    elif c > 0: ly.append("lãi vay ăn hết lãi chính")
    if not ok[2]: ly.append(f"đang thấp hơn đỉnh năm {vn(-hi * 100)}%")
    if not ok[3] and ok[0]: ly.append(f"lãi chính không hơn quý trước ({vn(c1 / t)} tỷ)")
    if not ok[4]: ly.append(f"vốn đã tăng {vn(dil * 100)}% trong một năm")
    if not ok[5]: ly.append(f"khách trả trước {vn(adv * 100)}% tài sản")
    return {"ok": [int(bool(x)) for x in ok], "ly": ly, "tot": tot, "q": f"Q{P[1]}/{P[0]}", "pe": round(min(pe, 999), 1), "core": round(c / t, 1), "coreb": round(c0 / t, 1), "hi": round(hi * 100, 1)}
def verdict(r, lq, strong, warn=None):   # đã tăng > 70% trong một năm: VN-Index yếu thì từ 2022 có 28% số lần lỗ > 15% (cả nhóm 4%); VN-Index khoẻ thì vẫn mua được
    if not r: return "Chưa chấm được"
    n = sum(r["ok"]); must = r["ok"][0] and r["ok"][1]
    if warn or not must or n < 5: return "Bỏ"
    if lq < 2: return "Khó mua bán"
    if n < 6: return "Chờ thêm"
    if not strong and (r.get("r250") or 0) >= 70: return "Đã chạy xa"
    return "Đáng mua" if strong else "Đạt, chờ VNI khoẻ"
def tien(s, I, P):
    """Chỉ để đọc, KHÔNG đổi 6 câu: tiền kinh doanh 4 quý có theo kịp lãi không, lãi có dựa vào tiền gửi/cho vay không (1.506 lần lãi tăng mạnh 2016–2026: đạt thì hơn 1–2,5 điểm sau 35 phiên, nhỏ nên chưa đủ làm luật)"""
    o = []; pt = I.get("15") or {}; ks = [prev(P, j) for j in range(4)]; fi = (I.get("6") or {}).get(P) or 0
    if pt.get(P) and pt[P] > 0 and fi >= .2 * pt[P]: o.append(f"tiền gửi, cho vay góp {vn(fi / pt[P] * 100)}% lãi quý")
    for ty in (4, 3):
        a = rows(s, ty, P, 5)
        v = next((a[0][i] for i, n in a[1].items() if "thuần từ hoạt động kinh doanh" in n.lower() and a[0][i]), None) if a else None
        if v and all(k in v for k in ks) and all(k in pt for k in ks):
            kh = next((a[0][i] for i, n in a[1].items() if "khấu hao" in n.lower() and a[0][i]), {}); k0, k4 = kh.get(P) or 0, kh.get(prev(P, 4)) or 0; dp = (pt.get(P) or 0) - (pt.get(prev(P, 4)) or 0)
            if k0 > 0 and dp > 0 and k4 - k0 >= .25 * dp: o.append(f"khấu hao giảm {vn((k4 - k0) / 1e9)} tỷ, bằng {vn((k4 - k0) / dp * 100)}% phần lãi tăng")
            c, l = sum(v[k] for k in ks) / 1e9, sum(pt[k] for k in ks) / 1e9
            o.append(f"tiền kinh doanh 4 quý {vn(c)} tỷ trên lãi trước thuế {vn(l)} tỷ" + (", tiền chưa về" if c < .5 * l else "")); break
    return o
def review(s, today, full=True):
    """full=False: chỉ tải thêm cân đối và giá khi câu 1 đạt (đỡ tải khi quét cả danh sách lãi tăng)"""
    k = last(today); a = rows(s, 2, k, 8)
    if not a: return None
    I = a[0]; pbt = I.get("15") or {}
    if not pbt or not I.get("5") or "gộp" not in a[1].get("5", "").lower(): return None   # ngân hàng: mẫu khác
    P = max(pbt); g = lambda i, p: (I.get(i) or {}).get(p) or 0
    if not full:
        core = lambda p: g("5", p) - g("9", p) - g("10", p); dp = g("15", P) - g("15", prev(P, 4))
        if dp <= 0 or g("5", P) - g("9", P) - g("10", P) <= g("7", P) or core(P) - core(prev(P, 4)) < .5 * dp or core(P) < .7 * g("15", P): return None
    b = rows(s, 1, k, 6); f = get(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialInfo?symbol={s}") or {}
    q = get(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={(today - datetime.timedelta(days=366)).isoformat()}&endDate={today.isoformat()}") or []
    q = sorted((x for x in q if x.get("Close")), key=lambda x: x["Date"]); C = [x["Close"] / (x.get("AdjRatio") or 1) for x in q]
    r = judge(I, b and b[0], C, f.get("SharesOutstanding"))
    if r and len(q) >= 21:
        r.update(lq=round(sum(x["Volume"] * x["Close"] for x in q[-20:]) / 20 / 1e9, 2), px=q[-1]["Close"], r20=round((C[-1] / C[-21] - 1) * 100, 1), r5=round((C[-1] / C[-6] - 1) * 100, 1), r60=round((C[-1] / C[-min(61, len(C))] - 1) * 100, 1), r250=round((C[-1] / C[0] - 1) * 100))
        if sum(r["ok"]) >= 5:
            try: r["ly"] += tien(s, I, P)
            except Exception as e: print("đọc dòng tiền lỗi", s, repr(e)[:80])   # chỉ là thông tin thêm, không được làm rớt mã
        if r["r250"] >= 70: r["ly"].append(f"giá đã tăng {vn(r['r250'])}% trong một năm")
    return r
if __name__ == "__main__":
    import sys
    T = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
    for s in sys.argv[1:]: r = review(s, T); print(s, verdict(r, (r or {}).get("lq", 0), False), r)
