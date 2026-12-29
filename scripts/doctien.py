# Bộ đọc số tiền cổ tức dùng chung cho phòng Săn tin (scout.py), có soát chéo.
# parse(chữ) -> (cổ tức tiền % mệnh giá, thưởng cổ phiếu %, đoạn trích); chac(chữ, số) -> (số cách ghi độc lập khớp nhau, câu đáng nghi).
# Số chỉ được dùng khi khớp từ 2 cách ghi và không có câu đáng nghi; còn lại phải đọc tay. Sửa file này phải chạy: python3 scripts/thu_tien.py và thu_doc.py
import re
VER = 11   # số bản bộ đọc: sửa cách đọc thì tăng, sổ đã đọc bằng bản cũ sẽ được đọc lại
def num(x):   # số kiểu Việt: 24.141,88 / 241,4188 / 1.500
    x = x.strip()
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", x): return float(x.replace(".", "").replace(",", "."))
    if re.fullmatch(r"\d{1,2}(,\d{3})+(\.\d+)?", x): return float(x.replace(",", ""))   # kiểu Anh: 1,000 đồng / 24,141.88
    return float(x.replace(",", "."))
N_ = r"(\d{1,3}(?:\.\d{3})+(?:,\d{1,4})?|\d{1,5}(?:[.,]\d{1,4})?)"
BAD = re.compile(r"biểu quyết|tán thành|đồng ý|không ý kiến|sở hữu|tham dự|có mặt|phiếu hợp lệ|vốn điều lệ|room|nước ngoài|chiếm")
BADA = re.compile(r"^.{0,25}?(tán thành|đồng ý|biểu quyết|tổng số (?:cổ phần|phiếu|cổ đông)|số cổ phần có quyền|số phiếu|cổ đông tham dự)")   # tỷ lệ phiếu đứng trước chữ tán thành
PAR = re.compile(r"(mệnh giá|giá|vốn điều lệ)\s*(?:(?:một|mỗi|01|1|của)?\s*c[ổỗôốồ]\s*(?:phi[ếêềé]u|ph[ầâấ]n)(?:\s*phổ thông)?)?\s*(là|:|=|bằng)?\s*$")   # số ngay sau chữ "mệnh giá"/"giá" là mệnh giá hay giá, không phải cổ tức ("52% mệnh giá (500 đồng/cp)" vẫn lấy)
PCV = re.compile(r"(?:bằng ti[ềêé]n)\s*:?\s*(\d{1,3})[.,]\.?(\d{1,4})\s*%[^%]{0,40}(?:v[ốôó]n đi[ềêé]u l[ệêe]|m[ệêe]nh giá)")
PVL = re.compile(r"cổ tức[^.;%]{0,60}?(\d{1,3}(?:[.,]\d{1,4})?)\s*%\s*/?\s*(?:trên\s*)?(?:v[ốôó]n đi[ềêé]u l[ệêe]|vđl|m[ệêe]nh giá)\s*,?\s*bằng tiền")
ENG = re.compile(r"vnd\s*(\d{1,2}(?:,\d{3})+(?:\.\d+)?|\d{3})\s*(?:per|/)\s*share|dividend per share[^\d]{0,25}(\d{1,2}(?:,\d{3})+(?:\.\d+)?|\d{3})(?![\d,]*\d)")
PHI = re.compile(r"^100[.,]0+\s*%|^\d{1,3}[.,]\d+\s*%\s*\|?\s*\d{1,3}[.,]\d+\s*%")   # "100,00% 0,00% 0,00%" là hàng kiểm phiếu, không phải cổ tức (DGW 08/2024)
DOI = re.compile(r"(?:chuyển|thay) đổi[^.;]{0,90}cổ tức[^.;]{0,60}từ[^.;]{0,40}bằng tiền(?: mặt)?\s*sang[^.;]{0,40}bằng c[ổỗôốồỏ] ph", re.I)   # đổi từ trả tiền sang trả cổ phiếu: không còn tiền (ITD 11/2021)
def parse(t):
    t = DOI.sub(" ", " ".join(t.split())); tl = re.sub(r"b[ằăâ]ng ti[êềễếé]n\b", "bằng tiền", re.sub(r"c[ỗốồổôỏ] phi[ếêềểễé]u", "cổ phiếu", re.sub(r"c[ỗốồổôỏó] t[ứửừựưữ]c", "cổ tức", t.lower())))   # bản quét hay mất dấu: "cô tức", "băng tiên"; thay chữ cùng độ dài
    cash, bon, snip = [], [], ""
    for m in re.finditer(r"cổ tức", tl):
        w = tl[max(0, m.start() - 150):m.end() + 260]
        if not re.search(r"tiền", w) or re.search(r"cổ tức bằng cổ phiếu|ưu đãi|giá chào bán", w[:260]): continue
        ok = lambda a: not BAD.search(w[max(0, a.start() - 45):a.start(1)]) and not BADA.search(w[a.end():a.end() + 40]) and not PHI.search(w[a.start(1):a.end() + 14])   # bỏ tỷ lệ biểu quyết, tán thành, sở hữu, bảng kiểm phiếu
        v = [num(a.group(1)) for a in re.finditer(r"(?:tỷ lệ|tiền mặt|bằng tiền)[^%\d]{0,50}?" + N_ + r"\s*%", w) if ok(a)]
        if re.search(r"c[ổỗôốồ] (?:phi[ếêềé]u|t[ứửừự]c b[ằăâ]ng c[ổỗôốồ])", w) and re.search(r"trong đó|b[ằăâ]ng c[ổỗôốồỏ] phi[ếêềé]u", w):   # chia cả tiền lẫn cổ phiếu ("25% (trong đó: 10% bằng tiền và 15% bằng cổ phiếu)"): chỉ lấy số đứng sát chữ tiền
            v = [num(a.group(1)) for a in re.finditer(N_ + r"\s*%\s*(?:mệnh giá\s*)?(?:bằng\s+)?ti[ềêé]n", w) if ok(a)] + [num(a.group(1)) for a in re.finditer(r"ti[ềêé]n(?: mặt)?\s*[:(]?\s*(?:là|tỷ lệ|với tỷ lệ)?\s*" + N_ + r"\s*%", w) if ok(a)]
        am = [num(a.group(1)) / 100 for a in re.finditer(N_ + r"\s*(?:đồng|đ)\s*/\s*(?:c[ổỗôốồ]\s*phi[ếêềé]u|cp|c[ổỗôốồ]\s*ph[ầâầ]n)", w) if ok(a) and not PAR.search(w[max(0, a.start() - 30):a.start()])]
        nh = [num(a.group(1)) / 100 for a in re.finditer(r"(?:được\s*)?nhận\s*(?:được\s*)?" + N_ + r"\s*(?:đ[ồôổ]ng|đ\b)", w)]
        am = [x for x in am if x != 100] + nh if nh else am   # có câu "được nhận X đồng" thì 10.000 đồng/cp bên cạnh là mệnh giá (DGW 09/2026: 30%, không phải 100%)   # "01 cổ phiếu được nhận 650 đồng"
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
        r = re.search(r"(\d{1,7})\s*:\s*(\d{1,7}(?:,\d{1,4})?)", tl[m.start():m.end() + 60])
        if a and 5 <= num(a.group(1)) <= 1000: bon.append(num(a.group(1)))
        elif r and int(r.group(1)) > 0: bon.append(round(float(r.group(2).replace(",", ".")) / int(r.group(1)) * 100, 2))   # "10:11,739" là 117,39% (DLT 12/2026)
    return (max(cash) if cash else 0), (max(b for b in bon if b <= 1000) if bon else 0), snip[:300]
