# Dư nợ vay mua cổ phiếu: khoản cho vay của 16 công ty chứng khoán niêm yết, cả tổng lẫn từng công ty (việc cố định, chủ trang dặn 30/12/2026). Chỉ để đọc thị trường, KHÔNG phải luật mua bán.
# Đo 30/12/2026 (39 quý): dư nợ tăng từ 50% thì 120 phiên sau VN-Index +3,0% (các quý khác +11,9%) ở 2016–21 và −4,4% (+8,2%) từ 2022; gom lại chỉ khoảng bốn đợt nên chưa kết luận.
# python3 scripts/vay.py [năm quý] → in và ghi data/vay.json. dong() trả một câu cho quý mới nhất, tự đo lại trong mùa báo cáo. Khoản cho vay gồm cả ứng trước tiền bán; trần của luật là 2 lần vốn chủ.
import json, os, sys, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
S = "SSI VND HCM VCI VIX SHS MBS FTS BSI CTS AGR BVS VDS TVS ORS APS".split(); F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "vay.json")
vn = lambda x, n=1: f"{x:,.{n}f}".replace(",", "_").replace(".", ",").replace("_", ".")
def quy(t):   # quý gần nhất đã hết
    return (t.year, (t.month - 1) // 3) if t.month > 3 else (t.year - 1, 4)
def quy_bc(t):   # quý gần nhất mà cả sàn ĐÃ nộp báo cáo (hết quý từ 32 ngày); 01/01/2027 nganh.py hỏi quý 4 chưa có ai nộp nên ra 0/165 mã
    return quy((t.replace(day=1) - datetime.timedelta(1)).replace(day=1)) if t.month in (1, 4, 7, 10) else quy(t)
def lay(s, y, q):
    u = f"https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={s}&type=1&year={y}&quarter={q}&count=8"
    for _ in range(2):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))
            return {str(r["ID"]): {v["Period"]: v["Value"] for v in r["Values"] if v["Value"] is not None} for r in d if str(r["ID"]) in ("1010104", "4", "4010101")}
        except Exception as e: x = e
    print(s, "không lấy được:", type(x).__name__); return {}
def do(y, q):
    with ThreadPoolExecutor(6) as e: D = dict(zip(S, e.map(lambda s: lay(s, y, q), S)))
    try: J = json.load(open(F))
    except FileNotFoundError: J = {}
    for k in range(3, -1, -1):
        n = y * 4 + q - 1 - k; p, o, r = (f"Q{m % 4 + 1} {m // 4}" for m in (n, n - 4, n - 1))
        ok = [s for s in S if all(D[s].get(i, {}).get(x) for i in ("1010104", "4", "4010101") for x in (p, o))]
        if not ok or len(ok) < len((J.get(f"{n // 4}Q{n % 4 + 1}") or {}).get("ct") or {}): continue   # nguồn lỗi thì không đè số cũ đầy đủ hơn
        c = lambda i, x: sum(D[s][i][x] for s in ok); g = lambda s, i, a, b: round((D[s][i][a] / D[s][i][b] - 1) * 100, 1) if D[s][i].get(b) else None
        J[f"{n // 4}Q{n % 4 + 1}"] = {"n": len(ok), "vay": round(c("1010104", p) / 1e9), "nam": round((c("1010104", p) / c("1010104", o) - 1) * 100, 1), "lan": round(c("1010104", p) / c("4", p), 2), "von": round((c("4010101", p) / c("4010101", o) - 1) * 100, 1),
            "ct": {s: [round(D[s]["1010104"][p] / 1e9), g(s, "1010104", p, o), g(s, "1010104", p, r), round(D[s]["1010104"][p] / D[s]["4"][p], 2)] for s in ok}}   # tỷ, % so cùng kỳ, % so quý trước, lần vốn chủ
    J = dict(sorted(J.items())); s = json.dumps(J, ensure_ascii=False, separators=(",", ":")).replace('},"20', '},\n"20')
    open(F, "w").write(s + "\n"); return J
def cau(k, x):
    if x["n"] < 12: return f"{k} mới có {x['n']}/16 công ty, chưa dùng tổng"
    return f"{k} {vn(x['vay'] / 1000)} nghìn tỷ, so cùng kỳ {vn(x['nam'])}%, bằng {vn(x['lan'], 2)} lần vốn chủ ({x['n']}/16 công ty)" + (" → NÓNG, đọc lại thị trường" if x["nam"] >= 50 else "")
def dong(t=None):
    t = t or datetime.date.today(); y, q = quy(t); k = f"{y}Q{q}"
    try: J = json.load(open(F))
    except FileNotFoundError: J = {}
    ngay = (t - datetime.date(y + (q == 4), (q * 3) % 12 + 1, 1)).days   # ngày kể từ đầu quý mới
    if ngay >= 17 and (J.get(k) or {}).get("n", 0) < 16 and ngay <= 45: J = do(y, q)
    k2 = k if k in J else max(J)
    return "Dư nợ vay mua cổ phiếu: " + cau(k2, J[k2]) + (f" · {k} chưa có báo cáo" if k2 != k and ngay >= 17 else "")
if __name__ == "__main__":
    y, q = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else quy(datetime.date.today())
    J = do(y, q)
    for k in list(J)[-4:]: print(cau(k, J[k]))
    k = max(J); print(f"\nTừng công ty {k}: tỷ đồng · so cùng kỳ · so quý trước · lần vốn chủ")
    for s, (a, b, c, d) in sorted(J[k]["ct"].items(), key=lambda x: -x[1][0]): print(f"{s:4}{vn(a, 0):>8}  {vn(b, 0) if b is not None else '-':>5}%  {vn(c, 0) if c is not None else '-':>4}%  {vn(d, 2)}" + ("  sát trần 2 lần" if d >= 1.7 else "") + ("  vọt trong quý" if (c or 0) >= 25 else ""))
