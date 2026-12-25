# Nhân viên Săn tin: đọc văn bản gốc (tài liệu/nghị quyết ĐHCĐ, tờ trình, lấy ý kiến cổ đông, nghị quyết HĐQT) của các mã đủ thanh khoản,
# tìm cổ tức tiền hoặc thưởng cổ phiếu lớn bất thường (ví dụ TMB 11/2026: cổ tức tiền 241% mệnh giá ≈ 93% giá, thưởng 183%) -> data/scout.json, báo điện thoại.
# Chuyện hiếm, không đủ mẫu để backtest thành lệnh: đây là tin để anh tự quyết, không phải lệnh tự động.
import json, re, os, sys, html, time, shutil, tempfile, subprocess, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
from groups import UA
OUT = sys.argv[1] if len(sys.argv) > 1 else "data/scout.json"
NOW = datetime.datetime.now(datetime.timezone.utc); VN = NOW + datetime.timedelta(hours=7); today = VN.date()
DYMIN, BONMIN, MAXDOC = 15, 50, int(os.environ.get("MAXDOC", "45"))
old = {}
try: old = json.load(open(OUT))
except Exception: pass
CF = os.path.join(os.path.dirname(OUT) or ".", "scout_cache.json")
try: cache = json.load(open(CF))   # url văn bản -> kết quả đã đọc (không đọc lại)
except Exception: cache = {}
since = (today - datetime.timedelta(days=int(os.environ.get("DAYS", "10")))).isoformat()
def get(u, raw=True, t=40):
    for i in range(3):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
            return b if raw == "b" else b.decode("utf-8", "replace") if raw else json.loads(b)
        except Exception: time.sleep(1 + 2 * i)
    return None
try:   # toàn thị trường: mọi cổ phiếu HOSE, HNX, UPCoM
    U = sorted(x["stock_code"] for x in get("https://bgapidatafeed.vps.com.vn/getlistallstock", raw=False) if x.get("type") == "S" and re.fullmatch(r"[A-Z0-9]{3}", x.get("stock_code") or ""))
except Exception: U = []
if len(U) < 1000: U = sorted(set(U) | set(json.load(open("data/qend_uni.json"))) | set((json.load(open("data/base.json")).get("base") or {})))
if os.environ.get("ONLY"): U = os.environ["ONLY"].split(",")
DOCT = re.compile(r"(tài liệu|nghị quyết|tờ trình|biên bản|thông báo mời họp).{0,50}(đại hội|đhđcđ|đhcđ)|lấy ý kiến cổ đông|nghị quyết (hđqt|hội đồng quản trị).{0,80}(cổ tức|phát hành|tăng vốn)|phương án.{0,40}(cổ tức|phát hành cổ phiếu)", re.I)
def docs(s):
    p = get(f"https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx?symbol={s}&floorID=0&configID=0&PageIndex=1&PageSize=40&Type=1") or ""
    out = []
    for m in re.finditer(r'timeTitle">([^<]+)</span>.*?href="([^"]+)" title="([^"]*)"', p, re.S):
        try: d = datetime.datetime.strptime(m.group(1).strip(), "%d/%m/%Y %H:%M").date().isoformat()
        except ValueError: continue
        t = " ".join(html.unescape(m.group(3)).split()); h = m.group(2)
        if d >= since and "/du-lieu/" in h and DOCT.search(t):
            out.append((s, d, t, (h if h.startswith("http") else "https://cafef.vn" + h).split("?")[0]))
    return out
with ThreadPoolExecutor(8) as ex: D = [x for l in ex.map(docs, U) for x in l]
HAVE = all(shutil.which(x) for x in ("pdftotext", "pdftoppm", "tesseract"))
def ocr_pdf(b):
    with tempfile.TemporaryDirectory() as td:
        f = os.path.join(td, "a.pdf"); open(f, "wb").write(b)
        try: t = subprocess.run(["pdftotext", "-l", "60", f, "-"], capture_output=True, timeout=90).stdout.decode("utf-8", "replace")
        except Exception: t = ""
        if len(re.findall(r"cổ|của|được|công ty", t.lower())) >= 8 or not HAVE: return t
        try:   # bản scan: OCR tiếng Việt 30 trang đầu
            subprocess.run(["pdftoppm", "-r", "150", "-gray", "-f", "1", "-l", "40", f, os.path.join(td, "p")], timeout=240, check=True)
            ims = sorted(os.path.join(td, x) for x in os.listdir(td) if x.startswith("p"))
            run = lambda im: subprocess.run(["tesseract", im, "-", "-l", "vie"], capture_output=True, timeout=120, env={**os.environ, "OMP_THREAD_LIMIT": "1"}).stdout.decode("utf-8", "replace")
            with ThreadPoolExecutor(4) as ex: return "\n".join(ex.map(run, ims))
        except Exception: return t