NGHI = re.compile(r"t[ốôó]i [đd]a|không (?:thống nhất |được )?thông qua|tạm hoãn|bằng tiền(?: mặt)?\s*(?:và)?\s*/?\s*hoặc[^.;]{0,30}cổ phiếu|không thực hiện ch[iỉ]\s*trả|đã\s*(?:thực hiện\s*)?(?:hoàn tất\s*)?(?:việc\s*)?(?:ch[iỉ]\s*trả|tạm ứng)")
def chac(t, c):   # soát lại số vừa đọc: đếm số cách ghi độc lập cùng ra một số (đồng/cp, %, tổng tiền chia số cổ phiếu) và câu làm số đó chưa chắc. Dưới 2 cách hoặc có câu nghi thì phải đọc tay (28/12/2026: DGW đọc nhầm phiếu bầu 100% thành cổ tức 10.000đ)
    if not c: return 0, ""
    tl = re.sub(r"b[ằăâ]ng ti[êềễếé]n\b", "bằng tiền", re.sub(r"c[ỗốồổôỏ] phi[ếêềểễé]u|c[ỗốồổôỏ] ph[ầâấă]n", "cổ phiếu", re.sub(r"c[ỗốồổôỏó] t[ứửừựưữ]c", "cổ tức", " ".join(t.split()).lower())))
    phieu = lambda i: bool(re.search(r"cổ tức (?:năm \d{4} )?bằng cổ phiếu(?:(?!tiền).){0,150}$", tl[max(0, i - 190):i]))   # số đi liền sau "cổ tức bằng cổ phiếu ... tỷ lệ" là phần trả bằng cổ phiếu (LSS 11/2022: 6,5%)
    A = c * 100; near_ = lambda x: abs(x - A) <= max(1, A * .001); vt = []; k = set()
    for m in re.finditer(N_ + r"\s*(?:đ[ồôổ]ng|đ|vnđ)\s*(?:/|trên|một|cho)?\s*(?:0?1|một|mỗi)?\s*(?:cổ phiếu|cp)|nhận\s*(?:được\s*)?" + N_ + r"\s*đ", tl):
        if near_(num(m[1] or m[2])) and not (A == 10000 and "nhận" not in m[0]): k.add("dong"); vt.append(m.start())
    for m in ENG.finditer(tl):
        if near_(num((m[1] or m[2]).rstrip(".,"))): k.add("dong"); vt.append(m.start())
    for m in re.finditer(N_ + r"\s*%", tl):
        if abs(num(m[1]) - c) <= max(.006, c * .001) and not PHI.search(tl[m.start():m.end() + 14]) and not phieu(m.start()) and "cổ tức" in tl[max(0, m.start() - 260):m.end() + 160]: k.add("pt"); vt.append(m.start())
    if c > 100 and round(c, 1) != c and sum(1 for m in re.finditer(N_ + r"\s*%", tl) if abs(num(m[1]) - c) < .006 and re.search(r"cổ tức|dividend|bằng tiền|in cash", tl[max(0, m.start() - 160):m.end() + 90])) >= 2: k.add("lap")   # "254,0932%" lặp lại nhiều chỗ: trên 100% và lẻ thì không thể là tỷ lệ phiếu (CLM 11/2026)
    cp = {num(m[1]) for m in re.finditer(r"(\d{1,3}(?:\.\d{3}){2,3})\s*(?:cổ phiếu|cp)\b", tl)}; vd = {num(m[1]) for m in re.finditer(r"vốn điều lệ[^\d]{0,60}(\d{1,3}(?:\.\d{3}){3,4})", tl)}
    for m in re.finditer(r"(\d{1,3}(?:\.\d{3}){3,4})(?:,\d+)?", tl):
        T_ = num(m[1])
        if not phieu(m.start()) and "cổ tức" in tl[max(0, m.start() - 200):m.end() + 120] and (any(abs(T_ / n - A) <= A * .003 for n in cp if n > 1e6) or any(abs(T_ / v * 100 - c) <= c * .003 for v in vd)): k.add("tong"); vt.append(m.start())
    ng = next((m[0] for i in vt for m in [NGHI.search(tl[max(0, i - 220):i + 130])] if m), "")
    return len(k), ng
