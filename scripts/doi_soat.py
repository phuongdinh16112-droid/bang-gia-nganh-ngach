# Đối soát báo cáo tài chính một mã, trước khi tin bất cứ con số nào. Bốn lớp:
# 1 các bảng trong báo cáo khớp nhau · 2 hai nguồn số khớp nhau · 3 số khớp với bản PDF công ty nộp · 4 ý kiến kiểm toán, và năm đã kiểm toán so với bốn quý tự lập.
# python3 scripts/doi_soat.py MÃ → in từng phép so. mo.py gọi doi_soat(); ghi dòng theo MÃ DÒNG, không theo tên (tên trùng nhau từng làm nợ vay ra 0).
import json, re, os, subprocess, tempfile, hashlib, unicodedata, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from review import rows, prev, vn
TMP = os.path.join(tempfile.gettempdir(), "doi_soat"); ENV = {**os.environ, "OMP_THREAD_LIMIT": "1"}
def web(u):
    e = None
    for _ in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
        except Exception as x: e = x
    raise e
LC = {4: {"kd": "104", "dt": "212", "tc": "311", "ts": "201", "ct": "308", "vay": "303", "tra": "304", "kh": "10201", "tk": "10302", "ln": "101"},
      3: {"kd": "109", "dt": "208", "tc": "309", "ts": "201", "ct": "307", "vay": "303", "tra": "304"}}
def chuan(I, B=None):   # ngân hàng, công ty chứng khoán dùng mẫu khác: đổi về số dòng của công ty thường, dòng nào không tương ứng thì bỏ (MBB 30/12/2026: dòng 5 là lãi mua bán chứng khoán đầu tư mà bị đọc thành lãi gộp)
    ten = (I or ({}, {}))[1]; tt = next((i for i in ("15", "11", "9") if "trước thuế" in ten.get(i, "").lower()), None)
    if tt in ("15", None): return I, B, None
    nh = tt == "11"; v, u = I[0], (B or ({}, {}))[0]; g = {"15": tt, "19": "13" if nh else "11", **({"21": "15"} if nh else {})}
    J = {x: v[y] for x, y in g.items() if y in v}; J["thu"] = {q: sum((v.get(x) or {}).get(q) or 0 for x in ("1", "2", "3", "4", "5", "6", "7")) for q in v.get("1") or {}} if nh else v.get("112") or {}
    if B:
        vc, ng = (u.get("308"), u.get("4")) if nh else (u.get("4"), u.get("5")); vc, ng = vc or {}, ng or {}
        gop = next((y for i, y in u.items() if re.search(r"(?i)vốn điều lệ|vốn góp của (chủ|cổ)|vốn đầu tư của chủ", B[1][i]) and any(y.values())), {})
        B = ({"2": u.get("2") or {}, "4": ng, "302": vc, "301": {q: ng[q] - (vc.get(q) or 0) for q in ng}, "3020101": gop}, {"2": "tổng tài sản", "4": "tổng nguồn vốn", "302": "vốn chủ", "301": "nợ phải trả", "3020101": "vốn góp"})
    return (J, {x: ten.get(y, "") for x, y in g.items()} | {"thu": "tổng thu nhập"}), B, "ngân hàng" if nh else "công ty chứng khoán"
def bang(s, k, n=9):   # B cân đối, I kết quả, C lưu chuyển tiền (kèm kiểu 3 trực tiếp / 4 gián tiếp)
    with ThreadPoolExecutor(4) as ex: a = list(ex.map(lambda t: rows(s, t, k, n), (1, 2, 3, 4)))
    B, I = a[0], a[1]; ty = next((t for t, r in ((4, a[3]), (3, a[2])) if r and any((r[0].get(LC[t]["kd"]) or {}).values())), None)
    if I and B:
        I, B, loai = chuan(I, B)
        if loai: return B, I, None, None
    return B, I, (a[ty - 1] if ty else None), ty
