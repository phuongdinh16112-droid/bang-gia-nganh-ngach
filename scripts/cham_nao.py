# Chấm cách chọn mã của Não: mã đáng canh (t) và mã đã đọc báo cáo mà KHÔNG chọn (doc) trong data/nao.json, từ giá ngày kết luận, so VN-Index sau 20 và 60 phiên.
# Chỉ giữ mã được chọn thì không bao giờ biết chọn có hơn không chọn. Chạy: python3 scripts/cham_nao.py (đủ 30 mã mỗi bên mới được kết luận)
import json, os, sys, statistics as S
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from nao import nen, F
L = [(x["k"], x["s"], x["d"], x.get("p")) for x in json.load(open(os.path.join(os.path.dirname(F), "ketluan.json")))["t"]]   # sổ chung từ 30/12/2026, gồm cả mã đọc trước mùa báo cáo
with ThreadPoolExecutor(4) as ex: K = dict(zip({s for _, s, _, _ in L}, ex.map(lambda s: nen(s, min(d for _, a, d, _ in L if a == s)), {s for _, s, _, _ in L})))
import datetime, urllib.request
a = int(datetime.datetime.fromisoformat(min(d for _, _, d, _ in L) + "T00:00:00+07:00").timestamp()) - 20 * 86400
V = json.load(urllib.request.urlopen(urllib.request.Request(f"https://services.entrade.com.vn/chart-api/v2/ohlcs/index?resolution=1D&symbol=VNINDEX&from={a}&to={int(datetime.datetime.now().timestamp())}", headers={"User-Agent": "Mozilla/5.0"}), timeout=20))
V = {datetime.datetime.fromtimestamp(t, datetime.timezone(datetime.timedelta(hours=7))).date().isoformat(): c for t, c in zip(V["t"], V["c"])}; D = sorted(V)
def sau(s, d, n):   # % thay đổi và phần hơn VN-Index sau n phiên kể từ phiên đóng cửa gần nhất tới ngày d; chưa đủ phiên thì None
    i = max(k for k, x in enumerate(D) if x <= d); q = {x[0]: x[4] for x in K[s]}
    if i + n >= len(D): return None
    f = lambda j: next((q[D[k]] for k in range(j, -1, -1) if D[k] in q), None); b, e = f(i), f(i + n)
    return ((e / b - 1) * 100, (e / b - V[D[i + n]] / V[D[i]]) * 100) if b and e else None
for n in (20, 60):
    for g in ("nên", "chờ", "không nên"):
        R = [(s, r) for k, s, d, _ in L if k == g for r in [sau(s, d, n)] if r]
        print(f"{n} phiên · {g}: " + (f"{len(R)} mã, TB {S.mean(r[0] for _, r in R):+.1f}%, hơn VN-Index TB {S.mean(r[1] for _, r in R):+.1f}, trung vị {S.median(r[1] for _, r in R):+.1f}" if R else f"{sum(k == g for k, *_ in L)} mã, chưa đủ phiên"))
