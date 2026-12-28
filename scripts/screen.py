# Lọc cổ phiếu toàn thị trường theo trường phái các nhà đầu tư nổi tiếng -> data/screen.json
# Nguồn: danh sách mã VNDirect; chỉ số + báo cáo tài chính năm (6 năm) FireAnt; giá/thanh khoản FireAnt.
# Tiêu chí là bản chuyển thể cho thị trường Việt Nam, ghi rõ trong RULES để trang hiển thị.
import json, os, sys, time, datetime, urllib.request, statistics
from concurrent.futures import ThreadPoolExecutor
from groups import SYMS, SECTOR, UA
CACHE = os.environ.get("SC_CACHE")
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
FIN_WORDS = ("Ngân hàng", "Chứng khoán", "Bảo hiểm", "Tài chính", "Quỹ", "Đầu tư Tài chính")

def get(u, key=None, tries=3):
    if CACHE and key and os.path.exists(f"{CACHE}/{key}.json"): return json.load(open(f"{CACHE}/{key}.json"))
    for i in range(tries):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40))
            if CACHE and key: json.dump(d, open(f"{CACHE}/{key}.json", "w"))
            return d
        except Exception: time.sleep(2 + 2 * i)
    return None

def pmap(f, xs, n=10):
    with ThreadPoolExecutor(n) as ex: return list(ex.map(f, xs))

