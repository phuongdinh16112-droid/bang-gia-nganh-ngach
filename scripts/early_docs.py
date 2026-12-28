# Văn bản sớm về cổ tức tiền (trước khi có lịch GDKHQ chính thức) -> data/early.json
# Nguồn chính thức: văn bản công bố thông tin của DN (nghị quyết, lấy ý kiến cổ đông, ĐHĐCĐ, thông báo) qua VNDirect và bản PDF gốc. Không dùng tiêu đề báo.
# Mã quét: mã từng chia cổ tức tiền >= 3% giá từ 2024. Chỉ giữ văn bản sau đợt GDKHQ gần nhất của mã, có số tiền/tỷ lệ cạnh cụm "cổ tức".
# Backtest (scripts/div_bt.py + thử nghiệm): mua sớm theo văn bản không hơn mua theo lịch chính thức, nên đây là phần THEO DÕI, không phải lệnh mua.
import json, re, sys, os, html, time, datetime, urllib.request, subprocess, shutil, tempfile
from concurrent.futures import ThreadPoolExecutor
from groups import UA
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
def get(u, raw=False):
    for i in range(3):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
            return b.decode("utf-8", "replace") if raw else json.loads(b)
        except Exception: time.sleep(2 + 2 * i)
    return None
# Lịch sử cổ tức tiền từ 2024 (để biết mã nào hay chia và đợt gần nhất)
past = []
for pg in range(1, 20):
    r = get(f"https://api-finfo.vndirect.com.vn/v4/events?q=type:DIVIDEND~locale:VN~effectiveDate:gte:2024-01-01&size=1000&page={pg}&sort=effectiveDate:asc")
    if not r or not r.get("data"): break
    past += [x for x in r["data"] if x.get("dividend") and len(x["code"]) == 3 and x.get("effectiveDate")]
    if len(r["data"]) < 1000: break
last_ex, upcoming = {}, {}
for x in past:
    d = x["effectiveDate"][:10]
    if d < today.isoformat(): last_ex[x["code"]] = max(last_ex.get(x["code"], ""), d)
    elif d <= (today + datetime.timedelta(days=45)).isoformat(): upcoming[x["code"]] = d
codes = sorted({x["code"] for x in past})
px = {}
for i in range(0, len(codes), 80):
    try:
        for q in json.loads(get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(codes[i:i + 80]), raw=True)):
            v = q.get("lastPrice") or q.get("r")
            if v: px[q["sym"]] = v * 1000
    except Exception: pass
big = {x["code"] for x in past if x["code"] in px and x["dividend"] / px[x["code"]] >= 0.05}
if os.environ.get("ONLY"): big = set(os.environ["ONLY"].split(","))
DIVW = re.compile(r"cổ tức")
AMT = re.compile(r"(\d{1,3}(?:[.,]\d{3})+|\d{3,5})\s*(?:đồng|đ)\b|(\d{1,3}(?:[.,]\d{1,2})?)\s*%")
OFFICIAL = re.compile(r"ngày giao dịch không hưởng quyền|ngày đăng ký cuối cùng|gdkhq|chốt danh sách|chốt ds|chốt ngày|chốt cổ tức|thời gian thanh toán|tài liệu trả cổ tức|"
                      r"báo cáo cập nhật|báo cáo lần đầu|earnings|update|ipo", re.I)
