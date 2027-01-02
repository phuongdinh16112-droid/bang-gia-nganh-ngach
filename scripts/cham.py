# Bảng chấm việc làm (chủ trang chốt 29/12/2026, thay đích lãi 5% mỗi tháng): chấm cái mình làm chủ được, không chấm lãi.
# python3 scripts/cham.py → in bảng. daily.py gọi mỗi phiên, ghi vào data/daily.json (mục kpi). Không hiện trên trang.
# Khớp thật của chủ trang: chủ trang báo giá thì ghi % lệch so với giá máy vào data/khop.json {"lech": [...], "thieu": số lệnh chưa rõ khối lượng}. Không ghi mã, giá, số lượng vì kho công khai.
import json, os, sys, hashlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import khoa
rj = khoa.rj
vet = lambda: hashlib.md5(json.dumps(khoa.LUAT, sort_keys=True).encode()).hexdigest()[:12]   # đổi luật rồi sửa luôn danh sách khoá thì vẫn lộ
TRAN = ("tổng vốn", "quá 12", "vượt trần", "quá 20% vốn")
def du(v):   # lệnh ghi đủ: ngày, giá đặt, % vốn; đã khớp thì có ngày và giá khớp
    return bool(v[1] and v[5] and v[6]) and (v[8] != "khớp" or bool(v[9] and v[10]))
def truot(): return {k: v for k, v in (rj("live.json").get("t") or {}).items() if v[8] in ("huỷ", "không khớp")}
def cham(miss, tre=(), doi=0, qua=None):   # miss {khoá lệnh: % giá sau 5 phiên so với giá đặt}; tre: lệnh quá 5 phiên mà chưa có giá; doi: số lần đã ghi nhận đổi luật
    T = rj("live.json").get("t") or {}; n, ok = len(T), sum(du(v) for v in T.values()); o = []
    o.append(["Lệnh ghi đủ trước", "100%", f"{ok}/{n}" if n else "chưa có lệnh", "ok" if n and ok == n else "bad" if n else "run"])
    L = rj("khop.json"); Z = [x if isinstance(x, list) else ["", x] for x in L.get("lech") or []]; c = [abs(x[1]) for x in Z]   # mỗi dòng là % lệch, hoặc [nhóm, % lệch]
    ct = [abs(x[1]) for x in Z if x[0] == "PP1"]; qua_ct = bool(ct) and sum(ct) / len(ct) > 0.25   # cổ tức chịu lệch kém nhất: 0,5% mỗi chiều là hết lãi
    if c: o.append(["Lệch giá khớp thật", "TB ≤ 0,5%, cổ tức ≤ 0,25%", f"{sum(c) / len(c):.2f}% ({len(c)} lần)".replace(".", ",") + (f", cổ tức {sum(ct) / len(ct):.2f}%".replace(".", ",") if ct else ""), "ok" if sum(c) / len(c) <= .5 and not qua_ct and not L.get("thieu") else "bad"])
    else: o.append(["Lệch giá khớp thật", "TB ≤ 0,5%", "chờ bạn báo giá khớp", "run"])
    if qua is None:
        import check; qua = [x for x in check.run() if any(k in x for k in TRAN) or (x.startswith("nhóm ") and " có " in x)]
    o.append(["Vượt trần vốn", "0", "; ".join(qua) or "0", "bad" if qua else "ok"])
    K = truot(); co = sum(k in miss for k in K)
    o.append(["Lệnh không khớp có giá sau 5 phiên", "đủ", f"{co}/{len(K)}" + ("" if co == len(K) else f", {len(K) - co - len(tre)} chờ đủ ngày") + (f", {len(tre)} thiếu" if tre else "") if K else "chưa có", "bad" if tre else "ok" if co == len(K) else "run"])
    z = max(doi, len(khoa.loi()) + (khoa.khoa() and rj("khoa.json").get("vet") not in (None, vet())))
    o.append(["Đổi luật khi đang khoá", "0", str(int(z)), "bad" if z else "ok"])
    return o
if __name__ == "__main__":
    P = rj("daily.json")
    for a, b, c, d in cham(P.get("miss") or {}, P.get("tre") or (), P.get("doi") or 0): print(f"{ {'ok': 'ĐẠT', 'bad': 'CHƯA', 'run': 'chờ'}[d]:5s} {a} (đích {b}): {c}")
    try:
        import am10; z = am10.am10()   # chỉ in cho Não đọc mỗi tối, không lên trang
        print("Lệnh đang lỗ từ 10%: " + ("; ".join(z) or "không có"))
    except Exception as e: print("Lệnh đang lỗ từ 10%: CHƯA KIỂM ĐƯỢC, phải tự xem", type(e).__name__)
    try:
        import tien; print(tien.dong())   # tiền có quay lại khi thị trường đang giảm chưa
    except Exception as e: print("Tiền quay lại: CHƯA ĐO ĐƯỢC", type(e).__name__)
    try:
        import dubao; dubao.main()   # sổ dự báo của Não: tự chấm câu tới hạn
    except Exception as e: print("Sổ dự báo: CHƯA CHẤM ĐƯỢC", type(e).__name__)
    try:
        import doc_truoc; print(doc_truoc.dong())   # mã phải đọc trước mùa báo cáo, không phải danh sách mua
    except Exception as e: print("Phải đọc trước mùa báo cáo: CHƯA XEM ĐƯỢC", type(e).__name__)