HOI = re.compile(r"(?:thông qua|phương án|tờ trình|quyết định|mức|nghị quyết|tạm ứng)[^.;]{0,60}(?:ch[iỉ]\s*tr[ảaà]|trả|chia|tạm ứng)[^.;]{0,20}c[ổỗôốồỏ]\s*t[ứửừựưu]c[^.;]{0,40}b[ằăâ]ng ti[ềêéế]n", re.I)   # không bắt các câu quy định chung trong điều lệ
HOI2 = re.compile(r"c[ổỗôốồỏ]\s*t[ứửừựưu]c[^;]{0,140}?\d{1,3}(?:[.,]\d{1,2})?\s*%[^;.%]{0,30}?b[ằăâ]ng\s*ti[ềêéế]n", re.I)   # "chi cổ tức 90%/VĐL (trong đó 47%/VĐL bằng tiền mặt)": không đọc ra số thì phải nhắc đọc tay (DSN 2016, KBC 2022)
HOI3 = re.compile(r"t[ỷỉyý] l[ệêe]\s*(?:ch[iỉ]\s*tr[ảaà]|chia|trả|tạm ứng)?\s*c[ổỗôốồỏ]\s*t[ứửừựưu]c[^.;%]{0,40}?[:=là]\s*(\d{1,3}(?:[.,]\d{1,2})?)\s*%", re.I)   # "Tỷ lệ chia cổ tức : 50%" không ghi tiền hay cổ phiếu (BAX 11/2021): máy từng bỏ qua im lặng, nay bắt đọc tay
def hoi_(t):
    t = " ".join(t.split())
    return bool(HOI.search(t) or HOI2.search(t) or any(num(m[1]) >= 10 and not re.search(r"c[ổỗôốồỏ] phi", m[0].lower()) and not re.search(r"cổ phi|cổ phần|bằng c[ổỗôốồỏ]", t[m.end():m.end() + 60].lower()) for m in HOI3.finditer(t)))
