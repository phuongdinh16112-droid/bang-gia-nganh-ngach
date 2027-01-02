# Canh bảng: báo lệnh MUA / BÁN về điện thoại qua ntfy: Phương pháp 1 (lướt cổ tức) và tiền nhàn rỗi (lãi đột biến, hàng hóa).
# Cùng quy tắc với trang (drawTin): cổ tức tiền >= 5%, mua trong cửa sổ trước GDKHQ (dừng mua ở 6 phiên trước, từ 25/12/2026: mua sát hơn gần như hoà vốn), tối đa 4 mã, bán ATC trước GDKHQ 3 phiên.
# Mỗi lệnh báo một lần (lưu ở data/alert_state.json). Chỉ gửi trong phiên 8:30–14:30 giờ VN.
import json, os, sys, datetime, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from groups import gia_that
import ghnote   # chưa có khóa ntfy thì báo qua app GitHub
VN = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)
HOL = {'2026-01-01', '2026-02-16', '2026-02-17', '2026-02-18', '2026-02-19', '2026-02-20', '2026-04-27', '2026-04-30', '2026-05-01', '2026-09-01', '2026-09-02', '2026-11-24',
       '2027-01-01', '2027-02-04', '2027-02-05', '2027-02-08', '2027-02-09', '2027-02-10', '2027-04-16', '2027-04-30', '2027-05-03', '2027-07-27', '2027-09-02', '2027-09-03', '2027-11-24'}
D = datetime.date
is_s = lambda d: d.weekday() < 5 and d.isoformat() not in HOL
def add(a, k):
    d = D.fromisoformat(a); s = 1 if k > 0 else -1; n = 0
    while n != k:
        d += datetime.timedelta(days=s)
        if is_s(d): n += s
    return d.isoformat()
def sess(a, b):
    if a == b: return 0
    d = D.fromisoformat(a); e = D.fromisoformat(b); s = 1 if d <= e else -1; n = 0
    while d != e:
        d += datetime.timedelta(days=s)
        if is_s(d): n += s
    return n
today = VN.date().isoformat()
hm = VN.hour * 100 + VN.minute
if not is_s(VN.date()) or not (830 <= hm <= 1430):
    print("ngoài giờ báo"); sys.exit(0)
d = json.load(open("data/signals.json")); r = {"min": 6, "run": 5, **d["rule"]}
try: QQ = json.load(open("data/quotes.json")).get("q") or {}
except Exception: QQ = {}
px, MC, LOW = {}, {}, {}
def rj(f_, z=None):
    try: return json.load(open("data/" + f_))
    except Exception: return {} if z is None else z
LVT = rj("live.json").get("t") or {}   # sổ lệnh thật do live.py ghi (trạng thái khớp, % vốn từng lệnh)
E, Qd, S6, Z, LD = rj("earn.json"), rj("qend.json"), rj("six.json"), rj("crash.json"), rj("lead.json").get("pos") or {}
SW = {k: v for k, v in rj("sent.json").items() if v[1] >= add(today, -90)}   # lệnh nhóm tiền nhàn rỗi đã báo: {khoá sổ lệnh: [% vốn, ngày báo]}; live.py chỉ ghi sổ các lệnh có ở đây
qp = Qd.get("picks") or []
STP = rj("stop.json").get("t") or {}   # lệnh bị cắt lỗ 20% (live.py ghi): {khoá sổ lệnh: {"sell": ngày bán, "r": % lỗ}}
st_f = "data/alert_state.json"
st = {k: v for k, v in rj("alert_state.json").items() if v >= add(today, -70)}   # tin đã gửi; nhớ dài hơn thời gian cầm lâu nhất (35 phiên)
try: HALT = json.load(open("data/halt.json"))
except Exception: HALT = {}
def eff(s_, e_):   # ngày bán thật: mã ngừng giao dịch thì dời sang phiên mở lại
    while e_ <= today and s_ in ((HALT.get("d") or {}).get(e_) or []): e_ = add(e_, 1)
    return e_
# Phần vốn các nhóm ngoài cổ tức đang giữ (từ 27/12/2026): mọi lệnh mua mới chỉ được dùng tiền còn trống, tổng không quá 100% vốn, như kiểm định
OTH = sum(v[6] or 0 for v in LVT.values() if len(v) > 11 and v[8] in ("chờ", "khớp") and v[1] <= today < eff(v[0], v[2]))   # chưa bán được vì ngừng giao dịch thì vốn vẫn kẹt
OTH += sum(v[0] for k, v in SW.items() if v[1] == today and k not in LVT)   # vừa báo hôm nay, sổ chưa kịp ghi
if qp and Qd["buy"] <= today < Qd["qe"]: OTH += sum(Qd.get("w", 0.05) for x in qp if f"CQ:{x['s']}:{Qd['qe']}" not in LVT and f"CQ:{x['s']}:{Qd['qe']}" not in SW and Qd["buy"] < "2026-12-25")   # rổ cuối quý mua trước ngày mở sổ
AV, ORDV = rj("surfv.json"), {}   # sổ phần mua thêm khi giảm 6% (surf.py): phần đang cầm cũng chiếm vốn, trước 28/12/2026 bị bỏ sót
OTH += sum(a[0] for a in AV.values() if a[1] and (today <= a[3] if a[3] else True))
try:
    syms = ",".join(sorted({e["s"] for e in d["ev"] + (d.get("pre") or [])} | {v[0] for v in LVT.values() if len(v) > 11 or v[8] == "chờ"}))
    for q in json.load(urllib.request.urlopen(urllib.request.Request("https://bgapidatafeed.vps.com.vn/getliststockdata/" + syms, headers={"User-Agent": "Mozilla/5.0"}), timeout=20)):
        p = gia_that(q)
        if p: px[q["sym"]] = p * 1000
        if q.get("r"): LOW[q["sym"]] = (float(q.get("lowPrice") or 0), float(q["r"]))   # đáy phiên hôm nay, tham chiếu
        MC[q["sym"]] = {"10": "HOSE", "02": "HNX", "03": "UPCOM"}.get(q.get("mc"))
except Exception as e: print("không lấy được giá", e)
C = []
for e in d["ev"]:
    p = px.get(e["s"]) or e["px"]; dy = e["d"] / p * 100
    if e.get("rk") or dy < r["dy"] or e["val"] < r["val"] or (e.get("fl") and len(e["fl"]) > r["flags"]): continue
    n = sess(today, e["ex"])
    if n < 1: continue
    hi, lo = (25, 7) if dy >= 8 else (20, r["min"])   # chế độ lướt T+0
    a = add(e["ex"], -hi)
    pb = (e.get("pub") or "")[:10]   # chỉ mua khi đã có thông báo chính thức (như backtest); văn bản đọc sớm chỉ để theo dõi
    if pb and add(pb, 1) > a: a = add(pb, 1)
    C.append({**e, "p": p, "dy": dy, "n": n, "a": a, "b": add(e["ex"], -lo), "sd": add(e["ex"], -3), "score": dy - (5 if e["val"] > 10 else 0), "got": None})
