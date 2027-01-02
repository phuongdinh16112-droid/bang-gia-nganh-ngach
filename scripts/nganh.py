# Bước 2 của thứ tự thị trường chung → ngành → mã (chủ trang dặn 30/12/2026): ngành nào lãi tăng ĐỀU nhiều mã, ngành nào chỉ một công ty kéo.
# Đã đo 39 quý: ngành lãi tăng đều chỉ hơn ngành khác 0,5 điểm sau 60 phiên, KHÔNG phải lý do mua. Dùng để hiểu và chọn chỗ đọc sâu.
# python3 scripts/nganh.py [năm quý] → mỗi ngành một dòng, xếp theo tỷ lệ mã có lãi quý tăng so cùng kỳ.
import json, sys, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
from groups import G
import vay
A = {k: list(v) for k, v in G.items() if k != "Danh mục theo dõi"}
A.update({k: v.split() for k, v in {"Ngân hàng": "VCB BID CTG MBB ACB TCB VPB STB SHB HDB TPB VIB", "Chứng khoán": "SSI VND HCM VCI VIX SHS MBS FTS BSI CTS", "Nhà ở": "VHM NVL KDH NLG DXG PDR DIG HDG", "Bán lẻ": "MWG FRT DGW PNJ PET", "Thép": "HPG HSG NKG TVN", "Điện": "POW NT2 REE PC1 GEG VSH HND QTP", "Thực phẩm": "VNM MSN SAB DBC BAF QNS MCH", "Công nghệ": "FPT CMG CTR", "Xây dựng": "CTD HHV VCG LCG C4G FCN HBC CII"}.items()})
def lai(s, y, q):
    u = f"https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={s}&type=2&year={y}&quarter={q}&count=5"
    for _ in range(2):
        try: d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=12)) or []; break
        except Exception: d = []
    i = "13" if s in A["Ngân hàng"] else "11" if s in A["Chứng khoán"] else None
    r = [x for x in d if str(x["ID"]) == i] if i else [x for x in d if x["Name"].startswith("21.")] or [x for x in d if x["Name"].startswith("19.")]
    v = {z["Period"]: z["Value"] for z in r[0]["Values"]} if r else {}; a, b = v.get(f"Q{q} {y}"), v.get(f"Q{q} {y - 1}")
    return None if a is None or b is None else (a, b)
if __name__ == "__main__":
    y, q = map(int, sys.argv[1:3]) if len(sys.argv) > 2 else vay.quy_bc(datetime.date.today()); C = sorted({s for v in A.values() for s in v})
    with ThreadPoolExecutor(8) as e: L = dict(zip(C, e.map(lambda s: lai(s, y, q), C)))
    if sum(1 for x in L.values() if x) < .6 * len(C): raise SystemExit(f"Quý {q}/{y} mới có {sum(1 for x in L.values() if x)}/{len(C)} mã, CHƯA ĐO ĐƯỢC")
    R = []
    for g, v in A.items():
        z = {s: L[s] for s in v if L[s]}
        if not z: continue
        a, b = (sum(x[i] for x in z.values()) for i in (0, 1)); m = max(z, key=lambda s: z[s][0] - z[s][1])
        R.append((sum(x[0] > x[1] for x in z.values()) / len(z), g, len(z), len(v), a, b, m, a - z[m][0], b - z[m][1]))
    print(f"Lãi sau thuế quý {q}/{y} so cùng kỳ · có số {sum(1 for x in L.values() if x)}/{len(C)} mã")
    pt = lambda a, b: "nền lỗ" if b <= 0 else f"{(a / b - 1) * 100:+.0f}%"
    for t, g, n, N, a, b, m, a1, b1 in sorted(R, reverse=True): print(f"{g}: {round(t * n)}/{n} mã tăng" + (f" (thiếu {N - n})" if n < N else "") + f" · cả ngành {pt(a, b)}, bỏ {m} còn {pt(a1, b1)}")
