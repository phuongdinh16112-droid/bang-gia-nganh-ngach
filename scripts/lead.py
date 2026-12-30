# Tiền nhàn rỗi · Mã dẫn chỉ số (thêm 26/12/2026). Chạy sau giờ đóng cửa, mỗi phiên 1 lần -> data/lead.json
# 10 mã vốn hoá lớn nhất (không tính ngân hàng, chứng khoán): mã trên trung bình 50 phiên và hơn VN-Index từ 20 điểm % trong 120 phiên, lấy mã mạnh nhất, GTGD ≥ 20 tỷ
# → phiên sau mua ATC 5% vốn (mở cửa tăng từ 6% hoặc đóng cửa trần thì bỏ). Chỉ cầm 1 mã, không lướt. Đóng cửa dưới trung bình 50 phiên → phiên sau bán ATC.
# Cắt lỗ 15% theo giá đóng cửa (từ 27/12/2026): phiên sau bán ATC, chỉ mua mã dẫn mới sau khi mã vừa cắt đã thủng trung bình 50 phiên (đúng như kiểm định).
# Chỉ mua khi VN-Index đóng cửa trên trung bình 50 phiên (từ 30/12/2026): cả tài khoản 32,8 → 33,1%/năm, từ 2022 35,0 → 35,9%, sụt −18,3 → −17,9%, bớt 31 lệnh.
# Kiểm định thật 2016–2026 (vốn 1 tỷ, cả tài khoản, mua phiên sau tín hiệu): 26,3 → 27,9%/năm, từ 2022 22,9 → 25,5%, sụt −12,8 → −13,1%. Gần hết phần thêm là nhờ VIC năm 2025: không tăng tỷ trọng.
import json, sys, os, re, datetime, urllib.request, concurrent.futures as cf
from concurrent.futures import ThreadPoolExecutor
from groups import UA
from chot import chot
OUT = os.environ.get("OUTT") or "data/lead.json"; TOP, LB, XS, MA, LQ, W, GAP, CUT = 10, 120, 0.2, 50, 20, 0.05, 0.06, 0.15
UNI = "VIC VHM VGI VPL GAS HPG MCH ACV GVR VNM BSR MSN FPT VRE MSR HVN SAB BCM PLX MWG VJC VEA DGC PNJ POW NVL KBC MVN GEE GEX REE BVH VEF FOX KDH".split()
now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7); D = datetime.date
HOL = set(re.findall(r"'(20\d\d-\d\d-\d\d)'", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alert.py")).read().split("D = datetime.date")[0]))
is_s = lambda d: d.weekday() < 5 and d.isoformat() not in HOL
def nxt(a):
    d = D.fromisoformat(a) + datetime.timedelta(days=1)
    while not is_s(d): d += datetime.timedelta(days=1)
    return d.isoformat()
last = now.date() if now.hour * 100 + now.minute >= 1520 else now.date() - datetime.timedelta(days=1)   # phiên đã đóng cửa gần nhất
while not is_s(last): last -= datetime.timedelta(days=1)
ASOF = os.environ.get("ASOF"); last = ASOF or last.isoformat()   # ASOF: thử lại ngày cũ
def load(f, d):
    try: return json.load(open(f))
    except Exception: return d
P = load(OUT, {})
if P.get("day") == last: print("đã tính", last); sys.exit()
def get(u):
    for _ in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read())
        except Exception: pass
sh, shd = P.get("sh") or {}, P.get("shd") or "2000-01-01"   # số cổ phiếu lưu hành: lấy lại mỗi 30 ngày; mã nào nguồn chậm thì giữ số cũ, lượt sau lấy tiếp
old_ = (D.fromisoformat(last) - D.fromisoformat(shd)).days >= 30; sh = {**{s: v for s, v in (load("data/caps.json", {}).get("n") or {}).items() if s in UNI}, **sh}
todo = UNI if old_ else [s for s in UNI if s not in sh] if len(sh) < 30 else []
if todo:
    ex = ThreadPoolExecutor(12); fx = {s: ex.submit(get, f"https://www.fireant.vn/api/Data/Finance/LastestFinancialInfo?symbol={s}") for s in todo}; cf.wait(fx.values(), timeout=150)
    z = {s: r.result().get("SharesOutstanding") for s, r in fx.items() if r.done() and r.result()}; sh.update({s: v for s, v in z.items() if v}); ex.shutdown(wait=False, cancel_futures=True)
    if len(z) >= 0.8 * len(todo): shd = last
    json.dump({**P, "sh": sh, "shd": shd}, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
if len(sh) < 25 or not {"VIC", "VHM", "VGI", "GAS", "HPG", "ACV"} <= set(sh): print("thiếu số cổ phiếu lưu hành", len(sh)); sys.stdout.flush(); os._exit(1)
def hist(s):   # {ngày: (đóng điều chỉnh, tham chiếu, mở, cao, đóng, GTGD tỷ)}
    o, a, b = {}, D.fromisoformat(last) - datetime.timedelta(days=200), D.fromisoformat(last)
    for pg in range(1, 10):
        q = ((get(f"https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol={s}&StartDate={a:%m/%d/%Y}&EndDate={b:%m/%d/%Y}&PageIndex={pg}&PageSize=20") or {}).get("Data") or {}).get("Data")
        if q is None: return s, None
        for r in q:
            f = lambda k: float(r.get(k) or 0); c = f("GiaDongCua")
            if c: o[datetime.datetime.strptime(r["Ngay"], "%d/%m/%Y").date().isoformat()] = (f("GiaDieuChinh") or c, f("GiaThamChieu"), f("GiaMoCua"), f("GiaCaoNhat"), c, f("GiaTriKhopLenh"))   # GTGD = 0: phiên ngừng giao dịch
        if len(q) < 20: break
    return s, o
pos = P.get("pos")
if ASOF: px = {s: 1 for s in sh}; big = list(sh)
else:
    px = {q["sym"]: float(q.get("lastPrice") or q.get("r") or 0) for q in get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(sh)) or []}
    if sum(v > 0 for v in px.values()) < 25: print("bảng giá thiếu", len(px)); sys.exit(1)
    big = sorted(sh, key=lambda s: -sh[s] * px.get(s, 0))[:TOP]
ban = P.get("ban")   # mã vừa cắt lỗ: {"s": mã, "to": từ phiên này mới tìm mã dẫn mới}
need = sorted(set(big) | ({pos["s"]} if pos else set()) | ({ban["s"]} if ban else set())) + ["VNINDEX"]
with ThreadPoolExecutor(6) as ex: H = dict(ex.map(hist, need))
V = H["VNINDEX"] or {}; ds = sorted(V)
if not ds or ds[-1] != last or len(ds) <= LB or any(not H[s] for s in need): print("chưa đủ dữ liệu phiên", last, len(ds), [s for s in need if not H[s]]); sys.exit(1)
if not ASOF and not chot(last, V[last][4]): sys.exit(1)
if ASOF: big = sorted((s for s in sh if last in H[s]), key=lambda s: -sh[s] * H[s][last][4])[:TOP]
def line(s):   # giá điều chỉnh theo lịch VN-Index, phiên không khớp giữ giá cũ; mã mới lên sàn: chưa đủ 120 phiên thì None
    h, c, p = H[s], [], None
    for d in ds: p = h[d][0] if d in h else p; c.append(p)
    return c
vc = [V[d][4] for d in ds]
def st(s):
    c = line(s); m = sum(c[-MA:]) / MA if c[-MA] else None
    return {"c": c[-1], "m": m, "up": bool(m and c[-1] > m), "xs": (c[-1] / c[-1 - LB] - vc[-1] / vc[-1 - LB]) if c[-1 - LB] else None, "lq": sum(H[s].get(d, (0,) * 6)[5] for d in ds[-20:]) / 20}
def loss(s, d0):   # lãi/lỗ từ giá đóng cửa ngày mua; lấy số nhẹ hơn của giá điều chỉnh và cách nối từng phiên, phòng ngày chia thưởng nguồn chưa kịp điều chỉnh
    h, r, p = H[s], 1.0, None
    for d in sorted(x for x in h if d0 <= x <= last and h[x][5]):
        if p: r *= h[d][4] / (h[d][1] if h[d][1] and abs(h[d][1] / p - 1) > 0.03 else p)
        p = h[d][4]
    return max(r, h[last][0] / h[d0][0] if last in h and d0 in h else r) - 1
SENT = load("data/sent.json", {}); note = ""
if pos and pos.get("sell", "9") <= last and not (H[pos["s"]].get(pos["sell"]) or (0,) * 6)[5]: pos["sell"] = nxt(last); note = "ngày bán không giao dịch: dời"
elif pos and pos.get("sell", "9") <= last: note = f"đã bán {pos['s']}"; ban = {"s": pos["s"]} if pos.get("cut") else ban; pos = None
elif pos and pos["buy"] <= last and not pos.get("ok"):   # ngày mua đã qua: máy có báo và mua được không
    r = H[pos["s"]].get(pos["buy"]); lim = max((g for g in (.07, .10, .15) if r and r[1] and r[3] <= r[1] * (1 + g) * 1.001), default=0, key=lambda g: -g)
    if not ASOF and f"DD:{pos['s']}:{pos['buy']}" not in SENT: note = f"chưa báo mua {pos['s']}: bỏ"; pos = None
    elif not r or not r[5] or (r[1] and r[2] / r[1] - 1 >= GAP) or (r[4] >= r[3] and r[1] and r[4] / r[1] - 1 >= lim - .006): note = f"{pos['s']} mở cao hoặc trần: bỏ"; pos = None
    else: pos.update(ok=1, p=round(r[4] * 1000), a=r[0])
if pos and pos.get("ok") and pos["buy"] < last and not pos.get("sell"):
    z = st(pos["s"])
    if z["m"] and z["c"] < z["m"]: pos["sell"] = nxt(last)
    elif loss(pos["s"], pos["buy"]) <= -CUT: pos["sell"] = nxt(last); pos["cut"] = round(loss(pos["s"], pos["buy"]) * 100, 1); note = f"cắt lỗ {pos['s']} {pos['cut']}%"
if ban and ban.get("to", "9") <= last: ban = None
elif ban and not ban.get("to"):
    z = st(ban["s"])
    if z["m"] and z["c"] < z["m"]: ban["to"] = nxt(last)
T = [(s, st(s)) for s in big]; OKS = [(z["xs"], s) for s, z in T if z["xs"] is not None and z["xs"] >= XS and z["up"] and z["lq"] >= LQ]
try:   # nguy cơ huỷ niêm yết thì bỏ, như mọi kiểu lệnh khác (chủ trang dặn 26/12/2026, chỗ này bị sót tới 30/12). 46 lệnh kiểm định: 31 lệnh có đủ tin cũ để soát, không lệnh nào đổi
    from risk import risk; RK = risk([s for _, s in OKS]); OKS = [x for x in OKS if x[1] not in RK]; print("nguy cơ huỷ niêm yết, bỏ:", RK)
except Exception as e: print("lọc nguy cơ huỷ lỗi", e)
KHOE = vc[-1] >= sum(vc[-MA:]) / MA   # VN-Index dưới trung bình 50 phiên thì không tìm mã mới (chủ trang duyệt 30/12/2026); mã đang giữ vẫn bán theo luật cũ
if not pos and OKS and not ban and KHOE:
    s = max(OKS)[1]; pos = {"s": s, "sig": last, "buy": nxt(last), "xs": round(max(OKS)[0] * 100), "p": round(H[s][last][4] * 1000)}
if pos: z = st(pos["s"]); h_ = H[pos["s"]].get(last); pos["ma"] = round(z["m"] / z["c"] * h_[4] * 1000) if z["m"] and h_ else pos.get("ma")
o = {"at": now.strftime("%Y-%m-%dT%H:%M:%S"), "day": last, "w": W, "khoe": int(KHOE), "pos": pos, "ban": ban, "top": [[s, round((z["xs"] or 0) * 100), int(z["up"])] for s, z in T], "sh": sh, "shd": shd}
json.dump(o, open(OUT, "w"), ensure_ascii=False, separators=(",", ":")); print(last, "mã dẫn:", pos, note, "| đạt:", sorted(((round(x * 100), s) for x, s in OKS), reverse=True), "| top:", o["top"])
sys.stdout.flush(); os._exit(0)   # không đợi luồng tải chậm còn sót