# Điểm mua theo lịch các năm trước (signals.json → pre): cùng quy tắc với trang — chỉ dùng chỗ trống, tối đa 1 mã chưa công bố
for q in (d.get("pre") or []) if r.get("pre") else []:   # ĐÃ TẮT 25/12/2026: chỉ mua khi có thông báo chính thức (kiểm định: bớt sụt, lãi cả kỳ cao hơn)
    p = px.get(q["s"]) or q["px"]; dy = q["d"] / p * 100
    if q.get("rk") or dy < r["dy"] or q["val"] < r["val"] or (q.get("fl") and len(q["fl"]) > r["flags"]): continue
    P0 = q["P"] if is_s(D.fromisoformat(q["P"])) else add(q["P"], 1)   # ngày dự kiến rơi vào ngày nghỉ -> phiên kế tiếp
    a, b, sd = add(P0, -10), add(P0, 1 if dy >= 8 else 3), add(P0, 5)
    x = next((y for y in C if y["s"] == q["s"] and not y.get("pre")), None); pd = add(x["pub"][:10], 1) if x and x.get("pub") else None
    if pd and pd <= sd:   # có tin đúng hẹn: trước phiên có tin là lệnh theo lịch, sau đó là lệnh thường
        if pd > a: x.update(pa=a, pb=b if b < pd else add(pd, -1), pd=pd, ps=dy - (5 if q["val"] > 10 else 0), P=q["P"])
        continue
    C.append({**q, "ex": None, "p": p, "dy": dy, "a": a, "b": b, "sd": sd, "pre": True, "score": dy - (5 if q["val"] > 10 else 0), "got": None})
# Sổ lệnh (data/book.json): lệnh đã báo giữ nguyên, không tính lại theo giá mới (giá vượt/rớt ngưỡng 5% không làm mất mã đang giữ)
bk_f = "data/book.json"
BK = json.load(open(bk_f)) if os.path.exists(bk_f) else {"upto": "", "buys": []}
NOFILL, RESIZE, CANCEL, WKC = [], [], [], []
VOID = {v["s"]: v for v in d.get("void") or []}   # dự đoán theo lịch bị bỏ vì đợt cổ tức đó đã chia sớm (signals.py)
try: MKH = json.load(open("data/market.json")).get("h") or {}   # thị trường yếu (VN-Index đóng cửa dưới trung bình 50 phiên) từng phiên, do market.py ghi
except Exception: MKH = {}
def weak(day):   # xét phiên đóng cửa gần nhất trước ngày mua
    k_ = [d_ for d_ in MKH if d_ < day]
    return bool(k_ and MKH[max(k_)])
CAP = lambda pre, day=today: 0 if weak(day) else 0.0625 if pre else 0.125   # thị trường yếu thì ngừng mua cổ tức (từ 27/12/2026); trần mỗi mã cổ tức 12,5% vốn (4 mã = nửa tài khoản, nửa kia cho lãi đột biến; từ 25/12/2026); chưa có tin chính thức thì một nửa
CAPM = 0.20   # trần vốn mỗi mã khi mua thêm
MAXS, MINW = 12, 0.04   # từ 27/12/2026: cả tài khoản tối đa 12 mã khác nhau; lệnh dưới 4% vốn thì bỏ (trừ mua lúc sập, chia đều 5 mã)
pcs = lambda v: ("6.25" if abs(v - 0.0625) < 1e-6 else f"{v * 100:.1f}").rstrip("0").rstrip(".").replace(".", ",")
BK["buys"] = [b_ for b_ in BK["buys"] if b_[1] >= "2026-12-25"]   # sổ chạy từ 25/12/2026: lệnh ngày trước đó là máy điền lùi, chưa từng báo
fre = max(0, 1 - OTH - sum(b_[6] or 0 for b_ in BK["buys"] if len(b_) > 6 and b_[1] <= today < b_[2] and (LVT.get(f"{b_[0]}:{b_[1]}") or [0] * 9)[8] not in ("huỷ", "không khớp")))   # tiền còn trống để nâng lệnh chờ
for b_ in BK["buys"]:
    s_, got, sd, ex, pre, p0 = b_[:6]
    lv_ = LVT.get(f"{s_}:{got}") or []
    if len(lv_) > 8 and lv_[8] == "không khớp": NOFILL.append((s_, got)); continue   # hết hạn chờ mua mà giá chưa chạm mức đặt: bỏ khỏi sổ, trả vốn
    if (len(lv_) > 8 and lv_[8] == "huỷ") or (pre and s_ in VOID and (len(lv_) <= 8 or lv_[8] == "chờ")): CANCEL.append((s_, got)); continue   # bỏ khỏi sổ, live.py ghi "huỷ"
    x = next((y for y in C if y["s"] == s_ and ex and y.get("ex") == ex), None) or next((y for y in C if y["s"] == s_ and not y.get("bk") and bool(y.get("pre")) == bool(pre)), None) or next((y for y in C if y["s"] == s_ and not y.get("bk")), None)
    if got < today <= sd and weak(today) and max(MKH) >= add(today, -1) and f"{s_}:{got}" not in STP and len(lv_) > 8 and lv_[8] == "chờ" and s_ in LOW:   # thị trường yếu: huỷ lệnh chưa khớp, trừ khi sáng nay giá đã chạm mức đặt
        lo_, rf_ = LOW[s_]; lim_ = rf_ if len(b_) > 8 and b_[8] and today >= b_[8] else rf_ * 0.99
        if not (hm >= 900 and 0 < lo_ <= lim_ * 1.0001): WKC.append((s_, got)); continue
    late = False
    if today > sd:   # đã qua ngày bán: đã báo bán (hoặc chưa từng khớp, hoặc quá 3 phiên) là xong; máy lỡ không báo được thì nhắc bán ngay hôm nay
        late = len(lv_) > 8 and lv_[8] == "khớp" and lv_[7] is None and today <= add(sd, 3) and not any(f"{k_}:{s_}:{sd}" in st for k_ in ("sell", "pre-sell"))
        if not late:
            if x and x.get("ex") == ex: x["bk"] = got; x["sold"] = 1   # cùng đợt cổ tức: không mua lại
            continue   # đợt cổ tức khác của cùng mã: là lệnh mới, không dính lệnh cũ
    if x and x.get("ex") != ex and ex and abs(sess(ex, x["ex"]) if x.get("ex") else 99) > 15: x = None   # đợt cổ tức khác, không phải đổi ngày của đợt đang cầm
    if not x:
        x = {"s": s_, "ex": ex, "sd": sd, "a": got, "b": got, "p": px.get(s_) or p0, "d": 0, "dy": 0, "score": 0, "stub": True, "got": None}; C.append(x)
    if f"{s_}:{got}" in STP: x["sd"] = STP[f"{s_}:{got}"]["sell"]; x["cut"] = STP[f"{s_}:{got}"]["r"]   # cắt lỗ 20%
    if late or (x["sd"] < today and len(lv_) > 8 and lv_[8] == "khớp" and lv_[7] is None and not any(f"{k_}:{s_}:{x['sd']}" in st for k_ in ("sell", "pre-sell"))): x["sd"] = today; x["late"] = 1   # lỡ ngày bán, hoặc GDKHQ dời lên sớm: bán ngay hôm nay
    x["bk"] = got; x["bpct"] = b_[6] if len(b_) > 6 else None
    nw_ = min(CAP(pre), (x["bpct"] or 0) + fre)
    if x["bpct"] and not weak(today) and abs(x["bpct"] - nw_) > 1e-3 and not (len(lv_) > 8 and lv_[8] == "khớp") and today < sd: RESIZE.append((s_, got, x["bpct"], nw_)); fre -= nw_ - x["bpct"]; x["bpct"] = nw_   # lệnh chưa khớp: theo mức vốn của hôm nay
