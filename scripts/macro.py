# Bối cảnh vĩ mô: giá dầu Brent, VN-Index so với MA50, sức mạnh nhóm ngách, mùa vụ, nhóm hưởng lợi → data/macro.json
import json, sys, csv, io, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
from groups import G, UA
OUT = sys.argv[1] if len(sys.argv) > 1 else "data/macro.json"
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
def url(u, t=40): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
def hist(s, days=260):
    st = (today - datetime.timedelta(days=days)).isoformat()
    u = f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={st}&endDate={today.isoformat()}"
    for _ in range(3):
        try:
            q = sorted(json.loads(url(u)), key=lambda r: r["Date"])
            return s, [(r["Date"][:10], r["Close"], r["Close"] * r["Volume"]) for r in q if r["Close"]]
        except Exception: pass
    return s, []
out = {"asof": today.isoformat(), "at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
# Brent
try:
    rows = [r for r in csv.DictReader(io.StringIO(url("https://raw.githubusercontent.com/datasets/oil-prices/main/data/brent-daily.csv", 60).decode())) if r["Price"]]
    q = [(r["Date"], float(r["Price"])) for r in rows[-80:]]
    try:  # giá trực tuyến (CafeF, cập nhật trong ngày) vì bộ dữ liệu trên chậm khoảng 1 tuần
        import re as _re
        t = url("https://cafef.vn/du-lieu/hang-hoa.chn", 40).decode("utf-8", "ignore")
        m = _re.search(r'"material":"Dầu Brent","last":([\d.]+).*?"lastUpdate":"(\d{4}-\d{2}-\d{2})', t)
        if m and float(m.group(1)) > 0:
            q = [x for x in q if x[0] < m.group(2)] + [(m.group(2), float(m.group(1)))]
    except Exception as e: print("brent cafef lỗi", e)
    d0 = (datetime.date.fromisoformat(q[-1][0]) - datetime.timedelta(days=28)).isoformat()
    b20 = [x[1] for x in q if x[0] <= d0][-1]; p = [x[1] for x in q]
    out["brent"] = {"d": q[-1][0], "px": p[-1], "c20": round((p[-1] / b20 - 1) * 100, 1), "ma50": p[-1] > sum(p[-50:]) / 50}
except Exception as e: print("brent lỗi", e)
syms = sorted({s for k, v in G.items() if k != "Danh mục theo dõi" for s in v})
with ThreadPoolExecutor(8) as ex: H = dict(ex.map(hist, syms + ["VNINDEX"]))
v = H.get("VNINDEX") or []
T_ = today.isoformat(); DONG = bool(v) and v[-1][0] == T_ and __import__("chot").chot(T_, v[-1][1])   # phiên hôm nay đã chốt giá thì phần hiển thị tính cả hôm nay
da = lambda q: [x for x in q if x[0] < T_ or DONG]
w_ = da(v) or v
v = [x for x in v if x[0] < T_] or v
if len(w_) > 50:
    c = [x[1] for x in w_]
    out["vni"] = {"d": w_[-1][0], "px": c[-1], "c20": round((c[-1] / c[-21] - 1) * 100, 1), "ma50": round(sum(c[-50:]) / 50, 1), "up": c[-1] > sum(c[-50:]) / 50}
grp, stk = [], []
for k, ss in G.items():
    if k == "Danh mục theo dõi": continue
    r = []
    for s in ss:
        q = da(H.get(s) or [])
        if len(q) < 25: continue
        liq = sum(x[2] for x in q[-20:]) / 20 / 1e9
        r10, r20 = q[-1][1] / q[-11][1] - 1, q[-1][1] / q[-21][1] - 1
        ma20 = q[-1][1] >= sum(x[1] for x in q[-20:]) / 20
        if liq >= 1: r.append(r10); stk.append({"s": s, "g": k, "r20": round(r20 * 100, 1), "liq": round(liq, 1), "ma20": ma20, "px": q[-1][1]})
    if len(r) >= 2: grp.append({"g": k, "r10": round(sum(r) / len(r) * 100, 1), "n": len(r)})
grp.sort(key=lambda x: -x["r10"]); out["groups"] = grp
stk = [x for x in stk if x["r20"] > 0 and x["ma20"]]; stk.sort(key=lambda x: -x["r20"]); out["top"] = stk[:5]

# ---------- Phương pháp 2: 10 mã mạnh nhất TOÀN THỊ TRƯỜNG (lọc theo luật, không dùng danh sách chọn sẵn), chỉ khi VN-Index trên MA50, xét lại mỗi 5 phiên (backtest scripts/sector_t0_bt.py UNI=all MODE=stock N=10 VF=50) ----------
import os
NP = 10
GOF = {s: k for k, ss in G.items() if k != "Danh mục theo dõi" for s in ss}
if os.environ.get("MACRO_FULL"):
    try:
        lst = json.loads(url("https://api-finfo.vndirect.com.vn/v4/stocks?q=type:STOCK~status:LISTED&fields=code,floor&size=3000", 60))["data"]
        U = sorted({x["code"] for x in lst if len(x["code"]) == 3 and x["code"].isalpha()} - set(H))
        with ThreadPoolExecutor(12) as ex: H.update(dict(ex.map(lambda s: hist(s, 60), U)))
    except Exception as e: print("toàn thị trường lỗi", e)

VS = [x[0] for x in v]                      # các phiên đã đóng cửa
VCL = {x[0]: x[1] for x in v}
def pick(d):
    i = VS.index(d)
    if i < 50: return None, []
    c = [VCL[VS[j]] for j in range(i - 49, i + 1)]
    if c[-1] < sum(c) / 50: return False, []
    cs = []
    for s in H:
        if s == "VNINDEX": continue
        q = [x for x in H.get(s) or [] if x[0] <= d]
        if len(q) < 22 or q[-1][0] != d: continue
        liq = sum(x[2] for x in q[-21:-1]) / 20 / 1e9
        r20 = q[-1][1] / q[-21][1] - 1
        if liq >= 1 and r20 > 0: cs.append({"s": s, "g": GOF.get(s, ""), "r20": round(r20 * 100, 1), "liq": round(liq, 1), "px": q[-1][1]})
    cs.sort(key=lambda x: -x["r20"]); return True, cs[:NP]
ANC = "2026-01-02"
reb = [d for i, d in enumerate([x for x in VS if x >= ANC]) if i % 5 == 0]
# phiên giao dịch tiếp theo (hôm nay nếu là ngày làm việc)
nxt = today.isoformat() if today.weekday() < 5 else None
pp2 = {"reb": None}
if reb:
    last = reb[-1]; prev = reb[-2] if len(reb) > 1 else None
    n_after = len([x for x in VS if x > last])          # số phiên đã qua kể từ lần xét
    ok, cur = pick(last); _, old = pick(prev) if prev else (None, [])
    # lệnh xét lại được đặt ATC phiên kế tiếp sau ngày có dữ liệu chọn mã
    act = n_after == 0                                   # hôm nay là phiên thực hiện
    pp2 = {"reb": last, "act": act, "ok": ok, "next_in": 5 - n_after if n_after < 5 else 0,
           "hold": cur, "drop": [x for x in old if x["s"] not in {c["s"] for c in cur}] if act else [],
           "new": [c["s"] for c in cur if c["s"] not in {x["s"] for x in old}] if act else [],
           "since": {}}
    # ngày bắt đầu cầm của từng mã đang giữ (tính ngược các lần xét)
    for c in cur:
        d0 = last
        for d in reversed(reb[:-1]):
            o, h = pick(d)
            if c["s"] in {x["s"] for x in h}: d0 = d
            else: break
        pp2["since"][c["s"]] = d0
if not os.environ.get("MACRO_FULL"):      # chạy 30 phút: giữ danh sách đã quét toàn thị trường buổi sáng
    try:
        o = json.load(open(OUT)).get("pp2") or {}
        if o.get("reb") == pp2.get("reb") and o.get("full"): pp2 = o
    except Exception: pass
else: pp2["full"] = 1
out["pp2"] = pp2
try:
    _o = json.load(open(OUT)).get("ai")
    if _o: out["ai"] = _o
except Exception: pass
# Mùa vụ: cặp nhóm–tháng mạnh 2016–2021 và vẫn vượt VN-Index 2022–2026 (backtest scripts/season_bt.py)
SEA = {2: [("Đường mía", "+2,4%")], 3: [("Phân bón & hóa chất", "+2,5%"), ("Chăn nuôi", "+1,7%")], 6: [("Thủy sản", "+3,5%"), ("Dịch vụ hàng không", "+3,0%")], 9: [("Dầu khí thượng nguồn", "+3,5%")]}
out["season"] = SEA.get(today.month, [])

# ---------- Chuyên gia tự tổng hợp: tin vĩ mô/thế giới (CafeF RSS) + giá nhóm → nhận định ----------
import re, html as H_
from email.utils import parsedate_to_datetime
news = []
for f in ["vi-mo-dau-tu", "tai-chinh-quoc-te", "thi-truong-chung-khoan"]:
    try:
        x = url(f"https://cafef.vn/{f}.rss").decode("utf-8", "replace")
        for it in re.findall(r"<item>(.*?)</item>", x, re.S):
            ti = re.search(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", it, re.S); dd = re.search(r"<pubDate>(.*?)</pubDate>", it)
            ln = re.search(r"<link>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</link>", it, re.S)
            try: d = parsedate_to_datetime(dd.group(1)).date()
            except Exception: continue
            if (today - d).days <= 3 and ti: news.append({"t": " ".join(H_.unescape(ti.group(1)).split()), "u": ln.group(1).strip() if ln else ""})
    except Exception as e: print("rss lỗi", f, e)
# Chủ đề → nhóm hưởng lợi (+) / bị ảnh hưởng (−)
TH = [
 ("Xung đột Trung Đông / chiến tranh → rủi ro giá dầu", r"iran|israel|trung đông|houthi|biển đỏ|eo biển hormuz|opec|chiến tranh|xung đột vũ trang|tấn công", ["Dầu khí thượng nguồn", "Vận tải biển", "Phân bón & hóa chất"], ["Dịch vụ hàng không"]),
 ("Giá dầu", r"giá dầu|dầu thô|brent|wti", ["Dầu khí thượng nguồn", "Vận tải biển"], ["Dịch vụ hàng không"]),
 ("Fed / lãi suất giảm", r"(fed|ngân hàng trung ương|nhnn|lãi suất).{0,40}(hạ|giảm|cắt)", ["Khu công nghiệp", "Đá & VLXD"], []),
 ("Fed / lãi suất tăng", r"(fed|ngân hàng trung ương|nhnn|lãi suất).{0,40}(tăng|nâng)", [], ["Khu công nghiệp"]),
 ("Đầu tư công / hạ tầng", r"cao tốc|vành đai|đầu tư công|sân bay|đường sắt|giải ngân", ["Đá & VLXD", "Dịch vụ hàng không"], []),
 ("Thuế quan / thương mại Mỹ", r"thuế quan|thuế đối ứng|chống bán phá giá|trump.{0,30}thuế", [], ["Thủy sản", "Dệt may & sợi", "Gỗ"]),
 ("FDI / khu công nghiệp", r"\bfdi\b|vốn ngoại|khu công nghiệp|nhà máy.{0,30}(lớn|tỷ usd)", ["Khu công nghiệp"], []),
 ("Cao su", r"cao su", ["Cao su tự nhiên"], []),
 ("Phân bón / ure", r"phân bón|\bure\b|urê", ["Phân bón & hóa chất"], []),
 ("Cước vận tải / container", r"cước (vận tải|tàu|container)|container", ["Vận tải biển", "Cảng biển"], []),
 ("Điện / năng lượng", r"giá điện|\bevn\b|dppa|thủy điện|điện gió|điện mặt trời", ["Điện tái tạo & thủy điện"], []),
 ("Thủy sản / cá tra / tôm", r"cá tra|tôm|thủy sản", ["Thủy sản"], []),
 ("Dệt may / đơn hàng", r"dệt may|đơn hàng", ["Dệt may & sợi"], []),
 ("Khối ngoại mua ròng", r"khối ngoại.{0,20}mua ròng", [], []),
 ("Khối ngoại bán ròng", r"khối ngoại.{0,20}bán ròng", [], []),
 ("Dịch bệnh", r"dịch bệnh|mers|covid|đại dịch|cúm", ["Dược phẩm"], ["Dịch vụ hàng không"]),
]
R10 = {x["g"]: x["r10"] for x in grp}
hits = []
for name, rx, plus, minus in TH:
    m = [n for n in news if re.search(rx, n["t"].lower())]
    if m: hits.append({"th": name, "n": len(m), "ex": m[0]["t"], "u": m[0]["u"], "plus": plus, "minus": minus})
hits.sort(key=lambda h: -h["n"])
ex, focus, avoid = [], [], []
if (out.get('brent') or {}).get('c20', 0) < -5: avoid += ['Phân bón & hóa chất', 'Cao su tự nhiên']
vn = lambda v: f'{v:+.1f}%'.replace('.', ',')
vu = out.get("vni", {}).get("up"); b = out.get("brent") or {}
ex.append("Thị trường " + ("thuận (VN-Index trên MA50): được cầm thêm mã ngách mạnh + lướt T+0." if vu else "chưa thuận (VN-Index dưới MA50): giữ tỷ trọng thấp, ưu tiên Lướt cổ tức + T+0, không đuổi nhóm ngách."))
for h in hits[:5]:
    conf = [g for g in h["plus"] if R10.get(g, -9) > 0 and g not in avoid]; weak = [g for g in h["plus"] if R10.get(g, 0) <= 0 and g in R10]
    s = f"Tin {h['th'].lower()} ({h['n']} bài, vd: “{h['ex'][:70]}”)"
    if conf: s += f" → giá đã xác nhận ở {', '.join(f'{g} ({vn(R10[g])})' for g in conf)}: đáng chú ý."; focus += conf
    elif weak: s += f" → {', '.join(weak)} chưa tăng theo: chỉ theo dõi, chờ giá xác nhận."
    if h["minus"]: s += f" Bất lợi cho {', '.join(h['minus'])}."; avoid += h["minus"]
    if "Khối ngoại mua" in h["th"]: s += " Dòng tiền ngoại hỗ trợ thị trường chung."
    if "Khối ngoại bán" in h["th"]: s += " Áp lực bán từ khối ngoại."
    ex.append(s)
if b.get("c20", 0) > 5: focus += ["Cao su tự nhiên", "Phân bón & hóa chất"]; ex.append(f"Brent {vn(b['c20'])}/20 phiên → tháng tới Cao su, Phân bón hay chạy theo (backtest +2–3%).")
if b.get("c20", 0) < -5: ex.append(f"Brent {vn(b['c20'])}/20 phiên → tháng tới tránh dồn Phân bón, Cao su.")
focus = [g for g in dict.fromkeys(focus) if g not in avoid]
top = [g["g"] for g in grp[:3] if g["r10"] > 0 and g["g"] not in avoid]
if vu: focus = list(dict.fromkeys(focus + top))
ex.append("Kết luận: " + ("tập trung " + ", ".join(focus[:3]) if focus and vu else "đứng ngoài nhóm ngách, chỉ Lướt cổ tức + T+0" if not vu else "chưa có nhóm nổi bật") + (f"; tránh {', '.join(dict.fromkeys(avoid))}" if avoid else "") + ".")
CH = {
 "Xung đột Trung Đông / chiến tranh → rủi ro giá dầu": "nguồn cung dầu bị đe dọa → Brent tăng → 1–3 tháng: giá xăng, cước vận tải, CPI tăng → NHNN khó hạ lãi suất → có lợi dầu khí thượng nguồn, vận tải biển; bất lợi hàng không (nhiên liệu ~35% chi phí), nhựa, ngân hàng/BĐS nếu lãi suất nhích lên",
 "Giá dầu": "giá dầu là đầu vào của cả nền kinh tế → dầu tăng: lạm phát, chi phí logistics tăng, lợi nhuận ngành dùng nhiều nhiên liệu co lại sau 1 quý; dầu giảm: ngược lại, mở dư địa giảm lãi suất",
 "Fed / lãi suất giảm": "lãi suất thế giới giảm → USD yếu → áp lực tỷ giá giảm → NHNN có dư địa nới lỏng → 3–6 tháng: tín dụng tăng, chi phí vốn giảm → BĐS, KCN, VLXD, chứng khoán hưởng lợi rõ nhất",
 "Fed / lãi suất tăng": "USD mạnh → tỷ giá chịu áp lực → NHNN hút tiền, lãi suất liên ngân hàng tăng → 1–3 tháng: khối ngoại bán, nhóm vay nợ nhiều (BĐS, KCN) bị định giá lại",
 "Đầu tư công / hạ tầng": "giải ngân dự án → 3–12 tháng: sản lượng đá, nhựa đường, thép, xi măng tăng → doanh thu nhà thầu, đá xây dựng ghi nhận dần theo quý; giá thường chạy trước KQKD 1 quý",
 "Thuế quan / thương mại Mỹ": "Mỹ là thị trường xuất khẩu lớn nhất → thuế tăng làm biên lợi nhuận và đơn hàng thủy sản, dệt may, gỗ giảm 1–2 quý sau; ngược lại nếu được miễn/giảm thuế thì nhóm này bật mạnh",
 "FDI / khu công nghiệp": "vốn FDI đăng ký → 6–18 tháng: thuê đất KCN tăng, sau đó điện, cảng, logistics ăn theo khi nhà máy đi vào hoạt động",
 "Cao su": "giá cao su tự nhiên đi theo dầu (cao su tổng hợp làm từ dầu) và nhu cầu lốp xe Trung Quốc → giá cao su tăng phản ánh vào lợi nhuận DN cao su 1 quý sau",
 "Phân bón / ure": "giá urê theo giá khí và mùa vụ → giá tăng trước vụ Đông Xuân/Hè Thu → lợi nhuận DN phân bón quý kế tiếp",
 "Cước vận tải / container": "cước tăng → doanh thu chủ tàu tăng ngay, cảng hưởng lợi theo sản lượng; nhà xuất khẩu chịu chi phí cao hơn",
 "Điện / năng lượng": "cơ chế giá điện/DPPA → dòng tiền ổn định hơn cho điện tái tạo; thủy văn thuận lợi (La Nina) → thủy điện lãi lớn trong mùa mưa",
 "Thủy sản / cá tra / tôm": "giá xuất khẩu và đơn hàng Mỹ/EU/Trung Quốc → biên lợi nhuận DN thủy sản thay đổi sau 1–2 quý",
 "Dệt may / đơn hàng": "đơn hàng phục hồi → doanh thu dệt may tăng 1–2 quý sau; phụ thuộc tồn kho của nhà bán lẻ Mỹ",
 "Dịch bệnh": "dịch lan rộng → du lịch, hàng không giảm ngay; dược, thiết bị y tế tăng cầu",
}
for h in hits:
    if CH.get(h["th"]): h["ch"] = CH[h["th"]]
out["long"] = [f"{h['th']}: {h['ch']}." for h in hits[:4] if h.get("ch")]
if b.get("c20", 0) < -5: out["long"].insert(0, "Dầu giảm mạnh: 1–2 kỳ điều hành xăng giảm giá → CPI hạ → NHNN giữ được lãi suất thấp → 3–6 tháng: ngân hàng, BĐS, hàng không, vận tải hưởng lợi; dầu khí thượng nguồn, phân bón, cao su kém.")
if b.get("c20", 0) > 5: out["long"].insert(0, "Dầu tăng mạnh: chi phí đầu vào và lạm phát tăng → lãi suất khó giảm → 3–6 tháng: dầu khí, cao su, phân bón lợi; hàng không, nhựa, vận tải bộ chịu chi phí.")
out["news"] = news[:80]
# PP1 · tiền nhàn rỗi theo giá hàng hóa (backtest: khí +5%/20 phiên → Phân bón; Brent +5% → Cao su, Vận tải biển; Brent −5% → Nhựa;
# 4 mã tăng mạnh nhất 20 phiên, thanh khoản ≥ 1 tỷ; bán hết khi VN-Index dưới MA10). Ghép vào PP1: 2022+ +137 → +163%/năm, sụt giữ −15%.
try:
    import re as _re
    try: _cf = url("https://cafef.vn/du-lieu/hang-hoa.chn", 40).decode("utf-8", "ignore")
    except Exception: _cf = ""
    def _c20(csvu, name):
        rows = [r for r in csv.reader(io.StringIO(url(csvu, 60).decode())) if r and r[0][:1].isdigit() and r[1]]
        q = [(r[0], float(r[1])) for r in rows[-60:]]
        m = _re.search(r'"material":"' + name + r'","last":([\d.]+).*?"lastUpdate":"(\d{4}-\d{2}-\d{2})', _cf)
        if m and float(m.group(1)) > 0: q = [x for x in q if x[0] < m.group(2)] + [(m.group(2), float(m.group(1)))]
        d0 = (datetime.date.fromisoformat(q[-1][0]) - datetime.timedelta(days=28)).isoformat()   # 20 phiên ≈ 28 ngày lịch (bộ CSV chậm ~1 tuần, không đếm theo dòng)
        return round((q[-1][1] / [x[1] for x in q if x[0] <= d0][-1] - 1) * 100, 1), q[-1][1]
    cb, pb = _c20("https://raw.githubusercontent.com/datasets/oil-prices/main/data/brent-daily.csv", "Dầu Brent")
    cg, pg = _c20("https://raw.githubusercontent.com/datasets/natural-gas/main/data/daily.csv", "Khí Tự nhiên")
    act = (["Phân bón & hóa chất"] if cg >= 5 else []) + (["Cao su tự nhiên", "Vận tải biển"] if cb >= 5 else []) + (["Nhựa"] if cb <= -5 else [])
    vc = [x[1] for x in v]; v10 = len(vc) >= 10 and vc[-1] >= sum(vc[-10:]) / 10
    cand = []
    for g in act:
        for s_ in G.get(g, []):
            h = [x for x in (H.get(s_) or []) if x[0] < today.isoformat()] or (H.get(s_) or [])
            if len(h) > 21 and sum(x[2] for x in h[-20:]) / 20 >= 1e9: cand.append({"s": s_, "g": g, "r20": round((h[-1][1] / h[-21][1] - 1) * 100, 1), "px": h[-1][1]})
    cand.sort(key=lambda x: -x["r20"])
    out["hh"] = {"brent": cb, "brent_px": pb, "gas": cg, "gas_px": pg, "act": act, "v10": v10, "picks": cand[:4] if v10 else []}
    # Sổ hàng hóa: mã đang giữ (held), mã giữ đầu ngày đổi (prev), ngày đổi (chg) -> trang báo MUA/BÁN đúng như máy báo (alert.py)
    try: _o = json.load(open(OUT)).get("hh") or {}
    except Exception: _o = {}
    T_ = today.isoformat(); _ln = False
    try: _E = json.load(open("data/earn.json")); _ln = bool(_E.get("picks")) and _E.get("buy", "9") <= T_ < _E.get("sell", "0")   # đang cầm lãi đột biến: tiền nhàn rỗi không sang hàng hóa
    except Exception: pass
    held = [] if _ln else [c["s"] for c in out["hh"]["picks"]]
    oh = _o["held"] if "held" in _o else [c["s"] for c in _o.get("picks") or []]
    if sorted(held) != sorted(oh): prv, chg = (_o.get("prev") or [] if _o.get("chg") == T_ else oh), T_
    else: prv, chg = _o.get("prev") or [], _o.get("chg")
    out["hh"].update(held=held, prev=prv, chg=chg, ln=_ln)
except Exception as e: print("hh lỗi", e)
out["expert"] = ex; out["themes"] = hits[:8]
json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False)[:800])
