# Sổ lệnh thật: giữ mọi lệnh PP1 máy đã lập (data/book.json chỉ giữ 60 ngày) -> data/live.json, kèm trạng thái khớp và giá bán thật (CafeF)
# để so kết quả thực tế với backtest.
# Dòng: [mã, ngày báo mua, ngày bán, GDKHQ, mua sớm, giá tham chiếu lúc báo, % vốn, giá bán, trạng thái, ngày khớp, giá khớp]
# Trạng thái (từ 25/12/2026): "chờ" = đã báo, chưa khớp; "khớp" = giá thấp nhất phiên đã chạm mức đặt;
# "huỷ" = bỏ trước khi khớp; "không khớp" = hết hạn mua mà giá chưa chạm. Mức đặt: −1% tham chiếu, từ 5 phiên trước hạn mua là giá tham chiếu (như lệnh máy báo).
import json, datetime, urllib.request
VN = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date(); today = VN.isoformat()
B = (json.load(open("data/book.json")) or {}).get("buys") or []
try: T = json.load(open("data/live.json")).get("t") or {}
except Exception: T = {}
B = [b for b in B if b[1] >= "2026-12-25"]; T = {k: v for k, v in T.items() if v[1] >= "2026-12-25"}   # sổ chạy từ 25/12/2026; lệnh trước đó là máy điền lùi, chưa từng báo
WIN, LATE = {}, set()
for b in B:
    k = f"{b[0]}:{b[1]}"; o = T.get(k) or []
    T[k] = list(b[:7]) + [o[7] if len(o) > 7 and o[2] == b[2] else None] + (o[8:11] if len(o) > 10 else ["chờ", None, None])
    if len(b) > 8 and b[7]: WIN[k] = (b[7], b[8])
    if len(b) > 9 and b[9] > 915: LATE.add(k)   # báo sau giờ mở cửa: đáy phiên có thể xảy ra trước lúc báo, chỉ tính từ phiên sau
for k, v in T.items():   # lệnh chưa khớp mà alert.py đã bỏ khỏi sổ: đã huỷ
    if len(v) < 12 and v[8] == "chờ" and not any(k == f"{b[0]}:{b[1]}" for b in B): v[8] = "huỷ"
def hist(s, a, b):   # giá thật (chưa điều chỉnh) từ a tới b: {ngày: (tham chiếu, mở, thấp, đóng)} theo đồng
    e0, e1 = datetime.date.fromisoformat(a), datetime.date.fromisoformat(b)
    u = f"https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol={s}&StartDate={e0:%m/%d/%Y}&EndDate={e1:%m/%d/%Y}&PageIndex=1&PageSize=60"
    try:
        a_ = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["Data"]["Data"]
        return {datetime.datetime.strptime(r["Ngay"], "%d/%m/%Y").date().isoformat(): tuple(round((r[f] or 0) * 1000) for f in ("GiaThamChieu", "GiaMoCua", "GiaThapNhat", "GiaDongCua")) for r in a_ if r.get("KhoiLuongKhopLenh")}   # phiên ngừng giao dịch CafeF vẫn trả giá cũ: bỏ
    except Exception as er: print("live: không lấy được giá", s, a, b, er); return None
for k, v in T.items():
    if len(v) > 11: continue   # lãi đột biến: xử lý riêng ở dưới
    if v[8] == "chờ":   # đối chiếu giá thấp nhất từng phiên với mức đặt
        end, ref_from = WIN.get(k, (None, None))
        old = not end   # lệnh cũ chưa lưu hạn mua: chỉ kiểm giá đã ghi trong sổ có chạm được trước ngày bán không, giữ nguyên giá đã ghi
        if old and v[4] and v[2] >= today: continue   # lệnh theo lịch: chờ alert.py ghi hạn mua rồi mới đối chiếu
        if old: end = v[2]
        last = min(today, end or v[2])
        H = hist(v[0], v[1], last)
        if H is None: continue
        for d in sorted(H):
            if d < v[1] or d > last or (d == v[1] and k in LATE): continue
            ref, op, lo, cl = H[d]
            if not ref or not lo: continue
            lim = v[5] if old else ref if (ref_from and d >= ref_from) else ref * 0.99
            if lo <= lim: v[8], v[9], v[10] = "khớp", d, v[5] if old else round(min(op, lim) if op else lim); break
        else:
            if end < today: v[8] = "không khớp"
    if v[8] == "khớp" and v[7] is None and v[2] and v[2] < today:
        H = hist(v[0], v[2], v[2]); v[7] = (H or {}).get(v[2], (0, 0, 0, None))[3]
# Lãi đột biến (từ 25/12/2026): dòng có thêm [11] "LN", [12] % lãi quý tăng. Mua ATC ngày mua, đóng cửa trần thì phiên sau; bán ATC ngày bán.
# Giá bán ghi = giá mua × (giá điều chỉnh ngày bán / giá điều chỉnh ngày mua): đã tính cổ tức, chia tách trong lúc cầm
def adj(s, a, b):   # {ngày: (tham chiếu, cao, đóng, đóng điều chỉnh)}; CafeF trả tối đa ~30 phiên mỗi trang nên lấy nhiều trang
    e0, e1 = datetime.date.fromisoformat(a), datetime.date.fromisoformat(b); out = {}
    for pg in range(1, 6):
        u = f"https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol={s}&StartDate={e0:%m/%d/%Y}&EndDate={e1:%m/%d/%Y}&PageIndex={pg}&PageSize=30"
        try: a_ = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["Data"]["Data"] or []
        except Exception as er: print("live LN: không lấy được giá", s, a, b, er); return None
        new = {datetime.datetime.strptime(r["Ngay"], "%d/%m/%Y").date().isoformat(): tuple(float(r.get(f) or 0) * 1000 for f in ("GiaThamChieu", "GiaCaoNhat", "GiaDongCua", "GiaDieuChinh", "GiaMoCua", "GiaThapNhat", "KhoiLuongKhopLenh")) for r in a_}
        if not set(new) - set(out): break
        out.update(new)
        if len(a_) < 30: break
    return out