# Ngày mã ngừng giao dịch (data/halt.json, Giám sát tự ghi khi cả sàn không khớp lệnh): không mua; ngày bán dời sang phiên giao dịch kế tiếp
hl = lambda x, day: bool(set((HALT.get("d") or {}).get(day) or []) & {x["s"], x.get("sx") or "HOSE"})
def nopen(x, d_):
    while hl(x, d_): d_ = add(d_, 1)
    return d_
for x in C: x["sd"] = nopen(x, x["sd"])
isp = lambda x, day: bool(x.get("pre") or (x.get("pd") and day < x["pd"]))
inw = lambda x, day: (x["pa"] <= day <= x["pb"]) if x.get("pd") and day < x["pd"] else (x["a"] <= day <= x["b"])
ND = " · không khớp thì mai đặt lại, đừng nâng giá"   # nhóm cổ tức lãi trung bình 0,9% một lệnh: khớp lệch 0,5% mỗi chiều là hết lãi (đo 02/01/2027)
def dat(x):   # giá đặt chờ mua hôm nay: 5 phiên cuối đặt đúng giá tham chiếu, trước đó thấp hơn 1%
    c = add(x["b"], -5)
    return f"đặt chờ mua đúng giá tham chiếu (~{f(x['p'])})" if today >= c else f"đặt chờ mua −1% tham chiếu (~{f(x['p']*0.99)}), từ {dm(c)} đặt chờ giá tham chiếu"
sc = lambda x, day: x["ps"] if x.get("pd") and day < x["pd"] else x["score"]
pos = {}
def mxl(x):   # tối đa mỗi lệnh theo thanh khoản (kiểm định thật: 10% GTGD/phiên); chỉ ghi khi nhỏ hơn phần của tài khoản 1 tỷ
    v = x.get("val")
    if not v: return ""
    mx = v * 0.1 * 1000
    return (" · tối đa " + (f"{mx / 1000:.1f} tỷ" if mx >= 1000 else f"{mx:.0f} tr").replace(".", ",")) if mx < (x.get("pct") or 0.5) * 1000 else ""
def sz(x, solo, day):   # tỷ trọng (kiểm định thật 25/12/2026): tối đa 4 mã, mỗi mã ≤ 12,5% vốn, không ký quỹ
    used = sum(y.get("pct") or 0 for y in pos.values() if y["sd"] > day)
    return round(max(0, min(CAP(isp(x, day), day), 1 - used - (OTH if day == today else 0))), 4)   # trừ cả phần các nhóm khác đang giữ
if C:
    day = min([x.get("bk") or x.get("pa") or x["a"] for x in C] + [today])
    while day <= today:
        for s_ in [s_ for s_, x in pos.items() if x["sd"] < day]: del pos[s_]
        for x in C:
            if x.get("bk") == day and not x.get("sold") and x["s"] not in pos: x["pct"] = x["bpct"] if x.get("bpct") is not None else sz(x, False, day); pos[x["s"]] = x; x["got"] = day
        if day == today:   # chỉ chọn cho hôm nay: ngày máy lỡ không chạy thì không điền lùi, còn trong cửa sổ thì mua hôm nay
            cl_ = sorted([x for x in C if x["s"] not in pos and not x.get("bk") and not x.get("stub") and inw(x, day) and not x["got"] and not hl(x, day)], key=lambda x: (isp(x, day), -sc(x, day)))
            hn_ = {v[0] for v in LVT.values() if len(v) > 11 and v[8] in ("chờ", "khớp") and v[1] <= today < eff(v[0], v[2])} | {k.split(":")[1] for k, v in SW.items() if v[1] == today and k not in LVT} | {x["s"] for x in qp if Qd["buy"] <= today < Qd["qe"] and Qd["buy"] < "2026-12-25"}
            for x in cl_:
                if len(pos) >= 4: break
                if x["s"] not in hn_ and len(hn_ | {s_ for s_, y in pos.items() if y["sd"] > today}) >= MAXS: continue
                if isp(x, day) and any(isp(y, day) for y in pos.values()): continue
                pc_ = sz(x, not pos and len(cl_) == 1, day)
                if pc_ < MINW: break   # còn ít tiền quá thì không mua
                x["pct"] = pc_; pos[x["s"]] = x; x["got"] = day
        day = add(day, 1)
f = lambda v: f"{v:,.0f}".replace(",", ".")
dm = lambda s: s[8:10] + "/" + s[5:7]
msgs = []
for s_, got in NOFILL:
    msgs.append((f"nofill:{s_}:{got}", f"HUỶ chờ mua {s_}", f"Lệnh chờ mua báo ngày {dm(got)} đã hết hạn mà giá thấp nhất phiên chưa chạm mức đặt: không khớp. Đã bỏ khỏi sổ, phần vốn này trả về tiền rảnh"))
for s_, got in CANCEL:
    v_ = VOID.get(s_) or {}
    msgs.append((f"cancel:{s_}:{got}", f"HUỶ chờ mua {s_}", f"Bỏ lệnh chờ mua báo ngày {dm(got)}" + (f": công ty đã chia sớm đợt cổ tức này ({f(v_['d'])}đ, GDKHQ {dm(v_['ex'])}), không còn lý do chờ" if v_ else "") + ". Đã đặt ở công ty chứng khoán thì tự huỷ lệnh"))
for s_, got in WKC:
    msgs.append((f"cancel:{s_}:{got}", f"HUỶ chờ mua {s_}", f"VN-Index đang dưới trung bình 50 phiên: ngừng mua cổ tức, bỏ lệnh chờ mua báo ngày {dm(got)}. Đã đặt ở công ty chứng khoán thì tự huỷ lệnh"))
for s_, got, p_, c_ in RESIZE:
    msgs.append((f"resize:{s_}:{got}:{today}", f"SỬA chờ mua {s_} · {pcs(c_)}% vốn", ("Mã chưa có tin cổ tức chính thức" if c_ < 0.125 else "Thị trường khoẻ lại") + f": lệnh chờ mua báo ngày {dm(got)} đổi từ {pcs(p_)}% thành {pcs(c_)}% vốn. Mức giá đặt giữ nguyên"))
upc = lambda x: (x.get("sx") or MC.get(x["s"])) == "UPCOM"
atc = lambda x: f"Bán hôm nay {dm(today)} trước 15:00 (UPCoM không có ATC, đặt từ 14:30)" if upc(x) else f"Đặt bán ATC hôm nay {dm(today)}"
ttl = lambda x: f"CẮT LỖ {x['s']} hôm nay" if x.get("cut") else f"BÁN {x['s']} " + ("NGAY (đã lỡ ngày bán)" if x.get("late") else "hôm nay")
cut_ = lambda x: f". Đã lỗ {-x['cut']:.0f}% theo giá đóng cửa, chạm mức cắt lỗ 20%: bán hết, cả phần mua thêm nếu có" if x.get("cut") else ""
BUYK = ("buy", "pre-buy", "dip-buy", "ln-buy", "hh-buy", "cq-buy", "sap-buy", "six-buy", "lead-buy", "surf-wait")   # Não chỉ giữ lệnh MUA, lệnh bán (kể cả ĐẶT CHỜ BÁN) luôn gửi
for x in C:   # mã đang giữ bị ngừng giao dịch hôm nay: báo dời lệnh bán
    if x["got"] and x["got"] < today <= x["sd"] and hl(x, today):
        msgs.append((f"halt:{x['s']}:{today}", f"{x['s']} ngừng giao dịch hôm nay", ((HALT.get("w") or {}).get(today) or "Mã tạm ngừng giao dịch") + f". Không đặt lệnh hôm nay, bán ATC {dm(x['sd'])}" + (f", trước GDKHQ {dm(x['ex'])}" if x.get("ex") else "")))
