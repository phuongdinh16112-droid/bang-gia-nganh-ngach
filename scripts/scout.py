# Nhân viên Săn tin: đọc văn bản gốc (tài liệu/nghị quyết ĐHCĐ, tờ trình, lấy ý kiến cổ đông, nghị quyết HĐQT) của các mã đủ thanh khoản,
# tìm cổ tức tiền hoặc thưởng cổ phiếu lớn bất thường (ví dụ TMB 11/2026: cổ tức tiền 241% mệnh giá ≈ 93% giá, thưởng 183%) -> data/scout.json, báo điện thoại.
# Chuyện hiếm, không đủ mẫu để backtest thành lệnh: đây là tin để anh tự quyết, không phải lệnh tự động.
import json, re, os, sys, html, time, shutil, tempfile, subprocess, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
from groups import UA
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ghnote   # chưa có khóa ntfy thì báo qua app GitHub
from doctien import *   # bộ đọc số tiền dùng chung, có soát chéo
from doctien import N_
import catalyst   # phân loại tin gốc thành chất xúc tác (Phòng Tin & Phân tích)
# Chia việc: SHARD=i/N -> máy thứ i chỉ đọc mã thứ i, i+N, ... rồi ghi phần việc ra OUT; MERGE=thư mục -> gộp các phần, phân tích, báo điện thoại
SHARD, MERGE = os.environ.get("SHARD"), os.environ.get("MERGE")
OUT = sys.argv[1] if len(sys.argv) > 1 else "data/scout.json"
NOW = datetime.datetime.now(datetime.timezone.utc); VN = NOW + datetime.timedelta(hours=7); today = VN.date()
DYMIN, BONMIN, MAXDOC = 15, 50, int(os.environ.get("MAXDOC", "45"))
old = {}
try: old = json.load(open(OUT))
except Exception: pass
CF = "data/scout_cache.json" if SHARD else os.path.join(os.path.dirname(OUT) or ".", "scout_cache.json")   # máy đọc ghi phần việc ra /tmp nhưng sổ đã đọc nằm ở data/ (28/12/2026: tìm nhầm trong /tmp nên TMB không bao giờ được đọc lại)
try: cache = json.load(open(CF))   # url văn bản -> kết quả đã đọc (không đọc lại)
except Exception: cache = {}
AGAIN = {u: v for u, v in cache.items() if v.get("v") != VER}; cache = {u: v for u, v in cache.items() if u not in AGAIN}   # văn bản đọc bằng bản cũ ra 0 đồng thì đọc lại một lần (28/12/2026: bản quét có chữ ký điện tử từng bị bỏ qua)
since = (today - datetime.timedelta(days=int(os.environ.get("DAYS", "10")))).isoformat()
since_c = (today - datetime.timedelta(days=30)).isoformat(); CAT = {}; GD = {}   # GD: GDKHQ cổ tức tiền sắp tới theo CafeF, nguồn thứ hai cho signals.py; CAT: tin xúc tác 30 ngày: mã -> [[ngày, loại, điểm, mô tả, tiêu đề, link]]
def get(u, raw=True, t=40):
    for i in range(3):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
            return b if raw == "b" else b.decode("utf-8", "replace") if raw else json.loads(b)
        except Exception: time.sleep(1 + 2 * i)
    return None
try:   # toàn thị trường: mọi cổ phiếu HOSE, HNX, UPCoM
    U = [] if MERGE else sorted(x["stock_code"] for x in get("https://bgapidatafeed.vps.com.vn/getlistallstock", raw=False) if x.get("type") == "S" and re.fullmatch(r"[A-Z0-9]{3}", x.get("stock_code") or ""))