def no_vay(B, p): return sum(v.get(p) or 0 for i, v in B[0].items() if i.startswith("30") and re.search(r"(?i)vay và nợ|trái phiếu chuyển đổi", B[1][i]))
def ocr(u, a, b, lai=False):   # chữ của trang a..b; PDF có sẵn chữ thì lấy thẳng. lai: đọc lại nét hơn và tự xoay trang nằm ngang
    os.makedirs(TMP, exist_ok=True); h = os.path.join(TMP, hashlib.md5(u.encode()).hexdigest()[:12]); T = f"{h}_{a}_{b}{'_lai' if lai else ''}.txt"
    if os.path.exists(T): return open(T).read()
    if not os.path.exists(h + ".pdf"):
        d = web(urllib.parse.quote(u, safe=":/?=&%")); open(h + ".pdf", "wb").write(d)
    x = subprocess.run(["pdftotext", "-layout", "-f", str(a), "-l", str(b), h + ".pdf", "-"], capture_output=True, text=True).stdout
    if lai or len(re.findall(r"\d{1,3}(?:[.,]\d{3}){2,}", x)) < 40:   # trang chữ chỉ có công văn, bảng số vẫn là ảnh (NT2): đọc ảnh
        subprocess.run(["pdftoppm", "-r", "300" if lai else "200", "-gray", "-f", str(a), "-l", str(b), "-png", h + ".pdf", f"{h}_{a}"], capture_output=True)
        P = sorted(os.path.join(TMP, y) for y in os.listdir(TMP) if y.startswith(os.path.basename(h) + f"_{a}-"))
        with ThreadPoolExecutor(4) as ex: x = "\n\f".join(ex.map(lambda y: subprocess.run(["tesseract", y, "-", "-l", "vie", "--psm", "1" if lai else "6"], capture_output=True, text=True, env=ENV).stdout, P))
        for y in P: os.remove(y)
    open(T, "w").write(x); return x
def tim(v, so, dong):   # 2: thấy đúng từng chữ số · 1: lệch một, hai chữ số (ảnh mờ) · 0: không thấy
    for u in (1, 1e3, 1e6):
        t = str(round(abs(v) / u))
        if len(t) == 6 and u == 1e6 and t in so: return 2   # báo cáo ghi theo triệu đồng
        if len(t) < (7 if u > 1 else 8): continue
        if t in so or any(t in d for d in dong): return 2
        if len(t) >= 9 and any(len(x) == len(t) and sum(p != q for p, q in zip(x, t)) <= (2 if len(t) >= 12 else 1) for x in so): return 1
        if len(t) >= 12 and any(t[:j] + t[j + 1:] in d for j in range(len(t)) for d in dong): return 1   # ảnh làm rơi một chữ số
    return 0
