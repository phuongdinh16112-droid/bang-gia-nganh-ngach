# Văn bản sớm về cổ tức tiền (trước khi có lịch GDKHQ chính thức) -> data/early.json
# Nguồn: tin công bố + toàn văn VNDirect (nghị quyết, lấy ý kiến cổ đông, ĐHĐCĐ, tin DN) và tiêu đề tin CafeF.
# Mã quét: mã từng chia cổ tức tiền >= 3% giá từ 2024. Chỉ giữ văn bản sau đợt GDKHQ gần nhất của mã, có số tiền/tỷ lệ cạnh cụm "cổ tức".
# Backtest (scripts/div_bt.py + thử nghiệm): mua sớm theo văn bản không hơn mua theo lịch chính thức, nên đây là phần THEO DÕI, không phải lệnh mua.
import json, re, sys, html, time, datetime, urllib.request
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
big = {x["code"] for x in past if x["code"] in px and x["dividend"] / px[x["code"]] >= 0.03}
DIVW = re.compile(r"cổ tức")
AMT = re.compile(r"(\d{1,3}(?:[.,]\d{3})+|\d{3,5})\s*(?:đồng|đ)\b|(\d{1,3}(?:[.,]\d{1,2})?)\s*%")
OFFICIAL = re.compile(r"ngày giao dịch không hưởng quyền|ngày đăng ký cuối cùng|gdkhq|chốt danh sách|chốt ds|chốt ngày|chốt cổ tức|thời gian thanh toán|tài liệu trả cổ tức|"
                      r"báo cáo cập nhật|báo cáo lần đầu|earnings|update|ipo", re.I)
CASH = re.compile(r"(tạm ứng|chia|trả|chi trả|thông qua|phân phối|dự kiến)[^.]{0,40}cổ tức[^.]{0,60}(tiền|đ/cp|đồng/cp|đồng/cổ phiếu|\d%)")
STOCKDIV = re.compile(r"cổ tức[^.]{0,40}bằng (cổ phiếu|cp)")
def amounts(t):
    out = []
    for m in DIVW.finditer(t):
        w = t[max(0, m.start() - 120):m.end() + 160]
        for a in AMT.finditer(w):
            if a.group(1): v = int(a.group(1).replace(".", "").replace(",", ""))
            else: v = float(a.group(2).replace(",", ".")) * 100   # % mệnh giá 10.000đ
            if 100 <= v <= 30000 and v % 50 == 0: out.append(int(v))
    return out
def txt(h): return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", h or "")).split())
def scan(s):
    since = max(last_ex.get(s, "2000"), (today - datetime.timedelta(days=75)).isoformat())
    docs = []
    r = get(f"https://api-finfo.vndirect.com.vn/v4/news?q=tagCodes:{s}~newsDate:gt:{since}&size=200&sort=newsDate:desc")
    for x in (r or {}).get("data", []):
        docs.append((x["newsDate"][:10], "VNDirect", x.get("newsTitle") or "", txt(x.get("newsContent"))[:4000]))
    p = get(f"https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx?symbol={s}&floorID=0&configID=0&PageIndex=1&PageSize=60&Type=1", raw=True)
    for m in re.finditer(r'timeTitle">([^<]+)</span>.*?href="([^"]+)" title="([^"]*)"', p or "", re.S):
        try: d = datetime.datetime.strptime(m.group(1).strip(), "%d/%m/%Y %H:%M").date().isoformat()
        except ValueError: continue
        if d > since: docs.append((d, "CafeF", html.unescape(m.group(3)), ""))
    hits = []
    for d, src, ti, ct in docs:
        t = (ti + " " + ct).lower()
        if OFFICIAL.search(t) or not CASH.search(t) or STOCKDIV.search(t): continue
        a = amounts(t)
        if a: hits.append({"d": d, "src": src, "t": ti[:160], "amt": max(set(a), key=a.count)})
    hits.sort(key=lambda h: h["d"])
    return s, hits
with ThreadPoolExecutor(5) as ex: R = dict(ex.map(scan, sorted(big)))
out = []
for s, hits in R.items():
    if not hits or s in upcoming: continue
    amt = hits[-1]["amt"]; dy = amt / px[s] * 100
    if dy < 3 or dy > 40: continue
    out.append({"s": s, "first": hits[0]["d"], "last": hits[-1]["d"], "amt": amt, "px": px[s], "dy": round(dy, 2), "n": len(hits),
                "docs": hits[-3:], "prev": last_ex.get(s)})
out.sort(key=lambda x: -x["dy"])
json.dump({"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"), "items": out},
          open(sys.argv[1] if len(sys.argv) > 1 else "data/early.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(big), "mã quét,", len(out), "có văn bản sớm:", [(x["s"], x["amt"], x["dy"], x["last"]) for x in out[:15]])
