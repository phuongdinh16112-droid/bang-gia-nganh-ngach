# Phòng Tin & Phân tích: ghép tin gốc (data/tin_cat.json do 6 máy Săn tin gom), lãi quý tăng mạnh (data/earn.json → wide),
# cổ tức/thưởng lớn (data/scout.json) và dòng tiền (CafeF: khối lượng, giá đã chạy) -> data/analyst.json.
# Tin chỉ để chọn mã cần mổ xẻ; kết luận từng mã do scripts/review.py chấm từ báo cáo tài chính (6 câu, đã kiểm trên dữ liệu 2016–2026).
# Backtest 2016–2026: mua theo tin mà không chấm thì thua VN-Index ở 2022+. Đây là NHẬN ĐỊNH để anh tự quyết, không phải lệnh.
import json, os, sys, time, datetime, statistics, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ghnote, review
from khuyen import y as nao_
from groups import UA
NOW = datetime.datetime.now(datetime.timezone.utc); today = (NOW + datetime.timedelta(hours=7)).date(); T = today.isoformat()
OUT = sys.argv[1] if len(sys.argv) > 1 else "data/analyst.json"
def load(f, d):
    try: return json.load(open(f))
    except Exception: return d
CAT, EARN, SCT, old = load("data/tin_cat.json", {}), load("data/earn.json", {}), load("data/scout.json", {}), load(OUT, {})
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
        except Exception: time.sleep(1 + 2 * i)
    return None
P = {}   # mã -> {"sc", "why": [[ngày, mô tả, link, điểm]]}
def vn(x, k=1):   # số kiểu Việt: 1.028,1
    t = f"{x:,.{k}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    return t[:-2] if k == 1 and t.endswith(",0") else t
def add(s, d, desc, w, u="", k=""):
    x = P.setdefault(s, {"sc": 0, "why": [], "k": {}})
    k = k or desc; n = x["k"].get(k, 0)
    if n >= 2: return   # cùng một loại tin tính tối đa 2 lần
    x["k"][k] = n + 1; x["sc"] += w; x["why"].append([d, desc, u, w])
