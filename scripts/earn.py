# PP1 · tiền nhàn rỗi: lãi đột biến (backtest 2016–2026, scripts trong phòng nghiên cứu):
# quý vừa báo lãi tăng > 50% và doanh thu tăng so cùng kỳ, người mua trả trước < 10% tổng tài sản, cùng kỳ năm trước của quý đang chạy < 60% lãi TB 8 quý
# P/E dự phóng < 15, lãi quý ≥ 5 tỷ, ≥ 30% phần lãi tăng đến từ hoạt động chính (không phải tài chính/liên kết/thanh lý) → mua 8 mã (lãi tăng mạnh nhất, GTGD trung vị 20 phiên ≥ 1 tỷ, ≥ 18/20 phiên có khớp) phiên đầu sau ngày 31 kể từ hết quý, bán sau 35 phiên. -> data/earn.json
import json, os, re, sys, time, datetime, statistics, urllib.request
from concurrent.futures import ThreadPoolExecutor
from groups import UA
OUT = sys.argv[1] if len(sys.argv) > 1 else "data/earn.json"
NOW = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7); today = NOW.date()
HOL = set(re.findall(r"'(20\d\d-\d\d-\d\d)'", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alert.py")).read().split("D = datetime.date")[0]))   # lịch nghỉ dùng chung, ở alert.py
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40))
        except Exception: time.sleep(2 + 2 * i)
    return None