def doi_soat(s, k):
    """Trả {"sai": [...] chặn, "xem": [...] phải đọc giải thích, "ok": [...], "P": quý}"""
    B, I, C, ty = bang(s, k); r = {"sai": [], "xem": [], "ok": [], "P": None}
    pt = ((I or [{}])[0].get("15") or {})
    if not pt or not B: r["sai"].append("nguồn không có báo cáo"); return r
    P = max(pt); r["P"] = P; Q = [prev(P, j) for j in range(5)][::-1]; ten = lambda p: f"Q{p[1]}/{p[0]}"; t = 1e9
    i = lambda x, p: (I[0].get(x) or {}).get(p); b = lambda x, p: (B[0].get(x) or {}).get(p); c = lambda x, p: ((C[0].get(LC[ty][x]) if C and x in LC[ty] else None) or {}).get(p); z = lambda x: x or 0
    def so(n, x, y, tol=.005, san=1e9, kho="sai"):
        if x is None or y is None: return
        d = abs(x - y); (r["ok"].append(n) if d <= max(san, tol * max(abs(x), abs(y))) else r[kho].append(f"{n}: {vn(x / t, 1)} so với {vn(y / t, 1)} tỷ"))
    for p in Q:   # lớp 1: cộng trừ trong từng bảng
        so(f"{ten(p)} tài sản = nguồn vốn", b("2", p), b("4", p)); so(f"{ten(p)} nợ + vốn chủ = nguồn vốn", z(b("301", p)) + z(b("302", p)) if b("302", p) else None, b("4", p))
        if i("3", p) is not None:
            so(f"{ten(p)} doanh thu − giá vốn = lãi gộp", i("3", p) - z(i("4", p)), i("5", p))
            so(f"{ten(p)} lãi gộp tới lãi trước thuế", z(i("5", p)) + z(i("6", p)) - z(i("7", p)) + z(i("8", p)) - z(i("9", p)) - z(i("10", p)) + z(i("14", p)), i("15", p))
            so(f"{ten(p)} lãi trước thuế − thuế = lãi sau thuế", z(i("15", p)) - z(i("18", p)), i("19", p)); so(f"{ten(p)} lãi mẹ + thiểu số = lãi sau thuế", z(i("21", p)) + z(i("20", p)) if i("21", p) is not None else None, i("19", p))
        if C:
            so(f"{ten(p)} ba dòng tiền cộng lại = tiền đổi trong kỳ", z(c("kd", p)) + z(c("dt", p)) + z(c("tc", p)) if c("kd", p) is not None else None, (C[0].get("4") or {}).get(p))
            so(f"{ten(p)} tiền cuối kỳ = tiền trên cân đối", (C[0].get("7") or {}).get(p), b("10101", p)); so(f"{ten(p)} lãi trước thuế ở hai bảng", c("ln", p), i("15", p), .01)
    if not C: r["xem"].append("ngân hàng, chứng khoán: máy chỉ so được tổng tài sản, vốn chủ và lãi; nợ xấu, dự phòng, tự doanh phải mở báo cáo gốc" if "thu" in I[0] else "nguồn không có lưu chuyển tiền, phải mở báo cáo gốc")
    if C and any(z(c("kh", p)) < 0 for p in Q): r["xem"].append("khấu hao theo quý ra số âm: công ty sửa số luỹ kế, chỉ được dùng số từ đầu năm")
    a0, a1 = Q[0], Q[-1]; Y = Q[1:]; S = lambda f, x: sum(z(f(x, p)) for p in Y)
    nv = {p: no_vay(B, p) for p in Q}
    if C:
        so("nợ vay đổi một năm = vay thêm − trả nợ", nv[a1] - nv[a0], S(c, "vay") + S(c, "tra"), .1, max(20e9, .05 * nv[a1]), "xem")
        if ty == 4 and b("10104", a1) is not None and b("10104", a0) is not None: so("tồn kho đổi một năm = dòng tiền tồn kho", z(b("10104", a1)) - z(b("10104", a0)), -S(c, "tk"), .15, max(20e9, .1 * z(b("10104", a1))), "xem")
    if b("3020111", a1) is not None and b("3020111", a0) is not None:
        me = S(i, "21") or S(i, "19"); ct = S(c, "ct") if C else 0; le = b("3020111", a1) - b("3020111", a0) - me - ct
        (r["xem"].append(f"lợi nhuận giữ lại đổi thêm {vn(le / t)} tỷ ngoài lãi {vn(me / t)} và cổ tức đã trả {vn(-ct / t)}: tìm lý do (cổ tức chưa trả, trích quỹ, chia cổ phiếu, bán vốn công ty con)") if abs(le) > max(10e9, .25 * abs(me)) else r["ok"].append("lợi nhuận giữ lại khớp lãi và cổ tức"))
    tb = (nv[a1] + nv[a0]) / 2; lv = S(i, "701")
    if tb > 100e9:
        ls = lv / tb * 100; (r["xem"].append(f"lãi vay chỉ bằng {vn(ls, 1)}% nợ: phần còn lại có thể đang tính vào giá trị công trình") if ls < 3.5 else r["xem"].append(f"lãi vay bằng {vn(ls, 1)}% nợ: nợ cuối kỳ thấp hơn nợ thật trong kỳ") if ls > 14 else r["ok"].append(f"lãi vay {vn(ls, 1)}% nợ"))
    pk = [z(b("1010301", p)) for p in (a0, a1)]; dt = [z(i("3", p)) for p in (a0, a1)]
    if pk[0] > 0 and dt[0] > 0 and pk[1] > .15 * dt[1] and pk[1] / pk[0] > 1.3 * max(dt[1] / dt[0], .5): r["xem"].append(f"khách nợ {vn(pk[0] / t)} → {vn(pk[1] / t)} tỷ, tăng nhanh hơn doanh thu {vn(dt[0] / t)} → {vn(dt[1] / t)}")
    def cf(ty_, kieu, end): return json.loads(web(f"https://cafef.vn/du-lieu/Ajax/PageNew/FinanceReport.ashx?Type={ty_}&Symbol={s}&TotalRow=4&EndDate={end}&ReportType={kieu}&Sort=DESC"))["Data"]["Value"]
    try:   # lớp 2: nguồn thứ hai
        n = 0
        for ty_, M in ((1, {"DTTBHCCDV": ("3", i), "LNGBHCCDV": ("5", i), "TotalProfit": ("15", i), "NetIncome": ("21", i)}), (2, {"TotalAsset": ("2", b), "TotalOwnerCapital": ("302", b)})):
            for q in cf(ty_, "QUY", f"{P[1]}-{P[0]}"):
                p = (q["Year"], q["Quater"])
                if p not in Q: continue
                for w in q["Value"]:
                    if w["Code"] in M and w["Value"]:
                        x, f = M[w["Code"]]; n += 1; v = w["Value"] * 1e3
                        if x == "21" and (f(x, p) is None or abs(v - z(i("19", p))) <= 1e9): continue   # CafeF hay ghi cả phần cổ đông thiểu số
                        if x == "3" and abs(v - z(i("1", p))) <= 1e9: continue   # CafeF ghi doanh thu chưa trừ chiết khấu
                        so(f"{ten(p)} {w['Name'].lower()}, hai nguồn khác nhau" + ("" if p == P else " (số quý cũ đã bị sửa lại, xem báo cáo soát xét)"), f(x, p), v, .01, 1e9, "sai" if p == P else "xem")
        if not n: r["xem"].append("không có nguồn thứ hai để so")
    except Exception as e: r["xem"].append(f"nguồn thứ hai lỗi {e!r}"[:80])
    y = P[0] - 1   # lớp 4a: năm đã kiểm toán so với bốn quý tự lập
    N = rows(s, 2, (y, 0), 1); L4 = rows(s, 2, (y, 4), 4); N, L4 = (chuan(x)[0] if x else x for x in (N, L4)); f = lambda x: ((N or [{}])[0].get(x) or {}).get((y, 0))
    if f("15") and L4:
        for x, n in (("3", "doanh thu"), ("15", "lãi trước thuế"), ("21", "lãi công ty mẹ")):
            v = (L4[0].get(x) or {})
            if len(v) == 4: so(f"{n} năm {y}: bốn quý và báo cáo năm đã kiểm toán", sum(v.values()), f(x), .03, 2e9, "xem")
    else: r["xem"].append(f"nguồn không có báo cáo năm {y} để so với bốn quý")
    try:   # lớp 3: bản PDF công ty nộp
        D = json.loads(web(f"https://cafef.vn/du-lieu/Ajax/PageNew/FileBCTC.ashx?Symbol={s}&Type=1&Year=0"))["Data"] or []
        g = [x for x in D if (x["Year"], x["Quarter"]) == P and "giải trình" not in x["Name"].lower()]; g = [x for x in g if "hợp nhất" in x["Name"].lower()] or [x for x in g if "công ty mẹ" not in x["Name"].lower()] or g
        if not g: r["xem"].append("chưa có bản PDF quý này")
        else:
            x = ocr(g[0]["Link"], 1, 13); so_ = {re.sub(r"\D", "", m) for m in re.findall(r"\d{1,3}(?:\s?[.,]\s?\d{3}){1,}", x)}; dg = [re.sub(r"\D", "", l) for l in x.split("\n")]; dg = [l for l in dg if len(l) > 8]
            nam = [p for p in Q if p[0] == P[0]]; ytd = lambda n: sum(z(c(n, p)) for p in nam) if C and all(c(n, p) is not None for p in nam) else None
            M = {"tổng tài sản": b("2", P), "vốn chủ": b("302", P), "tiền": b("10101", P), "phải thu ngắn hạn": b("10103", P), "tồn kho": b("10104", P), "vay ngắn hạn": b("3010101", P), "vay dài hạn": b("3010206", P),
                 "doanh thu": i("3", P), "lãi gộp": i("5", P), "lãi trước thuế": i("15", P), "lãi sau thuế": i("19", P), "tiền kinh doanh từ đầu năm": ytd("kd"), "tiền đầu tư từ đầu năm": ytd("dt"), "tiền tài chính từ đầu năm": ytd("tc")}
            ln = {n: sum(z(i(k_, p)) for p in nam) for n, k_ in (("doanh thu", "3"), ("lãi gộp", "5"), ("lãi trước thuế", "15"), ("lãi sau thuế", "19"))}
            if C: ln.update({"tiền kinh doanh từ đầu năm": c("kd", P), "tiền đầu tư từ đầu năm": c("dt", P), "tiền tài chính từ đầu năm": c("tc", P)}); ln = {n: v for n, v in ln.items() if v}   # số quý đọc hỏng thì thử số từ đầu năm
            K = {n: tim(v, so_, dg) or (tim(ln[n], so_, dg) if n in ln else 0) for n, v in M.items() if v and abs(v) >= 1e9}; r["goc"] = {"file": g[0]["Name"], "thay": sum(v > 0 for v in K.values()), "tong": len(K)}
            kt = [n for n, v in K.items() if not v]
            if kt:   # còn thiếu số: đọc lại lượt hai rồi mới kết luận
                x = ocr(g[0]["Link"], 2, 15, True); so_ |= {re.sub(r"\D", "", m) for m in re.findall(r"\d{1,3}(?:\s?[.,]\s?\d{3}){1,}", x)}; dg += [l for l in (re.sub(r"\D", "", l) for l in x.split("\n")) if len(l) > 8]
                for n in kt: K[n] = tim(M[n], so_, dg) or (tim(ln[n], so_, dg) if n in ln else 0)
                r["goc"]["thay"] = sum(v > 0 for v in K.values()); kt = [n for n, v in K.items() if not v]
            if len(kt) > len(K) / 2: r["sai"].append(f"bản gốc đọc ra {len(K) - len(kt)}/{len(K)} số: phải mở PDF nhìn bằng mắt")
            else:
                r["ok"] += [f"{n} đúng bản gốc" for n, v in K.items() if v]
                if kt: r["sai"].append("không thấy trong bản gốc: " + ", ".join(f"{n} {vn(M[n] / t, 1)} tỷ" for n in kt))
        g = [x for x in D if re.search(r"soát xét|kiểm toán", x["Name"])]; g = [x for x in g if "hợp nhất" in x["Name"].lower()] or [x for x in g if "công ty mẹ" not in x["Name"].lower()] or g   # lớp 4b: ý kiến kiểm toán
        if not g: r["xem"].append("không có báo cáo soát xét hay kiểm toán")
        else:
            x = re.sub(r"\s+", " ", unicodedata.normalize("NFC", ocr(g[0]["Link"], 2, 8))); n = g[0]["Name"].replace("Báo cáo tài chính ", "")
            if not re.search(r"(?i)trung thực và hợp lý", x): x += " " + re.sub(r"\s+", " ", unicodedata.normalize("NFC", ocr(g[0]["Link"], 2, 7, True)))
            w = [m[0] for m in re.finditer(r"(?i).{0,60}(kết luận ngoại trừ|ý kiến kiểm toán ngoại trừ|ý kiến ngoại trừ|cơ sở của (?:kết luận|ý kiến)[^.]{0,20}ngoại trừ|từ chối|không thể thu thập|trái ngược|nghi ngờ đáng kể|không chắc chắn trọng yếu).{0,120}", x)]
            nm = [m[0] for m in re.finditer(r"(?i)vấn đề (?:cần )?nhấn mạnh.{0,260}", x)]
            if w: r["sai"].append(f"kiểm toán có ý kiến, {n}: …{w[0]}…")
            elif not re.search(r"(?i)trung thực và hợp lý|kết luận của kiểm toán viên|ý kiến của kiểm toán viên", x): r["xem"].append(f"chưa đọc được trang ý kiến kiểm toán ({n})")
            else: r["ok"].append(f"kiểm toán chấp nhận toàn phần ({n})")
            if nm: r["xem"].append(f"kiểm toán nhấn mạnh: {nm[0]}")
    except Exception as e: r["xem"].append(f"đọc bản gốc lỗi {e!r}"[:120])
    return r
if __name__ == "__main__":
    import sys, datetime
    from review import last
    for s in sys.argv[1:]:
        r = doi_soat(s, last((datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date())); print(f"\n== {s} {r['P']} · khớp {len(r['ok'])} · bản gốc {r.get('goc')}")
        for x in r["sai"]: print("  SAI", x)
        for x in r["xem"]: print("  XEM", x)