def tran(ref, hi, cl):   # đóng cửa ở giá trần (biên độ 7/10/15%)
    g = cl / ref - 1 if ref else 0
    return cl >= hi * 0.9999 and any(m - 0.006 <= g <= m + 0.001 for m in (0.07, 0.10, 0.15))
def rdj(f):
    try: return json.load(open(f))
    except Exception: return {}
# Chỉ ghi lệnh máy đã gửi tin (data/sent.json do alert.py ghi, kèm đúng % vốn đã báo); chưa báo được thì không ghi, không điền lùi
SW, E, Q_, S6, Z, LD = rdj("data/sent.json"), rdj("data/earn.json"), rdj("data/qend.json"), rdj("data/six.json"), rdj("data/crash.json"), rdj("data/lead.json").get("pos") or {}
N_ = []   # (khoá, mã, ngày bán, giá lúc báo, thanh khoản tỷ/phiên, nhóm, số kèm)
N_ += [(f"LN:{x['s']}:{E['q']}", x["s"], E["sell"], x.get("px"), x.get("val"), "LN", x.get("pg")) for x in E.get("picks") or []]
N_ += [(f"CQ:{x['s']}:{Q_['qe']}", x["s"], Q_["qe"], x.get("p"), x.get("liq"), "CQ", x.get("avg")) for x in Q_.get("picks") or []]
N_ += [(f"S6:{x['s']}:{S6['q']}", x["s"], S6["sell"], x.get("p"), x.get("liq"), "S6", x.get("pg")) for x in S6.get("picks") or []]
if Z.get("buy"): N_ += [(f"SAP:{x['s']}:{Z['sig']}", x["s"], Z["sell"], x.get("p"), x.get("liq"), "SAP", x.get("f")) for x in Z.get("picks") or []]
if LD: N_.append((f"DD:{LD['s']}:{LD['buy']}", LD["s"], LD.get("sell") or "9999-12-31", LD.get("p"), None, "DD", LD.get("xs")))   # chưa biết ngày bán: 9999-12-31
for k, s, sell, p, lq, kd, xt in N_:
    if k in T:
        if T[k][7] is None and T[k][2] >= today: T[k][2] = sell   # chưa bán: theo ngày bán mới nhất
    elif k in SW: T[k] = [s, SW[k][1], sell, None, 0, round(p or 0), round(min(SW[k][0], (lq or 9e9) * 0.1), 4), None, "chờ", None, None, kd, xt]   # theo tài khoản 1 tỷ, ≤ 10% giá trị giao dịch/phiên
for k, v in T.items():
    if len(v) < 12 or v[7] is not None or v[8] in ("huỷ", "không khớp") or v[1] >= today: continue
    H = adj(v[0], v[1], min(today, v[2] if v[2][0] == "9" else (datetime.date.fromisoformat(v[2]) + datetime.timedelta(days=21)).isoformat()))
    if not H: continue
    if v[8] == "chờ":
        for d in sorted(H):
            ref, hi, cl, _, op, lo, vol = H[d]
            if not vol and v[11] not in ("SAP", "DD"): continue   # phiên ngừng giao dịch: CafeF vẫn trả giá cũ, không tính là khớp
            if v[11] == "SAP":
                if d < v[1] or d >= today: continue
                if op and vol and not (hi == lo and tran(ref, hi, cl)): v[8], v[9], v[10] = "khớp", d, round(op)
                else: v[8] = "không khớp"
                break
            if v[11] == "DD":   # chỉ mua đúng ngày báo; mở cửa tăng từ 6% hoặc đóng cửa trần thì bỏ (như scripts/lead.py)
                if d < v[1] or d >= today: continue
                if d == v[1] and cl and vol and not tran(ref, hi, cl) and not (ref and op / ref - 1 >= 0.06): v[8], v[9], v[10] = "khớp", d, round(cl)
                else: v[8] = "không khớp"
                break
            if d < v[1] or d >= today or d >= v[2] or not cl or tran(ref, hi, cl): continue
            v[8], v[9], v[10] = "khớp", d, round(cl); break
        else:
            if v[2] < today: v[8] = "không khớp"
    if v[8] == "khớp" and v[2] < today:   # bán ở phiên có giao dịch đầu tiên từ ngày bán (mã ngừng giao dịch thì dời)
        b_ = next((d for d in sorted(H) if v[2] <= d < today and H[d][6]), None) if v[2] in H else None
        a0 = H.get(v[9])
        if b_ and a0 and a0[3] and H[b_][3]: v[2] = b_; v[7] = round((a0[2] if v[11] == "SAP" else v[10]) * H[b_][3] / a0[3])
json.dump({"at": today, "from": min((v[1] for v in T.values()), default=today), "t": dict(sorted(T.items(), key=lambda z: z[1][1]))}, open("data/live.json", "w"), ensure_ascii=False, indent=0)
print("sổ lệnh thật:", [(v[0], v[1], v[8], v[9], v[10], v[7]) for v in T.values()])