for x in C:
    if x["got"] and today < x["sd"] and today == max(add(x["sd"], -5), add(x["got"], 2)):   # 5 phiên cuối (giữ ≥ 2 phiên): hạ lệnh chờ bán từ giá vốn +10% xuống +4,5% tham chiếu (cả lệnh mua sớm, như backtest)
        msgs.append((f"sellup:{x['s']}:{x['sd']}", f"ĐẶT CHỜ BÁN {x['s']} +4,5%", f"Từ hôm nay tới {dm(add(x['sd'], -1))}: mỗi phiên đặt chờ bán +4,5% tham chiếu (hoặc giá vốn +10% nếu thấp hơn). Không khớp thì bán ATC {dm(x['sd'])}" + (f", trước GDKHQ {dm(x['ex'])}" if x.get("ex") else " nếu vẫn chưa có tin cổ tức")))
    if x.get("stub"):   # mã trong sổ lệnh đã rời danh sách (giá đổi, hết lịch): vẫn báo bán đúng ngày
        if x["got"] and x["got"] < today and x["sd"] == today:
            msgs.append((f"sell:{x['s']}:{today}", ttl(x), f"{atc(x)} (mua từ {dm(x['got'])}){cut_(x)}. Giá ~{f(x['p'])}"))
        continue
    if x.get("pre"):   # chưa có công bố, mua theo lịch năm trước
        why = f"năm trước công bố {dm(x['qpub'][:10])}, chia {f(x['d'])}đ ({x['dy']:.1f}% giá) · dự kiến công bố ~{dm(x['P'])}"
        if x["got"] == today:
            msgs.append((f"pre-buy:{x['s']}:{today}", f"MUA {x['s']} · {pcs(x.get('pct', 0.125))}% vốn" + mxl(x), f"Chưa công bố cổ tức, mua theo lịch năm trước: {dat(x)}, mua đến {dm(x['b'])}{ND} · {why} · có tin thì giữ tới trước GDKHQ 3 phiên, tới {dm(x['sd'])} chưa có tin thì bán ATC"))
        elif x["got"] and x["got"] < today and x["sd"] == today:
            msgs.append((f"pre-sell:{x['s']}:{today}", f"BÁN {x['s']} hôm nay", f"Tới {dm(today)} chưa công bố cổ tức → bán ATC hôm nay"))
        continue
    if x["got"] == today:
        msgs.append((f"buy:{x['s']}:{today}", f"MUA {x['s']} · {pcs(x.get('pct', 0.125))}% vốn" + mxl(x), f"{dat(x)[0].upper() + dat(x)[1:]}, không mua ATC · cổ tức {f(x['d'])}đ ({x['dy']:.1f}%) · mua đến {dm(x['b'])}{ND} · bán ATC {dm(x['sd'])} (trước GDKHQ {dm(x['ex'])})"))
    elif x["got"] and x["got"] < today and x["sd"] == today:
        msgs.append((f"sell:{x['s']}:{today}", ttl(x), f"{atc(x)}, trước GDKHQ {dm(x['ex'])} (không nhận cổ tức){cut_(x)}. Giá ~{f(x['p'])}"))
# Tiền nhàn rỗi: lãi đột biến (mua/bán theo đợt) và hàng hóa (mua khi có tín hiệu, bán khi hết)
PPW = sum(x.get("pct") or 0 for x in C if x["got"] and x["got"] <= today < x["sd"])   # phần vốn cổ tức đang giữ hoặc đang chờ khớp
ROOM = max(0.0, 1 - PPW - OTH); ORD = {}   # tiền còn trống hôm nay; ORD: khoá tin -> các lệnh ghi sổ khi gửi được tin
done_ = lambda k: k in SW or k in LVT
def take(w, n=1):
    global ROOM
    ROOM = max(0.0, ROOM - w * n); return w
HS = {v[0] for v in LVT.values() if len(v) > 11 and v[8] in ("chờ", "khớp") and v[1] <= today < eff(v[0], v[2])} | {k.split(":")[1] for k, v in SW.items() if v[1] == today and k not in LVT} | {x["s"] for x in C if x["got"] and x["got"] <= today < x["sd"]} | {x["s"] for x in qp if Qd["buy"] <= today < Qd["qe"] and Qd["buy"] < "2026-12-25"}   # các mã đang giữ
def fit(X):   # chỉ lấy đủ tới 12 mã cả tài khoản, theo đúng thứ tự ưu tiên
    o = []
    for x in X:
        if x["s"] in HS or len(HS) < MAXS: HS.add(x["s"]); o.append(x)
    return o
fresh = E.get("at", "") >= today or hm >= 1030   # ngày mua cả đợt: chờ lượt tính lại buổi sáng, 10:30 chưa có thì dùng danh sách gần nhất
# ---- MUA. Thứ tự lấy tiền: thị trường sập (mua đầu phiên) → mã dẫn chỉ số → lãi đột biến → mã 6/6 → cuối quý
try:   # mua lúc thị trường sập (5 mã rơi mạnh nhất): tổng 30% tiền rảnh (từ 28/12/2026, trước đó 20%)
    zp = Z.get("picks") or []; zk = [f"SAP:{x['s']}:{Z.get('sig')}" for x in zp]
    if zp and Z.get("buy") == today and not any(done_(k) for k in zk):
        zw = min(Z.get("tot", 0.3) * (1 - PPW) / len(zp), ROOM / len(zp), 0.06)   # bỏ bớt mã thì chia cho mã còn lại, mỗi mã không quá 6%
        zp = fit(zp) if zw >= 0.002 else []; zk = [f"SAP:{x['s']}:{Z.get('sig')}" for x in zp]
        if zp:
            take(zw, len(zp)); ORD[f"sap-buy:{Z['sig']}"] = [(k, zw) for k in zk]
            msgs.append((f"sap-buy:{Z['sig']}", f"MUA lúc thị trường sập · {pcs(round(zw, 3))}% vốn/mã", ", ".join(f"{x['s']} (~{f(x['p'])}" + mxl({"val": x.get("liq"), "pct": zw}) + ")" for x in zp) + f". HOSE đặt ATO, HNX và UPCoM mua ngay từ 9:00; qua 9:15 thì mua giá đang khớp, mã trần không khớp được thì bỏ. Bán hết {dm(Z['sell'])}"))