CASH = re.compile(r"(tạm ứng|chia|trả|chi trả|thông qua|phân phối|dự kiến)[^.]{0,40}cổ tức[^.]{0,60}(tiền|đ/cp|đồng/cp|đồng/cổ phiếu|\d%)")
STOCKDIV = re.compile(r"cổ tức[^.]{0,40}bằng (cổ phiếu|cp)")
# số tiền lẻ (24.141,88 đồng/cổ phiếu; dividend per share VND 24,141.88): chỉ nhận khi ghi rõ là tính trên một cổ phiếu
EXA = re.compile(r"(?<![\d.,])(\d{1,2}[.,]\d{3}|\d{3})(?:[.,]\d{1,2})?\s*(?:đồng|đ|vnd)\s*/\s*(?:0?1\s*)?(?:cp|c[ổồỗôỏ]\s*phi[ếêéề]u|c[ổồỗôỏ]\s*ph[ầâàà]n|share)|dividend per share[^\d]{0,25}(\d{1,2}[.,]\d{3}|\d{3})(?:[.,]\d{1,2})?(?![\d.,]*\d)", re.I)
PCV = re.compile(r"(?:bằng ti[ềêé]n|in cash)\s*:?\s*(\d{1,3})[.,]\.?(\d{1,4})\s*%[^%]{0,40}(?:v[ốôó]n đi[ềêé]u l[ệêe]|charter capital|m[ệêe]nh giá|par value)", re.I)   # "trả bằng tiền: 254,0932% trên vốn điều lệ"
def exact(t):
    v = [int(re.sub(r"[.,]", "", a or b)) for a, b in EXA.findall(t)]
    v += [int(float(f"{a}.{b}") * 100) for a, b in PCV.findall(t)]
    return [x for x in v if 100 <= x <= 60000 and x != 10000]   # 10.000 là mệnh giá
def amounts(t):
    out = []
    for m in DIVW.finditer(t):
        w = t[max(0, m.start() - 120):m.end() + 160]
        for a in AMT.finditer(w):
            if a.group(1): v = int(a.group(1).replace(".", "").replace(",", ""))
            else: v = float(a.group(2).replace(",", ".")) * 100   # % mệnh giá 10.000đ
            if 100 <= v <= 30000 and v % 50 == 0: out.append(int(v))
    return out
# ---- Đọc PDF văn bản gốc (nghị quyết, biên bản, tài liệu ĐHĐCĐ/HĐQT) trên CafeF; PDF ảnh quét thì OCR tiếng Việt ----
CACHE_F = "data/pdfcache.json"
try: PC = json.load(open(CACHE_F))
except Exception: PC = {}
HAVE = all(shutil.which(x) for x in ("pdftotext", "pdftoppm", "tesseract"))
DOCT = re.compile(r"nghị quyết|biên bản|lấy ý kiến|tạm ứng cổ tức|tài liệu họp", re.I)
MEET = re.compile(r"tài liệu họp|nghị quyết đại hội|nghị quyết đhđcđ|nghị quyết đhcđ", re.I)   # hồ sơ họp cổ đông dài 20-60 trang, số tiền chia thường nằm giữa: đọc tới 30 trang
OCR_END = time.time() + 540   # tối đa 9 phút đọc bản quét mỗi lượt, văn bản chưa kịp đọc để lượt sau
def pdf_text(url, pages=3):
    with tempfile.TemporaryDirectory() as td:
        f = os.path.join(td, "a.pdf")
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            if len(b) > 45e6: print("tệp quá nặng, chưa đọc:", url[-60:]); return ""
            open(f, "wb").write(b)
            t = subprocess.run(["pdftotext", "-l", "40", "-layout", f, "-"], capture_output=True, timeout=60).stdout.decode("utf-8", "replace")
        except Exception: return ""
        # chữ đọc được (có dấu tiếng Việt chuẩn) thì dùng luôn, không thì OCR 6 trang đầu
        # chữ ký điện tử cũng có vài dòng chữ ("CÔNG TY CỔ PHẦN..."): bản quét chỉ có chữ ký thì mỗi trang rất ít chữ, phải OCR (lỗi 28/12/2026: sót TMB, CST)
        if len(re.findall(r"của|được|cổ|đồng|công ty", t.lower())) >= 5 and len(t.split()) >= 80 * min(40, t.count("\f") or 1): return t
        try:   # đọc từng trang; hồ sơ dài thì dừng khi đã gặp số tiền trên một cổ phiếu
            out = []
            for n in range(1, pages + 1):
                if time.time() > OCR_END: return None   # hết giờ: không ghi nhớ, lượt sau đọc lại
                g = os.path.join(td, "p")
                subprocess.run(["pdftoppm", "-r", "200" if pages <= 3 else "150", "-gray", "-singlefile", "-f", str(n), "-l", str(n), f, g], timeout=60, capture_output=True)
                if not os.path.exists(g + ".pgm"): break
                w = subprocess.run(["tesseract", g + ".pgm", "-", "-l", "vie"], capture_output=True, timeout=120, env={**os.environ, "OMP_THREAD_LIMIT": "1"}).stdout.decode("utf-8", "replace")
                os.remove(g + ".pgm"); out.append(w)
                if pages > 3 and exact(w): break
            return "\n".join(out)
        except Exception: return t
