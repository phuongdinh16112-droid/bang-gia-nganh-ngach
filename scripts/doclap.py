# Kiểm tra độc lập: chạy NGOÀI GitHub Actions (tác vụ hẹn giờ của Claude), không dùng chung mã với bộ máy, chỉ đọc, không sửa, không đụng luật mua bán.
# python3 scripts/doclap.py → xem trang thật có chạy đúng giờ không, so số với nguồn khác, luật có bị đổi không. Dòng cuối "ỔN" hoặc "HỎNG: …".
import collections, datetime as dt, json, os, random, re, shutil, subprocess, sys, tempfile, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
VN = dt.timezone(dt.timedelta(hours=7)); NOW = dt.datetime.now(VN); M = NOW.hour * 60 + NOW.minute; NGAY = NOW.date().isoformat()
REPO = "phuongdinh16112-droid/bang-gia-nganh-ngach"; WEB = "https://phuongdinh16112-droid.github.io/bang-gia-nganh-ngach/"
bad, ok, chua = [], [], []
def get(u, js=True, t=25):
    for k in range(2):
        try:
            z = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=t).read().decode("utf-8", "replace")
            return json.loads(z) if js else z
        except Exception as e: err = e
    raise err
def tuoi(at):
    t = dt.datetime.fromisoformat(at.replace("Z", "+00:00")); t = t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)
    return (NOW - t).total_seconds() / 60, t.astimezone(VN)
def viec(ten):   # một việc hỏng không làm mất các việc khác; nguồn đối chiếu lỗi thì ghi "chưa kiểm được", không nói là ổn
    def w(f):
        def g():
            try: return f()
            except Exception as e: chua.append(f"{ten} ({type(e).__name__})")
        V.append(g); return g
    return w
V = []; F = {}
def tai(f):
    try: F[f] = get(WEB + f"data/{f}.json?t={NOW.timestamp():.0f}")
    except Exception as e: bad.append(f"trang không mở được {f}.json ({type(e).__name__})")
def nen(res, ngay): return sorted({dt.datetime.fromtimestamp(t, VN).date().isoformat() for t in get(f"https://services.entrade.com.vn/chart-api/v2/ohlcs/index?resolution={res}&symbol=VNINDEX&from={int(NOW.timestamp()) - ngay * 86400}&to={int(NOW.timestamp())}")["t"]})
def phien_cuoi(): return sorted({*nen("1D", 20), *nen("1", 1)})   # nến phút để biết hôm nay có giao dịch không (nến ngày của hôm nay ra muộn)
def chua_dang(at):   # kho đã có bản mới hơn trang: máy săn tin vẫn chạy, hỏng ở bước đưa lên trang (02/01/2027)
    try: k = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../data/scout.json")))["at"]
    except Exception: return ""
    return f"; kho đã có bản {tuoi(k)[1]:%H:%M %d/%m}, trang chưa được đăng" if k > at else ""
@viec("giờ chạy")
def gio():
    L = phien_cuoi(); mo = NOW.weekday() < 5 and (L[-1] == NGAY or M < 9 * 60 + 20)
    lim = [("quotes", 15, "giá"), ("news", 45, "tin"), ("signals", 45, "tín hiệu")] if mo and (555 <= M <= 690 or 795 <= M <= 895) else [("news", 100, "tin")] if mo and 540 <= M <= 1320 else []
    for f, m, ten in lim:
        if f in F:
            a, t = tuoi(F[f]["at"])
            (bad if a > m else ok).append(f"{ten} cập nhật {t:%H:%M}" + (f", trễ {a:.0f} phút" if a > m else ""))
    if mo and M >= 500 and "base" in F:
        c = [d for d in L if d < NGAY][-1]
        (ok if F["base"]["asof"][:10] >= c else bad).append(f"mức tham khảo tính tới phiên {F['base']['asof'][:10]}" + ("" if F["base"]["asof"][:10] >= c else f", đáng ra {c}"))
    if "scout" in F:
        a, t = tuoi(F["scout"]["at"]); s = F["scout"]
        if a > (16 if NOW.weekday() < 6 else 40) * 60: bad.append(f"Săn tin chạy lần cuối {t:%H:%M %d/%m}" + chua_dang(s["at"]))
        else: ok.append(f"Săn tin {t:%H:%M %d/%m}")
        if s.get("m", 6) < 6: bad.append(f"Săn tin chỉ {s['m']}/6 máy chạy")
        if s.get("cu"): bad.append(f"{s['cu']} văn bản còn đọc bằng bản cũ")
        if s.get("sot"): ok.append(f"{len(s['sot'])} văn bản chờ đọc tay: " + ", ".join(x["s"] for x in s["sot"][:8]))
