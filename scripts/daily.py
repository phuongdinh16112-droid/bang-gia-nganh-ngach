# Giao ban mỗi ngày (từ 26/12/2026): sau giờ đóng cửa ghi sổ lệnh và tự đánh giá phiên vừa xong -> data/daily.json, báo điện thoại 1 lần/phiên.
# Mỗi phiên ghi đúng 1 lần, không sửa lại ngày cũ. Lệnh lấy từ data/live.json (sổ thật, chạy từ 25/12/2026), so với bản chụp hôm trước để biết lệnh nào mới báo, khớp, huỷ, đã bán.
# Mã chạy mạnh: tăng ≥ 4%, khối lượng ≥ 1,5 lần TB 20 phiên, GTGD ≥ 5 tỷ; chấm 6 câu bằng review.py; 5 phiên sau tự chấm lại xem nêu đúng hay sai.
# Chỉ để xem: kiểm định 2016–2026 mua đuổi mã vừa bứt phá thì lỗ từ 2022, nên không thành lệnh.
import json, os, sys, re, ast, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ghnote, review, surf
from groups import UA
OUT = sys.argv[1] if len(sys.argv) > 1 else "data/daily.json"; D = datetime.date; START = "2026-12-25"
HERE = os.path.dirname(os.path.abspath(__file__)); src = lambda f: open(os.path.join(HERE, f)).read()
HOL = set(re.findall(r"'(20\d\d-\d\d-\d\d)'", src("alert.py").split("D = datetime.date")[0]))
now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)
is_s = lambda d: d.weekday() < 5 and d.isoformat() not in HOL
def step(a, k):
    d = D.fromisoformat(a); s = 1 if k > 0 else -1; n = 0
    while n != k:
        d += datetime.timedelta(days=s); n += s * is_s(d)
    return d.isoformat()
def load(f, z):
    try: return json.load(open(f))
    except Exception: return z
last = now.date() if now.hour * 100 + now.minute >= 1520 else now.date() - datetime.timedelta(days=1)
while not is_s(last): last -= datetime.timedelta(days=1)
last = last.isoformat()
P = load(OUT, {}); R = P.get("d") or []; SNAP = P.get("snap") or {}
if last < START or (R and R[-1]["d"] >= last): print("đã giao ban", last); sys.exit()
def get(u):
    for _ in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read())
        except Exception: pass
