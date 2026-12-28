# Nhân viên Săn tin: đọc văn bản gốc (tài liệu/nghị quyết ĐHCĐ, tờ trình, lấy ý kiến cổ đông, nghị quyết HĐQT) của các mã đủ thanh khoản,
# tìm cổ tức tiền hoặc thưởng cổ phiếu lớn bất thường (ví dụ TMB 11/2026: cổ tức tiền 241% mệnh giá ≈ 93% giá, thưởng 183%) -> data/scout.json, báo điện thoại.
# Chuyện hiếm, không đủ mẫu để backtest thành lệnh: đây là tin để anh tự quyết, không phải lệnh tự động.
import json, re, os, sys, html, time, shutil, tempfile, subprocess, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
from groups import UA
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ghnote   # chưa có khóa ntfy thì báo qua app GitHub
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
AGAIN = {u: v for u, v in cache.items() if v.get("v") != 5}; cache = {u: v for u, v in cache.items() if u not in AGAIN}   # văn bản đọc bằng bản cũ ra 0 đồng thì đọc lại một lần (28/12/2026: bản quét có chữ ký điện tử từng bị bỏ qua)
since = (today - datetime.timedelta(days=int(os.environ.get("DAYS", "10")))).isoformat()
since_c = (today - datetime.timedelta(days=30)).isoformat(); CAT = {}; GD = {}   # GD: GDKHQ cổ tức tiền sắp tới theo CafeF, nguồn thứ hai cho signals.py; CAT: tin xúc tác 30 ngày: mã -> [[ngày, loại, điểm, mô tả, tiêu đề, link]]
def get(u, raw=True, t=40):
    for i in range(3):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
            return b if raw == "b" else b.decode("utf-8", "replace") if raw else json.loads(b)
        except Exception: time.sleep(1 + 2 * i)
    return None
def num(x):   # số kiểu Việt: 24.141,88 / 241,4188 / 1.500
    x = x.strip()
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", x): return float(x.replace(".", "").replace(",", "."))
    if re.fullmatch(r"\d{1,2}(,\d{3})+(\.\d+)?", x): return float(x.replace(",", ""))   # kiểu Anh: 1,000 đồng / 24,141.88
    return float(x.replace(",", "."))
try:   # toàn thị trường: mọi cổ phiếu HOSE, HNX, UPCoM
    U = [] if MERGE else sorted(x["stock_code"] for x in get("https://bgapidatafeed.vps.com.vn/getlistallstock", raw=False) if x.get("type") == "S" and re.fullmatch(r"[A-Z0-9]{3}", x.get("stock_code") or ""))