WHEN = re.compile(r"((?:thời gian|thời điểm|ngày) (?:thực hiện|chi trả|chỉ trả|thanh toán|dự kiến)[^\n]{0,90})", re.I)
RD = re.compile(r"(?:ngày đăng ký cuối cùng|last (?:day of )?registration|record date)(?:(?!\d{1,2}/\d{1,2}/\d{4}).){0,110}?(\d{1,2}/\d{1,2}/\d{4})", re.I)
def read_doc(page_url, d, deep=False):
    if page_url in PC and (PC[page_url]["amt"] or PC[page_url].get("v") == 2): return PC[page_url]   # v = 2: đã đọc bằng cách mới
    res = {"v": 2, "d": d, "amt": [], "snip": "", "when": "", "rd": ""}
    p = get(page_url, raw=True) or ""
    for u in list(dict.fromkeys("https://" + x for x in re.findall(r"(?:https?:)?//((?:cafefnew|cafef1)\.mediacdn\.vn/download/[^\"'\s<>?]+?\.(?:pdf|PDF))", p)))[:3]:
        t = pdf_text(u, 30 if deep else 3)
        if t is None: return res
        t = " ".join(t.split())
        tl = t.lower()
        x_ = exact(t) if deep and re.search(r"c[ổồỗô]\s*t[ứưú]c[^.]{0,80}ti[ềêé]n|cash dividend", tl) else []
        if x_:
            v = max(set(x_), key=x_.count); m = EXA.search(t) or PCV.search(t); res["amt"] = [v]
            res["snip"] = t[max(0, m.start() - 60):m.end() + 170]
        for m in [] if x_ else re.finditer(r"cổ tức", tl):
            w = tl[max(0, m.start() - 160):m.end() + 200]
            if STOCKDIV.search(w) or not CASH.search(w) or re.search(r"ưu đãi cổ tức|giá chào bán|sau khi trừ", w): continue
            a = amounts(w)
            if a:
                res["amt"] += a
                if not res["snip"]: res["snip"] = t[max(0, m.start() - 60):m.end() + 170]
        mw = WHEN.search(t)
        if res["amt"] and mw: res["when"] = mw.group(1)[:110]
        mr = RD.search(t)
        if res["amt"] and mr:
            dd, mm, yy = mr.group(1).split("/")
            try: res["rd"] = datetime.date(int(yy), int(mm), int(dd)).isoformat()
            except ValueError: pass
        res["amt"] = res["amt"][:6]
        if res["amt"]: break
    PC[page_url] = res
    try: json.dump(PC, open(CACHE_F, "w"), ensure_ascii=False, separators=(",", ":"))
    except Exception: pass
    return res