@viec("giá")
def gia():   # giá trên trang (FireAnt) so với bảng giá VPS: chỉ so khi giá mới lấy dưới 20 phút hoặc ngoài phiên
    q = F["quotes"]["q"]; a, _ = tuoi(F["quotes"]["at"]); trong = 540 <= M <= 900
    if trong and a > 20: return
    v = {x["sym"]: x for x in get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(q))}; n = 0; sai = []; tc = []
    for s, x in q.items():
        if s not in v: continue
        n += 1; r, p = float(v[s].get("r") or 0) * 1000, float(v[s].get("lastPrice") or 0) * 1000
        if r and x[0] and abs(x[0] / r - 1) > .003: tc.append(s)
        if p and x[3] and abs(x[3] / p - 1) > (.03 if trong else .005): sai.append(f"{s} {x[3]:.0f}/{p:.0f}")
    if n < .8 * len(q): chua.append(f"giá: chỉ so được {n} mã"); return
    (bad if len(sai) > 3 else ok).append(f"giá lệch nguồn khác {len(sai)}/{n} mã" + (": " + ", ".join(sai[:5]) if sai else ""))
    if len(tc) > 15: chua.append(f"giá tham chiếu khác {len(tc)} mã (đổi ngày hoặc UPCoM)")
@viec("giá trị khớp")
def khop():   # 12 mã ngẫu nhiên mỗi ngày: giá trị khớp TB 20 phiên tính lại từ CafeF
    B = F["base"]["base"]; S = random.Random(NGAY).sample([s for s in B if B[s][1] and B[s][1] >= .3], 12); a = F["base"]["asof"][:10]
    d1 = dt.date.fromisoformat(a); d0 = d1 - dt.timedelta(days=45)
    def f(s):
        r = []
        for pg in (1, 2):
            z = get(f"https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol={s}&StartDate={d0:%m/%d/%Y}&EndDate={d1:%m/%d/%Y}&PageIndex={pg}&PageSize=20")["Data"]["Data"] or []; r += z
            if len(z) < 20: break
        z = [float(x["GiaTriKhopLenh"]) for x in r[:20]]
        return s, sum(z) / 20 if len(z) == 20 else None, B[s][1]
    with ThreadPoolExecutor(4) as ex: R = [x for x in ex.map(f, S) if x[1]]
    sai = [f"{s} {b:.2f} thay vì {c:.2f} tỷ" for s, c, b in R if abs(b / c - 1) > .25]
    if len(R) < 6: chua.append(f"giá trị khớp: chỉ {len(R)} mã đủ dữ liệu"); return
    (bad if len(sai) >= 2 else ok).append(f"giá trị khớp lệch {len(sai)}/{len(R)} mã" + (": " + ", ".join(sai[:4]) if sai else ""))
HO = "https://api.hsx.vn/"
def tai_ve(u, t=30): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=t).read()
def chu(b):   # chữ trong PDF của Sở; phần lớn là ảnh quét nên phải nhận chữ
    t = subprocess.run(["pdftotext", "-l", "3", "-", "-"], input=b, capture_output=True, timeout=40).stdout.decode("utf-8", "replace")
    if len(t.split()) > 100: return t
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-r", "170", "-gray", "-l", "2", "-", d + "/p"], input=b, timeout=60, capture_output=True)
        return "\n".join(subprocess.run(["tesseract", os.path.join(d, x), "-", "-l", "vie"], capture_output=True, timeout=90, env={**os.environ, "OMP_THREAD_LIMIT": "1"}).stdout.decode("utf-8", "replace") for x in sorted(os.listdir(d)))
def so_hose(e, ID):   # True: thông báo của Sở có đúng số tiền và ngày chốt; chuỗi: Sở ghi khác; None: không lấy được ở Sở
    if e["s"] not in ID: return None
    L = get(f"{HO}n/api/v1/1/news/securities/{ID[e['s']]}/1?pageIndex=1&pageSize=25")["data"]["list"]
    L = [x for x in L if re.search("ĐKCC|đăng ký cuối cùng", x["title"], re.I) and re.search("cổ tức|bằng tiền", x["title"], re.I) and NOW.timestamp() - x["postedDate"] < 75 * 86400]
    ex = dt.date.fromisoformat(e["ex"]); ngay = [ex + dt.timedelta(days=k) for k in range(1, 6)]; co = False
    for x in sorted(L, key=lambda x: "Thông báo" not in x["title"])[:2]:
        for f in get(f"{HO}m/api/v1/1/mediafiles/1/{x['id']}?pageIndex=1&pageSize=9")["data"]["list"][:2]:
            t = re.sub(r"\s+", "", chu(tai_ve("https://staticfile.hsx.vn" + urllib.parse.quote(f["filePath"][1:])))); co = co or len(t) > 300
            tien = {float(m.replace(".", "").replace(",", ".")) for m in re.findall(r"(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?)(?:đồng|đông|đổng|VND|VNĐ)", t, re.I)}
            if any(abs(v - e["d"]) < .02 * e["d"] for v in tien) and any(re.search(rf"(?<!\d)0?{d.day}/0?{d.month}/{d.year}", t) for d in ngay): return True
    return "khác" if co else None