import re
_DONE = re.compile(r"^(đã phát hành|báo cáo kết quả|thông báo kết quả|kết quả)|thông qua kết quả", re.I)
def past(t):   # sự kiện đã xong: ngày GDKHQ đã qua, hoặc là thông báo kết quả
    m = re.search(r"(\d{1,2})[./](\d{1,2})[./](\d{4}),? ngày GDKHQ", t)
    return bool(_DONE.search(t.split(":", 1)[-1].strip())) or bool(m and f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" <= T)
_ESOP = re.compile(r"người lao động|ESOP|lựa chọn|người nội bộ|điều chỉnh", re.I)
_RIGHT = re.compile(r"chào bán|bán ưu đãi|quyền mua|ra công chúng|riêng lẻ", re.I)
def bonw(t):   # cổ thưởng/cổ tức cổ phiếu: in thêm giấy không tạo tiền thật -> chỉ tính khi tỷ lệ >= 30%; ESOP, quyền mua, thủ tục: 0
    if _ESOP.search(t): return 0
    h = _RIGHT.split(t)[0]   # phần trước quyền mua/chào bán
    if not re.search(r"thưởng|cổ tức bằng cổ phiếu|cổ tức năm \d+ bằng cổ phiếu|nguồn vốn chủ sở hữu", h, re.I): return 0
    r = [int(y) / int(x) * 100 for x, y in re.findall(r"(?:tỷ lệ|tỉ lệ)\s*(\d+)\s*:\s*(\d+)", h) if int(x)]
    return 1.5 if r and max(r) >= 30 else 0 if r else 0.75
TX = {}   # giao dịch nội bộ/cổ đông lớn: mã -> {(người, chiều): [số cp, ngày, tiêu đề, link, thành CĐL]}; chấm theo tiền ròng sau khi có giá
_TX = re.compile(r"^(.*?)\s+(?:đăng ký|đã)\s+(mua|bán)\s+([\d.,]+)\s*(?:cp|cổ phiếu|ccq)", re.I)
for s, L in (CAT.get("c") or {}).items():
    for d, tg, w, desc, t, u in L:
        if w > 0 and past(t): continue
        b = t.split(":", 1)[-1].strip()
        m = _TX.search(b) if tg in ("org", "ins", "esop", "sell") else None
        if m:
            k = (m.group(1).strip().lower(), m.group(2).lower()); n = int(re.sub(r"[.,]", "", m.group(3)) or 0)
            o = TX.setdefault(s, {}).get(k)
            if not o or n > o[0]: TX[s][k] = [n, d, b[:100], u, "trở thành CĐL" in b or "cổ đông lớn" in b.lower()]
            continue
        if tg == "bon": w = bonw(b)
        if w: add(s, d, b[:100], w, u, tg)   # lý do = tiêu đề văn bản gốc
for s, D in TX.items():   # điểm tạm để chọn mã xem dòng tiền; điểm thật tính theo giá trị ở dưới
    P.setdefault(s, {"sc": 0, "why": [], "k": {}})["sc"] += max(-2, min(2, sum(1 if k[1] == "mua" else -1 for k in D)))
for x in EARN.get("wide") or []:
    q = EARN.get("wq", "")
    add(x["s"], T, f"lãi {q} " + (f"lỗ sang lãi {vn(x['ni'])} tỷ" if x.get("tag") else f"+{vn(x['pg'], 0)}% ({vn(x['nib'])} → {vn(x['ni'])} tỷ)"), 3 if x.get("tag") or x["pg"] >= 200 else 2, "", "earn")
for x in SCT.get("items") or []:
    if x.get("ex"): continue
    if (x.get("dy") or 0) >= 15: add(x["s"], x["d"], f"Săn tin: cổ tức tiền ~{vn(x['dy'])}% giá trong văn bản ĐHCĐ/HĐQT", 2, x["u"], "scd")
    if (x.get("bon") or 0) >= 50: add(x["s"], x["d"], f"Săn tin: thưởng/cổ tức cổ phiếu {vn(x['bon'])}%", 1.5, x["u"], "scb")
cand = sorted((s for s, x in P.items() if x["sc"] >= 2.5), key=lambda s: -P[s]["sc"])[:50]
def flow(s):   # dòng tiền 60 phiên: thanh khoản, giá đã chạy, phiên nổ khối lượng (giá điều chỉnh)
    a = []
    for pg in (1, 2):
        r = get(f"https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol={s}&StartDate=&EndDate=&PageIndex={pg}&PageSize=30")
        try: a += r["Data"]["Data"]
        except Exception: break
    a = a[::-1]
    if len(a) < 25: return s, None
    C = [x.get("GiaDieuChinh") or x["GiaDongCua"] for x in a]; V = [x.get("GiaTriKhopLenh") or 0 for x in a]
    a20 = statistics.mean(V[-25:-5]) or 1e-9
    vr = max((V[k] / a20, (C[k] / C[k - 1] - 1) * 100) for k in range(len(a) - 5, len(a)))
    return s, {"lq": round(statistics.mean(V[-20:]), 2), "r5": round((C[-1] / C[-6] - 1) * 100, 1), "r20": round((C[-1] / C[-21] - 1) * 100, 1), "r60": round((C[-1] / C[0] - 1) * 100, 1),
               "vr": round(vr[0], 1), "vu": round(vr[1], 1), "hi": round((C[-1] / max(C) - 1) * 100, 1), "px": a[-1]["GiaDongCua"] * 1000}
with ThreadPoolExecutor(6) as ex: F = dict(ex.map(flow, cand))
items = []
for s in cand:
    x, f = P[s], F.get(s)
    if not f: continue
    D = TX.get(s) or {}; sc = x["sc"] - max(-2, min(2, sum(1 if k[1] == "mua" else -1 for k in D)))
    net = sum((1 if k[1] == "mua" else -1) * v[0] * f["px"] / 1e9 for k, v in D.items())   # tỷ đồng, mua trừ bán
    if D:
        tw = 2 if net >= 20 else 1 if net >= 5 else -2 if net <= -20 else -1 if net <= -5 else 0
        tw += 1 if any(v[4] and k[1] == "mua" and v[0] * f["px"] / 1e9 >= 5 for k, v in D.items()) else 0
        sc += tw
        for k, v in D.items():
            if v[0] * f["px"] / 1e9 >= 1: x["why"].append([v[1], f"{v[2]} (~{vn(v[0] * f['px'] / 1e9)} tỷ)", v[3], 0.1 if k[1] == "mua" else -0.1])   # chi tiết; điểm nằm ở dòng ròng
        if abs(net) >= 1: x["why"].append([T + "~", f"Nội bộ/cổ đông lớn {'mua' if net > 0 else 'bán'} ròng ~{vn(abs(net))} tỷ trong 30 ngày", "", tw])
    if not any(w > 0 for *_, w in x["why"]): continue
    fl = [f"thanh khoản ~{vn(f['lq'])} tỷ/phiên", f"20 phiên {'+' if f['r20'] > 0 else ''}{vn(f['r20'])}%"]
    if f["vr"] >= 3 and f["vu"] >= 3: sc += 1; fl.append(f"tiền vào mạnh (khối lượng gấp {vn(f['vr'])} lần)")
    if f["r20"] >= 30: sc -= 1.5; fl.append("đã chạy xa")
    items.append({"s": s, "sc": round(sc, 1), "why": sorted(x["why"], reverse=True)[:6], "fl": " · ".join(fl), "cap": round(f["lq"] * 0.2 * 3 * 1000), **f})
items = [z for z in items if z["sc"] >= 3]
# Mổ xẻ: mọi mã lãi quý tăng mạnh (quét nhanh, bỏ ngay mã lãi không từ kinh doanh chính) và mọi mã có tin đủ điểm
MK = load("data/market.json", {}); strong = bool(MK.get("px") and MK.get("ma50") and MK["px"] >= MK["ma50"])
news = [z["s"] for z in items]; codes = news + [x["s"] for x in EARN.get("wide") or [] if x["s"] not in news]
def rv(s):
    try: return s, review.review(s, today, full=s in news)
    except Exception as e: print("mổ xẻ lỗi", s, repr(e)[:80]); return s, None
with ThreadPoolExecutor(8) as ex: RV = dict(ex.map(rv, codes))
RISK = load("data/risk.json", {}); wn = lambda s: (RISK.get(s) or [None, None])[1]
have = {z["s"]: z for z in items}; q_ = EARN.get("wq", "")
for x in EARN.get("wide") or []:   # mã lãi thật mà chưa có tin nào khác
    r = RV.get(x["s"])
    if x["s"] in have or not r or "lq" not in r: continue
    have[x["s"]] = {"s": x["s"], "sc": 0, "why": [[T, f"lãi {q_}", "", 0]], "fl": f"thanh khoản ~{vn(r['lq'])} tỷ/phiên · 20 phiên {'+' if r['r20'] > 0 else ''}{vn(r['r20'])}%", "cap": round(r["lq"] * 0.2 * 3 * 1000), "lq": r["lq"], "r20": r["r20"], "r60": r["r60"], "r5": r["r5"], "px": r["px"]}
SIX = [{"s": x["s"], "pg": x["pg"] if not x.get("tag") else 1, "q": r["q"], "lq": r["lq"], "px": r["px"]} for x in EARN.get("wide") or [] for r in [RV.get(x["s"])] if r and sum(r["ok"]) == 6 and r.get("lq", 0) >= 2 and not wn(x["s"])]   # đạt đủ 6 câu: scripts/six.py lập lệnh
items = []
for s, z in have.items():
    r = RV.get(s); w = wn(s)
    z["v"] = review.verdict(r, z["lq"], strong, w); z["n"] = sum(r["ok"]) if r else 0; z["ok"] = r["ok"] if r else []; z["pe"] = r["pe"] if r else None; z["q"] = r["q"] if r else ""
    if z.get("r60") is None and r: z["r60"] = r.get("r60")   # chỉ để xếp nhóm trên trang (đã chạy ≥25% trong 60 phiên), không đổi kết luận z["v"] mà lệnh đang dùng
    z["ly"] = (["đang bị cảnh báo"] if w else []) + ((r["ly"] or r["tot"]) if r and z["v"] == "Bỏ" else (r["tot"] + r["ly"]) if r else ["ngân hàng hoặc thiếu báo cáo"])
    if z["v"] == "Khó mua bán": z["ly"].append(f"chỉ khớp ~{vn(z['lq'])} tỷ/phiên")
    if z["lq"] < 0.5: continue   # gần như không khớp lệnh
    if z["sc"] or z["v"] in ("Đáng mua", "Đạt, chờ VNI khoẻ", "Đã chạy xa", "Chờ thêm"): items.append(z)
rk = {"Đáng mua": 0, "Đạt, chờ VNI khoẻ": 0, "Đã chạy xa": 1, "Chờ thêm": 1, "Bỏ": 2, "Khó mua bán": 3, "Chưa chấm được": 4}
items.sort(key=lambda z: (rk[z["v"]], z["lq"] < 2, -z["n"], z["pe"] or 999))
# Theo dõi cổ đông lớn: tổ chức/CĐL, nội bộ mua bán 10 ngày gần nhất (tin gốc)
d10 = (today - datetime.timedelta(days=10)).isoformat()
cd = sorted(([d, s, tg, t, u] for s, L in (CAT.get("c") or {}).items() for d, tg, w, desc, t, u in L if d >= d10 and tg in ("org", "ins", "sell")), reverse=True)[:30]
# báo điện thoại: mã mới vào nhóm "Đáng mua" (mỗi mã 1 lần / 20 ngày, tối đa 3 tin / lượt)
sent = {k: v for k, v in (old.get("sent") or {}).items() if v >= (today - datetime.timedelta(days=20)).isoformat()}
topic = os.environ.get("NTFY_TOPIC"); n = 0
for z in items:
    if z["v"] != "Đáng mua" or z["s"] in sent or n >= 3 or not (topic or ghnote.on()): continue
    if nao_(z["s"], z.get("q")) == "thôi": continue   # Não đã đọc và bảo chờ hoặc bỏ: không nhắn trái lời
    du = nao_(z["s"], z.get("q")) == "mua"   # chưa đủ tám bước của luật 29 (scripts/khuyen.py) thì không được nói "đáng mua"
    title = f"Phân tích: {z['s']} đáng mua (đạt 6/6)" if du else f"Đọc báo cáo: {z['s']} qua đủ 6 câu, chờ Não đọc"
    body = "; ".join(z["ly"]) + f". Dòng tiền: {z['fl']}." + (f" Mua tối đa ~{z['cap']:,} tr trong 3 phiên.".replace(",", ".") + " Nhận định để anh tự quyết, chưa phải lệnh." if du else " Mới là chấm bằng số, chưa đọc bản gốc: chưa khuyên mua.")
    ok = False
    if topic:
        try:
            urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/", data=json.dumps({"topic": topic, "title": title, "message": body, "priority": 3, "tags": ["bulb"],
                                   "click": "https://phuongdinh16112-droid.github.io/bang-gia-nganh-ngach/#team"}).encode(), headers={"Content-Type": "application/json"}), timeout=20); ok = True
        except Exception as e: print("ntfy lỗi", e)
    else: ok = ghnote.send(title, body)
    if ok: sent[z["s"]] = T; n += 1
json.dump({"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "ncat": sum(len(v) for v in (CAT.get("c") or {}).values()), "nearn": len(EARN.get("wide") or []), "strong": strong, "nrv": sum(1 for v in RV.values() if v), "items": items[:24], "six": SIX, "cd": cd, "sent": sent},
          open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
print(f"Phân tích: {len(P)} mã có tin, {len(items)} nhận định:", [(z["s"], z["sc"], z["v"]) for z in items[:10]])
