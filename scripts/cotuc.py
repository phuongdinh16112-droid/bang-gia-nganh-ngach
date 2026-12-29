# Bảng "Cổ tức sắp tới": mã nào vừa có giấy tờ mới mà chưa đọc (từ 29/12/2026, sau khi bỏ sót nghị quyết CAP ngày 30/11).
# python3 scripts/cotuc.py → liệt kê văn bản mới hơn ngày đã xem ("xem" trong data/cotuc.json). Đọc bản gốc xong thì sửa số tiền, ngày và "xem" trong sổ đó. Chỉ đọc, không đổi lệnh.
import datetime as D, json, os, re, urllib.request
from concurrent.futures import ThreadPoolExecutor
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"); rj = lambda f: json.load(open(os.path.join(H, f)))
K = re.compile(r"nghị quyết|cổ tức|đại hội|đhđcđ|đhcđ|khởi tố|kiểm soát|cảnh báo|tạm ứng", re.I); BO = re.compile(r"người có liên quan|hạn mức tín dụng|kiểm toán|con dấu", re.I)
def tin(s, tu):
    o = {}
    for c in (0, 1, 2, 3, 4, 5):
        h = urllib.request.urlopen(urllib.request.Request(f"https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx?symbol={s}&floorID=0&configID={c}&PageIndex=1&PageSize=30&Type=2", headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8", "ignore")
        for x in re.findall(r"<li.*?</li>", h, re.S):
            t = re.sub(r" +", " ", re.sub(r"<.*?>|\s+", " ", x)).strip(); m = re.match(r"(\d\d)/(\d\d)/(\d{4})", t)
            if m and K.search(t) and not BO.search(t) and (d := f"{m[3]}-{m[2]}-{m[1]}") > tu: o[t[17:].strip()[:150]] = d
    return sorted(((d, t) for t, d in o.items()), reverse=True)
def bo_sot(S, C):
    """Danh sách độc lập từ CafeF (data/cotuc_uni.json: mã chia tiền từ 3 trên 4 năm): đợt tới trong một năm từ 5% giá, khớp từ 2 tỷ, mà bảng không có thì báo."""
    U = rj("cotuc_uni.json"); T = D.date.today(); co = {c["s"] for k in ("big", "fc", "ev") for c in S.get(k) or []} | set(C); X = {}
    ua = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=25))
    if (T - D.date.fromisoformat(U["d"])).days > 100: print("danh sách đối chiếu bỏ sót đã cũ hơn 100 ngày, phải lấy lại từ CafeF")
    for s, L in U["u"].items():
        z = [v for d, v in L if 0 <= (D.date.fromisoformat(d) + D.timedelta(365) - T).days <= 365]
        if z and s not in co: X[s] = max(z)
    P = {}; M = sorted(X)
    for i in range(0, len(M), 60):
        for q in ua("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(M[i:i + 60])): P[q["sym"]] = float(q.get("lastPrice") or 0) or float(q.get("r") or 0)
    M = [s for s in M if P.get(s) and X[s] / P[s] / 10 >= 5]; t = int(D.datetime.now().timestamp())
    def lq(s):
        try: d = ua(f"https://services.entrade.com.vn/chart-api/v2/ohlcs/stock?from={t - 86400 * 45}&to={t}&symbol={s}&resolution=1D"); v = sorted(a * b / 1e6 for a, b in zip(d.get("c") or [], d.get("v") or [])); return s, (v[len(v) // 2] if len(v) >= 15 else 0)   # dưới 15 phiên có khớp trong 45 ngày: coi như không khớp
        except Exception: return s, None
    return [(s, X[s], X[s] / P[s] / 10, v) for s, v in ThreadPoolExecutor(6).map(lq, M) if v is None or v >= 2], len(M)
def main():
    C, S = rj("cotuc.json"), rj("signals.json"); han = (D.date.today() + D.timedelta(days=370)).isoformat(); cu = (D.date.today() - D.timedelta(days=60)).isoformat()
    M = sorted({c["s"] for c in S.get("big") or [] if c.get("fc") and c["fc"]["mid"] <= han and c["fc"]["d"] / c["px"] >= .05} | {f["s"] for f in S.get("fc") or [] if f["d"] / f["px"] >= .05} | set(C))
    def w(s):
        try: return s, tin(s, C.get(s, {}).get("xem", cu)), None
        except Exception as e: return s, [], type(e).__name__
    n = 0
    for s, L, e in ThreadPoolExecutor(4).map(w, M):
        if e: print(f"{s}: chưa kiểm được ({e})"); n += 1
        elif L: n += 1; print(f"{s}: phải đọc" + ("" if s in C else " (chưa có trong sổ)")); [print("   ", d, t) for d, t in L[:5]]
        elif s not in C: print(f"{s}: chưa đọc nghị quyết nào, số tiền đang là đoán"); n += 1
    try:
        Z, m = bo_sot(S, C)
        for s, v, y, l in Z: print(f"BỎ SÓT {s}: đợt cùng kỳ {v:.0f}đ = {y:.1f}% giá, khớp {'chưa rõ' if l is None else f'{l:.1f} tỷ'}, bảng không có"); n += 1
        print(f"đối chiếu ngoài: {m} mã chia từ 5% không có trong bảng, {len(Z)} mã khớp từ 2 tỷ")
    except Exception as e: print("chưa đối chiếu được phần bỏ sót:", type(e).__name__, e); n += 1
    if "kh" not in S: print("chưa có danh sách mã chia từ 10% bị loại, phải chạy Tính lại toàn bộ"); n += 1
    for x in S.get("kh") or []:   # mã chia lớn mà bộ lọc loại: Não đọc giấy tờ rồi ghi vào sổ (có "them" thì lên bảng, "Bỏ: ..." thì thôi nhắc)
        if x["s"] not in C: print(f"BỊ LOẠI {x['s']}: 12 tháng chia {x['ttm']:.0f}đ = {x['dy']}% giá, {x['ly']}, chưa đọc"); n += 1
    B = {b["s"]: b for b in S.get("big") or []}   # mã não đã cho lên bảng mà trang không hiện (29/12/2026: LCG thiếu ngày, SIP đợt tới dưới 5% giá)
    for s, v in C.items():
        b = B.get(s) or {}; f = b.get("fc") or b.get("nx") or {}
        if (v.get("nb") or "").startswith("Bỏ") or not v.get("d") or s not in B: continue
        if not (f.get("mid") or f.get("ex")): print(f"{s}: có trong sổ mà không có ngày nên bảng không hiện"); n += 1
        elif f["d"] / b["px"] < .03 and b["ttm"] / b["px"] >= .1 and not v.get("an"): print(f"{s}: đợt tới {f['d'] / b['px'] * 100:.1f}% giá, dưới 3% nên bảng không hiện, ghi lý do vào ô an"); n += 1
    A = rj("scout.json")   # bộ đọc văn bản ghi "chưa chắc" thì não phải mở bản gốc trong ngày (PMC 28/12/2026 nằm đó một ngày không ai đọc)
    for x in (A.get("sot") or []) + (A.get("ep") or []):
        if x["d"] > (D.date.today() - D.timedelta(days=5)).isoformat() and C.get(x["s"], {}).get("xem", "") < x["d"]: print(f"{x['s']}: máy đọc chưa chắc, phải mở bản gốc: {x['d']} {x['t'][:110]}"); n += 1
    print(f"soi {len(M)} mã, {n} mã phải xem" if n else f"soi {len(M)} mã: không có văn bản mới")
if __name__ == "__main__": main()
