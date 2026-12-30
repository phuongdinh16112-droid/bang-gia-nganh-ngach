# Tiền nhàn rỗi · Mua lúc thị trường sập (thêm 26/12/2026). Chạy sau giờ đóng cửa, mỗi phiên 1 lần -> data/crash.json
# Chỉ số: trung bình đều lãi/lỗ ngày của các mã GTGD TB 20 phiên ≥ 2 tỷ (cắt ±15%). Rơi ≥12% trong 10 phiên → chờ phiên bật ≥ +1,5%
# → chờ thêm 1 phiên (từ 26/12/2026): 10 mã đã chọn trung bình đóng cửa không thấp hơn mở cửa (phiên xanh) thì mở cửa phiên kế mua, phiên đỏ thì bỏ đợt đó (kiểm định: 2022+ tốt hơn, sụt nông hơn)
# → chọn 10 mã rơi mạnh nhất 20 phiên, từ 27/12/2026 chỉ MUA 5 mã rơi mạnh nhất còn lại sau phiên chờ (kiểm định: 28,6 -> 28,9%/năm, sụt không sâu hơn; GTGD ≥ 5 tỷ, không có nguy cơ huỷ niêm yết), tổng 20% tiền rảnh, bán ATC sau 15 phiên. Hai lần mua cách nhau ≥ 20 phiên.
# Từ 27/12/2026: phiên chờ mà mã nào vẫn giảm từ 3% thì bỏ mã đó, tiền chia cho mã còn lại (kiểm định: 27,9 -> 28,3%/năm; 2016–26 chỉ loại 3 mã DAH, PDR, NVL)
# Mua cả mã mở cửa ở giá sàn, chỉ bỏ mã trần trắng (đúng như kiểm định). Kiểm định 2016–2026: 11 đợt, 8 đợt lãi; từ 2022 phần lãi thêm gần như nhờ đợt 11/2022, nên không tăng tỷ trọng.
# Từ 30/12/2026: khớp ở mức giữa 20 phiên cũng phải ≥ 2 tỷ (DCL khớp thường 0,8 tỷ, một phiên xả kéo trung bình lên 16 tỷ; kiểm định 11 đợt, 109 mã: không mã cũ nào bị bỏ)
import json, sys, os, re, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
from statistics import median
from groups import UA
from chot import chot, fa
OUT = "data/crash.json"; W, X, B, N, HOLD, LQ, TOT, GAP, FALL, KEEP = 10, -0.12, 0.015, 10, 15, 5, 0.3, 20, -0.03, 5; LQM = 2
now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7); D = datetime.date
HOL = set(re.findall(r"'(20\d\d-\d\d-\d\d)'", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alert.py")).read().split("D = datetime.date")[0]))
is_s = lambda d: d.weekday() < 5 and d.isoformat() not in HOL
def add(a, k):
    d = D.fromisoformat(a); n = 0
    while n < k: d += datetime.timedelta(days=1); n += is_s(d)
    return d.isoformat()
last = now.date() if now.hour * 100 + now.minute >= 1520 else now.date() - datetime.timedelta(days=1)   # phiên đã đóng cửa gần nhất
while not is_s(last): last -= datetime.timedelta(days=1)
last = os.environ.get("ASOF") or last.isoformat()   # ASOF: thử lại ngày cũ
try: P = json.load(open(OUT))
except Exception: P = {}
if P.get("day") == last and not os.environ.get("ASOF"): print("đã tính", last); sys.exit()
if not os.environ.get("ASOF") and not chot(last, fa(last)): sys.exit(1)
def get(u):
    for _ in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read())
        except Exception: pass
st = (D.fromisoformat(last) - datetime.timedelta(days=240)).isoformat()
def hist(s):
    q = get(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={st}&endDate={last}")
    return s, None if q is None else {r["Date"][:10]: (r["Close"], r["Close"] * (r.get("Volume") or 0) / 1e9, r.get("Open") or 0) for r in q if r.get("Close")}
full = not P.get("uni") or (D.fromisoformat(last) - D.fromisoformat(P.get("ud", "2000-01-01"))).days >= 5   # quét cả thị trường mỗi 5 ngày, ngày thường chỉ mã có thanh khoản
U = P["uni"] if not full else set(json.load(open("data/qend_uni.json"))) | {x["stock_code"] for x in get("https://bgapidatafeed.vps.com.vn/getlistallstock") or [] if x.get("type") == "S" and re.fullmatch(r"[A-Z0-9]{3}", x.get("stock_code") or "")}
with ThreadPoolExecutor(12) as ex: R = dict(ex.map(hist, sorted(U)))
miss = sum(v is None for v in R.values()); H = {s: h for s, h in R.items() if h}
cnt = {}
for h in H.values():
    for d in h: cnt[d] = cnt.get(d, 0) + 1
days = sorted(d for d, n in cnt.items() if n >= max(40, 0.15 * len(H)))
if miss > 0.05 * len(R) or not days or days[-1] != last or len(days) < 110: print("chưa đủ dữ liệu phiên", last, "thiếu", miss, days[-1:]); sys.exit(1)
C, L, V = {}, {}, {}
for s, h in H.items():
    c, p = [], None
    for d in days: p = h[d][0] if d in h else p; c.append(p)
    v = [h.get(d, (0, 0, 0))[1] for d in days]; C[s] = c; L[s] = [sum(v[max(0, i - 19):i + 1]) / 20 for i in range(len(days))]; V[s] = v
n = len(days); MI = [1.0] * n
for i in range(61, n):
    r = [max(-.15, min(.15, C[s][i] / C[s][i - 1] - 1)) for s in C if L[s][i] >= 2 and C[s][i - 60]]
    MI[i] = MI[i - 1] * (1 + (sum(r) / len(r) if len(r) > 20 else 0))
arm, nx, ev = False, 0, []
for i in range(61 + W, n):
    r = MI[i] / MI[i - W] - 1
    if r <= X: arm = True
    if arm and i >= nx and MI[i] / MI[i - 1] - 1 >= B: ev.append(i); nx = i + GAP; arm = False
    elif r > -.02: arm = False
o = {"at": now.strftime("%Y-%m-%dT%H:%M:%S"), "day": last, "r": round((MI[-1] / MI[-1 - W] - 1) * 100, 1), "r1": round((MI[-1] / MI[-2] - 1) * 100, 1), "arm": arm, "tot": TOT, "keep": KEEP,
     "ud": last if full else P["ud"], "uni": sorted(s for s in L if max(L[s][-5:]) >= 0.7) if full else P["uni"]}
def choose(i):   # 10 mã rơi mạnh nhất 20 phiên tính tới phiên bật i
    from risk import risk
    k = sorted((s for s in C if L[s][i] >= LQ and median(V[s][i - 19:i + 1]) >= LQM and C[s][i - 20]), key=lambda s: C[s][i] / C[s][i - 20]); RK = {} if os.environ.get("ASOF") else risk(k[:30]); k = [s for s in k if s not in RK][:N]
    F = {q.get("sym"): {"10": "HOSE", "02": "HNX", "03": "UPCOM"}.get(q.get("mc")) for q in get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(k)) or []}
    print("nguy cơ huỷ niêm yết, bỏ:", RK)
    return [{"s": s, "p": round(C[s][i]), "f": round((C[s][i] / C[s][i - 20] - 1) * 100), "liq": round(L[s][i], 2), "sx": F.get(s)} for s in k]
if P.get("done"): o["done"] = P["done"]   # phiên bật đã xét xong
if P.get("picks") and P.get("sell", "") >= add(last, 1): o.update({k: P[k] for k in ("sig", "buy", "sell", "picks")})   # đang chờ mua hoặc đang cầm: giữ nguyên
elif P.get("picks") and P.get("chk", "") > last: o.update({k: P[k] for k in ("sig", "chk", "picks")})   # chưa hết phiên chờ
elif (P.get("picks") and P.get("chk") == last) or (ev and ev[-1] == n - 2 and P.get("done") != days[-2]):   # hết phiên chờ: xanh thì mua mở cửa phiên sau, đỏ thì bỏ
    if not (P.get("picks") and P.get("chk") == last): P = {**P, "sig": days[-2], "picks": choose(n - 2)}; print("hôm trước máy lỡ, tính bù phiên bật", days[-2])
    o["done"] = P["sig"]
    g = [H[x["s"]][last][0] / H[x["s"]][last][2] - 1 for x in P["picks"] if last in (H.get(x["s"]) or {}) and H[x["s"]][last][2]]
    print("phiên chờ", last, round(sum(g) / max(1, len(g)) * 100, 2), "%", len(g), "mã")
    fall = [x["s"] for x in P["picks"] if x["s"] in C and C[x["s"]][-1] / C[x["s"]][-2] - 1 <= FALL]; print("vẫn giảm từ 3%, bỏ:", fall)
    P["picks"] = [x for x in P["picks"] if x["s"] not in fall][:KEEP]   # 10 mã để xét phiên xanh, chỉ mua 5 mã rơi mạnh nhất
    if g and sum(g) >= 0 and P["picks"]:
        o["sig"], o["buy"], o["picks"] = P["sig"], add(last, 1), [{**x, "p": round(C[x["s"]][-1])} if x["s"] in C else x for x in P["picks"]]; o["sell"] = add(o["buy"], HOLD)
elif ev and ev[-1] == n - 1:
    o["sig"], o["chk"], o["picks"] = last, add(last, 1), choose(n - 1)
if os.environ.get("ASOF"): print("sự kiện", [days[i] for i in ev])
json.dump(o, open(OUT if not os.environ.get("ASOF") else os.environ["OUTT"], "w"), ensure_ascii=False, separators=(",", ":")); print(len(H), "mã", {k: v for k, v in o.items() if k != "uni"}, "mã có thanh khoản:", len(o["uni"]))
# ---------- bề rộng và nhóm ngành cho scripts/wave.py: mã GTGD TB 20 phiên ≥ 2 tỷ ----------
if not os.environ.get("ASOF"):
    from wave import S as SEC
    med = lambda v: (lambda a, k: a[k // 2] if k % 2 else (a[k // 2 - 1] + a[k // 2]) / 2)(sorted(v), len(v))
    BR, R20 = {}, {}
    for i in range(max(60, n - (15 if os.path.exists("data/wave.json") else 90)), n):
        v = [C[s][i] > sum(C[s][i - 49:i + 1]) / 50 for s in C if L[s][i] >= 2 and C[s][i - 49]]
        if len(v) > 50: BR[days[i]] = round(sum(v) / len(v) * 100, 1)
        r = {}
        for k, X_ in SEC.items():
            v = sorted(((C[s][i] / C[s][i - 20] - 1) * 100, s) for s in X_ if s in C and C[s][i - 20] and L[s][i - 20] >= 2)[::-1]
            if len(v) >= 2: r[k] = [round(med([x[0] for x in v]), 2), [[s, round(x)] for x, s in v[:3]]]
        R20[days[i]] = r
    json.dump({"day": last, "b": BR, "s": R20}, open("data/wave_in.json", "w"), ensure_ascii=False, separators=(",", ":")); print("bề rộng", BR.get(last), "nhóm", len(R20.get(last) or {}))