except Exception: U = []
if len(U) < 1000 and not MERGE: U = sorted(set(U) | set(json.load(open("data/qend_uni.json"))) | set((json.load(open("data/base.json")).get("base") or {})))
if os.environ.get("ONLY"): U = os.environ["ONLY"].split(",")
if SHARD: _i, _n = map(int, SHARD.split("/")); U = U[_i::_n]
DOCT = re.compile(r"(tài liệu|nghị quyết|tờ trình|biên bản|thông báo mời họp).{0,50}(đại hội|đhđcđ|đhcđ)|lấy ý kiến cổ đông|(nghị quyết|quyết định|quyết nghị)( của)? (hđqt|hội đồng quản trị).{0,80}(cổ tức|phân phối lợi nhuận|chia lợi nhuận|lợi nhuận còn lại|phát hành|tăng vốn)|phương án.{0,40}(cổ tức|phát hành cổ phiếu)", re.I)
def docs(s):
    p = get(f"https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx?symbol={s}&floorID=0&configID=0&PageIndex=1&PageSize=40&Type=1") or ""
    out = []
    for m in re.finditer(r'timeTitle">([^<]+)</span>.*?href="([^"]+)" title="(.*?)">', p, re.S):
        try: d = datetime.datetime.strptime(m.group(1).strip(), "%d/%m/%Y %H:%M").date().isoformat()
        except ValueError: continue
        t = " ".join(html.unescape(m.group(3)).split()); h = m.group(2)
        g = re.search(r"(\d{1,2})[./](\d{1,2})[./](\d{4}),? ngày GDKHQ", t); c = re.search(r"(?:tiền mặt|bằng tiền)[^()]*\(\s*([\d.,]+)\s*đ", t)
        if g and c:   # "PAT:30.12.2026, ngày GDKHQ trả cổ tức bằng tiền mặt (6.000đ/cp)", mã HOSE: "GEE: 29.12.2026, ngày GDKHQ tạm ứng cổ tức năm 2026 (đợt 3) bằng tiền (500 đ/cp)"; ngày sai kiểu 29.2.2026 thì bỏ
            try:
                v_ = num(c[1].rstrip(".,")); x_ = datetime.date(int(g[3]), int(g[2]), int(g[1])).isoformat()
                if x_ >= (today - datetime.timedelta(days=3)).isoformat() and [d, v_] not in GD.setdefault(s + ":" + x_, []): GD[s + ":" + x_].append([d, v_])
            except ValueError: pass
        if d >= since_c:
            for tg in catalyst.tags(s, t): CAT.setdefault(s, []).append([d, tg[0], tg[1], tg[2], t[:140], (h if h.startswith("http") else "https://cafef.vn" + h).split("?")[0]])
        if d >= since and "/du-lieu/" in h and DOCT.search(t):
            out.append((s, d, t, (h if h.startswith("http") else "https://cafef.vn" + h).split("?")[0]))
    return out
with ThreadPoolExecutor(int(os.environ.get("LTH", "8"))) as ex: D = [x for l in ex.map(docs, U) for x in l]
_u = set(U); _d = {x[3] for x in D}; D += [(v["s"], v["d"], v["t"], u) for u, v in AGAIN.items() if v["s"] in _u and u not in _d]
if MERGE: cache = {**AGAIN, **cache}   # máy đọc nào lỗi thì giữ kết quả cũ, lượt sau đọc lại
scan = len(U)
HAVE = all(shutil.which(x) for x in ("pdftotext", "pdftoppm", "tesseract"))
def ocr_pdf(b):
    with tempfile.TemporaryDirectory() as td:
        f = os.path.join(td, "a.pdf"); open(f, "wb").write(b)
        try: t = subprocess.run(["pdftotext", "-l", "60", f, "-"], capture_output=True, timeout=90).stdout.decode("utf-8", "replace")
        except Exception: t = ""
        if not HAVE or (len(re.findall(r"cổ|của|được|công ty", t.lower())) >= 8 and len(t.split()) >= 80 * min(40, t.count("\f") or 1)): return t   # bản quét chỉ có chữ của chữ ký điện tử thì vẫn phải OCR
        try:   # bản scan: OCR tiếng Việt 30 trang đầu
            subprocess.run(["pdftoppm", "-r", "150", "-gray", "-f", "1", "-l", "40", f, os.path.join(td, "p")], timeout=240, check=True)
            ims = sorted(os.path.join(td, x) for x in os.listdir(td) if x.startswith("p"))
            run = lambda im: subprocess.run(["tesseract", im, "-", "-l", "vie"], capture_output=True, timeout=120, env={**os.environ, "OMP_THREAD_LIMIT": "1"}).stdout.decode("utf-8", "replace")
            with ThreadPoolExecutor(2) as ex: return "\n".join(ex.map(run, ims))
        except Exception: return t