except Exception: U = []
if len(U) < 1000 and not MERGE: U = sorted(set(U) | set(json.load(open("data/qend_uni.json"))) | set((json.load(open("data/base.json")).get("base") or {})))
if os.environ.get("ONLY"): U = os.environ["ONLY"].split(",")
if SHARD: _i, _n = map(int, SHARD.split("/")); U = U[_i::_n]
DOCT = re.compile(r"(tài liệu|nghị quyết|tờ trình|biên bản|thông báo mời họp).{0,50}(đại hội|đhđcđ|đhcđ)|lấy ý kiến cổ đông|nghị quyết (hđqt|hội đồng quản trị).{0,80}(cổ tức|phát hành|tăng vốn)|phương án.{0,40}(cổ tức|phát hành cổ phiếu)", re.I)
def docs(s):
    p = get(f"https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx?symbol={s}&floorID=0&configID=0&PageIndex=1&PageSize=40&Type=1") or ""
    out = []
    for m in re.finditer(r'timeTitle">([^<]+)</span>.*?href="([^"]+)" title="([^"]*)"', p, re.S):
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
N_ = r"(\d{1,3}(?:\.\d{3})+(?:,\d{1,4})?|\d{1,5}(?:[.,]\d{1,4})?)"
BAD = re.compile(r"biểu quyết|tán thành|đồng ý|không ý kiến|sở hữu|tham dự|có mặt|phiếu hợp lệ|vốn điều lệ|room|nước ngoài|chiếm")
BADA = re.compile(r"^.{0,25}?(tán thành|đồng ý|biểu quyết|tổng số (?:cổ phần|phiếu|cổ đông)|số cổ phần có quyền|số phiếu|cổ đông tham dự)")   # tỷ lệ phiếu đứng trước chữ tán thành
PAR = re.compile(r"(mệnh giá|giá|vốn điều lệ)\s*(?:(?:một|mỗi|01|1|của)?\s*c[ổỗôốồ]\s*(?:phi[ếêềé]u|ph[ầâấ]n)(?:\s*phổ thông)?)?\s*(là|:|=|bằng)?\s*$")   # số ngay sau chữ "mệnh giá"/"giá" là mệnh giá hay giá, không phải cổ tức ("52% mệnh giá (500 đồng/cp)" vẫn lấy)
PCV = re.compile(r"(?:bằng ti[ềêé]n)\s*:?\s*(\d{1,3})[.,]\.?(\d{1,4})\s*%[^%]{0,40}(?:v[ốôó]n đi[ềêé]u l[ệêe]|m[ệêe]nh giá)")
PVL = re.compile(r"cổ tức[^.;%]{0,60}?(\d{1,3}(?:[.,]\d{1,4})?)\s*%\s*/?\s*(?:trên\s*)?(?:v[ốôó]n đi[ềêé]u l[ệêe]|vđl|m[ệêe]nh giá)\s*,?\s*bằng tiền")
ENG = re.compile(r"vnd\s*(\d{1,2}(?:,\d{3})+(?:\.\d+)?|\d{3})\s*(?:per|/)\s*share|dividend per share[^\d]{0,25}(\d{1,2}(?:,\d{3})+(?:\.\d+)?|\d{3})(?![\d,]*\d)")
def parse(t):
    t = " ".join(t.split()); tl = re.sub(r"b[ằăâ]ng ti[êềễếé]n\b", "bằng tiền", re.sub(r"c[ỗốồổôỏ] phi[ếêềểễé]u", "cổ phiếu", re.sub(r"c[ỗốồổôỏó] t[ứửừựưữ]c", "cổ tức", t.lower())))   # bản quét hay mất dấu: "cô tức", "băng tiên"; thay chữ cùng độ dài
    cash, bon, snip = [], [], ""
    for m in re.finditer(r"cổ tức", tl):
        w = tl[max(0, m.start() - 150):m.end() + 260]
        if not re.search(r"tiền", w) or re.search(r"cổ tức bằng cổ phiếu|ưu đãi|giá chào bán", w[:260]): continue
        ok = lambda a: not BAD.search(w[max(0, a.start() - 45):a.start(1)]) and not BADA.search(w[a.end():a.end() + 40])   # bỏ tỷ lệ biểu quyết, tán thành, sở hữu
        v = [num(a.group(1)) for a in re.finditer(r"(?:tỷ lệ|tiền mặt|bằng tiền)[^%\d]{0,50}?" + N_ + r"\s*%", w) if ok(a)]
        if re.search(r"c[ổỗôốồ] (?:phi[ếêềé]u|t[ứửừự]c b[ằăâ]ng c[ổỗôốồ])", w) and re.search(r"trong đó|b[ằăâ]ng c[ổỗôốồỏ] phi[ếêềé]u", w):   # chia cả tiền lẫn cổ phiếu ("25% (trong đó: 10% bằng tiền và 15% bằng cổ phiếu)"): chỉ lấy số đứng sát chữ tiền
            v = [num(a.group(1)) for a in re.finditer(N_ + r"\s*%\s*(?:mệnh giá\s*)?(?:bằng\s+)?ti[ềêé]n", w) if ok(a)] + [num(a.group(1)) for a in re.finditer(r"ti[ềêé]n(?: mặt)?\s*[:(]?\s*(?:là|tỷ lệ|với tỷ lệ)?\s*" + N_ + r"\s*%", w) if ok(a)]
        am = [num(a.group(1)) / 100 for a in re.finditer(N_ + r"\s*(?:đồng|đ)\s*/\s*(?:c[ổỗôốồ]\s*phi[ếêềé]u|cp|c[ổỗôốồ]\s*ph[ầâầ]n)", w) if ok(a) and not PAR.search(w[max(0, a.start() - 30):a.start()])]
        am += [num(a.group(1)) / 100 for a in re.finditer(r"(?:được\s*)?nhận\s*(?:được\s*)?" + N_ + r"\s*(?:đ[ồôổ]ng|đ\b)", w)]   # "01 cổ phiếu được nhận 650 đồng"
        am = [x for x in am if 1 <= x <= 300]
        if am: v = am   # có số tiền đ/cp thì tin số tiền (bản scan hay đọc nhầm "5%" thành "52%")
        else: v += am   # bỏ mệnh giá, giá mua
        v = [x for x in v if 1 <= x <= 300]   # cổ tức tiền tối đa 300% mệnh giá (30.000đ/cp); số lớn hơn là giá hay số khác
        if v:
            cash += v
            if not snip: snip = t[max(0, m.start() - 80):m.end() + 200]
    if re.search(r"cổ tức|dividend", tl):   # "trả bằng tiền: 254,0932% trên vốn điều lệ"; bản tiếng Anh: "VND 300 per share", "dividend per share VND 24,141.88"
        x_ = [(float(f"{a}.{b}"), m_) for m_ in PCV.finditer(tl) for a, b in [m_.groups()]]
        x_ += [(num(m_[1]), m_) for m_ in PVL.finditer(tl) if not re.search(r"tối thiểu|tôi thiêu|tối thiêu|kế hoạch|dự kiến", tl[max(0, m_.start() - 40):m_.end()])]   # "Cổ tức năm 2026 (18%/VĐL bằng tiền)" (SFC 12/2026)
        x_ += [(num((m_[1] or m_[2]).rstrip(".,")) / 100, m_) for m_ in ENG.finditer(tl) if re.search(r"dividend", tl[max(0, m_.start() - 60):m_.end()]) and not re.search(r"par value|price|face value|bvps|eps\b|book value|earnings", tl[max(0, m_.start() - 60):m_.start()])]   # phải có chữ dividend ngay cạnh; MVB 12/2026: 17.074 là giá trị sổ sách, MKP: 15.000 là giá phát hành
        for a, m_ in x_:
            if 1 <= a <= 300 and a != 100:
                cash.append(a); snip = snip or t[max(0, m_.start() - 80):m_.end() + 200]
    for m in re.finditer(r"tỷ lệ (?:phát hành|thực hiện quyền|thưởng)", tl):
        w = tl[max(0, m.start() - 400):m.end() + 120]
        if re.search(r"giá chào bán|chào bán cho cổ đông hiện hữu|esop|người lao động", w) or not re.search(r"vốn chủ sở hữu|thưởng|cổ tức bằng cổ phiếu|tăng vốn", w): continue
        a = re.search(r"(?:phát hành|thực hiện quyền|thưởng)[^%\d]{0,30}?" + N_ + r"\s*%", tl[m.start():m.end() + 60])
        r = re.search(r"(\d{1,7})\s*:\s*(\d{1,7})", tl[m.start():m.end() + 60])
        if a and 5 <= num(a.group(1)) <= 1000: bon.append(num(a.group(1)))
        elif r and int(r.group(1)) > 0: bon.append(int(r.group(2)) / int(r.group(1)) * 100)
    return (max(cash) if cash else 0), (max(b for b in bon if b <= 1000) if bon else 0), snip[:300]
