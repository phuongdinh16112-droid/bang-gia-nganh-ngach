# Não mổ một mã: gõ mã là chạy đủ mọi bước kiểm bắt buộc, in hồ sơ và cờ đỏ, ghi data/mo.json. Không ra lệnh, không đụng luật máy.
# python3 scripts/mo.py MÃ [MÃ...] · check.py gọi thieu(): mã trong Canh mua của Não chưa qua đủ bước, hoặc dính cờ chặn, thì báo lỗi.
import json, re, sys, os, html, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
from review import prev, last, vn, get, rows
from doi_soat import doi_soat, bang, no_vay, LC
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "mo.json")
BUOC = ["doi_soat", "so_huu", "huy", "tin", "lai", "tien", "no", "loang", "gia", "khop"]
CHAN = ("doi_soat", "huy", "so_huu")   # cờ ở ba bước này là chặn: không được đưa vào Canh mua. Khớp lệnh thấp chỉ cảnh báo (chủ trang cho mã thanh khoản thấp vào Canh mua)
KEY = re.compile(r"(?i)đại chúng|chào bán|riêng lẻ|phát hành|tăng vốn|thoái vốn|xử phạt|truy thu|vi phạm|khởi tố|thanh tra|kiểm toán|cổ tức|bất thường|đăng ký (mua|bán)|đã (mua|bán)|trúng|dự án|giấy phép|từ nhiệm|miễn nhiệm|chậm|đính chính|bảo đảm|thế chấp|bảo lãnh|cho vay|bên liên quan|người có liên quan|nội dung.{0,12}nghị quyết")
KIN = re.compile(r"(?i)nội dung.{0,12}nghị quyết|nghị quyết (hđqt|hội đồng quản trị)( số [\w/.,\- ]+)?( ngày [\d./ ]+)?\s*$")   # tiêu đề không nói bên trong có gì (VPL 28/12/2026: ba nghị quyết là đem tài sản bảo đảm 5.595 tỷ trái phiếu của Vinhomes)
GIUP = re.compile(r"(?i)(bảo đảm|thế chấp|bảo lãnh|cho vay).{0,80}(trái phiếu|nghĩa vụ|khoản vay|công ty)|(thế chấp|bảo lãnh).{0,60}bảo đảm cho ")
AN = re.compile(r"(?i)khởi tố|tạm giam|bị bắt|từ chối (kiểm toán|đưa ra ý kiến)|không đưa ra ý kiến")   # lãnh đạo vướng vòng lao lý hay kiểm toán từ chối trong một năm: chặn (TV1 29/12/2026: chủ tịch bị bắt, Big4 từ chối kiểm toán mà máy mổ báo "không có tin xấu")
T = lambda: (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
def web(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read().decode("utf-8", "replace")
def so_huu(s):
    d = (json.loads(web(f"https://cafef.vn/du-lieu/Ajax/PageNew/CoCauSoHuu.ashx?Symbol={s}")).get("Data") or {}).get("CoDongSoHuu") or []
    L = sorted(((float((x["AssetRate"] or "0").replace(",", ".")), x["Name"], x["UpdatedDate"]) for x in d), reverse=True)
    if not L: return "chưa có số cổ đông, phải mở báo cáo quản trị", None
    t = f"lớn nhất {L[0][1]} {vn(L[0][0], 1)}%, các cổ đông lớn cộng lại {vn(sum(x[0] for x in L), 1)}% (cập nhật {L[0][2]})"
    lon, L5 = sum(x[0] for x in L if x[0] >= 5), [x for x in L if x[0] >= 5]
    try: dc = dai_chung(s)
    except Exception as e: dc = None; print("lỗi tin đại chúng", s, repr(e)[:60])
    if dc: return t, f"công ty đã công bố thiếu điều kiện công ty đại chúng ({dc[0]}: {dc[1][:90]}): mở bản mới nhất xem đã sửa chưa, hạn chót ngày nào, có được miễn theo Khoản 7 Điều 59 Luật 68/2025 không"
    if L[0][0] > 90: return t, "một cổ đông nắm trên 90%, không đủ điều kiện công ty đại chúng, có thể bị huỷ niêm yết: mở công bố xem có được miễn theo Khoản 7 Điều 59 Luật 68/2025 không, hạn chót ngày nào"
    if sum(x[0] for x in L) > 100: return t, "số cổ đông vô lý, phải đối chiếu báo cáo quản trị; cộng các cổ đông từ 5% đang còn, trên 90% là thiếu điều kiện công ty đại chúng"
    if lon > 88: return t, f"{len(L5)} cổ đông từ 5% trở lên giữ {vn(lon, 1)}%, cổ đông nhỏ còn {vn(100 - lon, 1)}% ({'dưới' if lon > 90 else 'sát'} mức 10% để là công ty đại chúng), có thể bị huỷ niêm yết: đối chiếu báo cáo gần nhất"
    return t, None
def dai_chung(s):   # công bố "không đáp ứng điều kiện công ty đại chúng" gần nhất, không giới hạn 150 ngày (DHG báo 25/3/2026, VGR báo 15/5/2025 mà bước tin không thấy)
    o = []
    for p in range(1, 9):   # đọc lùi tới đầu 2025, lúc luật mới có hiệu lực
        t = web(f"https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx?symbol={s}&floorID=0&configID=0&PageIndex={p}&PageSize=60&Type=1")
        z = [("-".join(reversed(a.split("/"))), html.unescape(b).strip()) for a, b in re.findall(r'timeTitle">(\d\d/\d\d/\d{4})[^<]*</span>.*?title="(.*?)">', t, re.S)]
        o += z
        if not z or min(x[0] for x in z) < "2025-01-01": break
    o = sorted(((d, x) for d, x in o if re.search(r"(?i)đại chúng", x) and re.search(r"(?i)không|chưa|đáp ứng|điều kiện", x) and re.match(s + ":", x)), reverse=True)
    return o[0] if o and re.search(r"(?i)không|chưa", o[0][1]) else None
def tin(s):   # văn bản đã mở đọc (data/tin_tay.json, khoá là đường dẫn) thì thay tiêu đề bằng nội dung thật
    t = web(f"https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx?symbol={s}&floorID=0&configID=0&PageIndex=1&PageSize=60&Type=1"); lo = (T() - datetime.timedelta(days=150)).isoformat(); o = []
    try: DOC = {k.split("cafef.vn")[-1].split("?")[0]: v for k, v in json.load(open(os.path.join(os.path.dirname(F), "tin_tay.json"))).items()}
    except Exception: DOC = {}
    for a, u, b in re.findall(r"""timeTitle">(\d\d/\d\d/\d{4})[^<]*</span>.*?href=['"](.*?)['"][^>]*title="(.*?)">""", t, re.S):
        d, x, r = "-".join(reversed(a.split("/"))), html.unescape(b).strip(), DOC.get(u.split("cafef.vn")[-1].split("?")[0])
        if d >= lo and (KEY.search(x) or KIN.search(x)): o.append((d, f"{s}: đã đọc, {r[1]}" if r else x))
    return o
def an(s):
    lo, L = (T() - datetime.timedelta(days=365)).isoformat(), []
    for p in (1, 2, 3):
        t = web(f"https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx?symbol={s}&floorID=0&configID=0&PageIndex={p}&PageSize=50&Type=2"); z = [("-".join(reversed(a.split("/"))), html.unescape(b).strip()) for a, b in re.findall(r'timeTitle">(\d\d/\d\d/\d{4})[^<]*</span>.*?title="(.*?)">', t, re.S)]
        L += z
        if not z or min(x[0] for x in z) < lo: break
    return [(d, x) for d, x in L if d >= lo and AN.search(x)]
def cau_truc(H, L, C, D):   # đỉnh, đáy đáng kể (cao, thấp nhất 10 phiên trước và 10 phiên sau, biết sau 10 phiên). Chỉ tả giá: bốn cách mua bán theo nó đã đo và không đạt (so-tay/da-thu.md, 02/01/2027)
    n = len(C); ng = lambda i: f"{D[i][8:10]}/{D[i][5:7]}"
    if n < 60: return None
    dinh = [i for i in range(10, n - 10) if H[i] == max(H[i - 10:i + 11]) and H[i] > max(H[i - 10:i])][-2:]
    day = [i for i in range(10, n - 10) if L[i] == min(L[i - 10:i + 11]) and L[i] < min(L[i - 10:i])][-2:]
    if len(dinh) < 2 or len(day) < 2: return None
    a, b = H[dinh[1]] > H[dinh[0]], L[day[1]] > L[day[0]]; x = L[day[1]]; m = sum(C[-50:]) / 50; p = C[-1]
    return (f"{'đỉnh và đáy cao dần' if a and b else 'đỉnh và đáy thấp dần' if not a and not b else 'đi ngang, chưa rõ hướng'} · đỉnh gần nhất {vn(H[dinh[1]] / 1000, 2)} ({ng(dinh[1])}) · "
            + (f"đáy gần nhất {vn(x / 1000, 2)} ({ng(day[1])}), còn cách {vn((1 - x / p) * 100)}%" if p >= x else f"ĐÃ THỦNG đáy gần nhất {vn(x / 1000, 2)} ({ng(day[1])}): ai từng đỡ giá mà nay thôi đỡ, vì sao?")
            + f" · {'trên' if p >= m else 'dưới'} trung bình 50 phiên {vn(m / 1000, 2)}")
def mo(s):
    k, t, c = last(T()), {}, {}   # t: chữ từng bước · c: cờ đỏ từng bước
    with ThreadPoolExecutor(8) as ex:
        fx = {}; fx["f"] = ex.submit(get, f"https://www.fireant.vn/api/Data/Finance/LastestFinancialInfo?symbol={s}")
        fx["q"] = ex.submit(get, f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={(T() - datetime.timedelta(days=366)).isoformat()}&endDate={T().isoformat()}")
        fx["sh"], fx["tin"], fx["an"] = ex.submit(so_huu, s), ex.submit(tin, s), ex.submit(an, s)
        fx["nam"] = ex.submit(rows, s, 2, (k[0] - 1, 0), 1)
        R = {}
        for n, r in fx.items():
            try: R[n] = r.result()
            except Exception as e: R[n] = None; print("lỗi nguồn", s, n, repr(e)[:80])
    if R["sh"]: t["so_huu"], c["so_huu"] = R["sh"]
    try:
        from risk import risk
        z = risk([s]).get(s); t["huy"], c["huy"] = (f"{z[0]}: {z[1]}", z[1]) if z else ("không có tin cảnh báo, kiểm soát, đình chỉ trong một năm", None)
    except Exception as e: print("lỗi risk", repr(e)[:80])
    if R["an"]:
        t["huy"] = (t.get("huy") or "") + "".join(f"\n      {d} {x[:150]}" for d, x in R["an"][:6]); c["huy"] = c.get("huy") or f"pháp lý, kiểm toán: {R['an'][0][1][:130]} (đọc xem có đúng công ty này không)"
    elif R["an"] is None: c["huy"] = c.get("huy") or "chưa lấy được tin pháp lý"
    if R["tin"] is not None:
        t["tin"] = f"{len(R['tin'])} tin phải mở bản gốc:" + "".join(f"\n      {d} {x[:150]}" for d, x in R["tin"][:25])
        x = [y for _, y in R["tin"] if re.search(r"(?i)đại chúng", y) and re.search(r"(?i)không|chưa|điều kiện", y)]
        if x: c["huy"] = c.get("huy") or x[0][:140]
        g_, k_ = [f"{d} {y[:90]}" for d, y in R["tin"] if GIUP.search(y)], [f"{d} {y[:90]}" for d, y in R["tin"] if KIN.search(y)]
        if g_: c["tin"] = ("bảo lãnh cho công ty con, xem đang nắm bao nhiêu phần trăm: " if "công ty con" in g_[0].lower() else "đem tài sản hoặc tiền giúp công ty khác: ") + g_[0]
        elif k_: c["tin"] = "tiêu đề không nói nội dung, phải mở đọc: " + " · ".join(k_[:3])
    B, I, C, ty = bang(s, k, 8)
    if I and B and (I[0].get("15") or {}):
        i, b, l = (lambda x: I[0].get(x) or {}), (lambda x: B[0].get(x) or {}), (lambda x: ((C[0].get(LC[ty][x]) if C and x in LC[ty] else None) or {}))
        pt = i("15"); P = max(pt); ks = [prev(P, j) for j in range(7)][::-1]; k4 = ks[-4:]
        J = lambda v: " ".join(vn(v[x] / 1e9) if v.get(x) is not None else "–" for x in ks); S = lambda v: sum(v.get(x) or 0 for x in k4) / 1e9
        dt, lg, me = i("3") or i("thu"), i("5"), i("21") or i("19"); bg = {x: lg[x] / dt[x] * 100 for x in ks if dt.get(x) and lg.get(x) is not None}
        t["lai"] = f"7 quý tới Q{P[1]}/{P[0]} (tỷ) · doanh thu {J(dt)} · lãi gộp {J(lg)} · biên gộp " + " ".join(vn(v, 1) for v in bg.values()) + f" · lãi công ty mẹ {J(me)}"
        A_ = next((v for i_ in ("21", "19") for v in ((R["nam"] or ({},))[0].get(i_) or {}).values() if v), None); y_ = [me.get((k[0] - 1, q)) for q in (1, 2, 3, 4)]
        if A_ and None not in y_ and abs(A_ - sum(y_)) >= max(.1 * abs(y_[3]), 1e9):   # số quý là công ty tự báo, số năm đã kiểm toán (NT2 2025: kiểm toán thêm 131 tỷ, nền quý 4 không phải 422 tỷ)
            t["lai"] += f"\n      phải đọc: kiểm toán năm {k[0] - 1} {'thêm' if A_ > sum(y_) else 'bớt'} {vn(abs(A_ - sum(y_)) / 1e9)} tỷ lãi so với bốn quý tự báo. Nếu tính hết vào quý 4 thì nền quý 4/{k[0] - 1} là {vn((y_[3] + A_ - sum(y_)) / 1e9)} tỷ chứ không phải {vn(y_[3] / 1e9)} tỷ"
        w = []; g1, g2 = bg.get(P), bg.get(prev(P))
        if g1 is not None and g2 and g1 < .8 * g2: w.append(f"biên gộp tụt từ {vn(g2, 1)} xuống {vn(g1, 1)}%")
        ngoai = sum(i(n).get(P) or 0 for n in ("6", "8", "14"))
        if pt[P] > 0 and ngoai >= .3 * pt[P]: w.append(f"tài chính, liên kết, khoản khác bằng {vn(ngoai / pt[P] * 100)}% lãi quý: tách từng nguồn")
        z_ = [me.get(prev(P, j)) for j in (0, 4, 1, 5)]   # lãi quý giảm lần đầu: đo 30/12/2026, giá còn khoẻ thì 60 phiên sau kém mặt bằng 3,6–4,6 điểm
        if None not in z_ and z_[1] > 0 and z_[3] > 0 and z_[0] < z_[1] and z_[2] > z_[3]:
            f_ = lambda v: "+" * (v >= 0) + vn(v / 1e9); d_ = lambda n: (i(n).get(P) or 0) - (i(n).get(prev(P, 4)) or 0); g_ = d_("5") - d_("9") - d_("10") if i("5") and i("9") else None
            w.append(f"LÃI GIẢM LẦN ĐẦU: quý này {vn(z_[0] / 1e9)} so cùng kỳ {vn(z_[1] / 1e9)} tỷ, quý trước còn tăng" + (f"; hoạt động chính {f_(g_)} tỷ, liên doanh và khoản khác {f_(d_('8') + d_('14'))} tỷ" if g_ is not None else "") + ". Giá 60 phiên còn hơn mặt bằng thì mua vì lãi tăng là hết lý do; giảm từ hoạt động chính thì bán, giảm vì năm trước có khoản bất thường thì có thể giữ")
        kh4 = sum((i("14").get(x) or 0) + (i("6").get(x) or 0) for x in k4); pt4 = sum(pt.get(x) or 0 for x in k4)   # một quý cũ có lãi mua rẻ, đánh giá lại thì giá trên lãi 4 quý vô nghĩa (AGG quý 2/2026: 205 trong 281 tỷ)
        if pt4 > 0 and kh4 >= .4 * pt4 and "15" in I[0]: t["lai"] += f"\n      phải đọc: bốn quý qua tài chính và khoản khác bằng {vn(kh4 / pt4 * 100)}% lãi trước thuế: tách ra rồi mới nói giá gấp mấy lần lãi"
        ck = ((i("7").get(P) or 0) - (i("701").get(P) or 0)) / 1e9   # VHM quý 3/2026: 19.866 tỷ là lãi chia cho đối tác hợp tác kinh doanh
        if i("701").get(P) is not None and pt[P] > 0 and ck >= .2 * pt[P] / 1e9: t["lai"] += f"\n      phải đọc: chi phí tài chính ngoài lãi vay {vn(ck)} tỷ, bằng {vn(ck * 1e11 / pt[P])}% lãi trước thuế quý: chia lãi cho đối tác, lỗ tỷ giá hay trích lập đầu tư"
        if i("701") and i("9") and lg:   # đo 535 mã, 44 quý (so-tay/da-thu.md): lãi báo và lãi chính cùng tăng từ 30% thì hơn mặt bằng 38/44 quý; lãi báo tăng mà lãi chính giảm thì 18/44
            hc = lambda x: lg[x] - abs(i("9").get(x) or 0) - abs(i("10").get(x) or 0) - abs(i("701").get(x) or 0) if lg.get(x) is not None else None
            a_, b_, m_1, m_0 = hc(P), hc(prev(P, 4)), me.get(P), me.get(prev(P, 4))
            if None not in (a_, b_, m_1, m_0):
                t["lai"] += f"\n      LÃI CHÍNH (gộp trừ bán hàng, quản lý, lãi vay): {vn(a_ / 1e9)} so cùng kỳ {vn(b_ / 1e9)} tỷ; lãi công ty mẹ {vn(m_1 / 1e9)} so {vn(m_0 / 1e9)}"
                if m_0 > 0 and m_1 >= 1.3 * m_0: t["lai"] += " → " + ("lãi tăng TỪ hoạt động chính (chưa nói có lặp lại không)" if b_ > 0 and a_ >= 1.3 * b_ else "lãi báo tăng mà lãi chính GIẢM: tìm khoản khác, đừng mua vì lãi tăng" if a_ < b_ else "lãi chính tăng ít hơn lãi báo, hoặc đi lên từ lỗ: đọc phần chênh")
        l4 = sum(i("8").get(x) or 0 for x in k4)   # MVC quý 3/2026: cổ tức 10,6 tỷ của công ty liên kết vừa nằm trong doanh thu tài chính, vừa đã có trong lãi liên kết
        if pt4 > 0 and l4 >= .15 * pt4: t["lai"] += f"\n      phải đọc: lãi từ công ty liên kết bằng {vn(l4 / pt4 * 100)}% lãi trước thuế bốn quý: mở thuyết minh doanh thu tài chính xem cổ tức của chính công ty đó có bị cộng thêm lần nữa không, và công ty đó đang tốt lên hay xấu đi"
        B9 = lambda j: i("9").get(prev(P, j)); m9 = [B9(j) for j in (4, 5, 6)]   # DP3: quý 4 ba năm liền hoàn chi phí bán hàng đã trích trước, lãi dồn về quý 4
        if None not in m9 + [B9(3), B9(7)] and min(m9) > 0 and sum(m9) / 3 >= 2e9 and max(B9(3), B9(7)) < .25 * sum(m9) / 3: t["lai"] += f"\n      phải đọc: quý {prev(P, 3)[1]} hai năm liền chi phí bán hàng chỉ {vn(B9(7) / 1e9)} và {vn(B9(3) / 1e9)} tỷ, các quý khác khoảng {vn(sum(m9) / 3e9)} tỷ: công ty trích trước rồi hoàn lại, lãi dồn về quý đó. Đọc lãi cả năm, đừng đọc từng quý"
        lm = i("21"); L_ = lambda j: lm.get(prev(P, j)) or 0   # sổ kiểm định 30/12/2026: lãi tăng vọt có bền sang quý sau không, chỉ nói về lãi, không nói về giá
        if L_(4) > 0 and L_(3) > 0 and L_(0) > 1.5 * L_(4) and sum(L_(j) for j in (4, 5, 6)) > 0 and sum(L_(j) for j in (1, 2, 3, 4)) > 0:
            de, bac, q3 = L_(3) < sum(L_(j) for j in (4, 5, 6)) / 3, L_(0) >= 1.3 * sum(L_(j) for j in (1, 2, 3, 4)) / 4, P[1] == 3
            t["lai"] += f"\n      lãi quý sau: nền cùng kỳ {vn(L_(3) / 1e9)} tỷ là nền {'THẤP' if de else 'CAO'}, trước nay {('67–68' if de else '34–37') if q3 else ('63–68' if de else '42–46')}% số lần còn tăng trên 20%; quý này {'nhảy hẳn khỏi' if bac else 'chưa vượt'} mức thường, {('54–55' if bac else '29–30') if q3 else ('58–61' if bac else '44–46')}%"
        c["lai"] = "; ".join(w) or None
        if C:
            cf, ts, kh, ct = l("kd"), l("ts"), l("kh"), l("ct"); t["tien"] = f"tiền kinh doanh {J(cf)}, 4 quý {vn(S(cf))} trên lãi trước thuế {vn(S(pt))} · mua sắm, xây dựng 4 quý {vn(S(ts))}, cả mua công ty và gửi tiền {vn(S(l("dt")))} · khấu hao {J(kh)} · cổ tức trả 4 quý {vn(S(ct))}"
            w = [f"tiền kinh doanh chỉ bằng {vn(S(cf) / S(pt) * 100)}% lãi"] if S(pt) > 0 and S(cf) < .5 * S(pt) else []
            nam = [x for x in ks if x[0] == P[0]]; cu = [(x[0] - 1, x[1]) for x in nam]   # khấu hao so luỹ kế từ đầu năm, vì số từng quý hay bị công ty sửa
            if all(kh.get(x) is not None for x in nam + cu) and all(pt.get(x) is not None for x in cu):
                dp, dk = sum(pt[x] for x in nam) - sum(pt[x] for x in cu), sum(kh[x] for x in cu) - sum(kh[x] for x in nam)
                if dp > 0 and dk >= .25 * dp: w.append(f"từ đầu năm khấu hao bớt {vn(dk / 1e9)} tỷ, bằng {vn(dk / dp * 100)}% phần lãi tăng: chỉ được một nấc" if dk < dp else f"từ đầu năm khấu hao bớt {vn(dk / 1e9)} tỷ, nhiều hơn cả phần lãi tăng {vn(dp / 1e9)} tỷ")
            if S(ct) < 0 and -S(ct) > max(S(cf) + S(ts), 0): w.append("cổ tức trả nhiều hơn tiền dư sau đầu tư")
            q_, v_ = b("1010201"), (b("302").get(P) or 0) / 1e9; ck = ((q_.get(P) or 0) - (q_.get(prev(P, 4)) or 0)) / 1e9   # mua chứng khoán, trái phiếu để bán bị tính vào tiền kinh doanh (SIP quý 3/2026: âm 462 tỷ vì mua 1.821 tỷ)
            if v_ > 0 and ck >= .1 * v_: t["tien"] += f" · một năm mua thêm {vn(ck)} tỷ chứng khoán, trái phiếu"; w.append(f"mua thêm {vn(ck)} tỷ chứng khoán, trái phiếu bằng {vn(ck / v_ * 100)}% vốn chủ: mở thuyết minh xem của công ty nào, và cộng lại trước khi chê tiền kinh doanh")
            sau = lambda x: (x[0], x[1] + 1) if x[1] < 4 else (x[0] + 1, 1)
            tm = {x: (b("10101").get(x) or 0) + (b("10102").get(x) or 0) for x in ks + [prev(P, 7)]}; kt = [x for x in tm if x[1] in (2, 4) and prev(x) in tm and sau(x) in tm]   # tiền chỉ nhiều vào ngày kiểm toán, soát xét rồi vơi ngay quý sau (HDA 6/6 lần; 101 mã đo 30/12/2026 chỉ mình HDA)
            if len(kt) >= 3 and v_ > 0 and all(tm[x] > 1.5 * max(tm[prev(x)], tm[sau(x)]) for x in kt) and sum(tm[x] - max(tm[prev(x)], tm[sau(x)]) for x in kt) / len(kt) / 1e9 >= .05 * v_: w.append("tiền chỉ nhiều vào cuối quý 2, quý 4 là lúc kiểm toán xem, quý liền trước và liền sau đều vơi: tiền thật là số của quý vơi, hỏi tiền đi đâu")
            c["tien"] = "; ".join(w) or None
        if "thu" in I[0]: t["tien"] = "ngân hàng, chứng khoán: dòng tiền kinh doanh không nói lên lãi thật; thay bằng nợ xấu, nợ nhóm 2, dự phòng, lãi dự thu hoặc tự doanh trong báo cáo gốc"
        no, von, tien_ = no_vay(B, P) / 1e9, (b("302").get(P) or 0) / 1e9, ((b("10101").get(P) or 0) + (b("10102").get(P) or 0)) / 1e9
        ckd = ((b("1010201").get(P) or 0) + (b("1010202").get(P) or 0)) / 1e9; tien_ -= ckd   # chứng khoán kinh doanh không phải tiền (DHA quý 3/2026: "352 tỷ tiền" thật ra 151 tỷ tiền và 201 tỷ cổ phiếu VLB)
        t["no"] = f"nợ vay {vn(no)} tỷ, tiền và tiền gửi {vn(tien_)} tỷ{f", thêm {vn(ckd)} tỷ chứng khoán nắm để bán" if ckd >= 1 else ""}, vốn chủ {vn(von)} tỷ · phải thu {J(b('10103'))} · tồn kho {J(b('10104'))}"
        if "thu" in I[0]: t["no"] = f"tổng tài sản {vn((b('2').get(P) or 0) / 1e9)} tỷ, vốn chủ {vn(von)} tỷ, gấp {vn((b('2').get(P) or 0) / 1e9 / von, 1) if von > 0 else '?'} lần: soi nợ xấu, tiền gửi khách hàng trong báo cáo gốc"
        c["no"] = f"nợ vay trừ tiền gấp {vn((no - tien_) / von, 1)} lần vốn" if von > 0 and no - tien_ > von else "vốn chủ âm" if von <= 0 else None
        if von > 0:   # câu phải hỏi, chưa phải cờ: tiền nằm ở khoản không rõ là gì (VCP quý 3/2026: 696 tỷ "tài sản ngắn hạn khác" không có lời giải thích)
            KH = {"1010306": "phải thu ngắn hạn khác", "1020105": "phải thu dài hạn khác", "1010505": "tài sản ngắn hạn khác", "1010305": "cho vay ngắn hạn", "1020104": "cho vay dài hạn"}
            m_ = lambda i, x: (b(i).get(x) or 0) / 1e9; Z = prev(P, 1); tg = sum(m_(i, P) for i in KH); hoi = []
            if tg >= .2 * von: hoi.append(f"{vn(tg)} tỷ, bằng {vn(tg / von * 100)}% vốn chủ, nằm ở " + ", ".join(f"{x} {vn(m_(i, P))}" for i, x in KH.items() if m_(i, P) >= .02 * von) + ": mở thuyết minh xem của ai, để làm gì" + (" (mẫu báo cáo 2026 để tiền gửi bị ngân hàng phong toả vào tài sản ngắn hạn khác, DCM là vậy: đi vay thì xem khoản này trước)" if m_("1010505", P) >= .02 * von else ""))
            pk = lambda x: m_("3010111", x) + m_("3010205", x); tk_ = pk(P) - pk(prev(P, 4))   # VHM: đối tác góp vốn hợp tác 54.201 → 315.018 tỷ
            if tk_ >= .2 * von: hoi.append(f"phải trả khác tăng {vn(tk_)} tỷ một năm, bằng {vn(tk_ / von * 100)}% vốn chủ: mở thuyết minh xem ai góp, khi nào phải trả; khoản này có thể làm tiền kinh doanh đẹp hơn thật")
            gk = m_("10102", P) - ckd
            if gk >= .1 * von and no >= .5 * von: hoi.append(f"{vn(gk)} tỷ đang tính là tiền gửi trong khi nợ vay {vn(no)} tỷ: mở thuyết minh xem có phải tiền đem cho vay không (KBC quý 3/2026: 5.117 tỷ thì 5.010 tỷ là cho vay)")
            hoi += [f"{x} nhảy từ {vn(m_(i, Z))} lên {vn(m_(i, P))} tỷ trong một quý" for i, x in KH.items() if m_(i, P) - m_(i, Z) >= .1 * von]
            hoi += [f"{x} giảm từ {vn(m_(i, Z))} còn {vn(m_(i, P))} tỷ trong một quý: phần thu lại này có thể làm đẹp tiền kinh doanh, trừ ra rồi mới khen" for i, x in KH.items() if "phải thu" in x and m_(i, Z) - m_(i, P) >= .1 * von]
            vn_ = m_("3010101", P); tm_ = m_("10101", P)   # AGG quý 3/2026: bước nợ báo ổn trong khi 595 tỷ vay nước ngoài đến hạn đúng 31/12/2026, tiền chỉ 495
            chinh = sum((i("5").get(x) or 0) - abs(i("9").get(x) or 0) - abs(i("10").get(x) or 0) for x in k4) / 1e9 if B and I else 0
            if vn_ >= .4 * von and vn_ > 2 * tm_ and chinh < .15 * vn_: hoi.append(f"{vn(vn_)} tỷ vay phải trả trong một năm, tiền mặt chỉ {vn(tm_)} tỷ: mở thuyết minh vay, ghi ra khoản nào của ai, đến hạn NGÀY NÀO, trả bằng gì")
            g_ = m_("10207", P) - m_("10207", prev(P, 4))
            if g_ >= .05 * von: hoi.append(f"lợi thế thương mại một năm tăng {vn(g_)} tỷ: mở mục hợp nhất kinh doanh xem mua về tài sản gì, có phải phần lớn là khoản phải thu không")
            cc = m_("3010107", P) + m_("3010112", P)   # chi phí đã ghi mà chưa chi (CST quý 3/2026: tiền 196 tỷ, chi phí chưa chi 438 tỷ)
            if cc >= .1 * von and cc > tien_: hoi.append(f"{vn(cc)} tỷ chi phí đã ghi mà chưa chi, nhiều hơn {vn(tien_)} tỷ tiền đang có: đừng coi tiền đó là tiền dư để chia cổ tức")
            t["no"] += "".join(f"\n      phải đọc: {x}" for x in hoi)
        cp = b("3020101"); u, v = cp.get(P), cp.get(prev(P, 4))
        if R["tin"] is not None:
            ph = [y for _, y in R["tin"] if re.search(r"(?i)chào bán|riêng lẻ|phát hành thêm|tăng vốn", y) and not re.search(r"(?i)trái phiếu|esop|người lao động|đang sở hữu|sở hữu ra công chúng", y)]
            t["loang"] = (f"vốn góp một năm {vn(v / 1e9)} → {vn(u / 1e9)} tỷ" if u and v else "chưa đọc được vốn góp") + (f" · {len(ph)} tin bán thêm cổ phiếu" if ph else "")
            c["loang"] = f"vốn góp tăng {vn((u / v - 1) * 100)}% trong một năm" if u and v and u / v > 1.2 else f"đang hoặc sắp bán thêm cổ phiếu: {ph[0][:110]}" if ph else None
        ds = doi_soat(s, k); gg = ds.get("goc") or {}
        t["doi_soat"] = f"{len(ds['ok'])} phép so khớp · bản PDF công ty nộp khớp {gg.get('thay', 0)}/{gg.get('tong', 0)} số" + "".join(f"\n      phải đọc: {x}" for x in ds["xem"]); c["doi_soat"] = "; ".join(ds["sai"]) or None
        q = sorted((x for x in R["q"] or [] if x.get("Close")), key=lambda x: x["Date"]); sl = (R["f"] or {}).get("SharesOutstanding")
        if len(q) > 60 and sl:
            A = [x["Close"] / (x.get("AdjRatio") or 1) for x in q]; p = q[-1]["Close"]; l4 = S(me); gt = sorted(x["Volume"] * x["Close"] / 1e9 for x in q[-20:]); mc = p * sl / 1e9
            t["gia"] = f"giá {vn(p / 1000, 2)}, vốn hoá {vn(mc)} tỷ, gấp {vn(mc / l4, 1) if l4 > 0 else 'âm'} lần lãi 4 quý · 20 phiên {vn((A[-1] / A[-21] - 1) * 100)}%, 60 phiên {vn((A[-1] / A[-61] - 1) * 100)}% · cách đỉnh năm {vn((A[-1] / max(A) - 1) * 100)}%, trên đáy năm {vn((A[-1] / min(A) - 1) * 100)}%"
            q1_, q0_ = (me.get(P) or 0) / 1e9, (me.get(prev(P, 4)) or 0) / 1e9; t["gia"] += f"\n      GIÁ ĐANG TIN: nếu đòi lãi 13%/năm và công ty không lớn thêm thì cần {vn(mc * .13 / 4)} tỷ lãi mỗi quý, quý vừa rồi {vn(q1_)}, cùng quý năm trước {vn(q0_)}. Mình tin khác giá ở con số nào, vì sao? (cách tính, chưa kiểm định, không phải lý do mua)"
            dt4, lt4 = (sum((i(z).get(x) or 0) for x in k4) / 1e9 if B and I and "thu" not in I[0] else 0 for z in ("3", "15"))   # vĩ mô chạm vào công ty qua giá bán và lãi vay: phép cộng trừ, chưa phải dự báo
            if dt4 > 0 and lt4 > 0: t["gia"] += f"\n      NHẠY: giá bán giảm 1% mà chi phí giữ nguyên thì lãi trước thuế mất {vn(dt4 / lt4, 1)}% · lãi suất tăng 1 điểm thì vay mất {vn(no / lt4, 1)}%, tiền gửi được thêm tối đa {vn(tien_ / lt4, 1)}%"
            try: ct_ = cau_truc([x["High"] for x in q], [x["Low"] for x in q], [x["Close"] for x in q], [x["Date"] for x in q])
            except Exception as e: ct_ = None; print("lỗi cấu trúc giá", s, repr(e)[:60])
            if ct_: t["gia"] += f"\n      CẤU TRÚC GIÁ (chỉ tả, không phải lý do mua bán): {ct_}"
            c["gia"] = "đang rơi, chưa thấy đáy: thấp nhất 60 phiên" if A[-1] <= min(A[-60:]) * 1.01 else None
            n_ = T(); cq = n_.month in (3, 6, 9, 12) and n_.day >= 18 or n_.month in (1, 4, 7, 10) and n_.day <= 12; g8 = A[-1] / A[-9] - 1; tm = sorted(x["Volume"] * x["Close"] / 1e9 for x in q[-68:-8])[len(q[-68:-8]) // 2]   # mã mỏng vọt sát cuối quý: đo 30/12/2026
            if cq and g8 >= .15 and tm < 2: c["gia"] = f"MỎNG MÀ VỌT CUỐI QUÝ: 8 phiên +{vn(g8 * 100)}%, trước đó khớp {vn(tm, 2)} tỷ mỗi phiên. Từ 2022 có 229 lần như vậy, 8 phiên sau 73% giảm, kém các mã mỏng khác 4 điểm. Không mua đuổi; đang cầm thì bán trước khi hết quý. Hỏi: ai ghi sổ theo giá này, tới ngày nào"
            kt = [prev(P, j) for j in range(4, 8)]; l0 = sum(me[x] for x in kt) / 1e9 if all(me.get(x) is not None for x in kt) else None   # rẻ lúc lãi đỉnh: đo 29/12/2026, 2015–2026
            if l0 is not None and l4 > 1.5 * max(l0, 1) and A[-1] <= .6 * max(A): c["gia"] = (c["gia"] + "; " if c["gia"] else "") + f"RẺ LÚC LÃI ĐỈNH: lãi 4 quý {vn(l4)} tỷ so với {vn(l0)} tỷ năm trước mà giá đã mất trên 40%. " + ("166 lần tương tự, sau 60 phiên chỉ 35% có lãi, ở giữa −11%" if l4 >= 2.5 * max(l0, 1) else "138 lần tương tự, sau 60 phiên chỉ 35% có lãi, ở giữa −6%") + ". P/E thấp không phải lý do mua, phải biết lãi quý tới"
            n1, pe_ = A[-1] / A[0] - 1, mc / l4 if l4 > 0 else None   # giá lên mà công ty không lãi: DCL 10/2026 giá +60% một năm, lãi 4 quý từ 35 xuống lỗ 15 tỷ, rồi 20 phiên sàn liền không bán được
            if n1 >= .3 and l0 is not None and (l4 <= 0 or l4 < .9 * l0 or pe_ > 50): c["gia"] = (c["gia"] + "; " if c["gia"] else "") + f"GIÁ LÊN MÀ LÃI KHÔNG THEO KỊP: một năm giá +{vn(n1 * 100)}%, lãi 4 quý {vn(l0)} → {vn(l4)} tỷ{f", giá gấp {vn(pe_)} lần lãi" if pe_ else ""}. Đây là câu hỏi, không phải lý do loại (đo 30/12/2026: 3.607 lần, 2018–21 còn hơn mặt bằng 5 điểm sau 60 phiên, từ 2022 kém 1). Điều đo được: giá đã gấp đôi trong một năm thì từ 2022 cứ ba lần có một lần rơi trên 30% trong 60 phiên, dù lãi tăng hay giảm"
            V_ = [x["Volume"] * x["Close"] / 1e9 for x in q]; D_ = [x["Date"][:10] for x in q]; w_ = A[-20:]   # khúc giá đè / kéo / thả, đo 30/12/2026
            kh_ = "ĐANG KÉO" if g8 >= .15 else "ĐANG THẢ" if A[-1] <= .75 * max(w_) else "NẰM IM (đè)" if max(w_) / min(w_) <= 1.15 else "không rõ khúc"
            cu = [i for i in range(8, len(D_) - 1) if D_[i][5:7] in ("03", "06", "09", "12") and D_[i][:7] != D_[i + 1][:7]][-4:]; vot = [i for i in cu if A[i] / A[i - 8] - 1 >= .15]
            t["khuc"] = kh_ + f" · {len(vot)}/{len(cu)} cuối quý gần nhất vọt từ 15%" + "".join(f"\n      {D_[i][8:10]}/{D_[i][5:7]}/{D_[i][:4]}: 8 phiên +{vn((A[i] / A[i - 8] - 1) * 100)}%, 8 phiên sau thấp nhất {vn((min(A[i + 1:i + 9]) / A[i] - 1) * 100)}%, khớp mỗi phiên {vn(sum(V_[i - 2:i + 1]) / 3, 1)} tỷ lúc kéo, {vn(sum(V_[i + 1:i + 4]) / max(len(V_[i + 1:i + 4]), 1), 1)} tỷ ba phiên sau (đó là chỗ để thoát)" for i in vot)
            import chuong; ch_ = chuong.xet(A, V_, D_, p, chuong.con_quy(n_)); t["khuc"] += f"\n      ĐANG CẦM THÌ: {ch_[0]} · {ch_[1]}"   # một chỗ tính duy nhất, scripts/chuong.py
            if len(vot) >= 2: t["khuc"] += "\n      có nết cuối quý: chỉ vào khi còn khoảng 8–10 phiên VÀ đã thấy tiền lớn, bán hết trước khi hết quý, vốn không quá mức thoát được trong một phiên"
            m = (gt[9] + gt[10]) / 2; t["khop"] = f"giữa 20 phiên {vn(m, 1)} tỷ mỗi phiên"; c["khop"] = "mỗi phiên khớp chưa tới 2 tỷ" if m < 2 else None
        t["quy"] = f"Q{P[1]}/{P[0]}"
    r = {"d": T().isoformat(), "q": t.get("quy"), "thieu": [b for b in BUOC if b not in t], "co": {b: x for b, x in c.items() if x}}
    print(f"\n===== {s} · {r['q']}")
    try:   # 30/12/2026: PHP, BSR đọc lại từ đầu mà quên đã có kết luận trước
        N_ = json.load(open(os.path.join(os.path.dirname(F), "nao.json")))
        for x in N_["doc"] + N_["t"]:
            if x["s"] == s: print(f"  ĐÃ CÓ KẾT LUẬN {x['d']}, giá {x.get('p') or x.get('p0')}: {x.get('v') or x.get('st')} · " + " · ".join(x["ly"] if isinstance(x["ly"], list) else [x["ly"]]) + "\n  Đổi ý thì nói rõ tin mới nào làm đổi")
    except Exception as e: print("  chưa xem được kết luận cũ:", type(e).__name__)
    for b in BUOC: print(f"  [{'THIẾU' if b not in t else 'CỜ' if c.get(b) else 'ok'}] {b}: {t.get(b, 'không lấy được, phải tự mở báo cáo')}" + (f"\n      >> {c[b]}" if c.get(b) else ""))
    if t.get("khuc"): print("  Khúc giá: " + t["khuc"])
    for h in json.load(open("data/ho.json"))["nha"]:   # cùng nhà với ai: số là mức đi cùng nhau trong ngày sau khi trừ VN-Index, từ 2022 (cặp bất kỳ 0,07)
        if s in h["ma"]:
            w = {(a if b == s else b): v for (a, b), v in ((x[0].split("-"), x[1]) for x in h["cap"]) if s in (a, b)}
            print(f"  Cùng nhà {h['n']}: " + ", ".join(m + (f" {vn(w[m], 2)}{' đi rất sát, coi như một lệnh' if w[m] >= .4 else ''}" if m in w else " chưa đủ số") for m in h["ma"] if m != s))
    print("  Tự trả lời: lãi từ đâu và có lặp lại không · tiền có tới tay cổ đông không · lãi giữ lại là tiền thật không · giấy tờ gốc nói gì khác lời khen · mua giá nào, sai ở đâu")
    return r
def thieu():   # check.py gọi: mã Não đang canh phải có hồ sơ đủ bước và không dính cờ chặn
    try: M = json.load(open(F)); N_ = json.load(open(os.path.join(os.path.dirname(F), "nao.json"))); N, D_ = N_["t"], N_.get("doc") or []
    except Exception as e: return [f"không đọc được hồ sơ mổ: {e!r}"[:100]]
    o = []
    for x in N:
        if x.get("st") != "canh": continue
        r = M.get(x["s"])
        if not r: o.append(f"{x['s']} trong Canh mua mà chưa chạy mo.py"); continue
        o += [f"{x['s']} chưa kiểm bước {b}" for b in r["thieu"] if b not in (r.get("tay") or {})]
        o += [f"{x['s']} dính cờ chặn {b}: {r['co'][b][:70]}" for b in CHAN if b in r["co"] and b not in (r.get("tay") or {})]
    for x in D_:   # Danh sách chờ: mã đang bị Sở cảnh báo, mất điều kiện đại chúng hay kiểm toán ngoại trừ thì phải ghi "Bỏ"; "Bỏ" và "Chưa mua" đều không hiện trên trang
        r = M.get(x["s"])
        if r and not re.match("Bỏ|Chưa mua", x.get("v") or ""): o += [f"{x['s']} ở Danh sách chờ mà dính {b}: {r['co'][b][:70]}" for b in ("huy", "so_huu") if b in r["co"] and b not in (r.get("tay") or {})] + ([f"{x['s']} ở Danh sách chờ mà kiểm toán có ý kiến"] if "kiểm toán có ý kiến" in r["co"].get("doi_soat", "") and "doi_soat" not in (r.get("tay") or {}) else [])
    return o
def ghi(s, r):   # đọc lại ngay trước khi ghi, để hai lượt chạy cùng lúc không xoá hồ sơ của nhau
    try: M = json.load(open(F))
    except Exception: M = {}
    cu = (M.get(s) or {}).get("tay")
    if cu and (M.get(s) or {}).get("q") == r["q"]: r["tay"] = cu   # bước đã tự mở giấy tờ kiểm tay, sang quý mới thì hết giá trị
    M[s] = r; json.dump(M, open(F, "w"), ensure_ascii=False, indent=1, sort_keys=True)
if __name__ == "__main__":
    for s in sys.argv[1:]: ghi(s, mo(s))
    print("\nthiếu hồ sơ:", thieu() or "không")
