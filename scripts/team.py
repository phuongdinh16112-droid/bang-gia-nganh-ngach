# Não: sau mỗi lượt chạy, chấm từng nhân viên theo trách nhiệm của họ (giờ chạy cuối, tự kiểm kết quả) -> data/team.json
# Bảng điểm: mỗi ngày giao dịch ghi bạn nào đạt / trễ / lỗi, giữ 20 ngày. Sự cố báo điện thoại đúng tên người phụ trách; 2 giờ chưa sửa thì nhắc lần 2.
# Trang (tab Bộ máy) so giờ chạy cuối với lịch từng bạn để báo đúng giờ / trễ / lỗi.
# Có bạn trễ hoặc lỗi -> báo về điện thoại qua ntfy (mỗi sự cố 1 lần), chạy lại bình thường -> báo đã ổn.
import json, os, sys, re, html, urllib.request, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ghnote   # chưa có khóa ntfy thì báo qua app GitHub

OUT = sys.argv[1] if len(sys.argv) > 1 else "data/team.json"
NOW = dt.datetime.now(dt.timezone.utc)
VN = NOW + dt.timedelta(hours=7); TODAY = VN.date().isoformat(); MIN = VN.hour * 60 + VN.minute
HOL = {'2026-01-01', '2026-02-16', '2026-02-17', '2026-02-18', '2026-02-19', '2026-02-20', '2026-04-27', '2026-04-30', '2026-05-01', '2026-09-01', '2026-09-02', '2026-11-24',
       '2027-01-01', '2027-02-04', '2027-02-05', '2027-02-08', '2027-02-09', '2027-02-10', '2027-04-16', '2027-04-30', '2027-05-03', '2027-07-27', '2027-09-02', '2027-09-03', '2027-11-24'}   # như alert.py
is_s = lambda d: d.weekday() < 5 and d.isoformat() not in HOL


def load(f):
    try: return json.load(open("data/" + f))
    except Exception: return None


def stamp(d, k="at"):   # giờ chạy cuối, chuẩn ISO UTC
    v = (d or {}).get(k)
    if not v: return None
    return v + "T01:30:00Z" if len(v) == 10 else v   # chỉ có ngày -> coi như lượt 8:30 sáng


S, bad = {}, []
def put(k, d, n, ok=True, why="", key="at"):
    S[k] = {"at": stamp(d, key), "n": n}
    if not ok: S[k]["err"] = why; bad.append(why)


q = load("quotes.json"); qq = (q or {}).get("q") or {}
nq = sum(1 for v in qq.values() if v and (v[3] or v[0]) > 0)
put("gia", q, f"{nq} mã", nq >= 0.8 * max(len(qq), 1) and nq > 0, f"Bảng giá chỉ có {nq}/{len(qq)} mã có giá")

b = load("base.json"); nb = len((b or {}).get("base") or {})
_t0 = load("team.json") or {}; NMAX = _t0.get("nmax") or {}
put("nen", b, f"{nb} mã", nb > 0 and nb >= 0.5 * (NMAX.get("nen") or 0), f"Dữ liệu nền tụt còn {nb} mã (thường {NMAX.get('nen')})" if nb else "Dữ liệu nền trống", "asof")
if nb: NMAX["nen"] = max(nb, int((NMAX.get("nen") or 0) * 0.98))   # mức thường gặp, giảm dần nếu danh sách thu hẹp thật

n = load("news.json"); it = (n or {}).get("items") or []
d24 = (NOW - dt.timedelta(hours=24)).timestamp()
def ts(p):
    try: return dt.datetime.fromisoformat(p).timestamp()
    except Exception: return 0
n24 = sum(1 for x in it if ts(x.get("p", "")) >= d24)
put("tin", n, f"{n24} tin 24 giờ · {len((n or {}).get('tags') or {})} mã có tin đáng chú ý", bool(it), "Không lấy được tin")

e = load("early.json"); ne = len((e or {}).get("items") or [])
put("doc", e, f"{ne} mã có cổ tức trong tài liệu", e is not None, "Đọc tài liệu lỗi")