except Exception as e: print("mua lúc sập lỗi", e)
try:   # mã dẫn chỉ số (data/lead.json, scripts/lead.py): cầm tới khi thủng trung bình 50 phiên, không lướt
    if LD and LD["buy"] == today and not done_(f"DD:{LD['s']}:{today}") and ROOM >= MINW and fit([LD]):
        wd = take(min(0.05, ROOM)); ORD[f"lead-buy:{LD['s']}:{today}"] = [(f"DD:{LD['s']}:{today}", wd)]
        msgs.append((f"lead-buy:{LD['s']}:{today}", f"MUA mã dẫn chỉ số {LD['s']} · {pcs(round(wd, 3))}% vốn", f"Mua ATC 14:30–14:45 hôm nay, giá quanh {f(LD['p'])}; mở cửa tăng từ 6% hoặc trần thì bỏ. Bán khi đóng cửa dưới {f(LD['ma'])} (trung bình 50 phiên), cắt lỗ {f(LD['p'] * 0.85)}: máy báo, bán ATC phiên sau. Không lướt"))
except Exception as e: print("mã dẫn chỉ số lỗi", e)
try:   # lãi đột biến: chia đều tiền còn trống, mỗi mã tối đa 15% (từ 26/12/2026)
    nw = [x for x in E.get("picks") or [] if (x.get("d") or E.get("buy") or "9") <= today <= add(x.get("d") or E["buy"], 3) and today < E["sell"] and not done_(f"LN:{x['s']}:{E['q']}") and not done_(f"S6:{x['s']}:{E['q']}")]
    wl = min(ROOM / len(nw), 0.15) if nw else 0; nw = fit(nw) if fresh and wl >= MINW else []
    if nw:
        take(wl, len(nw)); lk = lambda x: (f"LN:{x['s']}:{E['q']}", wl); gh_ = lambda x: x["s"] + (mxl({"val": x.get("val"), "pct": wl}).replace(" · tối đa", " (≤") + ")" if mxl({"val": x.get("val"), "pct": wl}) else "")
        if len(nw) > 1 and f"ln-buy:{E['q']}" not in st:
            ORD[f"ln-buy:{E['q']}"] = [lk(x) for x in nw]
            msgs.append((f"ln-buy:{E['q']}", "MUA lãi đột biến " + ", ".join(gh_(x) for x in nw) + f" · {pcs(round(wl, 3))}% vốn/mã", f"Đợt {E['q']}: " + (f"lỡ ngày mua {dm(E['buy'])}, mua bù " if E["buy"] < today else "") + f"mua ATC (UPCoM: mua trước 15:00), mã đóng cửa trần không mua được thì để phiên sau; cầm 35 phiên, máy báo lướt phần mua thêm từ phiên thứ 3, phần gốc không bán giữa chừng, bán ATC {dm(E['sell'])}"))
        else:   # mã ra báo cáo trễ, mua bổ sung giữa đợt
            for x in nw:
                ORD[f"ln-buy:{E['q']}:{x['s']}"] = [lk(x)]
                msgs.append((f"ln-buy:{E['q']}:{x['s']}", f"MUA bổ sung lãi đột biến {gh_(x)} · {pcs(round(wl, 3))}% vốn", f"Đợt {E['q']}: {x['s']} vừa ra báo cáo, lãi quý +{x.get('pg')}%. Mua ATC hôm nay bằng tiền còn trống, bán ATC {dm(E['sell'])} cùng cả đợt"))
except Exception as e: print("lãi đột biến lỗi", e)
try:   # mã đạt 6/6 (data/six.json, scripts/six.py): mua cùng ngày lãi đột biến khi VN-Index khoẻ
    nb_ = [x for x in S6.get("picks") or [] if x.get("d") == today and not x.get("no") and not done_(f"S6:{x['s']}:{S6['q']}") and not done_(f"LN:{x['s']}:{S6['q']}") and not hl({"s": x["s"], "sx": x.get("sx")}, today)]
    w6 = min(S6["w"], ROOM / len(nb_)) if nb_ else 0; nb_ = fit(nb_) if fresh and w6 >= MINW else []
    if nb_:
        take(w6, len(nb_))
        for x in nb_:
            x["wt"] = round(w6, 4); ORD[f"six-buy:{S6['q']}:{x['s']}"] = [(f"S6:{x['s']}:{S6['q']}", w6)]
            msgs.append((f"six-buy:{S6['q']}:{x['s']}", f"MUA mã 6/6 {x['s']} · {pcs(round(w6, 3))}% vốn" + mxl({"val": x.get("liq"), "pct": w6}), f"Mua ATC hôm nay, đóng cửa trần thì để phiên sau. Báo cáo {S6['q']} đạt đủ 6 câu mổ xẻ. Bán ATC {dm(S6['sell'])}"))
        json.dump(S6, open("data/six.json", "w"), ensure_ascii=False, separators=(",", ":"))
except Exception as e: print("mã 6/6 lỗi", e)
try: ow_ = {z["s"] for z in json.load(open("data/own.json"))["t"] if not z.get("x") and z["e"] == Qd.get("qe")}   # mã chủ trang tự mua: chữ phải khớp ô trên trang
except Exception: ow_ = set()
try:   # cuối quý (từ kỳ 31/3/2027, tối đa 3 mã × 10% vốn): mua ngày mua, bán hết trong phiên cuối quý; UPCoM không có ATC
    qk = [f"CQ:{x['s']}:{Qd['qe']}" for x in qp]
    if qp and Qd["buy"] == today and not any(done_(k) for k in qk) and ROOM / len(qp) >= MINW:
        wq = take(min(Qd.get("w", 0.10), ROOM / len(qp)), len(qp)); ORD[f"cq-buy:{Qd['qe']}"] = [(k, wq) for k in qk]
        msgs.append((f"cq-buy:{Qd['qe']}", "MUA cuối quý " + ", ".join(f"{x['s']} {pcs(round(wq, 3))}% vốn" + mxl({"val": x.get("liq"), "pct": wq}) for x in qp), f"Mua rải trong phiên hôm nay (trần thì bỏ), bán hết rải trong phiên {dm(Qd['qe'])}, đừng để tới phiên sau. Giá giật rất mạnh, không mua quá mức này"))
    if qp and Qd["buy"] < today and add(Qd["qe"], -1) == today:
        qh = [x["s"] for x, k in zip(qp, qk) if done_(k) or Qd["buy"] < "2026-12-25"]
        for s_ in qh: msgs.append((f"cq-pre:{Qd['qe']}:{s_}", f"BÁN MỘT NỬA {s_} hôm nay" if s_ in ow_ else f"Mai BÁN HẾT cuối quý {s_}", f"Bán rải trong phiên, không bán lúc mở cửa. {dm(Qd['qe'])} bán hết phần còn lại, xong trước 15:00" if s_ in ow_ else f"Phiên cuối quý là {dm(Qd['qe'])}. Đang có lãi thì có thể bán trước một phần hôm nay"))