HO, HID = "https://api.hsx.vn/", {}
def hose(s, d, t):   # tệp ở CafeF hỏng thì lấy văn bản gốc ở Sở HOSE: cùng mã, lệch tối đa 4 ngày, tiêu đề giống nhất
    try:
        if not HID: HID.update({x["code"]: x["id"] for x in json.loads(get(HO + "l/api/v1/1/securities/stock?pageIndex=1&pageSize=2000"))["data"]["list"]})
        if s not in HID: return []
        D0 = datetime.date.fromisoformat(d); w = lambda x: set(re.findall(r"\w+", x.lower())) - {s.lower()}; k = datetime.timedelta(days=4); best = (0, None)
        for x in json.loads(get(f"{HO}n/api/v1/1/news/securities/{HID[s]}/1?pageIndex=1&pageSize=50&startDate={D0 - k}&endDate={D0 + k}"))["data"]["list"]:
            a, b = w(x["title"]), w(t); g = len(a & b) / max(1, len(a | b))
            if abs((datetime.datetime.fromtimestamp(x["postedDate"], datetime.timezone.utc) + datetime.timedelta(hours=7)).date() - D0) <= k and g > best[0]: best = (g, x["id"])
        if best[0] < .6: return []
        return ["https://staticfile.hsx.vn" + urllib.parse.quote(m["filePath"].replace("~", "")) for m in json.loads(get(f"{HO}m/api/v1/1/mediafiles/1/{best[1]}?pageIndex=1&pageSize=9"))["data"]["list"] if m["filePath"].lower().endswith(".pdf")][:6]
    except Exception as e: print("Sở HOSE lỗi", s, type(e).__name__); return []
def read(u, s=None, d=None, t=""):
    p = get(u) or ""; F_ = re.findall(r"(?:https?:)?//((?:cafefnew|cafef1)\.mediacdn\.vn/download/[^\"'\s<>?]+?\.(?:pdf|PDF))", p); r = tep(F_, 0 if p else 1)
    if (r["hong"] or not F_) and s:   # tệp hỏng, hoặc trang CafeF không kèm tệp nào
        L = hose(s, d, t); r2 = tep([x[8:] for x in L], 0) if L else None
        if r2 and not r2["hong"]: r2["ngu"] = "HOSE"; return r2
    return r
def tep(FS_, hong):
    cash = bon = 0; snip = ep = ""; ch = 0; ng = ""; hoi = 0
    for f in list(dict.fromkeys("https://" + x for x in FS_))[:6]:
        b = get(f, raw="b", t=90)
        if not b or len(b) > 45e6: print("chưa đọc được tệp", f[-60:]); hong += 1; continue
        t_ = ocr_pdf(b); c, bo, sn = parse(t_); ep = ep or ep_(t_)
        if len(t_.split()) < 30: hong += 1
        elif hoi_(t_): hoi = 1
        if c > cash: cash, snip = c, sn; ch, ng = chac(t_, c)
        bon = max(bon, bo)
    return {"cash": round(cash, 2), "bon": round(bon, 1), "snip": snip, "hoi": int(hoi and not cash), "hong": hong, "ch": ch, "ng": ng, "v": VER, **({"ep": ep} if ep else {})}   # hoi: có nói trả cổ tức bằng tiền mà không thấy số tiền; hong: số tệp chưa đọc được
# đọc trước tài liệu/nghị quyết ĐHCĐ, tờ trình, lấy ý kiến cổ đông; trong cùng loại đọc văn bản mới nhất trước, còn lại để lượt sau
rk = lambda x: (0 if re.search(r"đại hội|đhđcđ|đhcđ|lấy ý kiến|tờ trình", x[2], re.I) else 1, "" if not x[1] else "".join(chr(255 - ord(c)) for c in x[1]))
new = sorted((x for x in D if x[3] not in cache), key=rk)[:MAXDOC]
with ThreadPoolExecutor(int(os.environ.get("RTH", "3"))) as ex:   # đọc 3 văn bản cùng lúc
    for (s, d, t, u), r in zip(new, ex.map(lambda x: read(x[3], x[0], x[1], x[2]), new)):
        n_ = AGAIN.get(u, {}).get("n", 0) + 1
        if r["hong"] and n_ < 3: r.update(v=0, n=n_)   # tệp chưa đọc được: lượt sau đọc lại, tối đa 3 lần
        cache[u] = {"s": s, "d": d, "t": t[:160], **r}
