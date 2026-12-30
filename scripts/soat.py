# Rà soát sau mỗi lần kiểm định (từ 27/12/2026): soi từng lệnh trong nhật ký và cả tài khoản từng ngày. Còn lỗi thì thoát mã 1, không được đăng.
# python3 scripts/soat.py   (check.py gọi lại hàm soat())
import json, sys, collections, datetime
MAXW = {"PP1": .125, "LN": .15, "S6": .10, "DD": .05, "SAP": .06, "CQ": .10}; MAXN = {"PP1": 4, "LN": 8, "S6": 4, "DD": 1, "SAP": 5, "CQ": 3}
STOP = {"PP1": 25, "S6": 25, "DD": 22}   # cắt lỗ 20% / 20% / 15%, cộng thêm phần giá rơi tiếp trong phiên bán (tối đa 1 phiên sàn)
MINW, NAMES = 0.039, 12
SAN = {("TIP", "2019-08-02")}   # đã soi tay 29/12/2026: đóng cửa −23,4% ngày 30/8, phiên bán 3/9 nằm sàn, bán được ở giá mở cửa 4/9. Thêm mã nào cũng phải soi giá thật trước
def soat(D="data/"):
    o = []; J, P = (json.load(open(D + f)) for f in ("journal.json", "perf.json")); T = J["t"]; seen = set()
    for t in T:
        b, s, m, r, pb, ps, r1, g, w = t[0], t[1], t[2], t[3], t[6], t[7], t[8], t[9], t[10]; n = f"{m} {g} {b}"
        if g not in MAXW: o.append(f"{n}: nhóm đã bỏ"); continue
        if w > MAXW[g] + .003: o.append(f"{n}: vốn {w*100:.1f}% quá trần nhóm")
        if g != "SAP" and w < MINW: o.append(f"{n}: vốn {w*100:.1f}% quá nhỏ")
        if s <= b: o.append(f"{n}: bán {s} không sau ngày mua")
        for d in (b, s):
            if d < "9" and datetime.date.fromisoformat(d).weekday() > 4: o.append(f"{n}: {d} là cuối tuần")
        if (m, g, b) in seen: o.append(f"{n}: trùng lệnh")
        seen.add((m, g, b))
        if (m, b) not in SAN and g in STOP and min(r, r1) < -STOP[g]: o.append(f"{n}: lỗ {min(r, r1)}% quá mức cắt lỗ")
        if (m, b) not in SAN and min(r, r1) < -30: o.append(f"{n}: lỗ {min(r, r1)}%")
        if not pb or not ps or pb <= 0 or ps <= 0: o.append(f"{n}: thiếu giá")
        elif abs((1 + r1 / 100) / (ps / pb) - 1) > 0.05: o.append(f"{n}: % lãi {r1} không khớp giá {pb} → {ps}")
    for d in sorted({t[0] for t in T}):   # chỉ ngày có mua mới tăng số mã
        H = [t for t in T if t[0] <= d < t[1]]; W = collections.Counter()
        for t in H: W[t[2]] += t[10]
        if len(W) > NAMES: o.append(f"{d}: cầm {len(W)} mã")
        if sum(W.values()) > 1.02: o.append(f"{d}: tổng vốn {sum(W.values())*100:.0f}%")
        for m, w in W.items():
            if w > .2751: o.append(f"{d}: {m} chiếm {w*100:.0f}% vốn")
        for g, c in collections.Counter(t[9] for t in H).items():
            if c > MAXN.get(g, 0): o.append(f"{d}: {c} mã nhóm {g}")
    if J["k"] != P["k"]: o.append("tổng kết nhật ký khác biểu đồ")
    if (P["real"]["s16"], P["real"]["s22"], P["real"]["sd"], P["real"]["sd22"]) != tuple(P["k"][x] for x in ("c16", "c22", "d16", "d22")): o.append("số kiểm định trên trang không khớp nhau")
    c = 1
    for y in P["years"]: c *= 1 + y[1] / 100
    n = len(P["years"]) - 1 + 0.98; a = (c ** (1 / n) - 1) * 100
    if abs(a - P["k"]["c16"]) > 0.6: o.append(f"nhân lãi từng năm ra {a:.1f}%/năm, bảng ghi {P['k']['c16']}")
    return o
def luat():   # nhân viên nào thiếu luật chung (30/12/2026: mã dẫn chỉ số, canh mua không lọc nguy cơ huỷ; Mổ xẻ mã nhắn "đáng mua" khi Não chưa đọc)
    import os; H = os.path.dirname(os.path.abspath(__file__)); rd = lambda f: open(os.path.join(H, f)).read(); o = []
    for f in ("signals.py", "earn.py", "qend.py", "crash.py", "lead.py", "scout.py"):
        if "from risk import risk" not in rd(f): o.append(f"{f} chọn mã mà không bỏ mã nguy cơ huỷ niêm yết")
    if "not wn(x[" not in rd("analyst.py"): o.append("analyst.py lập danh sách 6/6 mà không bỏ mã nguy cơ huỷ niêm yết")
    for f, k in (("analyst.py", "import y as nao_"), ("scout.py", "import y as nao_"), ("alert.py", "import thieu")):
        if k not in rd(f): o.append(f"{f} nhắn khuyên mua mà không hỏi đủ tám bước")
    return o
if __name__ == "__main__":
    o = soat(sys.argv[1] if len(sys.argv) > 1 else "data/") + luat(); print("\n".join(o) or "sạch"); sys.exit(bool(o))
