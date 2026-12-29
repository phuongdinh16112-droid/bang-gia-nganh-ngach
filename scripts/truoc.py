# Trước đợt mua lãi đột biến: tính ngược mã nào có cửa vào danh sách, quý tới phải lãi bao nhiêu mới đủ điều kiện của scripts/earn.py. Để Não đọc trước từng mã. Không ra lệnh, không đụng luật máy.
# python3 scripts/truoc.py [năm quý], hoặc "cham" để chấm ý kiến đã ghi · cần = lãi quý đó phải đạt để qua: tăng trên 50%, từ 5 tỷ, nền quý sau dưới 60% TB 8 quý, P/E dự phóng dưới 15. dễ = cần / lãi quý trước đó.
import json, sys, os, datetime, statistics as S, urllib.request, time
from concurrent.futures import ThreadPoolExecutor
UA = {"User-Agent": "Mozilla/5.0"}; T = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
        except Exception: time.sleep(1 + i)
def lui(y, q, n):
    k = y * 4 + q - 1 - n; return k // 4, k % 4 + 1
def bc(s, ty, y, q, n): return get(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={s}&type={ty}&year={y}&quarter={q}&count={n}")
def lai(s, y, q):
    d = bc(s, 2, y, q, 16)
    if not isinstance(d, list): return s, None
    if not any("doanh thu thuần" in (r.get("Name") or "").lower() for r in d): return s, None   # ngân hàng, chứng khoán: earn.py không tính được doanh thu tăng nên không bao giờ chọn
    R = [r for r in d if "lợi nhuận sau thuế" in (r.get("Name") or "").lower()]
    R = [r for r in R if "công ty mẹ" in r["Name"].lower()] or [r for r in R if "không kiểm soát" not in r["Name"].lower()]
    return s, {(v["Year"], v["Quarter"]): v["Value"] / 1e9 for v in R[0]["Values"] if v.get("Value") is not None} if R else None
def gia(s):
    d = get(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={T - datetime.timedelta(days=370)}&endDate={T}") or []
    q = sorted((r["Date"][:10], r["Close"], r.get("Volume") or 0) for r in d)
    if len(q) < 60 or sum(r[2] > 0 for r in q[-20:]) < 18: return s, None
    return s, dict(tk=round(S.median(r[1] * r[2] for r in q[-20:]) / 1e9, 2), px=q[-1][1], dinh=round((q[-1][1] / max(r[1] for r in q[-251:]) - 1) * 100), t60=round((q[-1][1] / q[-61][1] - 1) * 100))
def can(n, y, q, cap=None):   # lãi quý (y, q) cần đạt; None: thiếu số
    b, nx = n.get(lui(y, q, 4)), n.get(lui(y, q, 3)); h = [n.get(lui(y, q, k)) for k in range(1, 8)]
    if b is None or nx is None or None in h or b <= 0 or nx <= 0: return None
    L = {"tăng 50%": 1.5 * b, "5 tỷ": 5, "nền quý sau": nx / .6 * 8 - sum(h)}
    if cap: L["P/E"] = (cap / 15 - h[0] - h[1]) / 2
    return max(L.values()), max(L, key=L.get)
def cham():   # chấm ý kiến Não ghi trước đợt (data/ykien.json): lãi quý có đạt mức cần không, giá từ mở cửa ngày mua tới mở cửa ngày bán, lúc thấp nhất
    J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "ykien.json"))); y, q = J["q"]; O = []
    for x in J["m"]:
        v = (lai(x["s"], y, q)[1] or {}).get((y, q)); d = get(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={x['s']}&startDate={J['mua']}&endDate={min(J['ban'], T.isoformat())}") if T.isoformat() >= J["mua"] else []
        k = sorted((r["Date"][:10], r["Open"], r["Low"], r["Close"]) for r in d or []); r = None
        if k: r = (round(((k[-1][1] if k[-1][0] >= J["ban"] else k[-1][3]) / k[0][1] - 1) * 100, 1), round((min(z[2] for z in k) / k[0][1] - 1) * 100, 1))
        O.append((x, v, r)); print(f"{x['s']} {x['y']} · cần {x['can']:g} tỷ, đoán đạt {x['p']}% → " + (f"lãi {v:.0f} tỷ, {'đạt' if v >= x['can'] else 'không đạt'}" if v is not None else "chưa có báo cáo") + (f" · giá {r[0]:+}%, thấp nhất {r[1]}% (đoán lỗ từ 10%: {x['lo']}%)" if r else ""))
    for k in ("nên", "chờ", "không nên"):
        R = [r[0] for x, _, r in O if x["y"] == k and r]
        if R: print(f"{k}: {len(R)} mã, trung bình {S.mean(R):+.1f}%, lỗ từ 10%: {sum(z <= -10 for z in R)}")
if __name__ == "__main__":
    if sys.argv[1:2] == ["cham"]: cham(); sys.exit()
    y, q = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else lui(T.year, (T.month - 1) // 3 + 1, 0)
    C = sorted({x["stock_code"] for x in get("https://bgapidatafeed.vps.com.vn/getlistallstock") or [] if x.get("type") == "S" and len(x.get("stock_code", "")) == 3})
    K = [x for i in range(0, len(C), 200) for x in get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(C[i:i + 200])) or []]   # khớp hôm nay từ 0,3 tỷ mới tải báo cáo, khỏi tải cả sàn
    C = [x["sym"] for x in K if float(x.get("lot") or 0) * 10 * float(x.get("lastPrice") or x.get("r") or 0) * 1000 >= 3e8]; print("tải báo cáo", len(C), "mã", flush=True)
    with ThreadPoolExecutor(12) as ex: F = {s: v for s, v in ex.map(lambda s: lai(s, *lui(y, q, 1)), C) if v}
    # tỷ lệ đạt thật của hai năm trước, cùng quý, theo mức "dễ"
    B = {}
    for v in F.values():
        for k in (4, 8):
            Y = lui(y, q, k); c = can(v, *Y); p = v.get(lui(*Y, 1)); x = v.get(Y)
            if c and x is not None and p and p >= 3: r = c[0] / p; B.setdefault(0 if r <= .5 else 1 if r <= .8 else 2 if r <= 1.1 else 3 if r <= 1.6 else 4, []).append(x >= c[0])
    TL = {k: (round(100 * S.mean(v)), len(v)) for k, v in sorted(B.items())}; print("tỷ lệ đạt theo mức dễ (≤0,5 · ≤0,8 · ≤1,1 · ≤1,6 · hơn):", TL)
    A = []
    for s, v in F.items():
        c, p = can(v, y, q), v.get(lui(y, q, 1))
        if c and p and p >= 3 and c[0] / p <= 1.6: A.append(s)
    with ThreadPoolExecutor(10) as ex: P = {s: g for s, g in ex.map(gia, A) if g and g["tk"] >= 1}
    def von(s):
        d = bc(s, 1, *lui(y, q, 1), 2) or []; v = {str(r.get("ID")): [x["Value"] for x in r["Values"] if x.get("Value") is not None] for r in d}
        cp = (v.get("3020101") or [0])[-1]; a, t = (v.get("3010104") or [0])[-1], (v.get("2") or [0])[-1]; return s, cp * P[s]["px"] / 1e4 / 1e9, round(100 * a / t) if t else None
    with ThreadPoolExecutor(10) as ex: V = {s: (c, a) for s, c, a in ex.map(von, P)}
    O = []
    for s, g in P.items():
        v = F[s]; c = can(v, y, q, V[s][0]); p = v[lui(y, q, 1)]; r = c[0] / p
        if r <= 1.6: O.append(dict(s=s, can=round(c[0], 1), vi=c[1], de=round(r, 2), q=[round(v.get(lui(y, q, k), 0), 1) for k in (4, 3, 2, 1)], vh=round(V[s][0]), tra_truoc=V[s][1], **g))
    O.sort(key=lambda x: x["de"]); print(len(F), "mã có báo cáo ·", len(O), "mã có cửa · lãi 4 cột: cùng kỳ, rồi ba quý gần nhất")
    for x in O: print(f"{x['s']} cần {x['can']} ({x['vi']}) dễ {x['de']} | lãi {x['q']} | vốn hoá {x['vh']} | trả trước {x['tra_truoc']}% | khớp {x['tk']} tỷ | giá {x['px']/1000:g} | {x['dinh']}% từ đỉnh | 60 phiên {x['t60']}%" + (" | RƠI QUÁ 30%, máy sẽ bỏ" if x["dinh"] < -30 else "") + (" | trả trước ≥10%, máy sẽ bỏ" if (x["tra_truoc"] or 0) >= 10 else ""))