def num(x):   # số kiểu Việt: 24.141,88 / 241,4188 / 1.500
    x = x.strip()
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", x): return float(x.replace(".", "").replace(",", "."))
    return float(x.replace(",", "."))
N_ = r"(\d{1,3}(?:\.\d{3})+(?:,\d{1,4})?|\d{1,5}(?:[.,]\d{1,4})?)"
BAD = re.compile(r"biểu quyết|tán thành|đồng ý|không ý kiến|sở hữu|tham dự|có mặt|phiếu hợp lệ|vốn điều lệ|room|nước ngoài|chiếm")
BADA = re.compile(r"^.{0,25}?(tán thành|đồng ý|biểu quyết|tổng số (?:cổ phần|phiếu|cổ đông)|số cổ phần có quyền|số phiếu|cổ đông tham dự)")   # tỷ lệ phiếu đứng trước chữ tán thành
PAR = re.compile(r"mệnh giá|giá|vốn điều lệ")
def parse(t):
    t = " ".join(t.split()); tl = re.sub(r"c[ỗốồổ] t[ứửừự]c", "cổ tức", t.lower())
    cash, bon, snip = [], [], ""
    for m in re.finditer(r"cổ tức", tl):
        w = tl[max(0, m.start() - 150):m.end() + 260]
        if not re.search(r"tiền", w) or re.search(r"cổ tức bằng cổ phiếu|ưu đãi|giá chào bán", w[:260]): continue
        ok = lambda a: not BAD.search(w[max(0, a.start() - 45):a.start(1)]) and not BADA.search(w[a.end():a.end() + 40])   # bỏ tỷ lệ biểu quyết, tán thành, sở hữu
        v = [num(a.group(1)) for a in re.finditer(r"(?:tỷ lệ|tiền mặt|bằng tiền)[^%\d]{0,50}?" + N_ + r"\s*%", w) if ok(a)]
        v += [num(a.group(1)) / 100 for a in re.finditer(N_ + r"\s*(?:đồng|đ)\s*/\s*(?:cổ phiếu|cp|cổ phần)", w) if ok(a) and not PAR.search(w[max(0, a.start() - 30):a.start()])]   # bỏ mệnh giá, giá mua
        v = [x for x in v if 1 <= x <= 300]   # cổ tức tiền tối đa 300% mệnh giá (30.000đ/cp); số lớn hơn là giá hay số khác
        if v:
            cash += v
            if not snip: snip = t[max(0, m.start() - 80):m.end() + 200]
    for m in re.finditer(r"tỷ lệ (?:phát hành|thực hiện quyền|thưởng)", tl):
        w = tl[max(0, m.start() - 400):m.end() + 120]
        if re.search(r"giá chào bán|chào bán cho cổ đông hiện hữu|esop|người lao động", w) or not re.search(r"vốn chủ sở hữu|thưởng|cổ tức bằng cổ phiếu|tăng vốn", w): continue
        a = re.search(r"(?:phát hành|thực hiện quyền|thưởng)[^%\d]{0,30}?" + N_ + r"\s*%", tl[m.start():m.end() + 60])
        r = re.search(r"(\d{1,7})\s*:\s*(\d{1,7})", tl[m.start():m.end() + 60])
        if a and 5 <= num(a.group(1)) <= 1000: bon.append(num(a.group(1)))
        elif r and int(r.group(1)) > 0: bon.append(int(r.group(2)) / int(r.group(1)) * 100)
    return (max(cash) if cash else 0), (max(b for b in bon if b <= 1000) if bon else 0), snip[:300]