vn = lambda x, n=1: f"{x:,.{n}f}".replace(",", "_").replace(".", ",").replace("_", ".")
sg = lambda x, n=1: ("+" if x > 0 else "") + vn(x, n).replace("-", "−") + "%"
gia = lambda p: vn(p / 1000, 2).rstrip("0").rstrip(",")
# ---------- giá cả thị trường ----------
st = step(last, -32)   # đủ TB 20 phiên và 20 phiên chấm KPI
def hist(s):   # [(ngày, giá điều chỉnh, khối lượng)]: CafeF trước, FireAnt dự phòng
    o = {}; a, b = D.fromisoformat(st), D.fromisoformat(last)
    for pg in (1, 2, 3):
        q = ((get(f"https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol={s}&StartDate={a:%m/%d/%Y}&EndDate={b:%m/%d/%Y}&PageIndex={pg}&PageSize=20") or {}).get("Data") or {}).get("Data") or []
        for r in q:
            c = float(r.get("GiaDieuChinh") or 0) or float(r.get("GiaDongCua") or 0)
            if c: o[datetime.datetime.strptime(r["Ngay"], "%d/%m/%Y").date().isoformat()] = (float(r["GiaDongCua"]) if s == "VNINDEX" else c * 1000, float(r.get("KhoiLuongKhopLenh") or 0))
        if len(q) < 20: break
    if last in o: return s, sorted((d, *v) for d, v in o.items())
    q = get(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={st}&endDate={last}")
    return s, None if q is None else sorted((r["Date"][:10], r["Close"], r.get("Volume") or 0) for r in q if r.get("Close"))
U = load("data/crash.json", {}).get("uni") or []
if step(last, 1) <= now.date().isoformat() and now.hour * 100 + now.minute >= 900 and is_s(now.date()): print("phiên mới đã mở, bảng giá không còn của phiên", last); sys.exit(1)
TB = {q["sym"]: q for i in range(0, len(U), 150) for q in get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(U[i:i + 150])) or [] if q.get("r") and q.get("lastPrice")}   # bảng giá phiên vừa đóng cửa, một lần cho cả danh sách
f = lambda q, k: float(q.get(k) or 0)
chg = {s: (f(q, "lastPrice") / f(q, "r") - 1) * 100 for s, q in TB.items()}; val = {s: f(q, "lot") * 10 * f(q, "avePrice") / 1e6 for s, q in TB.items()}   # tỷ đồng
PV = {x["s"] for r in R[-6:] for x in r.get("run") or []}
cand = [s for s in chg if chg[s] >= 4 and val[s] >= 5]
with ThreadPoolExecutor(8) as ex: H = dict(ex.map(hist, sorted(PV | set(cand) | {"VNINDEX"})))
VX = H.pop("VNINDEX") or []; H = {s: h for s, h in H.items() if h}
if len(TB) < .7 * max(len(U), 1) or len(VX) < 2 or VX[-1][0] != last or any(s not in H or H[s][-1][0] != last for s in cand): print("chưa đủ dữ liệu phiên", last, "bảng giá", len(TB), "VN-Index", VX[-1:]); sys.exit(1)
if not __import__("chot").chot(last, VX[-1][1]): sys.exit(1)
vni = (VX[-1][1] / VX[-2][1] - 1) * 100
up = sum(v > 0 for v in chg.values()); dn = sum(v < 0 for v in chg.values())
run = []
for s in cand:
    h = H[s]; v20 = sum(x[2] for x in h[-21:-1]) / max(1, len(h[-21:-1]))
    if len(h) >= 21 and h[-1][2] >= 1.5 * v20: run.append([s, round(chg[s], 1), round(val[s], 1), round(h[-1][2] / v20, 1), h[-1][1]])
run = sorted(run, key=lambda x: -x[2])[:10]
def rv(x):
    try: return review.review(x[0], D.fromisoformat(last), full=True)
    except Exception as e: print("chấm lỗi", x[0], repr(e)[:80])