HOI = re.compile(r"(?:thông qua|phương án|tờ trình|quyết định|mức|nghị quyết|tạm ứng)[^.;]{0,60}(?:ch[iỉ]\s*tr[ảaà]|trả|chia|tạm ứng)[^.;]{0,20}c[ổỗôốồỏ]\s*t[ứửừựưu]c[^.;]{0,40}b[ằăâ]ng ti[ềêéế]n", re.I)   # không bắt các câu quy định chung trong điều lệ
def read(u):
    p = get(u) or ""
    cash = bon = 0; snip = ""; hoi = 0; hong = 0 if p else 1
    for f in list(dict.fromkeys("https://" + x for x in re.findall(r"(?:https?:)?//((?:cafefnew|cafef1)\.mediacdn\.vn/download/[^\"'\s<>?]+?\.(?:pdf|PDF))", p)))[:6]:
        b = get(f, raw="b", t=90)
        if not b or len(b) > 45e6: print("chưa đọc được tệp", f[-60:]); hong += 1; continue
        t_ = ocr_pdf(b); c, bo, sn = parse(t_)
        if len(t_.split()) < 30: hong += 1
        elif HOI.search(t_): hoi = 1
        if c > cash: cash, snip = c, sn
        bon = max(bon, bo)
    return {"cash": round(cash, 2), "bon": round(bon, 1), "snip": snip, "hoi": int(hoi and not cash), "hong": hong, "v": 5}   # hoi: có nói trả cổ tức bằng tiền mà không thấy số tiền; hong: số tệp chưa đọc được