left, nread, ndocs = sum(1 for x in D if x[3] not in cache), len(new), len(D)
if SHARD:   # máy đọc: chỉ nộp phần việc, Não gộp sau
    json.dump({"new": {x[3]: cache[x[3]] for x in new}, "scan": scan, "docs": ndocs, "read": nread, "left": left, "cat": CAT, "gd": GD}, open(OUT, "w"), ensure_ascii=False)
    print(f"máy {SHARD}: {scan} mã, {ndocs} văn bản, đọc {nread}, còn {left}"); sys.exit(0)
if MERGE:   # gộp phần việc của các máy đọc
    scan = ndocs = nread = left = nm = 0
    for f in sorted(os.listdir(MERGE)) if os.path.isdir(MERGE) else []:
        try: P = json.load(open(os.path.join(MERGE, f)))
        except Exception: continue
        cache.update(P["new"]); CAT.update(P.get("cat") or {}); GD.update(P.get("gd") or {}); scan += P["scan"]; ndocs += P["docs"]; nread += P["read"]; left += P["left"]; nm += 1
    print(f"gộp {nm} máy đọc")
    if not nm:   # không máy nào nộp bài: giữ nguyên số cũ, chỉ ghi lại để Não báo lỗi (28/12/2026: từng xoá hết số của TMB, CLM về 0)
        old["m"] = 0; json.dump(old, open(OUT, "w"), ensure_ascii=False, separators=(",", ":")); sys.exit(1)
px, lq = {}, {}
try: DT_ = json.load(open("data/doctay.json"))   # văn bản Não đã đọc tay: {đường dẫn: {s, cash (% mệnh giá), n}}, số này thay số máy đọc
except Exception: DT_ = {}
for u, x in DT_.items():
    if u in cache: cache[u].update(cash=x["cash"], ch=9, ng="", hoi=0, hong=0)