# ---- 1. Danh sách mã + chỉ số mới nhất ----
lst = get("https://api-finfo.vndirect.com.vn/v4/stocks?q=type:STOCK~status:LISTED&fields=code,floor,companyName,shortName&size=3000", "list")["data"]
lst = [x for x in lst if len(x["code"]) == 3]
NAME = {x["code"]: x.get("shortName") or x["companyName"] for x in lst}
FLOOR = {x["code"]: x["floor"] for x in lst}
FULL = {x["code"]: x["companyName"] for x in lst}
info = dict(zip([x["code"] for x in lst], pmap(lambda s: get(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialInfo?symbol={s}", f"i_{s}"), [x["code"] for x in lst])))
info = {s: v for s, v in info.items() if isinstance(v, dict) and v.get("MarketCapitalization")}
print("có chỉ số:", len(info), file=sys.stderr)
_l2 = get("https://api-finfo.vndirect.com.vn/v4/industry_classification?q=industryLevel:2&size=100", "ind2")["data"]
FINSET = {c for x in _l2 if x["industryCode"] in ("8300", "8500", "8700") for c in (x.get("codeList") or "").split(",")}
def isfin(s):
    v = info[s]
    return s in FINSET or v.get("NIM") is not None or any(w.lower() in FULL[s].lower() for w in FIN_WORDS)

U = [s for s, v in info.items() if v["MarketCapitalization"] >= 300e9]
# ---- 2. Báo cáo năm: kết quả KD (2), cân đối (1), lưu chuyển tiền (4) ----
def reports(s):
    y = today.year
    out = {}
    for ty in (1, 2, 4):
        d = get(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={s}&type={ty}&year={y}&quarter=0&count=6", f"r{ty}_{s}")
        if not isinstance(d, list): return s, None
        out[ty] = d
    return s, out
NF = [s for s in U if not isfin(s)]
REP = dict(pmap(reports, NF, 10))
def quarters(s):
    v = info[s]; y, q = v.get("Year"), v.get("Quarter")
    if not y or not q: return s, None
    d = get(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={s}&type=2&year={y}&quarter={q}&count=8", f"q_{s}_{y}{q}")
    return s, d if isinstance(d, list) else None
QREP = dict(pmap(quarters, NF, 10))
print("báo cáo:", sum(1 for v in REP.values() if v), file=sys.stderr)

def series(rep, ty, ids=None, name=None):
    for r in rep[ty]:
        if (ids and r["ID"] in ids) or (name and name.lower() in r["Name"].lower()):
            return [v["Value"] for v in r["Values"]], [v["Year"] for v in r["Values"]]
    return None, None
def borrow(rep):  # vay ngắn hạn + dài hạn (năm cuối và năm trước)
    st = lt = None
    for r in rep[1]:
        n = r["Name"].lower()
        if "vay" in n and r["Level"] >= 4:
            vals = [v["Value"] or 0 for v in r["Values"]]
            pid = str(r["ParentID"])
            if pid.startswith("30101"): st = [a + b for a, b in zip(st or [0] * len(vals), vals)]
            elif pid.startswith("30102"): lt = [a + b for a, b in zip(lt or [0] * len(vals), vals)]
    return st, lt

F = {}
for s in U:
    v = info[s]; f = {"s": s, "name": NAME.get(s, ""), "floor": FLOOR.get(s), "fin": isfin(s), "mcap": v["MarketCapitalization"] / 1e9,
                      "pe": v.get("PE"), "pb": v.get("PB"), "roe": v.get("ROE"), "eps": v.get("EPS"),
                      "g3": v.get("BasicEPSGrowth_03Yr"), "gttm": v.get("ProfitGrowth_TTM"), "cr": v.get("CurrentRatio"),
                      "de": v.get("TotalDebtOverEquity"), "npm": v.get("NetProfitMargin_03YrAvg") or v.get("NetProfitMargin"),
                      "roic": v.get("ROIC"), "ebit": v.get("EBIT"), "dil": v.get("CharterCapitalGrowth_TTM"), "board": s in SYMS}
    px = v["MarketCapitalization"] / v["SharesOutstanding"] if v.get("SharesOutstanding") else None
    f["px"] = px
    f["dy"] = (v.get("DividendInCash_03YrAvg") or 0) / px * 100 if px else None
    rep = REP.get(s)
    if rep:
        npat, yrs = series(rep, 2, ids=[21])
        if not npat or all(x is None for x in npat): npat, yrs = series(rep, 2, ids=[19])
        rev, _ = series(rep, 2, ids=[3]); gp, _ = series(rep, 2, ids=[5])
        ta, _ = series(rep, 1, ids=[2]); eq, _ = series(rep, 1, ids=[302]); ca, _ = series(rep, 1, ids=[101]); cl, _ = series(rep, 1, ids=[30101])
        ltl, _ = series(rep, 1, ids=[30102]); cash, _ = series(rep, 1, ids=[10101]); fa, _ = series(rep, 1, ids=[10202])
        cfo, _ = series(rep, 4, ids=[104]); capex, _ = series(rep, 4, ids=[201]); dvp, _ = series(rep, 4, ids=[308])
        stb, ltb = borrow(rep)
        ok = lambda a: a and all(x is not None for x in a[-5:])
        if ok(npat) and ok(eq) and ok(ta):
            f["years"] = yrs[-5:]; f["npat"] = [round(x / 1e9, 1) for x in npat[-5:]]
            f["roe5"] = [round(n / e * 100, 1) if e and e > 0 else None for n, e in zip(npat[-5:], eq[-5:])]
            f["loss_years"] = sum(1 for x in npat[-5:] if x <= 0)
            f["ca"], f["cl"], f["ltl"] = ca[-1], cl[-1], ltl[-1] if ltl else 0
            f["bor"] = ((stb[-1] if stb else 0) + (ltb[-1] if ltb else 0))
            f["bor_eq"] = f["bor"] / eq[-1] if eq[-1] and eq[-1] > 0 else None
            f["ltb"] = ltb[-1] if ltb else 0
            f["fcf5"] = sum((c or 0) + (x or 0) for c, x in zip(cfo[-5:], capex[-5:])) / 1e9 if cfo and capex else None
            f["npat5"] = sum(npat[-5:]) / 1e9
            f["gm"] = [round(g / r * 100, 1) if r else None for g, r in zip(gp[-2:], rev[-2:])] if gp and rev else None
            f["divpaid"] = [-(x or 0) / 1e9 for x in dvp[-5:]] if dvp else None
            # Piotroski cần năm cuối (t) và năm trước (t-1)
            try:
                roa = lambda i: npat[i] / ta[i]
                lev = lambda i: (ltb[i] if ltb else 0) / ta[i]
                crr = lambda i: ca[i] / cl[i] if cl[i] else 0
                gmr = lambda i: gp[i] / rev[i] if rev[i] else 0
                atr = lambda i: rev[i] / ta[i]
                p = [npat[-1] > 0, (cfo[-1] or 0) > 0, roa(-1) > roa(-2), (cfo[-1] or 0) > npat[-1], lev(-1) <= lev(-2),
                     crr(-1) > crr(-2), (f["dil"] or 0) <= 0.001, gmr(-1) > gmr(-2), atr(-1) > atr(-2)]
                f["fscore"] = sum(bool(x) for x in p); f["fparts"] = [bool(x) for x in p]
            except Exception: pass
            # Greenblatt: lợi suất EBIT/EV và lợi nhuận trên vốn hữu hình
            if f.get("ebit") and f["ebit"] > 0:
                ev = v["MarketCapitalization"] + f["bor"] - (cash[-1] or 0)
                nwc = max(0, (ca[-1] or 0) - (cash[-1] or 0) - ((cl[-1] or 0) - (stb[-1] if stb else 0)))
                cap = nwc + (fa[-1] or 0)
                if ev > 0 and cap > 0: f["ey"] = f["ebit"] / ev * 100; f["roc"] = f["ebit"] / cap * 100
    # ---- Soi sổ sách: cờ đỏ (True = có vấn đề) ----
    if rep and f.get("npat"):
        fl = {}
        pbt = v.get("ProfitBeforeIncomeTaxes") or 0
        fin_p = v.get("ProfitFromFinancialActivities") or 0; oth = v.get("OtherProfit") or 0
        fl["fin"] = pbt > 0 and (fin_p / pbt > 0.4 or oth / pbt > 0.2)
        if cfo and npat and all(x is not None for x in cfo[-3:]) and sum(npat[-3:]) > 0:
            fl["cash"] = sum(cfo[-3:]) < 0.7 * sum(npat[-3:])
        rec, _ = series(rep, 1, ids=[10103]); inv, _ = series(rep, 1, ids=[10104])
        if rev and len(rev) > 1 and rev[-1] and rev[-2]:
            gr = rev[-1] / rev[-2] - 1
            if rec and len(rec) > 1 and rec[-2]: fl["rec"] = rec[-1] / rec[-2] - 1 - gr > 0.25 and rec[-1] > 0.1 * rev[-1]
            if inv and len(inv) > 1 and inv[-2]: fl["inv"] = inv[-1] / inv[-2] - 1 - gr > 0.25 and inv[-1] > 0.1 * rev[-1]
            fl["revdown"] = gr < -0.1 and npat[-1] > npat[-2] * 1.2
        qr = QREP.get(s)
        if qr:
            qn = next((r for r in qr if r["ID"] == 21), None) or next((r for r in qr if r["ID"] == 19), None)
            qv = [x["Value"] for x in qn["Values"]] if qn else []
            if len(qv) == 8 and all(x is not None for x in qv):
                f["q"] = [round(x / 1e9, 1) for x in qv]; f["qp"] = [x["Period"] for x in qn["Values"]]
            qv = [x for x in qv if x is not None] if all(x is not None for x in qv[-5:]) else []   # mã mới lên sàn chưa đủ 8 quý vẫn phải soát (TD6 quý 3/2026 lỗ mà không bị cắm cờ)
            if qv: fl["qdrop"] = qv[-1] < 0 or (len(qv) >= 5 and qv[-5] > 0 and qv[-1] < 0.7 * qv[-5])
            if len(qv) >= 4: fl["spike"] = sum(qv[-4:]) > 0 and max(qv[-4:]) > 0.6 * sum(qv[-4:])
        fl["dilute"] = (v.get("CharterCapitalGrowth_TTM") or 0) > 0.2
        f["flags"] = [k for k, x in fl.items() if x]
    F[s] = f

FLAGN = {"fin": "Lãi dựa nhiều vào tài chính/thu nhập khác", "cash": "Lãi không ra tiền (dòng tiền KD 3 năm < 70% lãi)",
         "rec": "Phải thu phình nhanh hơn doanh thu", "inv": "Tồn kho phình nhanh hơn doanh thu", "revdown": "Doanh thu giảm mà lãi tăng mạnh",
         "qdrop": "Quý gần nhất lỗ hoặc giảm > 30% so cùng kỳ", "spike": "Một quý chiếm > 60% lãi 4 quý (đột biến)", "dilute": "Vốn điều lệ tăng > 20% trong 1 năm (phát hành hoặc chia cổ phiếu)"}

# ---- 3. Các trường phái ----
def chk(f, rules):
    res = []
    for key, test in rules:
        try: r = bool(test(f))
        except Exception: r = False
        res.append(r)
    return res
G = lambda f, k, d=None: f.get(k) if f.get(k) is not None else d
SCHOOLS = [
 {"id": "graham", "name": "Benjamin Graham", "style": "Nhà đầu tư phòng thủ: công ty lớn, tài chính lành mạnh, có lãi và trả cổ tức đều, mua giá rẻ.",
  "nonfin": True, "rules": [
    ("Vốn hóa ≥ 1.000 tỷ", lambda f: f["mcap"] >= 1000),
    ("Tài sản ngắn hạn ≥ 1,5 lần nợ ngắn hạn", lambda f: f["ca"] / f["cl"] >= 1.5),
    ("Vay dài hạn ≤ vốn lưu động ròng", lambda f: f["ltb"] <= f["ca"] - f["cl"]),
    ("Có lãi cả 5 năm", lambda f: f["loss_years"] == 0),
    ("Trả cổ tức tiền 3 năm gần đây", lambda f: f["dy"] and f["dy"] > 0),
    ("Lãi 2 năm gần nhất ≥ 2 năm đầu + 33%", lambda f: sum(f["npat"][-2:]) >= 1.33 * sum(f["npat"][:2])),
    ("P/E ≤ 15", lambda f: 0 < f["pe"] <= 15),
    ("P/E × P/B ≤ 22,5", lambda f: f["pe"] * f["pb"] <= 22.5)]},
 {"id": "buffett", "name": "Warren Buffett", "style": "Doanh nghiệp tốt có lợi thế bền: ROE cao đều, ít vay, biên lãi tốt, ra tiền thật; mua giá hợp lý.",
  "nonfin": True, "rules": [
    ("ROE ≥ 15% cả 5 năm", lambda f: all(x is not None and x >= 15 for x in f["roe5"])),
    ("Nợ vay ≤ 50% vốn chủ", lambda f: f["bor_eq"] is not None and f["bor_eq"] <= 0.5),
    ("Biên lãi ròng TB 3 năm ≥ 10%", lambda f: f["npm"] >= 0.10),
    ("Lãi năm cuối ≥ năm đầu, không năm nào lỗ", lambda f: f["npat"][-1] >= f["npat"][0] and f["loss_years"] == 0),
    ("Dòng tiền tự do 5 năm ≥ 50% lợi nhuận", lambda f: f["fcf5"] >= 0.5 * f["npat5"]),
    ("P/E ≤ 18", lambda f: 0 < f["pe"] <= 18)]},
 {"id": "lynch", "name": "Peter Lynch", "style": "Tăng trưởng giá hợp lý (GARP): lãi tăng 15–50%/năm nhưng P/E không cao hơn tốc độ tăng (PEG ≤ 1).",
  "nonfin": False, "rules": [
    ("EPS tăng 15–50%/năm (3 năm)", lambda f: 0.15 <= f["g3"] <= 0.5),
    ("Lãi 4 quý gần nhất vẫn tăng", lambda f: f["gttm"] > 0),
    ("PEG = P/E ÷ tăng trưởng ≤ 1", lambda f: 0 < f["pe"] / (f["g3"] * 100) <= 1),
    ("P/E ≤ 20", lambda f: 0 < f["pe"] <= 20),
    ("Nợ phải trả ≤ vốn chủ (trừ ngân hàng)", lambda f: f["fin"] or f["de"] <= 1)]},
 {"id": "greenblatt", "name": "Joel Greenblatt", "style": "Công thức thần kỳ: xếp hạng theo lợi suất EBIT/EV (rẻ) + lợi nhuận trên vốn (tốt), lấy 30 mã đứng đầu.",
  "nonfin": True, "rank": True, "rules": [
    ("Vốn hóa ≥ 500 tỷ", lambda f: f["mcap"] >= 500),
    ("Có EBIT dương, đủ số liệu", lambda f: f["ey"] > 0 and f["roc"] > 0),
    ("Top 30 tổng hạng (rẻ + tốt)", lambda f: f.get("mrank", 999) <= 30)]},
 {"id": "piotroski", "name": "Joseph Piotroski", "style": "Mã giá trị (P/B thấp) đang cải thiện: điểm F 9 tiêu chí về lãi, dòng tiền, đòn bẩy, hiệu quả. Chọn F ≥ 7.",
  "nonfin": True, "rules": [
    ("P/B thuộc 40% thấp nhất thị trường", lambda f: f["pb"] <= PB40),
    ("Điểm F ≥ 7/9", lambda f: f["fscore"] >= 7),
    ("Vốn hóa ≥ 500 tỷ", lambda f: f["mcap"] >= 500)]},
 {"id": "neff", "name": "John Neff", "style": "P/E thấp + cổ tức: tỷ lệ (tăng trưởng % + cổ tức %) ÷ P/E cao, tăng trưởng vừa phải 5–25%.",
  "nonfin": False, "rules": [
    ("P/E ≤ 10", lambda f: 0 < f["pe"] <= 10),
    ("Lãi tăng 5–25%/năm (3 năm)", lambda f: 0.05 <= f["g3"] <= 0.25),
    ("Cổ tức tiền ≥ 3%", lambda f: f["dy"] >= 3),
    ("(Tăng trưởng + cổ tức) ÷ P/E ≥ 2", lambda f: (f["g3"] * 100 + f["dy"]) / f["pe"] >= 2)]},
 {"id": "income", "name": "Cổ tức bền (kiểu thu nhập)", "style": "Lợi suất cổ tức tiền cao, trả đều, trả từ lãi thật (không vay để trả), lợi nhuận không giảm.",
  "nonfin": False, "rules": [
    ("Cổ tức tiền TB 3 năm ≥ 6% giá", lambda f: f["dy"] >= 6),
    ("Có lãi cả 5 năm", lambda f: f["fin"] or f["loss_years"] == 0),
    ("Cổ tức đã trả ≤ lợi nhuận 5 năm", lambda f: f["fin"] or sum(f["divpaid"]) <= f["npat5"] * 1.0),
    ("Lãi 3 năm không giảm quá 5%/năm", lambda f: f["g3"] >= -0.05),
    ("Vốn hóa ≥ 500 tỷ", lambda f: f["mcap"] >= 500)]},
]
pbs = sorted(f["pb"] for f in F.values() if f.get("pb") and f["pb"] > 0 and not f["fin"])
PB40 = pbs[int(len(pbs) * 0.4)] if pbs else 1
gb = [f for f in F.values() if not f["fin"] and f.get("ey") and f.get("roc") and f["mcap"] >= 500]
for i, f in enumerate(sorted(gb, key=lambda f: -f["ey"])): f["r1"] = i + 1
for i, f in enumerate(sorted(gb, key=lambda f: -f["roc"])): f["r2"] = i + 1
for i, f in enumerate(sorted(gb, key=lambda f: f["r1"] + f["r2"])): f["mrank"] = i + 1

out = {"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"), "universe": len(U), "schools": []}
for sc in SCHOOLS:
    picks = []
    for f in F.values():
        if sc["nonfin"] and f["fin"]: continue
        res = chk(f, sc["rules"]); n = sum(res)
        if n >= len(res) - (0 if sc.get("rank") or sc["id"] == "piotroski" else 1) and len(f.get("flags", [])) <= 2:
            picks.append((n, f, res))
    picks.sort(key=lambda x: (-x[0], x[1].get("mrank", 0) if sc.get("rank") else -x[1]["mcap"]))
    out["schools"].append({"id": sc["id"], "name": sc["name"], "style": sc["style"], "rules": [r[0] for r in sc["rules"]],
        "full": sum(1 for n, f, _ in picks if n == len(sc["rules"]) and len(f.get("flags") or []) <= 1),
        "picks": [{"s": f["s"], "name": f["name"], "floor": f["floor"], "board": f["board"], "sec": SECTOR.get(f["s"]), "ok": res,
                   "mcap": round(f["mcap"]), "pe": f["pe"] and round(f["pe"], 1), "pb": f["pb"] and round(f["pb"], 2),
                   "roe": f["roe"] and round(f["roe"] * 100, 1), "dy": f["dy"] and round(f["dy"], 1), "g3": f["g3"] and round(f["g3"] * 100, 1),
                   "f": f.get("fscore"), "fl": f.get("flags"), "q": f.get("q"), "mr": f.get("mrank"), "ey": f.get("ey") and round(f["ey"], 1), "roc": f.get("roc") and round(f["roc"], 1)}
                  for n, f, res in picks[:40]]})
# Mã đạt nhiều trường phái cùng lúc
cnt = {}
for sc in out["schools"]:
    for p in sc["picks"]:
        if all(p["ok"]) and len(p["fl"] or []) <= 1: cnt.setdefault(p["s"], []).append(sc["name"])
out["multi"] = sorted([{"s": s, "name": NAME.get(s, ""), "by": v, "board": s in SYMS} for s, v in cnt.items() if len(v) >= 2], key=lambda x: -len(x["by"]))
out["flagn"] = FLAGN
out["flags"] = {s: f["flags"] for s, f in F.items() if f.get("flags") is not None}
out["qp"] = next((f["qp"] for f in F.values() if f.get("qp")), None)
# ---- 4. Ngành đang hưởng lợi và mã ăn theo ----
ind = get("https://api-finfo.vndirect.com.vn/v4/industry_classification?q=industryLevel:4&size=300", "ind4")["data"]
IND = {}
for x in ind:
    for c in (x.get("codeList") or "").split(","):
        if c: IND[c] = x["vietnameseName"].strip()
def hist(s):
    st = (today - datetime.timedelta(days=200)).isoformat()
    d = get(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={st}&endDate={today.isoformat()}", f"h_{s}_{today}")
    return s, sorted((r["Date"][:10], r["Close"], r.get("Volume") or 0, r.get("High") or r["Close"], r.get("Low") or r["Close"]) for r in d if r["Date"][:10] < today.isoformat()) if isinstance(d, list) else None
def tick(p, ex): return 100 if ex != "HOSE" else 10 if p < 10000 else 50 if p < 50000 else 100
def plan(s, q):  # cùng cách với bảng chính (base.py): xu hướng, điểm mua, cắt lỗ, chốt lời
    c = [x[1] for x in q]; hi = [x[3] for x in q]; lo = [x[4] for x in q]
    ma20 = sum(c[-20:]) / 20; ma50 = sum(c[-50:]) / 50
    atr = sum(max(hi[i] - lo[i], abs(hi[i] - c[i - 1]), abs(lo[i] - c[i - 1])) for i in range(len(c) - 14, len(c))) / 14
    trend = "Tăng" if ma20 > ma50 and c[-1] > ma50 else "Giảm" if ma20 < ma50 and c[-1] < ma50 else "Đi ngang"
    tk = tick(c[-1], FLOOR.get(s)); rd = lambda x: int(round(x / tk) * tk)
    buy = rd(ma20) if trend == "Tăng" else rd(max(hi[-20:]))
    sl = rd(max(buy - 2 * atr, buy * 0.92))
    if sl >= buy: sl = buy - tk
    r = buy - sl
    return {"tr": trend, "px": round(c[-1]), "buy": buy, "sl": sl, "tp1": rd(buy + 1.5 * r), "tp2": rd(buy + 3 * r)}
groups = {}
for s, v in info.items():
    if v["MarketCapitalization"] < 300e9 or s not in IND: continue
    g = v.get("ProfitGrowth_MRQ"); g2 = v.get("ProfitGrowth_TTM")
    if g is None: continue
    groups.setdefault(IND[s], []).append({"s": s, "name": NAME.get(s, ""), "gq": g, "gt": g2, "mcap": v["MarketCapitalization"] / 1e9,
                                          "pe": v.get("PE"), "fl": F.get(s, {}).get("flags"), "board": s in SYMS})
hot = []
for name, m in groups.items():
    if len(m) < 3: continue
    gs = sorted(x["gq"] for x in m); med = gs[len(gs) // 2]; br = sum(x["gq"] > 0 for x in m) / len(m)
    # lãi quý của cả ngành: tổng lãi quý gần nhất so cùng kỳ (chỉ mã có báo cáo quý)
    qs = [F[x["s"]]["q"] for x in m if F.get(x["s"], {}).get("q")]
    agg = (sum(q[-1] for q in qs) / sum(q[-5] for q in qs) - 1) if qs and sum(q[-5] for q in qs) > 0 else None
    hot.append({"ind": name, "n": len(m), "med": round(med * 100, 1), "breadth": round(br * 100), "agg": agg and round(agg * 100, 1), "m": m})
hot = [h for h in hot if h["med"] >= 20 and h["breadth"] >= 55]
hot.sort(key=lambda h: -h["med"])
need = sorted({x["s"] for h in hot for x in h["m"]})
H = dict(pmap(hist, need, 10))
for h in hot:
    for x in h["m"]:
        q = H.get(x["s"])
        if q and len(q) > 65:
            x["r3"] = round((q[-1][1] / q[-64][1] - 1) * 100, 1); x["r1"] = round((q[-1][1] / q[-22][1] - 1) * 100, 1)
            x["val"] = round(statistics.mean(r[1] * r[2] for r in q[-20:]) / 1e9, 2)
            x["plan"] = plan(x["s"], q)
    rs = sorted(x["r3"] for x in h["m"] if x.get("r3") is not None)
    h["r3med"] = rs[len(rs) // 2] if rs else None
    for x in h["m"]:
        x["gq"] = round(x["gq"] * 100, 1); x["gt"] = x["gt"] is not None and round(x["gt"] * 100, 1) or None; x["mcap"] = round(x["mcap"])
        x["pe"] = x["pe"] and round(x["pe"], 1)
        q = F.get(x["s"], {}).get("q")
        if q:
            x["qn"], x["qo"] = q[-1], q[-5]
        # mã ăn theo chưa chạy: lãi quý tăng, giá 3 tháng thấp hơn trung vị ngành, có thanh khoản, không nhiều cờ đỏ
        x["lag"] = bool(x["gq"] > 20 and x.get("r3") is not None and h["r3med"] is not None and x["r3"] < h["r3med"] and (x.get("val") or 0) >= 1 and len(x["fl"] or []) <= 1 and (x.get("qn") is None or x["qn"] > 0))
    h["m"].sort(key=lambda x: (not x["lag"], -x["gq"]))
out["hot"] = hot[:15]
for sc in out["schools"]: print(sc["name"], "đạt đủ:", sc["full"], [(p["s"], p["fl"]) for p in sc["picks"] if all(p["ok"])][:25])
print("ngành hưởng lợi:", [(h["ind"], h["med"], h["breadth"], [x["s"] for x in h["m"] if x["lag"]]) for h in out["hot"]])
print("nhiều trường phái:", [(m["s"], len(m["by"])) for m in out["multi"]][:20])
# ---- Mã tinh túy: đạt ≥ 3 trường phái, 0 cờ đỏ, lãi 3 năm vẫn tăng; kèm điểm vào/ra ----
best = []
for m in out["multi"]:
    f = F[m["s"]]
    if len(m["by"]) >= 3 and f.get("flags") == [] and (f.get("g3") or 0) > 0:
        best.append({"s": m["s"], "name": m["name"], "n": len(m["by"]), "by": m["by"], "pe": f["pe"] and round(f["pe"], 1),
                     "roe": f["roe"] and round(f["roe"] * 100, 1), "dy": f["dy"] and round(f["dy"], 1), "g3": round(f["g3"] * 100, 1)})
HB = dict(pmap(hist, [b["s"] for b in best], 8))
for b in best:
    q = HB.get(b["s"])
    if q and len(q) > 55: b["plan"] = plan(b["s"], q)
out["best"] = best[:10]
# Bộ lọc thị trường cho tín hiệu vào/ra (backtest: chỉ mua khi VN-Index trên MA50)
_, vq = hist("VNINDEX")
if vq and len(vq) > 50:
    m50 = sum(x[1] for x in vq[-50:]) / 50
    out["vni"] = {"d": vq[-1][0], "px": round(vq[-1][1], 2), "ma50": round(m50, 2), "up": vq[-1][1] > m50}
print("tinh túy:", [(b["s"], b["n"], b.get("plan", {}).get("tr")) for b in out["best"]])
try:   # lãi quý gần nhất so cùng kỳ (%), quý gần nhất có lãi không -> nhãn "Cơ hội ngoài PP1"
    out["gq"] = {k: [round((f["q"][-1] / f["q"][-5] - 1) * 100), f["q"][-1] > 0] for k, f in F.items() if f.get("q") and f["q"][-5] and f["q"][-5] > 0}
except Exception as e: print("gq lỗi", e, file=sys.stderr)
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "data/screen.json", "w"), ensure_ascii=False, separators=(",", ":"))