so = load("scout.json"); si = (so or {}).get("items") or []
left = (so or {}).get("left") or 0; cu_ = (so or {}).get("cu") or 0
put("san", so, f"{(so or {}).get('scan', 0)} mã · {(so or {}).get('docs', 0)} văn bản ĐHCĐ/HĐQT 10 ngày" + (f" · còn {left} chưa đọc" if left else "") + f" · {len({x['s'] for x in si})} mã có cổ tức/thưởng lớn bất thường",
    so is not None and left <= 90 and not cu_ and so.get("m", 6) >= 6, "Săn tin lỗi" if so is None else f"Săn tin chỉ {so.get('m')}/6 máy chạy được" if so.get("m", 6) < 6 else f"Săn tin tồn {left} văn bản chưa đọc" if left > 90 else f"Săn tin còn {cu_} văn bản chưa đọc lại")
sot = (so or {}).get("sot") or []   # Não kiểm nội dung, không chỉ giờ chạy: tài liệu đọc ra 0 đồng mà đáng lẽ có cổ tức
if sot and S["san"]: S["san"]["n"] += f" · {len(sot)} tài liệu cần đọc tay: {', '.join(dict.fromkeys(x['s'] for x in sot))[:60]}"
an = load("analyst.json"); ai = (an or {}).get("items") or []
_dm = [x["s"] for x in ai if x.get("v") in ("Đáng mua", "Đạt, chờ VNI khoẻ")]
put("pt", an, f"mổ xẻ {(an or {}).get('nrv', 0)} báo cáo · {len(_dm)} mã đạt 6/6" + (f": {', '.join(_dm)[:40]}" if _dm else ""),
    an is not None, "Mổ xẻ báo cáo lỗi")