try: TAY = json.load(open("data/canh_tay.json"))   # văn bản chỉ có trên trang công ty (CafeF đăng thiếu số tiền), đã đọc tay: [{s,d,cash (% mệnh giá),t,u,cho}]
except Exception: TAY = []
TAY = [x for x in TAY if x["d"] >= (today - datetime.timedelta(days=60)).isoformat()]
ser, lqm = {}, {}   # lqm: giá trị khớp trung vị 20 phiên (tỷ), không bị vài phiên đột biến kéo lên
def hist(s):   # giá đóng cửa thật (chưa điều chỉnh) 60 phiên và giá trị khớp TB 20 phiên (tỷ), nguồn CafeF
    try:
        a = [r for pg in (1, 2) for r in json.loads(get(f"https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol={s}&StartDate=&EndDate=&PageIndex={pg}&PageSize=30"))["Data"]["Data"]]   # mỗi trang tối đa 30 phiên
        z = [(datetime.datetime.strptime(x["Ngay"], "%d/%m/%Y").date().isoformat(), x["GiaDongCua"] * 1000, x.get("GiaDieuChinh") or x["GiaDongCua"]) for x in a]
        return s, a[0]["GiaDongCua"] * 1000, sum(x.get("GiaTriKhopLenh") or 0 for x in a[:20]) / max(len(a[:20]), 1), z, sorted(x.get("GiaTriKhopLenh") or 0 for x in a[:20])[len(a[:20]) // 2]
    except Exception: return s, None, None, None, None
with ThreadPoolExecutor(6) as ex:
    for s_, p_, l_, z_, m_ in ex.map(hist, sorted({v["s"] for v in cache.values() if v.get("cash") or v.get("bon")} | {x["s"] for x in TAY})):
        if p_: px[s_], lq[s_], ser[s_], lqm[s_] = p_, round(l_, 2), z_, m_
def analyse(x):   # phân tích: giá đã chạy bao nhiêu từ ngày văn bản, mua tối đa bao nhiêu theo thanh khoản (10% giá trị khớp trung vị × 3 phiên, đúng mức đã kiểm định; trước 28/12/2026 là 20% trung bình)
    z = ser.get(x["s"]) or []; b = [r for r in z if r[0] <= x["d"]]; x["ex"] = False; x["run"] = None
    if b and z:
        x["run"] = round((z[0][2] / b[0][2] - 1) * 100, 1)   # giá điều chỉnh: không tính phần giảm do chia cổ tức/thưởng
        x["ex"] = abs((z[0][1] / b[0][1]) - (z[0][2] / b[0][2])) > 0.03   # giá thật lệch giá điều chỉnh: đã qua ngày chốt quyền
        x["r60"] = round((z[0][2] / z[-1][2] - 1) * 100, 1)   # đã chạy bao nhiêu trong 60 phiên, kể cả trước khi có văn bản
        if x.get("cash"): x["dy"] = round(x["cash"] * 100 / b[0][1] * 100, 1)   # tỷ suất theo giá ngày văn bản
    x["cap"] = round(lqm[x["s"]] * 0.1 * 3 * 1000) if lqm.get(x["s"]) is not None else None
    w = []
    if x["run"] is not None: w.append(f"giá {'+' if x['run'] > 0 else ''}{x['run']:g}% từ ngày văn bản" + (" · đã chạy nhiều" if x["run"] >= 20 else " · còn sớm" if x["run"] < 5 else ""))
    if x["ex"]: w.append("đã qua ngày chốt quyền")
    if x["cap"] is not None: w.append(f"mỗi 3 phiên khớp được ~{x['cap']:,} tr".replace(",", "."))
    x["an"] = " · ".join(w)
    x["pri"] = 1 if x["dy"] >= DYMIN and not x["ex"] and (x["run"] is None or x["run"] < 20) and (x.get("lq") or 0) >= 0.3 else 0
    return x
def tin(v):   # số tiền được phép dùng: đọc tay, hoặc khớp 2 cách ghi (hay 1 cách và đúng bằng thông báo chính thức) mà không có câu nghi
    if not v.get("cash") or v.get("ch", 0) >= 9: return True
    dg = any(abs(a[1] - v["cash"] * 100) <= max(1, v["cash"] * .1) for k_, L_ in {**(old.get("gd") or {}), **GD}.items() if k_.split(":")[0] == v["s"] for a in L_)
    return v.get("ch", 0) + dg >= 2 and (not v.get("ng") or dg)
keep = (today - datetime.timedelta(days=60)).isoformat()
cache = {u: v for u, v in cache.items() if v.get("d", "") >= keep}
full, cache = cache, {u: (v if tin(v) else {**v, "cash": 0, "chua": v["cash"]}) for u, v in cache.items()}   # số chưa chắc: không đưa vào tin, canh mua; chuyển sang đọc tay
items = []
for u, v in cache.items():
    p = px.get(v["s"]); dy = round(v["cash"] * 100 / p * 100, 1) if p and v.get("cash") else 0
    if dy >= DYMIN or v.get("bon", 0) >= BONMIN:
        items.append(analyse({"s": v["s"], "d": v["d"], "t": v["t"], "u": u, "cash": v["cash"], "dy": dy, "bon": v.get("bon", 0), "px": p, "lq": lq.get(v["s"]), "snip": v.get("snip", "")}))
items.sort(key=lambda x: x["d"], reverse=True); items.sort(key=lambda x: -x["pri"])   # ưu tiên trước, trong nhóm mới nhất trước
sent = set(old.get("sent") or [])
# Canh mua (chủ trang yêu cầu 28/12/2026): mã thanh khoản thấp cũng báo, KHÔNG phải lệnh, không ghi sổ. Văn bản ghi cổ tức tiền ≥10% giá, còn mua bán được, chưa qua ngày chốt, giá chưa chạy 20%.
# Kiểm định 2016–2026 (trừ 1,5% phí và trượt giá): mua sau văn bản gần nhất, bán trước GDKHQ: 2016–21 +2,3% (158 lần), từ 2022 +5,8% (109 lần); mua sau thông báo chính thức thì khoảng 0.
# Đo lại 28/12/2026 với đủ 3.625 văn bản, cả lần hụt: tiền từ 10% giá 28 lần, lệnh ở giữa -1,1%; từ 20% giá 6 lần, ở giữa +1,8%, trung bình -0,1%. Vì vậy chỉ là canh, không phải lệnh.
def sess(ex): return sum(1 for k in range(1, max(0, (datetime.date.fromisoformat(ex) - today).days)) if (today + datetime.timedelta(days=k)).weekday() < 5)
EXD = {}
for k in {**(old.get("gd") or {}), **GD}:
    a_, b_ = k.split(":")
    if b_ >= today.isoformat() and b_ < EXD.get(a_, "9"): EXD[a_] = b_
try:
    for e_ in json.load(open("data/signals.json"))["ev"]:
        if today.isoformat() <= e_["ex"] < EXD.get(e_["s"], "9"): EXD[e_["s"]] = e_["ex"]
except Exception: pass
canh = {}
for v in sorted([{**v, "u": u} for u, v in cache.items() if v.get("cash")] + TAY, key=lambda v: v["d"]):   # văn bản đầu tiên ghi số tiền lớn nhất
    s_ = v["s"]
    if not px.get(s_) or v["cash"] * 100 / px[s_] < 0.08: continue
    x = analyse({"s": s_, "d": v["d"], "t": v["t"], "u": v["u"], "cash": v["cash"], "dy": 0, "bon": 0, "px": px[s_], "lq": lq.get(s_), "cho": v.get("cho"), "exd": EXD.get(s_)})
    if x["dy"] < 10 or x["ex"] or (x["lq"] or 0) < 0.02 or (x["run"] or 0) >= 20 or (x["exd"] and sess(x["exd"]) < 3): continue
    if s_ not in canh or x["cash"] > canh[s_]["cash"]: canh[s_] = {k: x[k] for k in ("s", "d", "t", "u", "cash", "dy", "px", "lq", "run", "r60", "cap", "cho", "exd")}
# Não soát sót: văn bản nói trả cổ tức bằng tiền mà không thấy số tiền, tệp hỏng, hoặc đã có thông báo cổ tức lớn mà tài liệu họp trước đó đọc ra 0 đồng
_co = {}
for v in list(cache.values()) + TAY:
    if v.get("cash"): _co.setdefault(v["s"], []).append(v["d"])
near = lambda s, d: any(abs((datetime.date.fromisoformat(d) - datetime.date.fromisoformat(x)).days) <= 45 for x in _co.get(s, []))
_gd = {k.split(":")[0]: max(a[1] for a in v) for k, v in {**(old.get("gd") or {}), **GD}.items() if v}
sot = []
for u, v in cache.items():
    if v["d"] < since or v.get("cash") or near(v["s"], v["d"]): continue
    if v.get("chua") and px.get(v["s"]) and v["chua"] * 100 / px[v["s"]] < 0.05: continue   # nhỏ hơn 5% giá: không ảnh hưởng quyết định
    w = f"đọc ra {v['chua'] * 100:,.0f}đ, chưa chắc".replace(",", ".") + (f" ({v['ng']})" if v.get("ng") else "") if v.get("chua") else "có cổ tức tiền, không thấy số" if v.get("hoi") else "tệp chưa đọc được" if v.get("hong") else f"đã báo cổ tức {_gd[v['s']]:.0f}đ mà đọc ra 0" if _gd.get(v["s"], 0) >= 1000 and re.search(r"tài liệu|tờ trình|nghị quyết (?:đại hội|đhđcđ|đhcđ)", v["t"], re.I) else ""
    if w: sot.append({"s": v["s"], "d": v["d"], "t": v["t"], "u": u, "w": w})
try: CT_ = json.load(open("data/cotuc.json"))   # mã Não đã đọc và ghi ở sổ cổ tức sau ngày ra văn bản thì không nhắc đọc lại (PMC 29/12/2026)
except Exception: CT_ = {}
sot = [x for x in sot if not (x["s"] in CT_ and x["d"] < CT_[x["s"]].get("xem", ""))]
sot.sort(key=lambda x: x["d"], reverse=True)
cu = sum(1 for v in cache.values() if v.get("v") != VER)   # còn bao nhiêu văn bản đọc bằng bản cũ
try:   # nguy cơ huỷ niêm yết: không đưa vào Canh mua (chủ trang dặn bỏ hẳn; trước 30/12/2026 chỗ này bị sót)
    from risk import risk; RK_ = risk(list(canh)); print("nguy cơ huỷ niêm yết, bỏ khỏi canh mua:", RK_); canh = {s: x for s, x in canh.items() if s not in RK_}
except Exception as e: print("lọc nguy cơ huỷ lỗi", e)
for x in canh.values():   # đã có nghị quyết cổ đông ghi đúng số tiền thì thôi ghi "chờ họp"
    q_ = [v["d"] for v in cache.values() if v["s"] == x["s"] and v["d"] > x["d"] and (v.get("cash") or 0) >= x["cash"] * .95 and re.search(r"nghị quyết (?:đại hội|đhđcđ|đhcđ)", v["t"], re.I)]
    if q_: x["cho"] = f"Cổ đông đã duyệt {max(q_)[8:10]}/{max(q_)[5:7]}, chưa có ngày chốt"
canh = sorted(canh.values(), key=lambda x: -x["dy"])[:8]
from khuyen import y as nao_   # chưa đủ tám bước của luật 29 thì chỉ báo tin, không khuyên mua
if MERGE and nm < 6: GD = {**{k: v for k, v in (old.get("gd") or {}).items() if k.split(":")[1] >= today.isoformat()}, **GD}   # thiếu phần của máy nào thì giữ lịch GDKHQ lần trước
topic = os.environ.get("NTFY_TOPIC")
def day_(ti, bo, u, pr=4):
    if not topic: return ghnote.send(ti, bo + " " + u)
    try:
        urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/", data=json.dumps({"topic": topic, "title": ti, "message": bo, "priority": pr, "tags": ["eyes"], "click": u}).encode(), method="POST", headers={"Content-Type": "application/json"}), timeout=20); return True
    except Exception as e: print("ntfy lỗi", e)
# Ai buộc chia: văn bản ghi công ty mẹ, thanh tra, kiểm toán chỉ đạo chia lãi còn lại thì mở cả nhà ra xem, mã nhiều lãi chưa chia nhất đứng đầu. Là tin để đọc, không phải lệnh.
try: _nh = json.load(open("data/nha.json")); _me = _nh["me"]; _tr = {x["s"]: x["treo"] / x["cap"] for x in (_nh.get("nn") or {}).get("ma") or [] if x.get("cap")}
except Exception: _me, _tr = {}, {}
ep = sorted(({"s": v["s"], "d": v["d"], "t": v["t"], "u": u, "w": v["ep"], "nha": sorted((k for k, m_ in _me.items() if k != v["s"] and m_[0] == _me.get(v["s"], [None])[0]), key=lambda k: -_tr.get(k, 0))} for u, v in cache.items() if v.get("ep")), key=lambda x: x["d"], reverse=True)
for x in ep:
    k = f"ep:{x['s']}:{x['d']}"
    if k in sent or x["d"] < since or not (topic or ghnote.on()): continue
    if any(y["d"] < x["d"] and (y["s"] == x["s"] or y["s"] in x["nha"]) for y in ep): sent.add(k); continue   # nhà này đã lộ ở văn bản trước rồi (TVD 25/12/2026 chỉ chia 30đ, nhà than đã lộ từ CST 6/11): không báo nữa
    if day_(f"ĐỌC GẤP {x['s']}: bị buộc chia lãi", f"{x['t']} ({x['d']}). Mã cùng công ty mẹ, nhiều lãi chưa chia đứng trước: {', '.join(k_ + (f' {_tr[k_] * 100:.0f}% vốn hoá' if k_ in _tr else '') for k_ in x['nha'][:8]) or 'chưa rõ'}. Tin để đọc, chưa phải lệnh.", x["u"]): sent.add(k)
for x in canh:   # mỗi mã một tin, một lần; đã chạy ≥25% trong 60 phiên thì không báo (kiểm định 2016–2026: bỏ 3 lần tốt nhất còn −3 tới −4% ở nhóm 25–40%)
    if x.get("r60") is None or x["r60"] >= 25: continue
    k = f"canh:{x['s']}:{x['cash']:.0f}"
    if k in sent or not (topic or ghnote.on()): continue
    if nao_(x["s"], ngay=x["d"]) == "thôi": continue   # Não đã đọc và bảo chờ hoặc bỏ
    du = nao_(x["s"], ngay=x["d"]) == "mua"
    if day_(f"{'CANH MUA' if du else 'CHIA TIỀN LỚN'} {x['s']}: chia {x['cash'] * 100:,.0f}đ (~{x['dy']:.0f}% giá)".replace(",", "."), f"Giá {x['px']:,.0f}. ".replace(",", ".") + (f"Mua tối đa ~{x['cap']:,} tr trong 3 phiên. ".replace(",", ".") if du else "") + (f"{x['cho']}. " if x.get("cho") else "") + ("Chỉ để canh, chưa phải lệnh của máy." if du else "Não chưa đọc bản gốc, chưa khuyên mua."), x["u"]): sent.update({k, f"{x['s']}:{x['d']}"})
for x in items:
    k = f"{x['s']}:{x['d']}"
    if k in sent or not (topic or ghnote.on()): continue
    if x.get("ex") or (x.get("run") or 0) >= 20: sent.add(k); continue   # đã qua ngày chốt quyền hoặc giá đã chạy ≥20%: không báo nữa
    if x["dy"] < DYMIN or (x.get("cap") or 0) < 10: sent.add(k); continue   # chỉ thưởng cổ phiếu (chủ trang đã bỏ), hoặc gần như không mua được: để trên trang, không báo điện thoại
    w = " · ".join(z for z in [f"cổ tức tiền {x['cash']:g}% mệnh giá (~{x['dy']:g}% giá)" if x["dy"] >= DYMIN else "", f"thưởng/cổ tức cổ phiếu {x['bon']:g}%" if x["bon"] >= BONMIN else "",
                          f"thanh khoản thấp ~{x['lq'] * 1000:.0f} tr/phiên" if x.get("lq") is not None and x["lq"] < 1 else ""] if z)
    if not topic:
        if ghnote.send(f"Săn tin: {x['s']} {w}", f"{x['t']} ({x['d']}). {x['an']}. Tin để anh xem, chưa phải lệnh. {x['u']}"): sent.add(k)
        continue
    try:
        urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/", data=json.dumps({"topic": topic, "title": f"Săn tin: {x['s']} {w}", "message": f"{x['t']} ({x['d']}). {x['an']}. Tin để anh xem, chưa phải lệnh.", "priority": 4, "tags": ["mag"], "click": x["u"]}).encode(), method="POST", headers={"Content-Type": "application/json"}), timeout=20)
        sent.add(k)
    except Exception as e: print("ntfy lỗi", e)
json.dump({"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "scan": scan, "docs": ndocs, "read": nread, "left": left, "m": int(SHARD.split("/")[1]) if SHARD else (nm if MERGE else 1), "items": items, "canh": canh, "sot": sot[:40], "ep": ep[:20], "cu": cu, "sent": sorted(sent)[-200:], "gd": dict(sorted(GD.items()))},
          open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(full, open(CF, "w"), ensure_ascii=False, separators=(",", ":"))
if CAT or not MERGE or scan: json.dump({"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "scan": scan, "c": {k: sorted(v, reverse=True) for k, v in sorted(CAT.items())}},
                                       open(os.path.join(os.path.dirname(OUT) or ".", "tin_cat.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print(f"{scan} mã, {ndocs} văn bản trong hạn, đọc mới {nread}, còn {left}, tin bất thường {len(items)}:", [(x["s"], x["cash"], x["dy"], x["bon"], x["d"]) for x in items[:10]])
