# Người mua cổ phiếu đang vay nhiều tới đâu: cộng dư nợ cho vay của 16 công ty chứng khoán niêm yết, so cùng kỳ. Chỉ để đọc thị trường, KHÔNG phải luật mua bán.
# Đo 30/12/2026 (39 quý): dư nợ tăng từ 50% thì 120 phiên sau VN-Index +3,0% (các quý khác +11,9%) ở 2016–21 và −4,4% (+8,2%) từ 2022; gom lại chỉ khoảng bốn đợt nên chưa kết luận.
# Chạy mỗi quý sau hạn báo cáo: python3 scripts/vay.py [năm quý]
import json, sys, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
S = "SSI VND HCM VCI VIX SHS MBS FTS BSI CTS AGR BVS VDS TVS ORS APS".split()
def lay(s, y, q):
    u = f"https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={s}&type=1&year={y}&quarter={q}&count=8"
    for _ in range(2):
        try: d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20)); break
        except Exception as e: d = e
    if isinstance(d, Exception): print(s, "không lấy được:", d); return {}
    return {str(r["ID"]): {v["Period"]: v["Value"] for v in r["Values"] if v["Value"] is not None} for r in d if str(r["ID"]) in ("1010104", "4", "4010101")}
if __name__ == "__main__":
    t = datetime.date.today() - datetime.timedelta(days=35)   # báo cáo quý ra trong khoảng 30 ngày
    y, q = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else ((t.year, (t.month - 1) // 3) if t.month > 3 else (t.year - 1, 4))
    with ThreadPoolExecutor(6) as e: D = dict(zip(S, e.map(lambda s: lay(s, y, q), S)))
    for k in range(3, -1, -1):
        n = y * 4 + q - 1 - k; p, o = f"Q{n % 4 + 1} {n // 4}", f"Q{n % 4 + 1} {n // 4 - 1}"
        ok = [s for s in S if all(D[s].get(i, {}).get(x) for i in ("1010104", "4", "4010101") for x in (p, o))]
        if len(ok) < 12: print(p, f"mới có {len(ok)}/16 công ty, chưa dùng"); continue
        c = lambda i, x: sum(D[s][i][x] for s in ok); tg = (c("1010104", p) / c("1010104", o) - 1) * 100
        print(f"{p}: {len(ok)} công ty, cho vay {c('1010104', p) / 1e12:.1f} nghìn tỷ, so cùng kỳ {tg:+.0f}%, bằng {c('1010104', p) / c('4', p):.2f} lần vốn, vốn góp {(c('4010101', p) / c('4010101', o) - 1) * 100:+.0f}%" + (" → NÓNG, đọc lại thị trường" if tg >= 50 else ""))
