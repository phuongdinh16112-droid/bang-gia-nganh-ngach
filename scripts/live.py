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
        return {datetime.datetime.strptime(r["Ngay"], "%d/%m/%Y").date().isoformat(): tuple(round((r[f] or 0) * 1000) for f in ("GiaThamChieu", "GiaMoCua", "GiaThapNhat", "GiaDongCua")) for r in a_}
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
        new = {datetime.datetime.strptime(r["Ngay"], "%d/%m/%Y").date().isoformat(): tuple(float(r.get(f) or 0) * 1000 for f in ("GiaThamChieu", "GiaCaoNhat", "GiaDongCua", "GiaDieuChinh", "GiaMoCua", "GiaThapNhat")) for r in a_}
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
SN_, S6, LD = rdj("data/alert_state.json"), rdj("data/six.json"), rdj("data/lead.json").get("pos") or {}
E = rdj("data/earn.json")
pk = E.get("picks") or []
for x in pk:
    d0 = x.get("d") or E.get("buy")
    if not d0 or d0 < "2026-12-25" or d0 > today or E.get("st") == "wait": continue
    k = f"LN:{x['s']}:{E['q']}"
    if k in T: T[k][2] = E["sell"]; continue
    idle = max(0, 1 - sum(b[6] or 0 for b in B if b[1] <= d0 < b[2] and (T.get(f"{b[0]}:{b[1]}") or [0] * 9)[8] == "khớp"))
    if LD and LD["buy"] <= d0 < LD.get("sell", "9"): idle = max(0, idle - 0.05)   # mã dẫn chỉ số đang dùng 5% vốn
    w = min(idle / len(pk), 0.15, (x.get("val") or 9e9) * 0.1)   # theo tài khoản 1 tỷ, ≤ 10% giá trị giao dịch/phiên
    T[k] = [x["s"], d0, E["sell"], None, 0, round(x.get("px") or 0), round(w, 3), None, "chờ", None, None, "LN", x.get("pg")]
try: Q_ = json.load(open("data/qend.json"))
except Exception: Q_ = {}
if "2026-12-25" <= Q_.get("buy", "") <= today < Q_.get("qe", ""):   # cuối quý: mua cuối phiên ngày mua, bán phiên cuối quý, cùng cách ghi với lãi đột biến
    for x in Q_.get("picks") or []:
        k = f"CQ:{x['s']}:{Q_['qe']}"
        if k not in T: T[k] = [x["s"], Q_["buy"], Q_["qe"], None, 0, round(x.get("p") or 0), round(min(Q_.get("w", 0.05), (x.get("liq") or 9e9) * 0.1), 3), None, "chờ", None, None, "CQ", x.get("avg")]
for x in S6.get("picks") or []:   # mã 6/6: chỉ ghi mã máy đã báo mua, mua ATC, bán cùng ngày lãi đột biến
    k = f"S6:{x['s']}:{S6['q']}"
    if k in T: T[k][2] = S6["sell"]
    elif x.get("d") and x["d"] <= today and not x.get("no") and f"six-buy:{S6['q']}:{x['s']}" in SN_: T[k] = [x["s"], x["d"], S6["sell"], None, 0, round(x.get("p") or 0), round(min(x.get("wt") or S6["w"], (x.get("liq") or 9e9) * 0.1), 3), None, "chờ", None, None, "S6", x.get("pg")]
for k, v in T.items():   # mã dẫn chỉ số: chưa biết ngày bán thì ghi 9999-12-31
    if len(v) > 11 and v[11] == "DD" and v[2] == "9999-12-31" and LD.get("s") == v[0] and LD.get("buy") == v[1] and LD.get("sell"): v[2] = LD["sell"]
if LD and LD["buy"] <= today and f"lead-buy:{LD['s']}:{LD['buy']}" in SN_ and f"DD:{LD['s']}:{LD['buy']}" not in T:
    T[f"DD:{LD['s']}:{LD['buy']}"] = [LD["s"], LD["buy"], LD.get("sell") or "9999-12-31", None, 0, LD.get("p") or 0, 0.05, None, "chờ", None, None, "DD", LD.get("xs")]
try: Z = json.load(open("data/crash.json")); SENT = json.load(open("data/alert_state.json"))
except Exception: Z, SENT = {}, {}
if Z.get("picks") and Z.get("buy") and f"sap-buy:{Z['sig']}" in SENT and Z["buy"] <= today < Z["sell"]:   # mua lúc thị trường sập: mua giá mở cửa, trần trắng thì bỏ
    idle = max(0, 1 - sum(b[6] or 0 for b in B if b[1] <= Z["buy"] < b[2] and (T.get(f"{b[0]}:{b[1]}") or [0] * 9)[8] == "khớp"))
    oth = sum(v[6] or 0 for v in T.values() if len(v) > 11 and v[11] in ("LN", "CQ", "S6", "DD") and v[1] <= Z["buy"] < v[2] and v[8] in ("chờ", "khớp"))
    for x in Z["picks"]:
        k = f"SAP:{x['s']}:{Z['sig']}"
        if k not in T: T[k] = [x["s"], Z["buy"], Z["sell"], None, 0, round(x.get("p") or 0), round(min(max(0, min(Z.get("tot", 0.2) * idle, idle - oth)) / len(Z["picks"]), (x.get("liq") or 9e9) * 0.1), 3), None, "chờ", None, None, "SAP", x.get("f")]
for k, v in T.items():
    if len(v) < 12 or v[7] is not None or v[8] in ("huỷ", "không khớp") or v[1] >= today: continue
    H = adj(v[0], v[1], min(today, v[2]))
    if not H: continue
    if v[8] == "chờ":
        for d in sorted(H):
            ref, hi, cl, _, op, lo = H[d]
            if v[11] == "SAP":
                if d < v[1] or d >= today: continue
                if op and not (hi == lo and tran(ref, hi, cl)): v[8], v[9], v[10] = "khớp", d, round(op)
                else: v[8] = "không khớp"
                break
            if v[11] == "DD":   # chỉ mua đúng ngày báo; mở cửa tăng từ 6% hoặc đóng cửa trần thì bỏ (như scripts/lead.py)
                if d < v[1] or d >= today: continue
                if d == v[1] and cl and not tran(ref, hi, cl) and not (ref and op / ref - 1 >= 0.06): v[8], v[9], v[10] = "khớp", d, round(cl)
                else: v[8] = "không khớp"
                break
            if d < v[1] or d >= today or d >= v[2] or not cl or tran(ref, hi, cl): continue
            v[8], v[9], v[10] = "khớp", d, round(cl); break
        else:
            if v[2] < today: v[8] = "không khớp"
    if v[8] == "khớp" and v[2] < today:
        a0, b0 = H.get(v[9]), H.get(v[2]) or H[max(H)]
        if a0 and a0[3] and b0[3]: v[7] = round((a0[2] if v[11] == "SAP" else v[10]) * b0[3] / a0[3])
json.dump({"at": today, "from": min((v[1] for v in T.values()), default=today), "t": dict(sorted(T.items(), key=lambda z: z[1][1]))}, open("data/live.json", "w"), ensure_ascii=False, indent=0)
print("sổ lệnh thật:", [(v[0], v[1], v[8], v[9], v[10], v[7]) for v in T.values()])