except Exception as e: print("cuối quý lỗi", e)
# ---- BÁN: lấy từ sổ lệnh thật. Mã ngừng giao dịch đúng ngày bán thì dời sang phiên mở lại; lỡ ngày bán vì máy không chạy thì nhắc bù trong 3 phiên
SLT = {"CL": "CẮT LỖ ", "LN": "BÁN lãi đột biến ", "S6": "BÁN HẾT mã 6/6 ", "SAP": "BÁN HẾT mã mua lúc thị trường sập ", "CQ": "BÁN HẾT cuối quý ", "DD": "BÁN mã dẫn chỉ số "}
WHY = {"CL": "đã lỗ từ 20% theo giá đóng cửa: bán hết, cả phần mua thêm nếu có", "LN": "trước khi báo cáo quý tới ra", "S6": "cùng ngày với nhóm lãi đột biến", "SAP": "đã cầm đủ 15 phiên", "CQ": "phiên cuối quý, phiên sau hay rơi mạnh", "DD": "đã đóng cửa dưới trung bình 50 phiên" if not LD.get("cut") else f"đã lỗ {-LD['cut']:.0f}% theo giá đóng cửa, chạm mức cắt lỗ 15%"}
try:
    GS = {}
    rows = [("CL" if k in STP else v[11], k.split(":")[2], v[0], v[2]) for k, v in LVT.items() if len(v) > 11 and v[8] in ("chờ", "khớp") and v[1] < today]
    if qp and Qd["buy"] < "2026-12-25": rows += [("CQ", Qd["qe"], x["s"], Qd["qe"]) for x in qp if f"CQ:{x['s']}:{Qd['qe']}" not in LVT]
    for kd, id_, s_, e0 in rows:
        e_ = eff(s_, e0)
        if e0 <= today < e_: msgs.append((f"halt:{s_}:{today}", f"{s_} ngừng giao dịch hôm nay", "Đến ngày bán nhưng không giao dịch được, dời lệnh bán sang phiên mở lại"))
        elif e_ <= today <= add(e_, 3): GS.setdefault((kd, id_, e_), []).append(s_)
    for (kd, id_, e_), ss in [(k_, [s_]) for k_, v_ in sorted(GS.items()) for s_ in v_]:   # mỗi mã một tin riêng
        up_ = [s_ for s_ in ss if MC.get(s_) == "UPCOM"]
        msgs.append((f"out:{kd}:{id_}:{e_}:{ss[0]}", SLT[kd] + ", ".join(ss) + (" hôm nay" if e_ == today else f" NGAY (quá ngày bán {dm(e_)})"), (f"Bán rải cả phiên hôm nay {dm(today)}, {'không bán lúc mở cửa, ' if ss[0] in ow_ else ''}xong trước 15:00, {WHY[kd]}" if kd == "CQ" else f"Bán ATC hôm nay {dm(today)}, {WHY[kd]}") + (f". {', '.join(up_)} ở UPCoM không có ATC: đặt bán từ 14:30, xong trước 15:00" if up_ and kd != "CQ" else "")))
except Exception as e: print("lệnh bán lỗi", e)
try:   # lướt phần mua thêm của mã đang cầm (data/surf.json, scripts/surf.py): phần gốc cầm tới ngày bán
    SF = json.load(open("data/surf.json"))
    if SF.get("day") == today:
        GR = [("", "lãi đột biến ", {s: {**v, "s": s, "k": "L"} for s, v in SF["x"].items()})] + [(":" + k, n, {s: v for s, v in (SF.get("y") or {}).items() if v["k"] == k}) for k, n in (("P", ""), ("Q", "cuối quý "), ("Z", "mua lúc thị trường sập "), ("S", "mã 6/6 "))]
        # chia đều tiền còn trống cho các lệnh chờ, mỗi lệnh không quá phần gốc, mỗi mã kể cả phần mua thêm không quá 20% vốn (chủ trang chốt 28/12/2026; kiểm định: 27,9 → 27,4%/năm, sụt −11,1 → −10,5%); dưới 1% vốn thì không đặt. Đã báo trong ngày thì giữ nguyên số đã báo
        KG = {"P": "PP1", "L": "LN", "Z": "SAP", "S": "S6", "Q": "CQ"}; WA = [v for g_ in GR for v in g_[2].values() if v["st"] == "cho" and not hl({"s": v["s"], "sx": v.get("sx")}, today)]
        for v in WA:
            wg = max((u[6] or 0 for u in LVT.values() if u[0] == v["s"] and u[8] == "khớp" and u[7] is None and (u[11] if len(u) > 11 else "PP1") == KG[v["k"]]), default=0)
            hs = sum(u[6] or 0 for u in LVT.values() if u[0] == v["s"] and u[8] == "khớp" and u[7] is None) + sum(z[0] for k_, z in AV.items() if k_.split(":")[1] == v["s"] and z[1] and not z[3])   # cả mã đang chiếm bao nhiêu vốn
            a = AV.get(f"{v['k']}:{v['s']}:{today}"); v["w"] = a[0] if a else int(max(0, min(wg, ROOM / len(WA), CAPM - hs)) * 1000 + 1e-6) / 1000
            if v["w"] < 0.01: v["w"] = 0
        for g_ in GR:
            for v in g_[2].values():
                o_ = SF["x"].get(v["s"]) if v["k"] == "L" else SF["y"].get(f"{v['k']}:{v['s']}")
                if o_ is not None: o_["w"] = v.get("w") if v["st"] == "cho" else (AV.get(f"{v['k']}:{v['s']}:{v.get('got')}") or [0])[0]
        json.dump(SF, open("data/surf.json", "w"), ensure_ascii=False)
        for sf_, n_, X_ in GR:
            X_ = [v for v in X_.values() if not hl({"s": v["s"], "sx": v.get("sx")}, today)]
            goc = lambda v: f"Phần gốc cầm tới {dm(v['sell'])}, không bán giữa chừng" if sf_ != ":P" else f"Phần gốc vẫn theo ngày bán {dm(v['sell'])}"
            w8 = [v for v in X_ if v["st"] == "cho" and v.get("w")]
            for v in w8:   # mỗi mã một tin riêng (chủ trang yêu cầu 28/12/2026)
                k8 = f"surf-wait:{today}{sf_}:{v['s']}"; ORDV[k8] = {f"{v['k']}:{v['s']}:{today}": [v["w"], None, None, None, None, None]}
                msgs.append((k8, f"MUA THÊM {n_}{v['s']} giá {f(v['lim'])} · {pcs(v['w'])}% vốn", "Đặt chờ mua thêm để lướt. Không khớp thì bỏ, mai có giá mới. " + goc(v)))
            # mã đang cầm bắt đầu chạy mạnh: báo giữ, không lướt (3 phiên gần đây đã báo thì thôi)
            gm = [v for v in X_ if v.get("why") == "manh" and not any(k_.startswith(f"surf-hold:{v['k']}:{v['s']}:") and k_.rsplit(":", 1)[1] >= add(today, -3) for k_ in st)]
            for v in gm: msgs.append((f"surf-hold:{v['k']}:{v['s']}:{today}", f"GIỮ {n_}{v['s']}: đang chạy mạnh", "Không mua thêm, không bán lướt lúc này. " + goc(v)))
            for v in X_:
                s = v["s"]
                for g_, p_, o_, q_, w_, *_r in v.get("done") or []:
                    if w_ == "chạm" and o_ >= add(today, -1): msgs.append((f"surf-tgt:{s}:{g_}{sf_}", f"BÁN PHẦN MUA THÊM {n_}{s}: đã tới giá", f"Đã qua giá bán {f(q_)} (mua thêm {f(p_)}): phần mua thêm coi như bán xong. " + goc(v)))
                if v["st"] != "cam": continue
                if today < v["by"]:
                    msgs.append((f"surf-got:{s}:{v['got']}{sf_}", f"MUA THÊM {n_}{s}: đã tới giá", f"Đã qua giá chờ mua {f(v['px'])} ngày {dm(v['got'])}. Nếu lệnh đã khớp: từ phiên {dm(add(v['got'], 1))} đặt chờ bán đúng số mua thêm giá {f(v['tgt'])} (+8%), chưa tới thì bán hết phần này cuối phiên {dm(v['by'])}. " + goc(v)))
                else: msgs.append((f"surf-out:{s}:{v['got']}{sf_}", f"BÁN PHẦN MUA THÊM {n_}{s} hôm nay", f"Hết hạn lướt: bán đúng số mua thêm ngày {dm(v['got'])} " + ("trước 15:00 (UPCoM không có ATC)" if v.get("sx") == "UPCOM" else "bằng ATC") + ". " + goc(v)))
