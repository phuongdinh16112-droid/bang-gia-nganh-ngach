# Tầng 4 của khung: cả thị trường đang đắt hay rẻ so với LÃI TỪ HOẠT ĐỘNG CHÍNH (bốn quý), tính cả khi bỏ VIC, VHM vì hai mã này làm lệch số chung.
# Đã đo 46 quý (so-tay/da-thu.md): rẻ KHÔNG báo được VN-Index sẽ tăng. Chỉ để biết đang trả đắt hay rẻ và đọc mã nào, không phải lý do mua. python3 scripts/giaca.py
import json, os, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
import vay
NH = "VCB BID CTG MBB ACB TCB VPB STB SHB HDB TPB VIB EIB".split(); CK = "SSI VND HCM VCI".split()
S = NH + CK + "VHM VIC VRE HPG FPT MWG VNM MSN SAB GAS PLX BSR POW KDH NVL PNJ VJC HVN REE GVR BCM DGC ACV".split(); vn = vay.vn
def tai(u):
    for _ in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request("https://www.fireant.vn/api/Data/" + u, headers={"User-Agent": "Mozilla/5.0"}), timeout=15)) or []
        except Exception as e: x = e
    print("lỗi nguồn", u[:60], repr(x)[:60]); return []
def chinh(s, D, p):   # (lãi công ty mẹ đã báo, lãi chính sau thuế 20% và sau phần cổ đông thiểu số) của một quý
    g = lambda i: (D.get(i) or {}).get(p) or 0
    if s in CK: v = D.get("11", {}).get(p); return None if v is None else (v, v)
    if s in NH: a, sau, me = g("1") + g("2") + g("3") + g("8") + g("10"), g("13"), g("15") or g("13")
    else: a, sau, me = g("5") - abs(g("9")) - abs(g("10")) - abs(g("701")), g("19"), g("21") or g("19")
    return None if not sau else (me, a * .8 * (me / sau if sau > 0 and 0 < me / sau <= 1 else 1))
def lay(s, y, q):
    h = datetime.date.today(); d = tai(f"Finance/LastestFinancialReports?symbol={s}&type=2&year={y}&quarter={q}&count=8"); D = {str(r["ID"]): {v["Period"]: v["Value"] for v in r["Values"]} for r in d}
    c = [z for z in tai(f"Companies/HistoricalQuotes?symbol={s}&startDate={h - datetime.timedelta(20)}&endDate={h}") if z.get("MarketCap")]
    P = [f"Q{k % 4 + 1} {k // 4}" for k in range(y * 4 + q - 1, y * 4 + q - 9, -1)]; L = [chinh(s, D, p) for p in P]
    if None in L or not c: return None
    z = max(c, key=lambda z: z["Date"]); return [sum(x[i] for x in L[a:a + 4]) / 1e12 for a in (0, 4) for i in (0, 1)] + [z["MarketCap"] / 1e12, z["Date"][:10]]
if __name__ == "__main__":
    y, q = vay.quy_bc(datetime.date.today())
    with ThreadPoolExecutor(10) as e: R = {s: r for s, r in zip(S, e.map(lambda s: lay(s, y, q), S)) if r}
    if len(R) < 36: raise SystemExit(f"Chỉ có {len(R)}/40 mã, CHƯA TÍNH ĐƯỢC (mùa báo cáo thì đợi đủ)")
    try: gv = list(json.load(open(os.path.join(os.path.dirname(vay.F), "pha.json")))["q"].items())[-1]
    except Exception: gv = None
    print(f"Lãi bốn quý tới Q{q}/{y} trên giá ngày {max(r[5] for r in R.values())}, {len(R)}/40 mã lớn" + (f" · giá vốn ngân hàng {gv[0]}: {vn(gv[1]['gv'], 2)}%" if gv else ""))
    for t, b in (("cả nhóm", ()), ("bỏ VIC, VHM", ("VIC", "VHM"))):
        b, c, b0, c0, v = (sum(r[i] for s, r in R.items() if s not in b) for i in range(5))
        print(f"· {t}: lãi báo {vn(100 * b / v, 1)}%, lãi chính {vn(100 * c / v, 1)}% · lãi chính so năm trước {vn(100 * (c / c0 - 1))}% · khoản ngoài {vn(100 * (1 - c / b))}% lãi báo")
    w = sorted(R, key=lambda s: R[s][1] - R[s][0])[:5]; print("· lãi báo hơn lãi chính nhiều nhất (đọc thuyết minh): " + ", ".join(f"{s} {vn(R[s][0] - R[s][1], 1)} nghìn tỷ" for s in w))