# Ai buộc chia: câu ghi rõ công ty mẹ, thanh tra, kiểm toán nhà nước chỉ đạo chia lãi còn lại. CST ghi câu này ngày 6/11/2026 (công văn 7788 của TKV), trước khi TMB, CLM ra số tiền (29/12/2026)
EP_A = re.compile(r"k[ếêề]t lu[ậâạ]n[^.;]{0,25}thanh tra|k[ếêề]t lu[ậâạ]n[^.;]{0,25}ki[ểêề]m to[áa]n nhà n[ưu][ớơo]c|ki[ếêề]n nghị c[ủu]a (?:thanh tra|ki[ểêề]m to[áa]n nhà)|\d+/kl-ttcp|(?:theo|thực hiện|căn cứ)[^.;]{0,40}(?:chỉ đạo|yêu cầu)[^.;]{0,25}(?:tập đoàn|tổng công ty|tkv|scic|công ty mẹ|chủ sở hữu)")
EP_B = re.compile(r"phân ph[ốôồ]i l[ợơ]i nhu[ậâạ]n|l[ợơ]i nhu[ậâạ]n[^.;]{0,30}(?:còn lại|chưa phân ph[ốôồ]i|chưa chia)|chi? tr[ảaà] c[ổỗôốồỏ] ?t[ứửừựưu]c|chia c[ổỗôốồỏ] ?t[ứửừựưu]c")
def ep_(t):   # trả về đoạn trích, hoặc rỗng
    t = " ".join(t.split()); tl = t.lower()
    for m in EP_A.finditer(tl):
        a, b = max(0, m.start() - 170), m.end() + 170
        if EP_B.search(tl[a:b]) and not re.search(r"nợ xấu|xử lý rủi ro|ngoại bảng", tl[a:b]): return t[a:b]   # EIB 2025: thanh tra về nợ, không phải chia lãi
    return ""