def read(u):
    p = get(u) or ""
    cash = bon = 0; snip = ""
    for f in list(dict.fromkeys("https://" + x for x in re.findall(r"(?:https?:)?//((?:cafefnew|cafef1)\.mediacdn\.vn/download/[^\"'\s<>?]+?\.(?:pdf|PDF))", p)))[:3]:
        b = get(f, raw="b", t=90)
        if not b or len(b) > 30e6: continue
        c, bo, sn = parse(ocr_pdf(b))
        if c > cash: cash, snip = c, sn
        bon = max(bon, bo)
    return {"cash": round(cash, 2), "bon": round(bon, 1), "snip": snip}
# đọc trước tài liệu/nghị quyết ĐHCĐ, tờ trình, lấy ý kiến cổ đông; trong cùng loại đọc văn bản mới nhất trước, còn lại để lượt sau
rk = lambda x: (0 if re.search(r"đại hội|đhđcđ|đhcđ|lấy ý kiến|tờ trình", x[2], re.I) else 1, "" if not x[1] else "".join(chr(255 - ord(c)) for c in x[1]))
new = sorted((x for x in D if x[3] not in cache), key=rk)[:MAXDOC]
for s, d, t, u in new: cache[u] = {"s": s, "d": d, "t": t[:160], **read(u)}
px, lq = {}, {}
def hist(s):   # giá đóng cửa thật (chưa điều chỉnh) và giá trị khớp TB 20 phiên (tỷ), nguồn CafeF
    try:
        a = json.loads(get(f"https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol={s}&StartDate=&EndDate=&PageIndex=1&PageSize=20"))["Data"]["Data"]
        return s, a[0]["GiaDongCua"] * 1000, sum(x.get("GiaTriKhopLenh") or 0 for x in a) / max(len(a), 1)
    except Exception: return s, None, None
with ThreadPoolExecutor(6) as ex:
    for s_, p_, l_ in ex.map(hist, sorted({v["s"] for v in cache.values() if v.get("cash") or v.get("bon")})):
        if p_: px[s_], lq[s_] = p_, round(l_, 2)
keep = (today - datetime.timedelta(days=60)).isoformat()
cache = {u: v for u, v in cache.items() if v.get("d", "") >= keep}
items = []
for u, v in cache.items():
    p = px.get(v["s"]); dy = round(v["cash"] * 100 / p * 100, 1) if p and v.get("cash") else 0
    if dy >= DYMIN or v.get("bon", 0) >= BONMIN:
        items.append({"s": v["s"], "d": v["d"], "t": v["t"], "u": u, "cash": v["cash"], "dy": dy, "bon": v.get("bon", 0), "px": p, "lq": lq.get(v["s"]), "snip": v.get("snip", "")})
items.sort(key=lambda x: x["d"], reverse=True)
sent = set(old.get("sent") or [])
topic = os.environ.get("NTFY_TOPIC")
for x in items:
    k = f"{x['s']}:{x['d']}"
    if k in sent or not topic: continue
    w = " · ".join(z for z in [f"cổ tức tiền {x['cash']:g}% mệnh giá (~{x['dy']:g}% giá)" if x["dy"] >= DYMIN else "", f"thưởng/cổ tức cổ phiếu {x['bon']:g}%" if x["bon"] >= BONMIN else "",
                          f"thanh khoản thấp ~{x['lq'] * 1000:.0f} tr/phiên" if x.get("lq") is not None and x["lq"] < 1 else ""] if z)
    try:
        urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/", data=json.dumps({"topic": topic, "title": f"Săn tin: {x['s']} {w}", "message": f"{x['t']} ({x['d']}). Tin để anh xem, chưa phải lệnh.", "priority": 4, "tags": ["mag"], "click": x["u"]}).encode(), method="POST", headers={"Content-Type": "application/json"}), timeout=20)
        sent.add(k)
    except Exception as e: print("ntfy lỗi", e)
json.dump({"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "scan": len(U), "docs": len(D), "read": len(new), "left": sum(1 for x in D if x[3] not in cache), "items": items, "sent": sorted(sent)[-200:]},
          open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(cache, open(CF, "w"), ensure_ascii=False, separators=(",", ":"))
print(f"{len(U)} mã, {len(D)} văn bản trong hạn, đọc mới {len(new)}, tin bất thường {len(items)}:", [(x["s"], x["cash"], x["dy"], x["bon"], x["d"]) for x in items[:10]])