# đọc trước tài liệu/nghị quyết ĐHCĐ, tờ trình, lấy ý kiến cổ đông; trong cùng loại đọc văn bản mới nhất trước, còn lại để lượt sau
rk = lambda x: (0 if re.search(r"đại hội|đhđcđ|đhcđ|lấy ý kiến|tờ trình", x[2], re.I) else 1, "" if not x[1] else "".join(chr(255 - ord(c)) for c in x[1]))
new = sorted((x for x in D if x[3] not in cache), key=rk)[:MAXDOC]
with ThreadPoolExecutor(int(os.environ.get("RTH", "3"))) as ex:   # đọc 3 văn bản cùng lúc
    for (s, d, t, u), r in zip(new, ex.map(lambda x: read(x[3]), new)):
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
    if x["cap"] is not None: w.append(f"mua tối đa ~{x['cap']:,} tr trong 3 phiên".replace(",", "."))
    x["an"] = " · ".join(w)
    x["pri"] = 1 if x["dy"] >= DYMIN and not x["ex"] and (x["run"] is None or x["run"] < 20) and (x.get("lq") or 0) >= 0.3 else 0
    return x
keep = (today - datetime.timedelta(days=60)).isoformat()
cache = {u: v for u, v in cache.items() if v.get("d", "") >= keep}
items = []
for u, v in cache.items():
    p = px.get(v["s"]); dy = round(v["cash"] * 100 / p * 100, 1) if p and v.get("cash") else 0
    if dy >= DYMIN or v.get("bon", 0) >= BONMIN:
        items.append(analyse({"s": v["s"], "d": v["d"], "t": v["t"], "u": u, "cash": v["cash"], "dy": dy, "bon": v.get("bon", 0), "px": p, "lq": lq.get(v["s"]), "snip": v.get("snip", "")}))
items.sort(key=lambda x: x["d"], reverse=True); items.sort(key=lambda x: -x["pri"])   # ưu tiên trước, trong nhóm mới nhất trước
sent = set(old.get("sent") or [])
# Canh mua (chủ trang yêu cầu 28/12/2026): mã thanh khoản thấp cũng báo, KHÔNG phải lệnh, không ghi sổ. Văn bản ghi cổ tức tiền ≥10% giá, còn mua bán được, chưa qua ngày chốt, giá chưa chạy 20%.
# Kiểm định 2016–2026 (trừ 1,5% phí và trượt giá): mua sau văn bản gần nhất, bán trước GDKHQ: 2016–21 +2,3% (158 lần), từ 2022 +5,8% (109 lần); mua sau thông báo chính thức thì khoảng 0.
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
    w = "có cổ tức tiền, không thấy số" if v.get("hoi") else "tệp chưa đọc được" if v.get("hong") else f"đã báo cổ tức {_gd[v['s']]:.0f}đ mà đọc ra 0" if _gd.get(v["s"], 0) >= 1000 and re.search(r"tài liệu|tờ trình|nghị quyết (?:đại hội|đhđcđ|đhcđ)", v["t"], re.I) else ""
    if w: sot.append({"s": v["s"], "d": v["d"], "t": v["t"], "u": u, "w": w})