except Exception as e: print("lướt lỗi", e)
try:
    H = (json.load(open("data/macro.json")).get("hh") or {}); hp = []   # hàng hóa ĐÃ GỠ 25/12/2026 (kiểm định thật: làm 2016–21 sụt sâu hơn); đang giữ thì chỉ còn báo bán
    prev = sorted(((v, k) for k, v in st.items() if k.startswith("hh-buy:")), reverse=True)
    held = prev[0][1][7:] if prev and f"hh-sell:{prev[0][1][7:]}" not in st else ""
    if hp and ",".join(hp) != held:
        msgs.append((f"hh-buy:{','.join(hp)}", "MUA hàng hóa " + ", ".join(hp) + " · " + "vốn trống", "Tín hiệu " + ", ".join(H.get("act") or []) + f": chia đều vốn trống (khi không có đợt lãi đột biến), bán khi hết tín hiệu hoặc VN-Index dưới MA10"))
        if held: st[f"hh-sell:{held}"] = today
    elif not hp and held:
        msgs.append((f"hh-sell:{held}", "BÁN hàng hóa " + held.replace(",", ", "), "Đã bỏ phần hàng hóa (kiểm định thật 25/12/2026): bán ATC hôm nay"))
except Exception as e: print("hàng hóa lỗi", e)
# Mua cổ thưởng ĐÃ GỠ 25/12/2026: cổ mới về mất trung vị 28 phiên, tính đúng thì sụt sâu. Lệnh đã báo mua trước đó vẫn được báo ngày bán
for x in d.get("bonus") or []:
    if today == x["ex"] and f"bn-buy:{x['s']}:{x['ex']}" in st:
        msgs.append((f"bn-sell:{x['s']}:{x['ex']}", f"BÁN cổ thưởng {x['s']} hôm nay", "Bán cổ cũ ATC hôm nay (GDKHQ) · cổ mới về tài khoản thì bán ngay"))
# UPCoM lệnh chờ giá đạp (như trang: drawDip): báo 1 lần khi tới ngày đặt, và ngày bán nếu đã khớp
for e in d["ev"]:
    if e.get("rk") or e.get("sx") != "UPCOM" or not (0.05 <= e["val"] < 0.5) or e.get("z") != 0 or (e.get("fl") and len(e["fl"]) > r["flags"]): continue
    p = px.get(e["s"]) or e["px"]; dy = e["d"] / p * 100
    a = add(e["ex"], -(10 if dy >= 8 else 7))
    if e.get("pub") and add(e["pub"][:10], 1) > a: a = add(e["pub"][:10], 1)
    last, sd = add(e["ex"], -5), add(e["ex"], -3)
    if a <= today <= last and dy >= r["dy"] and e["val"] >= r["val"]:   # ngưỡng 2 tỷ/phiên: không đặt lệnh mới cho mã ít thanh khoản, chỉ còn nhắc bán lệnh cũ
        msgs.append((f"dip-buy:{e['s']}:{e['ex']}", f"ĐẶT CHỜ UPCoM {e['s']}", f"Cổ tức {dy:.1f}% · mỗi phiên đặt mua ≤ −5% tham chiếu (~{f(p*0.95)}) tới {dm(last)}, không khớp thì bỏ · khớp thì bán ATC {dm(sd)} · dùng vốn rảnh"))
    if today == sd and f"dip-buy:{e['s']}:{e['ex']}" in st:   # chỉ nhắc bán mã đã báo đặt chờ
        msgs.append((f"dip-sell:{e['s']}:{e['ex']}", f"BÁN UPCoM {e['s']} hôm nay (nếu đã khớp)", f"Lệnh chờ giá đạp {e['s']} đã khớp thì bán ATC hôm nay, trước GDKHQ {dm(e['ex'])}"))
try:   # dấu hiệu đỉnh, đáy và nhóm dẫn (data/wave.json, scripts/wave.py): tính tối hôm trước, báo sáng nay; chỉ để biết, không phải lệnh
    for d_, k_, t_, b_ in rj("wave.json").get("ev") or []:
        if d_ >= add(today, -1): msgs.append((f"wave:{k_}:{d_}", t_, b_))
except Exception as e: print("đỉnh đáy lỗi", e)
try: from khuyen import thieu as KH_   # thiếu bước kiểm (scripts/khuyen.py) thì không báo canh mua
except Exception as e: print("khuyen lỗi", e); KH_ = lambda s: ["lỗi"]
NAO_ = rj("nao.json").get("t") or []   # mã Não canh/giữ (data/nao.json): báo khi giá tới vùng, dưới đây sau khi biết giá có cũ không
topic = os.environ.get("NTFY_TOPIC")
SXH = {e["s"]: e.get("sx") for e in d.get("ev") or []}
# Não duyệt trước khi gửi: giá hoặc tín hiệu cũ/thiếu thì giữ lệnh MUA (lệnh BÁN vẫn gửi); dữ liệu lành lại thì lượt sau gửi bù trong ngày
def _age(f):
    try: return (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(json.load(open(f))["at"].replace("Z", "+00:00"))).total_seconds() / 60
    except Exception: return 1e9
