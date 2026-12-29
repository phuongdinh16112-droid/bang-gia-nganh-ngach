# Sổ dự báo của Não (chủ trang dặn 30/12/2026: biết phân tích, đối chứng, đánh giá, dự báo): mỗi dự báo ghi TRƯỚC, có xác suất, hạn, mức nền; tới hạn máy tự chấm bằng giá đóng cửa, còn lại nhắc chấm tay.
# data/dubao.json: {"d": ngày ghi, "h": hạn, "m": mã, "q": câu, "p": % tin, "n": mức nền % (nếu đã đo), "k": kiểu, "x": mức, "kq": 1 đúng / 0 sai}. Đã ghi thì không sửa p; đổi ý thì thêm dòng mới.
# Kiểu tự chấm: tung_duoi, tung_tren (đóng cửa lần nào trong hạn), cham_duoi (giá thấp nhất), cuoi_duoi, cuoi_tren (phiên cuối hạn), trong (x=[thấp, cao] ở cuối hạn), tren_tb (đóng cửa cuối hạn trên trung bình x phiên), tung_tb (có phiên như vậy); "goc": ngày lấy giá đóng cửa làm gốc, khi đó x là tỷ lệ.
# Chạy: python3 scripts/dubao.py
import json, os, sys, datetime, urllib.request
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "dubao.json")
VN = datetime.timezone(datetime.timedelta(hours=7))
def nen(m, d):   # nến ngày: [ngày, thấp nhất, đóng cửa], lùi thêm để đủ trung bình 50 phiên
    a = int(datetime.datetime.fromisoformat(d + "T00:00:00+07:00").timestamp()) - 110 * 86400
    u = f"https://services.entrade.com.vn/chart-api/v2/ohlcs/{'index' if m == 'VNINDEX' else 'stock'}?resolution=1D&symbol={m}&from={a}&to={int(datetime.datetime.now().timestamp())}"
    j = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))
    return [[datetime.datetime.fromtimestamp(t, VN).date().isoformat(), l, c] for t, l, c in zip(j["t"], j["l"], j["c"])]
def cham(x, N, nay):   # 1 đúng, 0 sai, None chưa tới lúc. nay: ngày có giá đóng cửa mới nhất
    k, X = x["k"], x["x"]; het = N[-1][0] >= x["h"] or (datetime.date.fromisoformat(nay) - datetime.date.fromisoformat(x["h"])).days >= 4   # phải có nến của ngày hạn; hạn rơi vào ngày nghỉ thì chờ 4 ngày
    T = [i for i, r in enumerate(N) if x["d"] < r[0] <= x["h"]]
    if x.get("goc"):
        if nay < x["goc"]: return None
        X = X * [r[2] for r in N if r[0] <= x["goc"]][-1]; T = [i for i in T if N[i][0] > x["goc"]]
    if not T: return None
    tb = lambda i, n: N[i][2] > sum(r[2] for r in N[i - n + 1:i + 1]) / n
    if k in ("tung_duoi", "tung_tren", "cham_duoi", "tung_tb"):
        co = any({"tung_duoi": lambda i: N[i][2] < X, "tung_tren": lambda i: N[i][2] > X, "cham_duoi": lambda i: N[i][1] <= X, "tung_tb": lambda i: tb(i, X)}[k](i) for i in T)
        return 1 if co else 0 if het else None
    if not het: return None
    i = T[-1]; c = N[i][2]
    return int({"cuoi_duoi": lambda: c < X, "cuoi_tren": lambda: c > X, "trong": lambda: X[0] <= c <= X[1], "tren_tb": lambda: tb(i, X)}[k]())
def main(nay=None):
    J = json.load(open(F)); L = J["t"]; g = datetime.datetime.now(VN); hom = (g if g.hour >= 15 else g - datetime.timedelta(days=1)).date().isoformat(); nay = nay or hom; doi = 0; hu = []
    K = {}
    for x in L:
        if x.get("kq") is not None or not x.get("k"): continue
        try:
            if x["m"] not in K: K[x["m"]] = [r for r in nen(x["m"], min(y["d"] for y in L if y["m"] == x["m"])) if r[0] <= nay]
            r = cham(x, K[x["m"]], nay)
        except Exception as e: hu.append(f"{x['m']} ({type(e).__name__})"); continue
        if r is not None: x["kq"] = r; x["nc"] = nay; doi += 1; print("VỪA CHẤM:", "ĐÚNG" if r else "SAI", f"· tin {x['p']}% ·", x["m"], x["q"])
    if doi: json.dump(J, open(F, "w"), ensure_ascii=False, indent=0)
    for x in L:
        if x.get("kq") is None and not x.get("k") and x["h"] <= nay: print("TỚI HẠN, chấm tay:", x["m"], x["q"], f"(tin {x['p']}%, hạn {x['h']})")
    if hu: print("CHƯA LẤY ĐƯỢC GIÁ:", ", ".join(sorted(set(hu))))
    X = [x for x in L if x.get("kq") is not None]; b = lambda P: sum((p / 100 - k) ** 2 for p, k in P) / len(P)
    s = f"Sổ dự báo: {len(L)} câu, đã chấm {len(X)}"
    if X:
        s += f", điểm lệch {b([(x['p'], x['kq']) for x in X]):.2f} (đoán bừa 50% là 0,25; càng thấp càng tốt)".replace(".", ",", 1)
        Y = [x for x in X if x.get("n") is not None]
        if Y: s += f"; {len(Y)} câu có mức nền: Não {b([(x['p'], x['kq']) for x in Y]):.3f}, chỉ đọc mức nền {b([(x['n'], x['kq']) for x in Y]):.3f}"
        for a, z in ((0, 35), (35, 65), (65, 101)):
            Z = [x for x in X if a <= x["p"] < z]
            if Z: s += f"; tin {a}–{min(z, 100)}%: {len(Z)} câu, đúng {100 * sum(x['kq'] for x in Z) / len(Z):.0f}%"
        if len(X) < 30: s += ". Chưa đủ 30 câu, chưa kết luận giỏi hay dở"
    print(s)
if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else None)