@viec("ngày chốt cổ tức")
def cotuc():   # đợt cổ tức tiền sắp tới: thông báo gốc của Sở HOSE trước; mã HNX, UPCoM hoặc Sở không có thì mới so lịch CafeF
    L = sorted((e for e in F["signals"]["ev"] if e["ex"] > NGAY and e.get("d")), key=lambda e: -(e.get("val") or 0))[:15]
    try: ID = {x["code"]: x["id"] for x in get(HO + "l/api/v1/1/securities/stock?pageIndex=1&pageSize=2000")["data"]["list"]}
    except Exception: ID = {}; chua.append("không vào được trang Sở HOSE")
    if not shutil.which("tesseract"): chua.append("máy này thiếu bộ nhận chữ nên không đọc được văn bản của Sở, cổ tức chỉ so CafeF")
    def f(e):
        try: h = so_hose(e, ID)
        except Exception: h = None
        if h is True: return e, "", "HOSE"
        K = get(f"https://cafef.vn/du-lieu/Ajax/PageNew/LichSuKien.ashx?Symbol={e['s']}")["Data"] or []; r = {}
        for k in K:
            d = dt.datetime.fromtimestamp(int(re.search(r"-?\d+", k["Time"])[0]) / 1000, VN).date().isoformat()
            for t in k["Text"]:
                m = re.search(r"Cổ tức bằng Tiền, tỷ lệ ([\d.,]+)%", t)
                if m: r[d] = r.get(d, 0) + float(m[1].replace(",", ".")) * 100
        s = {d: v for d, v in r.items() if d > NGAY}
        if not s: return (e, f"{e['s']} văn bản HOSE không thấy {e['d']:.0f}đ chốt sau {e['ex'][8:]}/{e['ex'][5:7]}, cần mở xem", "") if h else (e, None, "")
        return e, "" if any(d == e["ex"] and abs(v / e["d"] - 1) < .02 for d, v in s.items()) else f"{e['s']} trang ghi {e['ex'][8:]}/{e['ex'][5:7]} {e['d']:.0f}đ, CafeF ghi " + ", ".join(f"{d[8:]}/{d[5:7]} {v:.0f}đ" for d, v in s.items()), "CafeF, HOSE đọc chưa ra" if h else "CafeF"
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(f, L))
    k = [r for _, r, _ in R if r]; o = [e["s"] for e, r, _ in R if r is None]; g = lambda w: [e["s"] for e, r, n in R if r == "" and n == w]
    (bad if k else ok).append(f"cổ tức sắp chốt khớp {sum(r == '' for _, r, _ in R)}/{len(R)} mã; theo HOSE: {', '.join(g('HOSE')) or 'không mã nào'}; theo CafeF (Sở không có): {', '.join(g('CafeF')) or 'không'}"
        + (f"; HOSE có văn bản nhưng số không khớp hoặc mờ, CafeF khớp: {', '.join(g('CafeF, HOSE đọc chưa ra'))}" if g("CafeF, HOSE đọc chưa ra") else "") + ("; lệch: " + "; ".join(k[:4]) if k else "") + ("; chưa nguồn nào có: " + ", ".join(o) if o else ""))
    if len(o) > len(L) / 2: chua.append("cổ tức: thiếu quá nửa số mã")
@viec("lượt chạy GitHub")
def luot():
    q = f"repos/{REPO}/actions/runs?per_page=60"
    try: R = get("https://api.github.com/" + q)["workflow_runs"]
    except Exception: R = json.loads(subprocess.run(["gh", "api", q], capture_output=True, text=True, timeout=40).stdout)["workflow_runs"]
    k = collections.Counter(); m = {}
    for r in R:
        if tuoi(r["created_at"])[0] < 1440 and r["name"] not in m and r["conclusion"] in ("success", "failure", "timed_out"): m[r["name"]] = r["conclusion"]   # lượt mới nhất của từng máy
    h = [n for n, c in m.items() if c != "success"]
    if h: bad.append("lượt mới nhất hỏng: " + ", ".join(h))
    else: ok.append(f"{len(m)} máy GitHub, lượt mới nhất đều xong")
@viec("luật và sổ lệnh")
def luat():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    for f, w in (("khoa", "luật chưa bị đổi"), ("soat", "sạch"), ("check", "ổn"), ("thu_tien", "đọc số tiền: ổn")):
        z = subprocess.run([sys.executable, f"scripts/{f}.py"], capture_output=True, text=True, timeout=100).stdout.strip().split("\n")[-1]
        if w not in z: bad.append(f"{f}: {z[:160]}")
    ok.append("đã soát luật, sổ lệnh, máy đọc")
if __name__ == "__main__":
    with ThreadPoolExecutor(5) as ex: list(ex.map(tai, ("quotes", "news", "signals", "base", "scout")))
    with ThreadPoolExecutor(6) as ex: list(ex.map(lambda f: f(), V))
    print("\n".join("· " + x for x in ok))
    if chua: print("Chưa kiểm được: " + "; ".join(chua))
    print(f"{NOW:%H:%M %d/%m} " + ("HỎNG: " + "; ".join(bad) if bad else "ỔN" if not chua else "chưa thấy hỏng, có mục chưa kiểm được"))
