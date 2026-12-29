# Tin & sự kiện 45 ngày gần nhất theo mã -> data/news.json (300 tin mới nhất): công bố thông tin từ Sở GDCK (HOSE) trước, CafeF bù mã UPCoM và tin cũ
import json, sys, re, html, time, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
from groups import SYMS, UA
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7)))
def get(sym):
    u = f"https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx?symbol={sym}&floorID=0&configID=0&PageIndex=1&PageSize=20&Type=1"
    for i in range(3):
        try: return sym, urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf-8", "replace")
        except Exception: time.sleep(2)
    return sym, None
with ThreadPoolExecutor(4) as ex: pages = dict(ex.map(get, SYMS))
rows = []
# Nguồn gốc: công bố thông tin của doanh nghiệp niêm yết trên trang Sở GDCK TP.HCM (HOSE, từ 28/12/2026 gồm cả mã chuyển từ HNX), 10 ngày gần nhất.
# CafeF chỉ dùng cho mã UPCoM và tin cũ hơn; tin trùng (cùng mã, cùng ngày, cùng tiêu đề) lấy bản của Sở.
import unicodedata
slug = lambda t: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", t.lower().replace("đ", "d")).encode("ascii", "ignore").decode()).strip("-")
SS = set(SYMS); nh = 0
try:
    for pg in range(1, 16):
        q = f"https://api.hsx.vn/n/api/v1/1/news/newstype/0/1?pageIndex={pg}&pageSize=200&startDate={(now - datetime.timedelta(days=10)):%Y-%m-%d}&endDate={now:%Y-%m-%d}"
        L = (json.load(urllib.request.urlopen(urllib.request.Request(q, headers=UA), timeout=60)).get("data") or {}).get("list") or []
        for x in L:
            t = " ".join(html.unescape(x.get("title") or "").split()); m = re.match(r"([A-Z0-9]{3}):", t)
            if not m or m.group(1) not in SS: continue
            dt = datetime.datetime.fromtimestamp(int(x["postedDate"]), datetime.timezone.utc).replace(tzinfo=now.tzinfo)   # Sở ghi sẵn giờ Việt Nam vào số giây: không cộng 7 tiếng lần nữa (28/12/2026: tin HAH 10:32 hiện 17:32)
            rows.append({"s": m.group(1), "p": dt.isoformat(timespec="minutes"), "t": t, "u": f"https://www.hsx.vn/tin-tuc/{slug(t)}/{x['id']}", "src": "HOSE"}); nh += 1
        if len(L) < 200: break
except Exception as e: print("tin Sở GDCK lỗi", e)
print("tin từ Sở GDCK:", nh)
for sym, page in pages.items():
    if not page: continue
    for m in re.finditer(r'timeTitle">([^<]+)</span>.*?href="([^"]+)" title="([^"]*)"', page, re.S):
        ts, href, title = m.group(1).strip(), m.group(2), " ".join(html.unescape(m.group(3)).split())
        try: dt = datetime.datetime.strptime(ts, "%d/%m/%Y %H:%M").replace(tzinfo=now.tzinfo)
        except ValueError: continue
        if (now - dt).days > 45: continue
        url = (href if href.startswith("http") else "https://cafef.vn" + href).split("?")[0].replace("http://", "https://")
        rows.append({"s": sym, "p": dt.isoformat(timespec="minutes"), "t": title, "u": url})
seen = set(); items = []
nk = lambda r: (r["s"], r["p"][:10], re.sub(r"\W", "", r["t"].lower())[:60])
for r in sorted(rows, key=lambda r: (r["p"][:10], r.get("src") == "HOSE", r["p"]), reverse=True):   # cùng ngày: bản của Sở đứng trước
    if (r["s"], r["u"]) in seen or nk(r) in seen: continue
    seen.add((r["s"], r["u"])); seen.add(nk(r)); items.append(r)
# Tin đã mở văn bản gốc đọc: {đường dẫn: [loại, nội dung]}, thay cho tiêu đề không nói gì
try: TAY = json.load(open("data/tin_tay.json"))
except Exception: TAY = {}
for r in items:
    if r["u"] in TAY: r["k"], r["t"] = TAY[r["u"]][0], f'{r["s"]}: {TAY[r["u"]][1]}'
TAGR = [("thoái vốn", r"^(?!.*nhận chuyển nhượng).*(?:thoái (toàn bộ )?vốn|chuyển nhượng (toàn bộ )?(vốn|cổ phần|phần vốn)|bán (toàn bộ )?(cổ phần|phần vốn))"),
        ("hợp đồng", r"^(?!.*(kiểm toán|vay|tín dụng|ngân hàng|thuê|truyền thông|bảo lãnh|liên quan|lao động|tư vấn)).*(trúng thầu|thắng thầu|ký (kết )?hợp đồng|hợp đồng (thi công|cung cấp|mua bán|xây|EPC))"),
        ("sáp nhập", r"sáp nhập"), ("mua CP quỹ", r"mua (lại )?cổ phiếu quỹ|mua lại cổ phiếu"), ("chào mua", r"chào mua công khai"),
        ("lãnh đạo mua", r"(đăng ký mua|đã mua)\b(?!.*(cổ phiếu quỹ|quyền mua))"), ("dự án", r"chủ trương đầu tư|giao đất|phê duyệt (quy hoạch|dự án)|khởi công")]
TAGR = [(k, re.compile(x, re.I)) for k, x in TAGR]
tags = {}
for r in items:
    if (now - datetime.datetime.fromisoformat(r["p"])).days > 30: continue
    t = re.sub(r"^[A-Z0-9]{3}:\s*", "", r["t"])
    for k, rx in TAGR:
        if rx.search(t): tags.setdefault(r["s"], []).append([k, r["p"][:10], r["t"], r["u"]]); break
if len(items) < 20: sys.exit("Quá ít tin: %d" % len(items))
json.dump({"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"), "items": items[:300], "tags": tags}, open(sys.argv[1], "w"), ensure_ascii=False, separators=(",", ":"))
print("tin", len(items))