tc = load("tin_cat.json"); ncd = len((an or {}).get("cd") or [])
put("cd", tc, f"{ncd} giao dịch tổ chức/nội bộ 10 ngày · {sum(len(v) for v in ((tc or {}).get('c') or {}).values())} tin xúc tác 30 ngày", bool(tc and tc.get("c")), "Không gom được tin cổ đông lớn")
_dep = [k for k in ("tin", "doc", "san", "pt", "cd") if S.get(k, {}).get("err")]
S["tp"] = {"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "n": "Phòng 5 bạn " + ("chưa thấy lỗi" if not _dep else "có lỗi: " + ", ".join(_dep))}
sc = load("screen.json"); fl = (sc or {}).get("flags") or {}
put("loc", sc, f"{len(fl)} mã đã soát, {sum(1 for v in fl.values() if v)} mã có cờ", bool(fl), "Lọc cờ trống")

r = load("research.json"); bt = load("backtest.json")
put("ng", r, f"{(r or {}).get('n', 0):,} đợt cổ tức từ {str((r or {}).get('from', ''))[:4]}".replace(",", "."), bool(r and bt), "Backtest lỗi")

g = load("signals.json"); ev = (g or {}).get("ev") or []
bk = (load("book.json") or {}).get("buys") or []; lvt = (load("live.json") or {}).get("t") or {}   # chỉ tính "đang giữ" khi giá đã chạm mức đặt (live.py đối chiếu)
stt = lambda b_: ((lvt.get(f"{b_[0]}:{b_[1]}") or [None] * 9) + [None] * 9)[8]
held = sorted({b_[0] for b_ in bk if b_[1] <= TODAY <= b_[2] and stt(b_) == "khớp"}); wait = sorted({b_[0] for b_ in bk if b_[1] <= TODAY <= b_[2] and stt(b_) in (None, "chờ")})
put("sig", g, f"{len(ev)} mã sắp GDKHQ đang theo dõi" + (f" · đang giữ {', '.join(held)}" if held else "") + (f" · chờ khớp {', '.join(wait)}" if wait else ""), g is not None, "Tín hiệu lỗi")

try:   # bộ tự kiểm (scripts/check.py): vốn không quá 100%, ngày mua/bán là phiên giao dịch, dữ liệu phiên trước đã tính đủ
    import check; ck = check.run(VN)
except Exception as e_: ck = ["tự kiểm không chạy được: " + repr(e_)[:80]]
if ck and g is not None: S["sig"]["err"] = "Tự kiểm thấy sai: " + "; ".join(ck[:4]); bad.append(S["sig"]["err"])
m = load("macro.json"); br = (m or {}).get("brent") or {}
put("vm", m, f"Brent {br.get('px', '—')} USD · VN-Index {'trên' if (m or {}).get('vni', {}).get('up') else 'dưới'} MA50" if isinstance(br, dict) else "", m is not None, "Vĩ mô lỗi", "at" if (m or {}).get("at") else "asof")

st = load("alert_state.json") or {}
key = bool(os.environ.get("NTFY_TOPIC"))
S["bao"] = {"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "n": f"{sum(1 for v in st.values() if v == TODAY)} lệnh đã báo hôm nay" + (" · đang báo qua app GitHub" if not key and ghnote.on() else ""), "key": key, "gh": not key and ghnote.on()}
if not key and not ghnote.on(): S["bao"]["err"] = "Chưa có khóa NTFY_TOPIC trong GitHub Secrets"; bad.append(S["bao"]["err"])

# ---- Giám sát: mã có lệnh còn giao dịch được không; tin thị trường (ngừng giao dịch, chuyển sàn, nghỉ lễ) ----
UA = {"User-Agent": "Mozilla/5.0"}; gw = []; gev = []
HJ = load("halt.json") or {}; HJ.setdefault("d", {}); HJ.setdefault("w", {})
if is_s(VN.date()) and 570 <= MIN <= 870:   # 9:30–14:30: sàn có ≥ 5 mã theo dõi mà không mã nào khớp lệnh, trong khi sàn khác có khớp -> sàn đó ngừng giao dịch hôm nay
    try:
        sy = sorted(set((b or {}).get("base") or {}) | {e_["s"] for e_ in (g or {}).get("ev") or []} | {b_[0] for b_ in bk} | {v_[0] for v_ in lvt.values() if len(v_) > 7 and v_[7] is None})
        Q = []
        for i in range(0, len(sy), 60):
            Q += json.load(urllib.request.urlopen(urllib.request.Request("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(sy[i:i + 60]), headers=UA), timeout=20))
        by = {}
        for q_ in Q: by.setdefault({"10": "HOSE", "02": "HNX", "03": "UPCOM"}.get(q_.get("mc"), "?"), []).append(q_)
        live = {k_ for k_, v_ in by.items() if any((x_.get("lot") or 0) > 0 for x_ in v_)}
        if not live and len(Q) >= 30 and MIN >= 600: gw.append("Cả ba sàn không khớp lệnh nào: kiểm tra có phải ngày nghỉ hoặc nguồn giá lỗi, chưa đặt lệnh theo máy")
        for k_, v_ in by.items():
            if live and k_ != "?" and len(v_) >= 5 and k_ not in live:
                gw.append(f"Sàn {k_} không khớp lệnh nào hôm nay (ngừng giao dịch): lệnh mã sàn {k_} dời sang phiên sau")
                if k_ not in (HJ["d"].get(TODAY) or []):
                    HJ["d"][TODAY] = sorted(set(HJ["d"].get(TODAY) or []) | {k_} | {x_["sym"] for x_ in v_}); HJ["w"].setdefault(TODAY, f"Sàn {k_} ngừng giao dịch hôm nay")
                    json.dump(HJ, open(os.path.join(os.path.dirname(OUT) or ".", "halt.json"), "w"), ensure_ascii=False)
    except Exception as e_: print("giám sát: không kiểm được giao dịch", e_)
act = {b_[0] for b_ in bk} | {v_[0] for v_ in lvt.values() if len(v_) > 7 and v_[7] is None and v_[8] in ("chờ", "khớp")} | {e_["s"] for e_ in (g or {}).get("ev") or []}   # mã đang có lệnh
KW = r"ngừng giao dịch|tạm ngừng|chuyển sàn|chuyển niêm yết|nghỉ giao dịch|lịch nghỉ|hủy niêm yết|đình chỉ|hệ thống giao dịch|kiểm soát đặc biệt"
try:   # nguồn gốc: "Tin từ HOSE" trên trang Sở GDCK TP.HCM, 3 ngày gần nhất
    q_ = f"https://api.hsx.vn/n/api/v1/1/news/newstype/-1/1?pageIndex=1&pageSize=100&startDate={(VN - dt.timedelta(days=3)):%Y-%m-%d}&endDate={VN:%Y-%m-%d}"
    for x_ in (json.load(urllib.request.urlopen(urllib.request.Request(q_, headers=UA), timeout=40)).get("data") or {}).get("list") or []:
        t_ = " ".join(html.unescape(x_.get("title") or "").split())
        if (re.search(KW, t_, re.I) or ("ký quỹ" in t_ and set(re.findall(r"\b[A-Z0-9]{3}\b", t_)) & act)) and t_ not in gev: gev.append(t_)
except Exception as e_: print("giám sát: không đọc được tin từ HOSE", e_)
# tin của chính mã đang có lệnh (công bố thông tin từ Sở): ngừng giao dịch, đình chỉ, hủy niêm yết
gev += [f"{x['s']}: {x['t']}" for x in it if x.get("s") in act and ts(x.get("p", "")) >= d24 - 2 * 86400 and re.search(r"ngừng giao dịch|đình chỉ|hủy niêm yết|hạn chế giao dịch", x.get("t") or "", re.I)][:5]
gev = [w_ for w_ in gw if w_ not in gev] + gev   # sàn ngừng giao dịch là tin thị trường (Giám sát làm đúng việc), không phải lỗi của Giám sát
S["gs"] = {"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "n": (f"{len(gev)} tin thị trường cần xem" if gev else "Không có tin ngừng giao dịch, chuyển sàn") + (f" · ngày ngừng giao dịch đã ghi: {', '.join(d_[8:10] + '/' + d_[5:7] for d_ in sorted(HJ['d']) if d_ >= TODAY)}" if any(d_ >= TODAY for d_ in HJ["d"]) else ""), "ev": gev[:6]}

# ---- Soát giờ: cùng luật với trang (teamSt trong page.html) ----
OWN = {"gs": "Soi lệnh", "gia": "Nhanh tay", "nen": "Cẩn thận", "tin": "Hóng chuyện", "doc": "Ham đọc", "san": "Soi chữ", "loc": "Đa nghi", "ng": "Kỹ tính", "sig": "Canh lệnh", "vm": "Nhìn xa", "bao": "Nhắc việc", "pt": "Suy luận", "cd": "Soi két"}
NAME = {"gs": "Giám sát", "gia": "Báo giá", "nen": "Dữ liệu", "tin": "Tin tức", "doc": "Đọc tài liệu", "san": "Săn tin", "loc": "Lọc cờ", "ng": "Nghiên cứu", "sig": "Tín hiệu", "vm": "Vĩ mô", "pt": "Mổ xẻ mã", "cd": "Cổ đông lớn"}
KIND = {"gs": "ses", "gia": "ses", "nen": "day", "tin": "news", "doc": "day", "san": "day", "loc": "day", "ng": "day", "sig": "news", "vm": "news", "pt": "day", "cd": "day"}
ago = lambda m: f"{m:.0f} phút" if m < 60 else f"{m / 60:.0f} giờ"
def late(kind, at):
    if not at: return "chưa chạy lần nào"
    t = dt.datetime.fromisoformat(at.replace("Z", "+00:00")); ss = is_s(VN.date())
    since = lambda a: (NOW - max(t, dt.datetime.fromisoformat(TODAY + "T00:00:00+07:00") + dt.timedelta(minutes=a))).total_seconds() / 60
    if kind == "ses":   # trong phiên 9:00–11:30, 13:00–14:50: quá 30 phút không có giá mới
        for a, b in ((540, 690), (780, 890)):
            if ss and a <= MIN <= b and since(a) > 30: return "trễ " + ago(since(a))
        return None
    if kind == "news":  # 8:30–22:15 ngày giao dịch: quá 90 phút không chạy
        return "trễ " + ago(since(510)) if ss and 510 <= MIN <= 1335 and since(510) > 90 else None
    need = VN.date() if ss and MIN >= 630 else VN.date() - dt.timedelta(days=1)   # chạy mỗi sáng: từ 10:30 phải có bản hôm nay
    while not is_s(need): need -= dt.timedelta(days=1)
    return f"chưa có bản {need:%d/%m}" if (t + dt.timedelta(hours=7)).date() < need else None
cur = {}
for k in KIND:
    w = S[k].get("err") or late(KIND[k], S[k]["at"])   # chạy ngay sau các bước của lượt này: còn cũ nghĩa là bước đó hỏng, không phải GitHub trễ
    if w: cur[k] = w
    if w and not S[k].get("err"): S[k]["w"] = w
prev = _t0.get("open") or {}   # sự cố đã báo về điện thoại: bạn -> lúc báo
topic = os.environ.get("NTFY_TOPIC")
def ntfy(title, body, pri, tag):
    if not topic: return ghnote.send(title, body)
    try:
        urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/", data=json.dumps({"topic": topic, "title": title, "message": body, "priority": pri, "tags": [tag],
            "click": "https://phuongdinh16112-droid.github.io/bang-gia-nganh-ngach/#team"}).encode(), method="POST", headers={"Content-Type": "application/json"}), timeout=20)
        return True
    except Exception as e: print("ntfy lỗi", e); return False
hi = _t0.get("hi")
seen = _t0.get("ev") or []; nev = [t_ for t_ in gev if t_ not in seen]   # tin thị trường mới: báo 1 lần
if nev and ntfy("Não: tin thị trường cần xem", "\n".join(nev[:5]), 4, "rotating_light"): seen = (nev + seen)[:50]   # lần đầu có khóa: gửi tin chào để anh biết điện thoại đã kết nối
if (topic or ghnote.on()) and not hi and ntfy("Não: đã kết nối điện thoại", "Từ giờ lệnh mua/bán và báo lỗi của cả phòng sẽ về máy này.", 3, "white_check_mark"): hi = TODAY
st_ = _t0.get("sot") or []; ns = [x for x in sot if x["u"] not in st_]   # tài liệu sót: báo mỗi văn bản 1 lần
if ns and ntfy(f"Não: {len(ns)} tài liệu cần đọc tay", "\n".join(f"{x['s']} {x['d'][8:]}/{x['d'][5:7]}: {x['w']}" for x in ns[:8]), 4, "mag"): st_ = ([x["u"] for x in ns] + st_)[:200]
new = {k: v for k, v in cur.items() if k not in prev}
fix = [k for k in prev if k not in cur]
opened = {k: v for k, v in prev.items() if k in cur}
if new and ntfy(f"Não: {len(new)} bạn có vấn đề", "\n".join(f"{NAME[k]} ({OWN[k]}): {v}" for k, v in new.items()), 4, "warning"):
    opened.update({k: NOW.strftime("%Y-%m-%dT%H:%M") for k in new})
esc = {k: v for k, v in (_t0.get("esc") or {}).items() if k in cur}
def _since(v):
    try: return (NOW.replace(tzinfo=None) - dt.datetime.fromisoformat(v)).total_seconds() / 3600
    except Exception: return 0
old2 = {k: cur[k] for k, v in opened.items() if k in cur and k not in esc and len(v) > 10 and _since(v) >= 2}   # 2 giờ chưa sửa: nhắc lần 2
if old2 and ntfy("Não nhắc lần 2: chưa sửa sau 2 giờ", "\n".join(f"{NAME[k]} ({OWN[k]}): {v}" for k, v in old2.items()), 4, "warning"):
    esc.update({k: TODAY for k in old2})
if fix and not ntfy("Não: đã chạy lại", "\n".join(f"{NAME[k]} chạy lại bình thường" for k in fix), 3, "white_check_mark"):
    opened.update({k: prev[k] for k in fix})   # chưa báo được thì lần sau báo lại
# ---- Bảng điểm: mỗi ngày giao dịch, mỗi bạn lấy mức tệ nhất trong ngày (o đạt, l trễ, b lỗi); giữ 20 ngày ----
H = _t0.get("hist") or {}
if is_s(VN.date()):
    dd = H.get(TODAY) or {}
    for k in list(KIND) + ["bao"]:
        z = "b" if S.get(k, {}).get("err") else "l" if k in cur else "o"
        if "olb".index(z) > "olb".index(dd.get(k, "o")) or k not in dd: dd[k] = z
    H[TODAY] = dd
H = {d_: H[d_] for d_ in sorted(H)[-20:]}
score = {k: [sum(1 for v in H.values() if v.get(k) == "o"), sum(1 for v in H.values() if k in v)] for k in list(KIND) + ["bao"]}
gt = load("gate.json") or {}
json.dump({"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "s": S, "bad": bad + [f"{NAME[k]}: {v}" for k, v in cur.items() if k in NAME and not S[k].get("err")], "open": opened, "esc": esc, "hi": hi, "ev": seen, "sot": st_,
           "hist": H, "score": score, "nmax": NMAX, "gate": gt if gt.get("d") == TODAY and gt.get("why") else None},
          open(OUT, "w"), ensure_ascii=False, indent=0)
print("não:", "; ".join(f"{NAME[k]}: {v}" for k, v in cur.items()) or "chưa thấy lỗi", "| chưa có khóa ntfy" if not topic else "")
