# Chu kỳ đang ở pha nào (chủ trang dặn 30/12/2026): ghép lãi suất, tiền trong dân, tín dụng, kinh tế, giá và dòng tiền trên sàn, dư nợ vay mua cổ phiếu. Mỗi quý một lần, KHÔNG phải luật mua bán.
# Đã đo 51 quý từ 2013: bốn pha này KHÔNG đoán được VN-Index (120 phiên sau, tiền dễ và tiền khó: 7,0 và 7,9% trước 2022; −3,0 và 8,5% từ 2022). Dùng để biết mình đang đứng đâu và soi mã nào trước.
# python3 scripts/pha.py → in và ghi data/pha.json. Số không có nguồn máy (tiền gửi dân cư, GDP, lãi liên ngân hàng) nằm ở mục "tay", kèm ngày và nguồn, phải tự cập nhật.
import json, os, time, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
import vay
S = "VCB BID CTG MBB ACB TCB VPB STB SHB EIB HDB TPB".split(); F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "pha.json"); vn = vay.vn
TEN = {1: "tạo đáy (tiền dễ dần, giá yếu)", 2: "tăng (tiền dễ dần, giá khoẻ)", 3: "cuối sóng (tiền khó dần, giá khoẻ)", 4: "giảm (tiền khó dần, giá yếu)"}
def tai(u):
    for i in range(2):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))
        except Exception as e: x = e
    raise x
def nh(a):
    s, t, y, q = a; d = tai(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={s}&type={t}&year={y}&quarter={q}&count=8")
    return {str(r["ID"]): {v["Period"]: v["Value"] for v in r["Values"] if v["Value"]} for r in d if str(r["ID"]) in ("10701", "303", "302", "306", "102")}
def do(y, q):
    P = lambda k: f"Q{(y * 4 + q - 1 - k) % 4 + 1} {(y * 4 + q - 1 - k) // 4}"
    L = [(s, t, y, q) for s in S for t in (1, 2)]
    with ThreadPoolExecutor(6) as e: D = dict(zip([(s, t) for s, t, *_ in L], e.map(nh, L)))
    g = lambda s, t, i, p: D[s, t].get(i, {}).get(p)
    def gia(k):   # giá vốn: chi phí lãi quý × 4 / trung bình tiền đi vay (tiền gửi khách, liên ngân hàng, giấy tờ có giá)
        p, r = P(k), P(k + 1); ok = [s for s in S if g(s, 2, "102", p) and g(s, 1, "303", p) and g(s, 1, "303", r)]
        no = lambda s, x: sum(g(s, 1, i, x) or 0 for i in ("303", "302", "306"))
        return (len(ok), round(-400 * sum(g(s, 2, "102", p) for s in ok) / sum((no(s, p) + no(s, r)) / 2 for s in ok), 2)) if ok else (0, None)
    n, v0 = gia(0)
    if n < 10: return None, n
    ok = [s for s in S if all(g(s, 1, i, x) for i in ("303", "10701") for x in (P(0), P(4)))]
    G = lambda i: round((sum(g(s, 1, i, P(0)) for s in ok) / sum(g(s, 1, i, P(4)) for s in ok) - 1) * 100, 1)
    return {"n": n, "gv": v0, "gv2": gia(2)[1], "gui": G("303"), "vay": G("10701")}, n
if __name__ == "__main__":
    y, q = vay.quy(datetime.date.today()); x, n = do(y, q)
    if x is None: print(f"Quý {q}/{y} mới có {n}/12 ngân hàng, dùng quý trước"); y, q = (y, q - 1) if q > 1 else (y - 1, 4); x, n = do(y, q)
    if x is None: raise SystemExit(f"Chỉ lấy được {n}/12 ngân hàng, CHƯA ĐO ĐƯỢC")
    d = tai(f"https://services.entrade.com.vn/chart-api/v2/ohlcs/index?resolution=1D&symbol=VNINDEX&from={int(time.time()) - 86400 * 420}&to={int(time.time())}"); c = d["c"]
    m = sum(c[-200:]) / 200; dinh = max(c[-250:]); k = f"{y}Q{q}"; de = x["gv"] < x["gv2"]; p = (1 if c[-1] < m else 2) if de else (3 if c[-1] >= m else 4)
    try: J = json.load(open(F))
    except FileNotFoundError: J = {"tay": {}, "q": {}}
    V = json.load(open(vay.F)).get(k)
    J["q"][k] = {**x, "d": str(datetime.date.fromtimestamp(d["t"][-1])), "vni": c[-1], "ma200": round(m, 1), "cach_dinh": round((c[-1] / dinh - 1) * 100, 1), "margin": V and V["nam"], "pha": p}
    try:
        b = json.load(open(os.path.join(os.path.dirname(F), "macro.json")))["brent"]; J["tay"]["Dầu Brent"] = {"d": b["d"], "s": f"{vn(b['px'], 2)} USD/thùng, 20 phiên {vn(b['c20'], 1)}%", "n": "máy lấy mỗi ngày"}
    except Exception as e: print("lỗi giá dầu", repr(e)[:60])
    json.dump(J, open(F, "w"), ensure_ascii=False, indent=0)
    print(f"PHA {p}: {TEN[p]} · số quý {k}, VN-Index ngày {J['q'][k]['d']}\n1. Lãi suất: giá vốn 12 ngân hàng {vn(x['gv'], 2)}%/năm, hai quý trước {vn(x['gv2'], 2)}% → tiền {'dễ' if de else 'khó'} dần")
    print(f"2. Tiền gửi và cho vay ({n}/12 ngân hàng), so cùng kỳ: gửi +{vn(x['gui'])}%, cho vay +{vn(x['vay'])}%" + (" → thiếu tiền gửi" if x["vay"] - x["gui"] >= 3 else " → gần cân"))
    print(f"3. Giá: VN-Index {vn(c[-1], 0)}, trung bình 200 phiên {vn(m, 0)}, cách đỉnh một năm {vn(J['q'][k]['cach_dinh'])}%\n4. Vay mua cổ phiếu: " + (vay.cau(k, V) if V else f"chưa có {k}, chạy scripts/vay.py"))
    for t, z in J["tay"].items(): print(f"· {t}: {z['s']} (tới {z['d']}, {z['n']})" + (" ← CŨ, tìm số mới" if (datetime.date.today() - datetime.date.fromisoformat(z["d"])).days > 120 else ""))
