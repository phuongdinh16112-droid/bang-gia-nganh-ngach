# PP1 · tiền nhàn rỗi · Cuối quý: mã có thói quen tăng mạnh những phiên cuối quý (làm đẹp sổ sách)
# Luật (backtest 2016–2026, chỉ dùng số liệu các quý trước): xét 6 quý gần nhất, mã có ≥3 quý tăng ≥8% trong 8 phiên cuối quý
# và trung bình ≥10%, GTGD TB 20 phiên ≥0,3 tỷ → tối đa 5 mã (TB cao nhất), mua ATC 8 phiên trước phiên cuối quý, bán ATC phiên cuối quý.
# Dùng tiền nhàn rỗi sau lãi đột biến, trước hàng hóa. Trần trắng phiên mua thì bỏ mã đó.
import json, sys, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
from groups import UA
OUT = sys.argv[1] if len(sys.argv) > 1 else "data/qend.json"
K, Q, M, X, A, N, LQ = 8, 6, 3, 0.08, 0.10, 5, 0.3
now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7); today = now.date()
HOL = {"2026-01-01", "2026-02-16", "2026-02-17", "2026-02-18", "2026-02-19", "2026-02-20", "2026-04-27", "2026-04-30", "2026-05-01", "2026-09-01", "2026-09-02",
       "2027-01-01", "2027-02-04", "2027-02-05", "2027-02-08", "2027-02-09", "2027-02-10", "2027-04-16", "2027-04-30", "2027-05-03", "2027-09-02", "2027-09-03"}
sess = lambda d: d.weekday() < 5 and d.isoformat() not in HOL
def qend(d):   # phiên cuối quý chứa ngày d
    m = (d.month - 1) // 3 * 3 + 3; e = datetime.date(d.year + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1)
    while not sess(e): e -= datetime.timedelta(days=1)
    return e
qe = qend(today)
if qe < today: qe = qend(qe + datetime.timedelta(days=5))
buy, k = qe, 0
while k < K:
    buy -= datetime.timedelta(days=1); k += sess(buy)
out = {"at": now.strftime("%Y-%m-%dT%H:%M:%S"), "qe": qe.isoformat(), "buy": buy.isoformat(), "picks": [],
       "rule": f"{Q} quý trước: ≥{M} quý tăng ≥{X*100:.0f}% trong {K} phiên cuối quý, TB ≥{A*100:.0f}%, GTGD ≥{LQ} tỷ, tối đa {N} mã"}
if (buy - today).days > 12:   # chưa tới gần kỳ: không tải dữ liệu
    json.dump(out, open(OUT, "w"), ensure_ascii=False, separators=(",", ":")); print("chưa tới kỳ", out["buy"]); sys.exit()
st = (today - datetime.timedelta(days=760)).isoformat()
def hist(s):
    u = f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={st}&endDate={today.isoformat()}"
    for _ in range(3):
        try:
            q = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read())
            return s, {r["Date"][:10]: (r["Close"], r["Close"] * (r.get("Volume") or 0), r.get("High") or r["Close"], r.get("Low") or r["Close"]) for r in q if r.get("Close")}
        except Exception: pass
    return s, {}
U = json.load(open("data/qend_uni.json"))
with ThreadPoolExecutor(8) as ex: H = dict(ex.map(hist, U))
days = sorted({d for h in H.values() for d in h if d < today.isoformat() or (d == today.isoformat() and now.hour >= 15)})
if len(days) < 300: print("thiếu dữ liệu", len(days)); sys.exit(1)
QD = [i for i in range(len(days) - 1) if days[i][5:7] in ("03", "06", "09", "12") and days[i + 1][5:7] != days[i][5:7]][-Q:]
ref = [d for d in days if d < buy.isoformat()][-20:]   # thanh khoản: 20 phiên trước phiên mua
picks = []
for s, h in H.items():
    w = [h[days[q]][0] / h[days[q - K]][0] - 1 for q in QD if days[q] in h and days[q - K] in h]
    if len(w) < Q: continue
    lq = sum(h.get(d, (0, 0))[1] for d in ref) / 20 / 1e9
    if lq < LQ or sum(x >= X for x in w) < M or sum(w) / Q < A: continue
    b = h.get(buy.isoformat()); p = round(b[0]) if b else None
    pv = h.get(days[days.index(buy.isoformat()) - 1]) if b and buy.isoformat() in days else None
    if b and pv and b[2] == b[3] and b[0] > pv[0]: continue   # trần trắng phiên mua: không mua được
    picks.append({"s": s, "avg": round(sum(w) / Q * 100, 1), "h": [round(x * 100) for x in w], "liq": round(lq, 2), "p": p})
out["picks"] = sorted(picks, key=lambda x: -x["avg"])[:N]
json.dump(out, open(OUT, "w"), ensure_ascii=False, separators=(",", ":")); print(out)