def qend(y, q): return datetime.date(y, 3 * q, 31 if q in (1, 4) else 30)
def prevq(y, q): return (y, q - 1) if q > 1 else (y - 1, 4)
# quý đã kết thúc gần nhất
y, q = today.year, (today.month - 1) // 3 + 1
Ly, Lq = prevq(y, q)
vni = get(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol=VNINDEX&startDate={(today - datetime.timedelta(days=200)).isoformat()}&endDate={today.isoformat()}") or []
SESS = sorted({r["Date"][:10] for r in vni})
def nth_after(d, n):  # phiên thứ n tính từ phiên đầu tiên sau ngày d (ngày tương lai: bỏ cuối tuần và ngày nghỉ lễ)
    ds = [x for x in SESS if x > d.isoformat()]
    k = datetime.date.fromisoformat(SESS[-1]) if SESS else today
    while len(ds) <= n:
        k += datetime.timedelta(days=1)
        if k.weekday() < 5 and k.isoformat() not in HOL and k.isoformat() > d.isoformat() and k.isoformat() not in ds: ds.append(k.isoformat())
    return ds[n]
def window(y, q):
    pub = qend(y, q) + datetime.timedelta(days=31)
    return nth_after(pub, 0), nth_after(pub, 35)
b, e = window(Ly, Lq)
import os as _os
if _os.environ.get("EQ"): Ly, Lq = map(int, _os.environ["EQ"].split(",")); b, e = window(Ly, Lq)
elif today.isoformat() > e:  # đợt này đã xong → đợt kế tiếp sau khi hết quý đang chạy
    Ly, Lq = y, q; b, e = window(Ly, Lq)
Ty, Tq = (Ly, Lq + 1) if Lq < 4 else (Ly + 1, 1)  # quý đang chạy lúc cầm hàng
lst = (get("https://api-finfo.vndirect.com.vn/v4/stocks?q=type:STOCK~status:LISTED&fields=code&size=3000") or {}).get("data", [])
codes = [x["code"] for x in lst if len(x["code"]) == 3]
if not codes:  # VNDirect chặn → danh sách toàn sàn của VPS
    codes = sorted({x["stock_code"] for x in (get("https://bgapidatafeed.vps.com.vn/getlistallstock") or []) if x.get("type") == "S" and len(x.get("stock_code", "")) == 3})
if not codes:  # dự phòng khi VNDirect chặn: danh sách mã trong data/screen.json
    import os
    codes = (os.environ.get("CODES") or "").split(",") if os.environ.get("CODES") else []
Wy, Wq = prevq(y, q)   # quý đã kết thúc gần nhất (đã/đang báo cáo)
if (today - qend(Wy, Wq)).days < 25: Wy, Wq = prevq(Wy, Wq)   # chưa tới hạn báo cáo: lấy quý trước
def fin(s):
    d = get(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={s}&type=2&year={max((Ly, Lq), (Wy, Wq))[0]}&quarter={max((Ly, Lq), (Wy, Wq))[1]}&count=12")
    if not isinstance(d, list): return s, None
    rows = [r for r in d if "lợi nhuận sau thuế" in (r.get("Name") or "").lower()]
    ni = [r for r in rows if "công ty mẹ" in r["Name"].lower()] or [r for r in rows if "không kiểm soát" not in r["Name"].lower()]
    rv = [r for r in d if "doanh thu thuần" in (r.get("Name") or "").lower()]
    if not ni: return s, None
    f = lambda r: {(v["Year"], v["Quarter"]): v["Value"] for v in r["Values"] if v.get("Value") is not None}
    by = {str(r.get("ID")): f(r) for r in d}   # 5 LN gộp, 6/7 DT/CP tài chính, 8 liên kết, 9 CP bán hàng, 10 CP quản lý, 14 LN khác, 15 LN trước thuế
    return s, (f(ni[0]), f(rv[0]) if rv else {}, by)
with ThreadPoolExecutor(10) as ex: F = dict(ex.map(fin, codes))
cand = []; wide = []   # wide: mọi mã lãi quý tăng mạnh / lỗ sang lãi (không qua bộ lọc) cho Phòng Tin & Phân tích tự suy luận
for s, v in F.items():
    if not v: continue
    ni, rv, by = v
    pc, pb = ni.get((Ly, Lq)), ni.get((Ly - 1, Lq)); base = ni.get((Ty - 1, Tq))
    wc, wb = ni.get((Wy, Wq)), ni.get((Wy - 1, Wq))   # quý đã báo gần nhất
    if wc is not None and wb is not None and wc >= 5e9:
        if wb <= 0: wide.append({"s": s, "tag": "lỗ sang lãi", "pg": 9999, "ni": round(wc / 1e9, 1), "nib": round(wb / 1e9, 1)})
        elif wc / wb - 1 >= 0.5: wide.append({"s": s, "pg": round((wc / wb - 1) * 100), "ni": round(wc / 1e9, 1), "nib": round(wb / 1e9, 1)})
    hist = [ni[(yy, qq)] for yy in (Ty - 1, Ty - 2) for qq in (1, 2, 3, 4) if (yy, qq) in ni]
    if None in (pc, pb, base) or pb <= 0 or base <= 0 or len(hist) < 5: continue
    avg = statistics.mean(hist); rc, rb = rv.get((Ly, Lq)), rv.get((Ly - 1, Lq))
    pg, rg = pc / pb - 1, (rc / rb - 1) if rc and rb and rb > 0 else 0
    bs = base / avg if avg > 0 else 9
    # nguồn phần lãi tăng thêm (trước thuế, so cùng kỳ): hoạt động chính = LN gộp − CP bán hàng − CP quản lý; còn lại tài chính, liên kết, khác
    g = lambda k, yy: (by.get(k) or {}).get((yy, Lq)) or 0
    dl = {"chính": sum(g(k, Ly) - g(k, Ly - 1) for k in ("5",)) - sum(g(k, Ly) - g(k, Ly - 1) for k in ("9", "10")),
          "tài chính": (g("6", Ly) - g("7", Ly)) - (g("6", Ly - 1) - g("7", Ly - 1)), "liên kết": g("8", Ly) - g("8", Ly - 1), "khác": g("14", Ly) - g("14", Ly - 1)}
    tot = g("15", Ly) - g("15", Ly - 1); sh = dl["chính"] / tot if tot > 0 else 0
    # backtest 2016–2026: lãi tăng chủ yếu từ tài chính / liên kết thì giá không theo → chỉ lấy mã có ≥ 30% phần tăng từ hoạt động chính
    if pg > 0.5 and rg > 0 and bs < 0.6 and pc >= 5e9 and sh >= 0.3:
        ttm = [ni.get(k) for k in [(Ly, Lq), prevq(Ly, Lq), prevq(*prevq(Ly, Lq)), prevq(*prevq(*prevq(Ly, Lq)))]]
        fwd = sum(ttm) - base + pc if None not in ttm else None   # lãi 4 quý tới (dự phóng): thay cùng kỳ năm trước của quý đang chạy bằng mức lãi quý vừa báo
        cand.append({"s": s, "pg": round(pg * 100), "rg": round(rg * 100), "base": round(bs * 100), "ni": round(pc / 1e9, 1), "nib": round(pb / 1e9, 1),
                     "sh": round(sh * 100), "src": max(dl, key=dl.get), "fwd": fwd})
def px(c):
    d = get(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={c['s']}&startDate={(datetime.date.fromisoformat(min(b, today.isoformat())) - datetime.timedelta(days=400)).isoformat()}&endDate={today.isoformat()}")
    if not isinstance(d, list) or not d: return None
    qq = sorted((r["Date"][:10], r["Close"], r.get("Volume") or 0) for r in d)
    ref = [r for r in qq if r[0] < b] or qq
    c["val"] = round(statistics.median(r[1] * r[2] for r in ref[-20:]) / 1e9, 2); c["px"] = qq[-1][1]
    if sum(1 for r in ref[-20:] if r[2] > 0) < 18: return None
    c["dinh"] = round((ref[-1][1] / max(r[1] for r in ref[-251:]) - 1) * 100)   # % dưới đỉnh 250 phiên
    if b in [r[0] for r in qq]: c["pb"] = next(r[1] for r in qq if r[0] == b)
    return c if c["val"] >= 1 else None
with ThreadPoolExecutor(8) as ex: cand = [c for c in ex.map(px, cand) if c]
# người mua trả tiền trước ≥ 10% tổng tài sản: lãi đến từ bàn giao hàng đã bán trước, thị trường đã phản ánh → bỏ (backtest 2016–2026)
def adv(c):
    d = get(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={c['s']}&type=1&year={Ly}&quarter={Lq}&count=2")
    if not isinstance(d, list): return c
    v = {str(r.get("ID")): {(x["Year"], x["Quarter"]): x["Value"] for x in r["Values"] if x.get("Value") is not None} for r in d}
    a, t = (v.get("3010104") or {}).get((Ly, Lq)), (v.get("2") or {}).get((Ly, Lq))
    if a is not None and t: c["adv"] = round(a / t * 100)
    if c.get("adv", 0) >= 10: return None
    # P/E dự phóng < 15: đoán trúng lãi tăng nhưng giá đã đắt thì không còn đường lên (backtest 2016–2026)
    cap = max(((k, x) for k, x in (v.get("3020101") or {}).items()), default=(None, None))[1]
    if cap and c.get("fwd") and c["fwd"] > 0 and c.get("px"):
        c["pe"] = round(c["px"] * cap / 1e4 / c["fwd"], 1)
        if c["pe"] >= 15: return None
    c.pop("fwd", None)
    return c
with ThreadPoolExecutor(8) as ex: cand = [c for c in ex.map(adv, cand) if c]
cand.sort(key=lambda c: -c["pg"])
try:   # bỏ mã có nguy cơ huỷ niêm yết (cảnh báo, kiểm soát, hạn chế, đình chỉ)
    from risk import risk
    RK = risk([c["s"] for c in cand[:30]]); cand = [c for c in cand if c["s"] not in RK]; print("nguy cơ huỷ niêm yết, bỏ:", RK)
except Exception as x_: print("lọc nguy cơ huỷ lỗi", x_)
st = "hold" if b <= today.isoformat() <= e else "wait" if today.isoformat() < b else "done"
cand = [c for c in cand[:8] if c.get("dinh", 0) >= -30]   # 26/12/2026: trong 8 mã lãi tăng mạnh nhất, bỏ mã đã rơi quá 30% từ đỉnh 1 năm, không lấy mã khác thay (kiểm định: sụt tối đa −16,8% → −13,9%, lãi giữ nguyên)
picks = cand[:8]
if st == "hold":
    # đang cầm: giữ nguyên các mã đã mua; mã ra báo cáo trễ (sau ngày mua cả rổ) chỉ được mua bổ sung vào chỗ còn trống, tối đa 8 mã
    try: prev = json.load(open(OUT))
    except Exception: prev = {}
    held = prev.get("picks") if prev.get("q") == f"Q{Lq}/{Ly}" and prev.get("st") == "hold" else None
    if held is None: picks = [dict(c, d=b) for c in cand[:8]]
    else:
        picks, have = list(held), {h["s"] for h in held}
        n_ = today   # ngày mua bổ sung: hôm nay nếu còn trong giờ báo, không thì phiên kế tiếp
        if NOW.hour >= 14: n_ += datetime.timedelta(days=1)
        while n_.weekday() > 4 or n_.isoformat() in HOL: n_ += datetime.timedelta(days=1)
        nxt_ = n_.isoformat()
        for c in cand:
            if len(picks) >= 8: break
            if c["s"] not in have: picks.append(dict(c, d=nxt_)); have.add(c["s"])
out = {"at": today.isoformat(), "q": f"Q{Lq}/{Ly}", "buy": b, "sell": e, "st": st, "n": len([1 for v in F.values() if v and (Ly, Lq) in v[0]]), "picks": picks, "wq": f"Q{Wq}/{Wy}", "wide": sorted(wide, key=lambda x: -x["pg"])[:400]}
json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False)[:600])
if OUT == "data/earn.json" and not _os.environ.get("EQ"):   # danh sách phải đọc trước mùa báo cáo: dùng lại số vừa tải; hỏng thì không kéo theo cả bước
    try:
        import doc_truoc; doc_truoc.tu_earn(F, (Wy, Wq))
    except Exception as e: print("doc_truoc lỗi:", type(e).__name__, e)