sot.sort(key=lambda x: x["d"], reverse=True)
cu = sum(1 for v in cache.values() if v.get("v") != 5)   # còn bao nhiêu văn bản đọc bằng bản cũ
canh = sorted(canh.values(), key=lambda x: -x["dy"])[:8]
if MERGE and nm < 6: GD = {**{k: v for k, v in (old.get("gd") or {}).items() if k.split(":")[1] >= today.isoformat()}, **GD}   # thiếu phần của máy nào thì giữ lịch GDKHQ lần trước
topic = os.environ.get("NTFY_TOPIC")
def day_(ti, bo, u, pr=4):
    if not topic: return ghnote.send(ti, bo + " " + u)
    try:
        urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/", data=json.dumps({"topic": topic, "title": ti, "message": bo, "priority": pr, "tags": ["eyes"], "click": u}).encode(), method="POST", headers={"Content-Type": "application/json"}), timeout=20); return True
    except Exception as e: print("ntfy lỗi", e)
for x in canh:   # mỗi mã một tin, một lần; đã chạy ≥25% trong 60 phiên thì không báo (kiểm định 2016–2026: bỏ 3 lần tốt nhất còn −3 tới −4% ở nhóm 25–40%)
    if x.get("r60") is None or x["r60"] >= 25: continue
    k = f"canh:{x['s']}:{x['cash']:.0f}"
    if k in sent or not (topic or ghnote.on()): continue
    if day_(f"CANH MUA {x['s']}: chia {x['cash'] * 100:,.0f}đ (~{x['dy']:.0f}% giá)".replace(",", "."), f"Giá {x['px']:,.0f}. Mua tối đa ~{x['cap']:,} tr trong 3 phiên. ".replace(",", ".") + (f"{x['cho']}. " if x.get("cho") else "") + "Chỉ để canh, chưa phải lệnh của máy.", x["u"]): sent.update({k, f"{x['s']}:{x['d']}"})
for x in items:
    k = f"{x['s']}:{x['d']}"
    if k in sent or not (topic or ghnote.on()): continue
    if x.get("ex") or (x.get("run") or 0) >= 20: sent.add(k); continue   # đã qua ngày chốt quyền hoặc giá đã chạy ≥20%: không báo nữa
    w = " · ".join(z for z in [f"cổ tức tiền {x['cash']:g}% mệnh giá (~{x['dy']:g}% giá)" if x["dy"] >= DYMIN else "", f"thưởng/cổ tức cổ phiếu {x['bon']:g}%" if x["bon"] >= BONMIN else "",
                          f"thanh khoản thấp ~{x['lq'] * 1000:.0f} tr/phiên" if x.get("lq") is not None and x["lq"] < 1 else ""] if z)
    if not topic:
        if ghnote.send(f"Săn tin: {x['s']} {w}", f"{x['t']} ({x['d']}). {x['an']}. Tin để anh xem, chưa phải lệnh. {x['u']}"): sent.add(k)
        continue
    try:
        urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/", data=json.dumps({"topic": topic, "title": f"Săn tin: {x['s']} {w}", "message": f"{x['t']} ({x['d']}). {x['an']}. Tin để anh xem, chưa phải lệnh.", "priority": 4, "tags": ["mag"], "click": x["u"]}).encode(), method="POST", headers={"Content-Type": "application/json"}), timeout=20)
        sent.add(k)
    except Exception as e: print("ntfy lỗi", e)
json.dump({"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "scan": scan, "docs": ndocs, "read": nread, "left": left, "m": int(SHARD.split("/")[1]) if SHARD else (nm if MERGE else 1), "items": items, "canh": canh, "sot": sot[:40], "cu": cu, "sent": sorted(sent)[-200:], "gd": dict(sorted(GD.items()))},
          open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(cache, open(CF, "w"), ensure_ascii=False, separators=(",", ":"))
if CAT or not MERGE or scan: json.dump({"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "scan": scan, "c": {k: sorted(v, reverse=True) for k, v in sorted(CAT.items())}},
                                       open(os.path.join(os.path.dirname(OUT) or ".", "tin_cat.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print(f"{scan} mã, {ndocs} văn bản trong hạn, đọc mới {nread}, còn {left}, tin bất thường {len(items)}:", [(x["s"], x["cash"], x["dy"], x["bon"], x["d"]) for x in items[:10]])
