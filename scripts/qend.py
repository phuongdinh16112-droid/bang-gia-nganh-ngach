# Tiền nhàn rỗi · Cuối quý: mã hay được kéo giá những phiên cuối quý (kiểu VGR). Thêm lại 26/12/2026 theo yêu cầu, tỷ trọng nhỏ.
# Luật: 2 quý liền trước đều tăng ≥15% trong 8 phiên cuối quý, GTGD TB 20 phiên ≥0,3 tỷ → tối đa 3 mã × 10% vốn (chủ trang chốt 28/12/2026, bắt đầu từ kỳ 31/3/2027),
# mua phiên thứ 8 trước phiên cuối quý, bán hết trong phiên cuối quý (phiên sau hay rơi mạnh). Quét toàn thị trường.
# Kiểm định 2016–2026, quy mô vốn giữ ở 1 tỷ, giá khớp trung bình phiên mua và phiên bán: 31,5 → 32,8%/năm, sụt không đổi; bỏ VGR ra thì 31,9%, nên không tăng quá 10%.
import json, os, sys, re, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
from groups import UA
OUT = sys.argv[1] if len(sys.argv) > 1 else "data/qend.json"
K, Q, X, N, LQ, W = 8, 6, 0.15, 3, 0.3, 0.10
now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7); today = now.date()
HOL = set(re.findall(r"'(20\d\d-\d\d-\d\d)'", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alert.py")).read().split("D = datetime.date")[0]))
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
out = {"at": now.strftime("%Y-%m-%dT%H:%M:%S"), "qe": qe.isoformat(), "buy": buy.isoformat(), "w": W if buy.isoformat() > "2026-12-28" else 0.05, "picks": [], "watch": [],
       "rule": f"2 quý liền trước đều tăng ≥{X*100:.0f}% trong {K} phiên cuối quý, GTGD ≥{LQ} tỷ, tối đa {N} mã × {W*100:.0f}% vốn"}
if (buy - today).days > 12:   # chưa tới gần kỳ thì không tải dữ liệu
    json.dump(out, open(OUT, "w"), ensure_ascii=False, separators=(",", ":")); print("chưa tới kỳ", out["buy"]); sys.exit()
st = (today - datetime.timedelta(days=640)).isoformat()
def get(u):
    for _ in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read())
        except Exception: pass
def hist(s):
    q = get(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={st}&endDate={today.isoformat()}") or []
    return s, {r["Date"][:10]: (r["Close"], r["Close"] * (r.get("Volume") or 0), r.get("High") or r["Close"], r.get("Low") or r["Close"]) for r in q if r.get("Close") and r.get("Volume")}
U = set(json.load(open("data/qend_uni.json"))) | {x["stock_code"] for x in get("https://bgapidatafeed.vps.com.vn/getlistallstock") or [] if x.get("type") == "S" and re.fullmatch(r"[A-Z0-9]{3}", x.get("stock_code") or "")}
with ThreadPoolExecutor(12) as ex: H = {s: h for s, h in ex.map(hist, sorted(U)) if h}
cnt = {}
for h in H.values():
    for d in h: cnt[d] = cnt.get(d, 0) + 1
days = sorted(d for d, n in cnt.items() if n >= 50 and (d < today.isoformat() or (d == today.isoformat() and now.hour >= 15)))
if len(days) < 300 or len(H) < 800: print("thiếu dữ liệu", len(days), len(H)); sys.exit(1)
QD = [i for i in range(len(days) - 1) if days[i][5:7] in ("03", "06", "09", "12") and days[i + 1][5:7] != days[i][5:7] and i >= K][-Q:]
ref = [d for d in days if d < buy.isoformat()][-20:]   # thanh khoản: 20 phiên trước phiên mua
def last(h, i): return next((h[days[j]][0] for j in range(i, max(-1, i - 6), -1) if days[j] in h), None)   # giá đóng cửa gần nhất có giao dịch
picks, watch = [], []
from risk import risk
for s, h in H.items():
    w = [(b / a - 1) if a and b else None for a, b in ((last(h, q - K), last(h, q)) for q in QD)]
    if None in w[-2:] or w[0] is None: continue   # đủ 6 quý giá như kiểm định: mã mới lên sàn không mua (kiểm định 28/12/2026: thêm mã mới lên sàn thì 33,5 → 31,9%/năm, sụt −13,5 → −17,7%)
    lq = sum(h.get(d, (0, 0))[1] for d in ref) / 20 / 1e9
    if lq < LQ: continue
    z = [x or 0 for x in w]; ok = min(z[-2:]) >= X; b = h.get(buy.isoformat()); cu = h[max(h)][0]
    r = {"s": s, "avg": round(sum(z[-2:]) / 2 * 100, 1), "h": [None if x is None else round(x * 100) for x in w], "liq": round(lq, 2), "p": round(b[0]) if b else None}
    i = days.index(buy.isoformat()) if buy.isoformat() in days else 0
    if ok and b and i and b[2] == b[3] and b[0] > (last(h, i - 1) or b[0]): ok = False; r["tran"] = 1   # trần trắng phiên mua: không mua được
    if ok: picks.append(r)
    elif min(z[-2:]) >= 0.08 or (sum(x >= 0.08 for x in z) >= 3 and sum(z) / len(z) >= 0.10): watch.append(r)
RK = risk([x["s"] for x in picks + watch]); print("nguy cơ huỷ niêm yết, bỏ:", RK)
if today <= buy: picks = [x for x in picks if x["s"] not in RK]   # đã mua rồi thì giữ để còn báo ngày bán
watch = [x for x in watch if x["s"] not in RK]
out["picks"] = sorted(picks, key=lambda x: -x["avg"])[:N]; out["watch"] = sorted(watch + sorted(picks, key=lambda x: -x["avg"])[N:], key=lambda x: -x["avg"])[:5]
sy = [x["s"] for x in out["picks"] + out["watch"]]
if sy:
    F = {q.get("sym"): {"10": "HOSE", "02": "HNX", "03": "UPCOM"}.get(q.get("mc")) for q in get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(sy)) or []}
    for x in out["picks"] + out["watch"]: x["sx"] = F.get(x["s"])
json.dump(out, open(OUT, "w"), ensure_ascii=False, separators=(",", ":")); print(len(H), "mã", out)