DONE = re.compile(r"đã (?:hoàn (?:thành|tất)|chi trả|thực hiện chi trả|thanh toán)[^.]{0,160}cổ tức|chi trả cổ tức[^.]{0,60}(?:đúng kế hoạch|đã hoàn (?:thành|tất))", re.I)   # báo cáo về đợt ĐÃ trả (PHR 19/10/2026), không phải đợt sắp trả
OFFI = re.compile(r"^[A-Z0-9]{3,4}\s*:|nghị quyết|thông báo|quyết định|công bố|tài liệu|biên bản|tờ trình|ngày đăng ký cuối cùng", re.I)
def txt(h): return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", h or "")).split())
def scan(s):
    since = max(last_ex.get(s, "2000"), (today - datetime.timedelta(days=75)).isoformat())
    docs, pdfs = [], []
    r = get(f"https://api-finfo.vndirect.com.vn/v4/news?q=tagCodes:{s}~newsDate:gt:{since}&size=200&sort=newsDate:desc")
    for x in (r or {}).get("data", []):
        ti_ = x.get("newsTitle") or ""
        if not OFFI.search(ti_): continue   # chỉ văn bản công bố thông tin, bỏ bài báo
        docs.append((x["newsDate"][:10], "CBTT", ti_, txt(x.get("newsContent"))[:4000]))
    p = get(f"https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx?symbol={s}&floorID=0&configID=0&PageIndex=1&PageSize=60&Type=1", raw=True)
    for m in re.finditer(r'timeTitle">([^<]+)</span>.*?href="([^"]+)" title="([^"]*)"', p or "", re.S):
        try: d = datetime.datetime.strptime(m.group(1).strip(), "%d/%m/%Y %H:%M").date().isoformat()
        except ValueError: continue
        if d <= since: continue
        ti = html.unescape(m.group(3)); href = m.group(2)
        if HAVE and "/du-lieu/" in href and DOCT.search(ti) and not OFFICIAL.search(ti):
            u = (href if href.startswith("http") else "https://cafef.vn" + href).split("?")[0]
            pdfs.append((d, ti, u))
    hits = []
    for d, src, ti, ct in docs:
        t = (ti + " " + ct).lower()
        if OFFICIAL.search(t) or not CASH.search(t) or STOCKDIV.search(t): continue
        a = amounts(t)
        if a: hits.append({"d": d, "src": src, "t": ti[:160], "amt": max(set(a), key=a.count)})
    for d, ti, u in pdfs[:6]:
        x = read_doc(u, d, bool(MEET.search(ti)) and d >= (today - datetime.timedelta(days=60)).isoformat())
        if x["amt"] and not DONE.search(x["snip"]):
            hits.append({"d": d, "src": "PDF", "t": ti[:160], "amt": max(set(x["amt"]), key=x["amt"].count), "snip": x["snip"], "when": x["when"], "rd": x.get("rd", ""), "u": u})
    hits.sort(key=lambda h: h["d"])
    return s, hits
with ThreadPoolExecutor(4) as ex: R = dict(ex.map(scan, sorted(big)))
cut = (today - datetime.timedelta(days=150)).isoformat()
json.dump({k: v for k, v in PC.items() if v.get("d", "") >= cut}, open(CACHE_F, "w"), ensure_ascii=False, separators=(",", ":"))
out = []
for s, hits in R.items():
    if not hits or s in upcoming: continue
    pdfh = [h for h in hits if h["src"] == "PDF"]
    amt = (pdfh or hits)[-1]["amt"]; dy = amt / px[s] * 100
    if dy < 3 or dy > (100 if pdfh else 40): continue
    rd = max((h.get("rd") or "" for h in hits), default="")
    if rd and rd < today.isoformat(): continue          # đợt này đã chốt xong
    ex = None
    if rd and rd >= today.isoformat():   # GDKHQ = 1 phiên trước ngày đăng ký cuối cùng (T+1)
        e = datetime.date.fromisoformat(rd) - datetime.timedelta(days=1)
        while e.weekday() >= 5: e -= datetime.timedelta(days=1)
        ex = e.isoformat()
    out.append({"s": s, "rd": rd, "ex": ex, "first": hits[0]["d"], "last": hits[-1]["d"], "amt": amt, "px": px[s], "dy": round(dy, 2), "n": len(hits),
                "docs": hits[-3:], "prev": last_ex.get(s)})
out.sort(key=lambda x: -x["dy"])
json.dump({"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"), "items": out},
          open(sys.argv[1] if len(sys.argv) > 1 else "data/early.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(big), "mã quét,", len(out), "có văn bản sớm:", [(x["s"], x["amt"], x["dy"], x["last"]) for x in out[:15]])