_nq = sum(1 for v in QQ.values() if v and (v[3] or v[0]) > 0)
gate, held = [], []
wk0 = add(today, -1); gate2 = [] if any(d_ >= wk0 for d_ in MKH) else [f"chưa biết thị trường yếu hay khoẻ phiên {dm(wk0)}"]   # % vốn cổ tức và mã 6/6 phụ thuộc: chờ lượt sau tính xong mới báo mua
WKB = ("buy", "pre-buy", "six-buy")
if not QQ or _nq < 0.8 * len(QQ): gate.append(f"bảng giá chỉ có {_nq}/{len(QQ)} mã có giá")
if (920 <= hm <= 1130 or 1310 <= hm <= 1430) and _age("data/quotes.json") > 30: gate.append(f"giá cũ {_age('data/quotes.json'):.0f} phút")   # quotes.py không ghi lại khi giá không đổi (nghỉ trưa): chỉ xét trong giờ khớp lệnh liên tục
if _age("data/signals.json") > 26 * 60: gate.append("Tín hiệu chưa chạy lại từ hôm qua")
if not gate and 915 <= hm:   # chỉ báo để anh tự quyết, không phải lệnh máy, không tính vào sổ máy
    k_ = lambda v: f"{v:g}".replace(".", ",")
    for x_ in NAO_:
        q_ = QQ.get(x_["s"]) or []; p_ = (q_[3] or 0) / 1000 if len(q_) > 4 and q_[4] > 0 else 0   # chưa khớp lệnh hôm nay thì chưa báo
        if not p_ or x_.get("dc"): continue   # dc: giá vừa điều chỉnh, vùng mua cũ không còn đúng
        if x_["st"] == "canh" and x_.get("ok") and x_["d"] < today <= x_["han"] and not (x_.get("ex") and today >= x_["ex"]) and x_["sl"] < p_ <= x_["hi"] and not KH_(x_["s"]):
            msgs.append((f"nao-vung:{x_['s']}:{x_['d']}", f"CANH MUA {x_['s']}: giá đã về vùng", f"Giá {k_(p_)} · vùng {k_(x_['lo'])}–{k_(x_['hi'])} · tối đa {x_.get('w', 5)}% vốn · chốt {k_(x_['tp'])} · cắt {k_(x_['sl'])} · {x_['ly']}. Nhận định riêng, không phải lệnh máy"))
        elif x_["st"] == "canh" and today <= x_["han"] and not (x_.get("ex") and today >= x_["ex"]) and not KH_(x_["s"]) and x_["sl"] < p_ <= x_["hi"] * 1.03 and not x_.get("ok"):   # báo sớm, trước khi giá tới (chủ trang dặn 02/01/2027); mỗi mã một lần, chưa phải canh mua
            msgs.append((f"nao-gan:{x_['s']}:{x_['d']}", f"{x_['s']} sắp tới giá" if p_ > x_["hi"] else f"{x_['s']} đã tới giá, còn chờ điều kiện", f"Giá {k_(p_)} · chỉ mua dưới {k_(x_['hi'])} · và phải có: {x_.get('dk') or x_.get('cho') or ''}. Chưa mua"))
        elif x_["st"] == "giữ" and sess(x_["b"], today) >= 3 and (p_ >= x_["tp"] or p_ <= x_["sl"]):
            t_ = "CHỐT" if p_ >= x_["tp"] else "CẮT"
            msgs.append((f"nao-ban:{x_['s']}:{x_['b']}", f"{t_} {x_['s']}", f"Giá {k_(p_)} chạm mức {'chốt ' + k_(x_['tp']) if t_ == 'CHỐT' else 'cắt ' + k_(x_['sl'])} · mua {k_(x_['p'])}. Nếu anh có mua theo thì bán"))
if gate or gate2:
    for key, title, body in msgs:
        if key not in st and key.split(":")[0] in (BUYK if gate else WKB): held.append(title)
    gate += gate2
    if held: msgs.append((f"gate:{today}", "Não giữ lệnh MUA", "Dữ liệu lỗi: " + "; ".join(gate) + ". Đang giữ: " + "; ".join(held[:5]) + ". Sửa xong lượt sau gửi bù."))
try: json.dump({"d": today, "why": gate, "held": held}, open("data/gate.json", "w"), ensure_ascii=False)
except Exception: pass
PRE = lambda key: "Cổ tức · " if key.split(":")[0] in ("buy", "pre-buy", "dip-buy", "sell", "pre-sell", "dip-sell", "sellup", "nofill", "cancel", "resize") else ""
def save_():   # lưu ngay sau từng tin: bị cắt giữa chừng không mất dấu tin đã gửi
    json.dump(st, open(st_f, "w"), ensure_ascii=False, indent=0); json.dump(SW, open("data/sent.json", "w"), ensure_ascii=False, indent=0); json.dump(AV, open("data/surfv.json", "w"), ensure_ascii=False, indent=0)
HOLDK = BUYK if gate and gate != gate2 else WKB if gate2 else ()
# Lệnh chờ mua thêm báo từ sáng mà nay có lệnh mới cần đúng số tiền đó: lệnh mới được ưu tiên, báo huỷ lệnh chờ trước (sửa lỗi 28/12/2026: hai bên cùng khớp thì vượt vốn)
CHO, HUY = {k: a_ for k, a_ in AV.items() if k.endswith(":" + today) and a_[0] and not a_[1]}, {}
if CHO and not HOLDK and ROOM + 0.001 < sum(a_[0] for a_ in CHO.values()):
    for k in CHO:
        s_ = k.split(":")[1]; HUY[f"surf-huy:{s_}:{today}"] = k
    msgs[:0] = [(k8, f"HUỶ đặt mua thêm {k8.split(':')[1]}", "Tiền để dành cho lệnh mua mới. Lệnh chờ mua thêm nào chưa khớp thì huỷ. Đã khớp rồi thì giữ, và mua lệnh mới ít đi đúng phần tiền đã khớp") for k8 in HUY]
for key, title, body in msgs:
    if key in st: continue
    if key.split(":")[0] in HOLDK: continue   # Não giữ lại lệnh mua
    if not key.startswith("halt:") and key.count(":") >= 2 and hl({"s": key.split(":")[1], "sx": SXH.get(key.split(":")[1])}, today): continue   # mã ngừng giao dịch hôm nay: không báo mua/bán
    print(title, "|", body)
    if not topic:
        if ghnote.send(PRE(key) + title, body): st[key] = today; SW.update({k_: [round(w_, 4), today] for k_, w_ in ORD.get(key) or []}); AV.update(ORDV.get(key) or {}); AV.pop(HUY.get(key), None); save_()
        continue
    try:
        payload = {"topic": topic, "title": PRE(key) + title, "message": body, "priority": 4,
                   "tags": ["moneybag" if title.startswith("MUA") else "bell"], "click": "https://phuongdinh16112-droid.github.io/bang-gia-nganh-ngach/#sig"}
        urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/", data=json.dumps(payload).encode(), method="POST", headers={"Content-Type": "application/json"}), timeout=20)
        st[key] = today; SW.update({k_: [round(w_, 4), today] for k_, w_ in ORD.get(key) or []}); AV.update(ORDV.get(key) or {}); AV.pop(HUY.get(key), None); save_()
    except Exception as e: print("ntfy lỗi", e)
save_()
keep = add(today, -60); nb = {(b_[0], b_[1]): b_ for b_ in BK["buys"] if (b_[0], b_[1]) not in CANCEL + WKC or f"cancel:{b_[0]}:{b_[1]}" not in st}   # tin huỷ chưa gửi được thì lượt sau gửi lại
for x in C:
    if x.get("got") == today and not x.get("bk") and not any(f"{k_}:{x['s']}:{today}" in st for k_ in ("buy", "pre-buy")): continue   # chưa gửi được tin mua thì chưa ghi sổ
    o_ = nb.get((x["s"], x.get("got")))
    if x.get("got") and x["got"] >= max(keep, "2026-12-25"): nb[(x["s"], x["got"])] = [x["s"], x["got"], x["sd"], x.get("ex"), 1 if x.get("pre") else 0, round(x.get("p") or 0), x.get("pct")] + ([x["b"], add(x["b"], -5)] if x.get("b") else [None, None]) + [(o_[9] if len(o_) > 9 else 900) if o_ else hm]   # [7] hạn mua, [8] từ ngày này chờ giá tham chiếu, [9] giờ báo
json.dump({"upto": today, "buys": sorted((b_ for b_ in nb.values() if b_[2] >= keep), key=lambda b_: b_[1])}, open(bk_f, "w"), ensure_ascii=False, indent=0)
print("đã xét", len(C), "mã, đang giữ", list(pos))