import concurrent.futures as cf   # nguồn báo cáo chậm thì chờ tối đa 150 giây, mã chưa xong ghi "chưa chấm", không giữ cả giao ban
ex_ = ThreadPoolExecutor(6); FX = [ex_.submit(rv, x) for x in run]; cf.wait(FX, timeout=150); V = [x.result() if x.done() else None for x in FX]
RUN = [{"s": x[0], "c": x[1], "v": x[2], "k": x[3], "p": x[4], "n": sum(r["ok"]) if r else None, "t": int(bool(r["ok"][0] and r["ok"][1])) if r else None} for x, r in zip(run, V)]   # t: 1 lãi thật và giá hợp lý, 0 chạy theo tiền
RUN.sort(key=lambda x: (-(x["t"] if x["t"] is not None else -1), -(x["n"] or 0)))
# ---------- mã lớn kéo chỉ số: xếp theo vốn hoá tăng/giảm trong phiên; số cổ phiếu lưu hành lấy lại mỗi 30 ngày ----------
BIG = "VCB BID CTG TCB MBB VPB ACB LPB HDB STB VIC VHM VRE VPL MSN MSR HPG FPT GAS GVR VNM HVN BSR VJC SSI MCH ACV".split()
CP = load("data/caps.json", {}); PL = None
if (now.date() - D.fromisoformat(CP.get("at", "2000-01-01"))).days >= 30:
    with ThreadPoolExecutor(8) as ex: z = dict(ex.map(lambda s: (s, (get(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialInfo?symbol={s}") or {}).get("SharesOutstanding")), BIG))
    if sum(1 for v in z.values() if v) >= 20: CP = {"at": now.date().isoformat(), "n": {k: v for k, v in z.items() if v}}; json.dump(CP, open("data/caps.json", "w"))
TV = {q["sym"]: q for q in get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(BIG)) or [] if q.get("r") and q.get("lastPrice") and q.get("mc") == "10"}   # chỉ mã HOSE tính vào VN-Index
dc = sorted(((CP["n"][s] * (f(q, "lastPrice") - f(q, "r")), s, round((f(q, "lastPrice") / f(q, "r") - 1) * 100, 1)) for s, q in TV.items() if s in CP.get("n", {})), reverse=True)
if dc: PL = {"up": [[s, c] for d, s, c in dc[:3] if d > 0], "dn": [[s, c] for d, s, c in dc[::-1][:3] if d < 0]}
# ---------- sổ lệnh thật ----------
L = load("data/live.json", {}).get("t") or {}; MH = load("data/market.json", {}).get("h") or {}; SF = load("data/surf.json", {})
def wt(v):   # % vốn: lệnh cổ tức theo thị trường yếu/khoẻ như máy báo; nhóm khác đã ghi sẵn
    if len(v) > 11: return v[6] or 0
    return min(v[6] or .125, .0625 if v[4] else .125)
BARS = {}
def bars(s, a):
    if s not in BARS:
        try: BARS[s] = {d: b for d, b in surf.bars(s, a, last).items() if b[4]}
        except Exception as e: print("không lấy được giá", s, e); BARS[s] = {}
    return BARS[s]
def path(s, d0, px, d1):   # lãi/lỗ từng phiên từ ngày khớp: {ngày: %}
    B = bars(s, d0); ds = sorted(d for d in B if d0 <= d <= min(d1, last)); o = {}
    for i, d in enumerate(ds):
        a = B[d][5] or B[d][4]
        if i == 0: o[d] = B[d][4] / px * .9985 - 1
        else: o[d] = a / (B[ds[i - 1]][5] or B[ds[i - 1]][4]) - 1
        if d == d1: o[d] = (1 + o[d]) * .9975 - 1
    return o
AC, hold, ev = {}, [], []
def acc(w, o):
    for d, r in o.items(): AC[d] = AC.get(d, 0) + w * r
def total(o):
    t = 1
    for r in o.values(): t *= 1 + r
    return round((t - 1) * 100, 1)
SN = {}
for k, v in L.items():
    if v[1] > last: continue
    s, w, old = v[0], wt(v), SNAP.get(k); stt = v[8]; o = {}
    if stt == "khớp" and v[9] and v[9] <= last:
        o = path(s, v[9], v[10], v[2]); acc(w, o)
        if v[2] > last: hold.append({"s": s, "c": round(o.get(last, 0) * 100, 1), "r": total(o), "w": round(w * 100, 1), "b": v[2]})
        if v[2] <= last: stt = "bán"
    SN[k] = stt
    if old == stt: continue
    if old is None: ev.append({"a": "Báo mua", "s": s, "p": v[5], "w": round(w * 100, 1)})
    if stt == "khớp": ev.append({"a": "Khớp", "s": s, "p": v[10], "w": round(w * 100, 1), "r": total(o)})
    elif stt == "bán": ev.append({"a": "Bán", "s": s, "r": total(o), "w": round(w * 100, 1)})
    elif stt in ("huỷ", "không khớp"): ev.append({"a": "Huỷ" if stt == "huỷ" else "Không khớp", "s": s})
Q = load("data/qend.json", {}); E = load("data/earn.json", {})
W = {(v[11] if len(v) > 11 else "PP1", v[0]): wt(v) for v in L.values() if v[8] == "khớp"}; GK = {"P": "PP1", "Q": "CQ", "Z": "SAP", "S": "S6"}
for g, s, v in [("LN", k, v) for k, v in (SF.get("x") or {}).items()] + [(GK[k.split(":")[0]], k.split(":")[-1], v) for k, v in (SF.get("y") or {}).items()]:   # phần mua thêm (T+)
    if (g, s) not in W: continue
    for a, pa, b, pb, _ in v.get("done") or []:
        if a >= START: acc(W[g, s], {b: pb / pa * .996 - 1})
        if b == last: ev.append({"a": "Bán phần mua thêm", "s": s, "p": pb, "r": round((pb / pa * .996 - 1) * 100, 1)})
    if v.get("st") == "cam":
        o = path(s, v["got"], v["px"], "9999"); acc(W[g, s], o)
        if v["got"] == last: ev.append({"a": "Mua thêm", "s": s, "p": v["px"], "r": total(o)})
if Q.get("buy", "9") < START and Q["buy"] <= last < Q.get("qe", ""):   # rổ cuối quý mua trước ngày mở sổ: có theo dõi, không tính vào kết quả sổ
    for x in Q.get("picks") or []:
        b = bars(x["s"], step(last, -3)); c = sorted(b)
        if len(c) > 1 and c[-1] == last: hold.append({"s": x["s"], "c": round(chg.get(x["s"], ((b[last][5] or b[last][4]) / (b[c[-2]][5] or b[c[-2]][4]) - 1) * 100), 1), "b": Q["qe"]})
day = AC.get(last, 0) * 100; cum = 1
for d in sorted(AC): cum *= 1 + AC[d]
b0 = [x for x in VX if x[0] < START]; vcum = (VX[-1][1] / b0[-1][1] - 1) * 100 if b0 else P.get("v0") and (VX[-1][1] / P["v0"] - 1) * 100 or 0
v0 = P.get("v0") or b0[-1][1]
# ---------- đánh giá ----------
EVL = []; mine = {h["s"] for h in hold}; big = [h for h in hold if abs(h["c"]) >= 4]
used = sum(h.get("w") or 0 for h in hold)
if used or abs(day) > .005: EVL.append(f"Tài khoản {sg(day, 2)}, VN-Index {sg(vni, 2)}: {'hơn' if day >= vni else 'kém'} {vn(abs(day - vni), 2)} điểm")
else: EVL.append(f"Sổ chưa có lệnh nào khớp, VN-Index {sg(vni, 2)}")
if up + dn: EVL.append(f"{up} mã tăng, {dn} mã giảm" + (": chỉ số giảm nhẹ nhưng đa số mã giảm" if vni > -.3 and dn > 1.5 * up else ": chỉ số giảm nhưng đa số mã tăng" if vni < 0 and up > dn else ""))
for h in big: EVL.append(f"{h['s']} {sg(h['c'])} trong phiên")
good = [x for x in RUN if x["t"] and (x["n"] or 0) >= 5 and x["s"] not in mine]
if good: EVL.append("Máy không cầm mã chạy có lãi thật: " + ", ".join(f"{x['s']} {sg(x['c'])}" for x in good[:4]))
ago = step(last, -5); po = next((r for r in R if r["d"] == ago), None); CK = None
if po and po.get("run"):   # tự chấm lại mã đã nêu 5 phiên trước
    CK = []
    for x in po["run"]:
        h = {d: c for d, c, _ in H.get(x["s"]) or []}
        if last in h and ago in h: CK.append([x["s"], round((h[last] / h[ago] - 1) * 100, 1), x["t"]])
    m = lambda t: [c for _, c, k in CK if k == t]; a, b = m(1), m(0)
    if a or b: EVL.append(f"Mã chạy nêu {ago[8:]}/{ago[5:7]}, sau 5 phiên: " + ", ".join(([f"lãi thật {sg(sum(a) / len(a))}"] if a else []) + ([f"theo tiền {sg(sum(b) / len(b))}"] if b else [])))
try: NAME = ast.literal_eval(re.search(r"^NAME = (\{.*\})", src("team.py"), re.M).group(1))
except Exception: NAME = {}
bad = [NAME.get(k, {"bao": "Báo điện thoại"}.get(k, k)) for k, v in ((load("data/team.json", {}).get("hist") or {}).get(last) or {}).items() if v == "b"]
if bad: EVL.append("Máy lỗi trong ngày: " + ", ".join(bad))
# ---------- Bảng chấm: chấm việc làm (cham.py), không đặt đích lãi tháng (chủ trang chốt 29/12/2026) ----------
import cham
mo, yr = last[:7], last[:4]; nx = step(last, 1)
def comp(pre):
    t = 1
    for d, r in AC.items():
        if d[:len(pre)] == pre: t *= 1 + r
    return round((t - 1) * 100, 2)
m_ = comp(mo); JY = load("data/journal.json", {}).get("y") or {}; y0 = JY.get(str(int(yr) - 1)); y1 = JY.get(yr) if yr <= START[:4] else comp(yr)
MI = dict(P.get("miss") or {}); TRE = []   # lệnh không khớp: giá 5 phiên sau so với giá đặt, để biết bỏ lỡ hay tránh được
for k, v in cham.truot().items():
    e5 = step(v[1], 5)
    if k in MI or e5 > last: continue
    b_ = bars(v[0], v[1]); e_ = max((d for d in b_ if v[1] < d <= e5), default=None)
    if e_ and v[1] in b_ and v[5]: MI[k] = round(b_[v[1]][4] / v[5] * (b_[e_][5] or b_[e_][4]) / (b_[v[1]][5] or b_[v[1]][4]) * 100 - 100, 1)
    else: TRE.append(k)
DOI = (P.get("doi") or 0)
try: KP = cham.cham(MI, TRE, DOI)
except Exception as e: KP = [["Bảng chấm", "chạy được", f"lỗi {e!r}"[:80], "bad"]]   # bảng chấm hỏng thì vẫn phải ghi sổ lệnh
if KP[-1][0].startswith("Đổi luật") and KP[-1][3] == "bad": DOI = max(DOI, 1)   # đã đổi luật một lần thì vết còn lại, sửa về cũng không xoá
if y0 is not None and y1 is not None: KP.append([f"Lãi năm {yr}", f"năm trước {sg(y0)}", sg(y1), "ok" if y1 > y0 else "bad" if nx[:4] != yr else "run"])
PK = P.get("pk") or []; open_ = {x["s"] for x in PK if "x" not in x}   # Phòng Tin: mã đạt 6/6 phải hơn VN-Index sau 20 phiên
for z in load("data/analyst.json", {}).get("items") or []:
    if z.get("v") in ("Đáng mua", "Đạt, chờ VNI khoẻ") and z["s"] not in open_: PK.append({"s": z["s"], "d": last})
for x in PK:
    if "x" in x or step(x["d"], 20) > last: continue
    b_ = bars(x["s"], x["d"]); e_ = max((d for d in b_ if d <= step(x["d"], 20)), default=None); V_ = {d: c for d, c, _ in VX}
    if e_ and x["d"] in b_ and x["d"] in V_ and e_ in V_: x["x"] = round(((b_[e_][5] or b_[e_][4]) / (b_[x["d"]][5] or b_[x["d"]][4]) - V_[e_] / V_[x["d"]]) * 100, 1)
dn_ = [x["x"] for x in PK if "x" in x]
KP.append(["Mã 6/6", "so VN-Index sau 20 phiên", sg(sum(dn_) / len(dn_)) if dn_ else f"chờ {len(PK)} mã", ("ok" if sum(dn_) > 0 else "bad") if dn_ else "run"])
sc_ = list((load("data/team.json", {}).get("score") or {}).values()); g_, n_ = sum(v[0] for v in sc_), sum(v[1] for v in sc_)
if n_: KP.append(["Máy chạy đúng", "đích 95%", f"{round(100 * g_ / n_)}%", "ok" if g_ >= .95 * n_ else "bad"])
TD = []   # việc phiên tới
sell = [v[0] for k, v in L.items() if v[2] == nx and SN.get(k) == "khớp"] + [x["s"] for x in Q.get("picks") or [] if Q.get("qe") == nx and x["s"] in mine]
if sell: TD.append("Bán " + ", ".join(sorted(set(sell))))
if E.get("buy") == nx and E.get("picks"): TD.append("Mua nhóm lãi đột biến: " + ", ".join(x["s"] for x in E["picks"]))
if load("data/crash.json", {}).get("buy") == nx: TD.append("Mua nhóm thị trường sập")
if load("data/crash.json", {}).get("chk") == nx: TD.append("Chờ phiên xanh để mua nhóm thị trường sập")
S6 = load("data/six.json", {})
if S6.get("buy") == nx and S6.get("picks") and not MH.get(last): TD.append("Mua mã 6/6: " + ", ".join(x["s"] for x in S6["picks"]))
LD = load("data/lead.json", {}).get("pos") or {}
if LD.get("buy") == nx: TD.append(f"Mua mã dẫn chỉ số {LD['s']}")
if LD.get("sell") == nx and LD.get("ok"): TD.append(f"Bán mã dẫn chỉ số {LD['s']}")
wait = [v[0] for k, v in L.items() if SN.get(k) == "chờ"]
if wait: TD.append("Chờ khớp " + ", ".join(wait))
sx = sorted({(h["b"], h["s"]) for h in hold if h["b"] > nx})
if sx: TD.append("Giữ " + ", ".join((f"{s} tới khi thủng trung bình 50 phiên" if b[0] == "9" else f"{s} tới {b[8:]}/{b[5:7]}") for b, s in sx))
rec = {"d": last, "m": m_, "vni": round(vni, 2), "px": round(VX[-1][1], 2), "weak": MH.get(last), "up": up, "dn": dn, "day": round(day, 2), "cum": round((cum - 1) * 100, 2), "vcum": round((VX[-1][1] / v0 - 1) * 100, 2), "ev": ev, "hold": hold, "run": RUN, "evl": EVL, "td": TD, "nx": nx}
if CK: rec["ck"] = CK
if PL: rec["pl"] = PL
WV = load("data/wave.json", {})   # nhóm ngành mạnh nhất 20 phiên và bề rộng thị trường (scripts/wave.py)
if WV.get("day") == last and WV.get("top"):
    rec["wv"] = {"b": WV.get("b"), "top": WV["top"], "wide": WV.get("wide")}
    EVL.append("Nhóm khoẻ nhất 20 phiên: " + ", ".join(f"{x[0]} {sg(x[1])}" for x in WV["top"]) + (f"; {vn(WV['b'], 0)}% số mã trên trung bình 50 phiên" if WV.get("b") is not None else ""))
json.dump({"at": now.strftime("%Y-%m-%dT%H:%M:%S"), "v0": v0, "snap": SN, "kpi": KP, "miss": MI, "tre": TRE, "doi": DOI, "pk": PK[-60:], "d": (R + [rec])[-250:]}, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
dm = lambda d: f"{d[8:]}/{d[5:7]}"
evs = "; ".join(e["a"] + " " + e["s"] + (f" {gia(e['p'])}" if e.get("p") else "") + (f" ({sg(e['r'])})" if e.get("r") is not None else "") for e in ev) or "không có lệnh"
body = "\n".join(["Bảng chấm: " + ("; ".join(f"{x[0]} {x[2]}" for x in KP[:5] if x[3] == "bad") or "không mục nào hỏng"), f"Sổ lệnh: {evs}", "Đánh giá: " + ". ".join(EVL)] + ([("Mã chạy mạnh: " + ", ".join(f"{x['s']} {sg(x['c'])}" + (" lãi thật" if x["t"] else "") for x in RUN[:6]))] if RUN else []) + ([f"Phiên {dm(nx)}: " + "; ".join(TD)] if TD else []))
print(f"Giao ban {dm(last)}\n{body}")
# chỉ ghi sổ, không gửi điện thoại (chủ trang bỏ giao ban 28/12/2026)
sys.stdout.flush(); os._exit(0)   # không đợi luồng tải chậm còn sót
