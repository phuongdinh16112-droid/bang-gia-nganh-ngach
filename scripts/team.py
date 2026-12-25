# Trưởng phòng: sau mỗi lượt chạy, soát lại các bước tự động (giờ chạy cuối, kết quả) -> data/team.json
# Trang (tab Bộ máy) so giờ chạy cuối với lịch từng bạn để báo đúng giờ / trễ / lỗi.
# Có bạn trễ hoặc lỗi -> báo về điện thoại qua ntfy (mỗi sự cố 1 lần), chạy lại bình thường -> báo đã ổn.
import json, os, sys, re, html, urllib.request, datetime as dt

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
put("nen", b, f"{nb} mã", nb > 0, "Dữ liệu nền trống", "asof")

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
put("san", so, f"{(so or {}).get('scan', 0)} mã · {(so or {}).get('docs', 0)} văn bản ĐHCĐ/HĐQT 10 ngày · {len({x['s'] for x in si})} mã có cổ tức/thưởng lớn bất thường", so is not None, "Săn tin lỗi")
sc = load("screen.json"); fl = (sc or {}).get("flags") or {}
put("loc", sc, f"{len(fl)} mã đã soát, {sum(1 for v in fl.values() if v)} mã có cờ", bool(fl), "Lọc cờ trống")

r = load("research.json"); bt = load("backtest.json")
put("ng", r, f"{(r or {}).get('n', 0):,} đợt cổ tức từ {str((r or {}).get('from', ''))[:4]}".replace(",", "."), bool(r and bt), "Backtest lỗi")

g = load("signals.json"); ev = (g or {}).get("ev") or []
bk = (load("book.json") or {}).get("buys") or []; held = sorted({b_[0] for b_ in bk if b_[1] <= TODAY <= b_[2]})
put("sig", g, f"{len(ev)} mã sắp GDKHQ đang theo dõi" + (f" · sổ lệnh đang giữ {', '.join(held)}" if held else ""), g is not None, "Tín hiệu lỗi")

m = load("macro.json"); br = (m or {}).get("brent") or {}
put("vm", m, f"Brent {br.get('px', '—')} USD · VN-Index {'trên' if (m or {}).get('vni', {}).get('up') else 'dưới'} MA50" if isinstance(br, dict) else "", m is not None, "Vĩ mô lỗi", "at" if (m or {}).get("at") else "asof")

st = load("alert_state.json") or {}
key = bool(os.environ.get("NTFY_TOPIC"))
S["bao"] = {"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "n": f"{sum(1 for v in st.values() if v == TODAY)} lệnh đã báo hôm nay", "key": key}
if not key: S["bao"]["err"] = "Chưa có khóa NTFY_TOPIC trong GitHub Secrets"; bad.append(S["bao"]["err"])

# ---- Giám sát: mã có lệnh còn giao dịch được không; tin thị trường (ngừng giao dịch, chuyển sàn, nghỉ lễ) ----
UA = {"User-Agent": "Mozilla/5.0"}; gw = []; gev = []
HJ = load("halt.json") or {}; HJ.setdefault("d", {}); HJ.setdefault("w", {})
if is_s(VN.date()) and 570 <= MIN <= 870:   # 9:30–14:30: sàn có ≥ 5 mã theo dõi mà không mã nào khớp lệnh, trong khi sàn khác có khớp -> sàn đó ngừng giao dịch hôm nay
    try:
        sy = sorted(set((b or {}).get("base") or {}) | {e_["s"] for e_ in (g or {}).get("ev") or []} | {b_[0] for b_ in bk})
        Q = []
        for i in range(0, len(sy), 60):
            Q += json.load(urllib.request.urlopen(urllib.request.Request("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(sy[i:i + 60]), headers=UA), timeout=20))
        by = {}
        for q_ in Q: by.setdefault({"10": "HOSE", "02": "HNX", "03": "UPCOM"}.get(q_.get("mc"), "?"), []).append(q_)
        live = {k_ for k_, v_ in by.items() if any((x_.get("lot") or 0) > 0 for x_ in v_)}
        for k_, v_ in by.items():
            if live and k_ != "?" and len(v_) >= 5 and k_ not in live:
                gw.append(f"Sàn {k_} không khớp lệnh nào hôm nay (ngừng giao dịch): lệnh mã sàn {k_} dời sang phiên sau")
                if k_ not in (HJ["d"].get(TODAY) or []):
                    HJ["d"][TODAY] = sorted(set(HJ["d"].get(TODAY) or []) | {k_} | {x_["sym"] for x_ in v_}); HJ["w"].setdefault(TODAY, f"Sàn {k_} ngừng giao dịch hôm nay")
                    json.dump(HJ, open(os.path.join(os.path.dirname(OUT) or ".", "halt.json"), "w"), ensure_ascii=False)
    except Exception as e_: print("giám sát: không kiểm được giao dịch", e_)
act = {b_[0] for b_ in bk} | {e_["s"] for e_ in (g or {}).get("ev") or []}   # mã đang có lệnh
KW = r"ngừng giao dịch|tạm ngừng|chuyển sàn|chuyển niêm yết|nghỉ giao dịch|lịch nghỉ|hủy niêm yết|đình chỉ|hệ thống giao dịch|kiểm soát đặc biệt"
try:   # nguồn gốc: "Tin từ HOSE" trên trang Sở GDCK TP.HCM, 3 ngày gần nhất
    q_ = f"https://api.hsx.vn/n/api/v1/1/news/newstype/-1/1?pageIndex=1&pageSize=100&startDate={(VN - dt.timedelta(days=3)):%Y-%m-%d}&endDate={VN:%Y-%m-%d}"
    for x_ in (json.load(urllib.request.urlopen(urllib.request.Request(q_, headers=UA), timeout=40)).get("data") or {}).get("list") or []:
        t_ = " ".join(html.unescape(x_.get("title") or "").split())
        if (re.search(KW, t_, re.I) or ("ký quỹ" in t_ and set(re.findall(r"\b[A-Z0-9]{3}\b", t_)) & act)) and t_ not in gev: gev.append(t_)
except Exception as e_: print("giám sát: không đọc được tin từ HOSE", e_)
# tin của chính mã đang có lệnh (công bố thông tin từ Sở): ngừng giao dịch, đình chỉ, hủy niêm yết
gev += [f"{x['s']}: {x['t']}" for x in it if x.get("s") in act and ts(x.get("p", "")) >= d24 - 2 * 86400 and re.search(r"ngừng giao dịch|đình chỉ|hủy niêm yết|hạn chế giao dịch", x.get("t") or "", re.I)][:5]
S["gs"] = {"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "n": (f"{len(gev)} tin thị trường cần xem" if gev else "Không có tin ngừng giao dịch, chuyển sàn") + (f" · ngày ngừng giao dịch đã ghi: {', '.join(d_[8:10] + '/' + d_[5:7] for d_ in sorted(HJ['d']) if d_ >= TODAY)}" if any(d_ >= TODAY for d_ in HJ["d"]) else ""), "ev": gev[:6]}
if gw: S["gs"]["err"] = "; ".join(gw); bad.append(S["gs"]["err"])

# ---- Soát giờ: cùng luật với trang (teamSt trong page.html) ----
NAME = {"gs": "Giám sát", "gia": "Báo giá", "nen": "Dữ liệu", "tin": "Tin tức", "doc": "Đọc tài liệu", "san": "Săn tin", "loc": "Lọc cờ", "ng": "Nghiên cứu", "sig": "Tín hiệu", "vm": "Vĩ mô"}
KIND = {"gs": "ses", "gia": "ses", "nen": "day", "tin": "news", "doc": "day", "san": "day", "loc": "day", "ng": "day", "sig": "news", "vm": "news"}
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
_t0 = load("team.json") or {}; prev = _t0.get("open") or {}   # sự cố đã báo về điện thoại
topic = os.environ.get("NTFY_TOPIC")
def ntfy(title, body, pri, tag):
    if not topic: return False
    try:
        urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/", data=json.dumps({"topic": topic, "title": title, "message": body, "priority": pri, "tags": [tag],
            "click": "https://phuongdinh16112-droid.github.io/bang-gia-nganh-ngach/#team"}).encode(), method="POST", headers={"Content-Type": "application/json"}), timeout=20)
        return True
    except Exception as e: print("ntfy lỗi", e); return False
hi = _t0.get("hi")
seen = _t0.get("ev") or []; nev = [t_ for t_ in gev if t_ not in seen]   # tin thị trường mới: báo 1 lần
if nev and ntfy("Trưởng phòng: tin thị trường cần xem", "\n".join(nev[:5]), 4, "rotating_light"): seen = (nev + seen)[:50]   # lần đầu có khóa: gửi tin chào để anh biết điện thoại đã kết nối
if topic and not hi and ntfy("Trưởng phòng: đã kết nối điện thoại", "Từ giờ lệnh mua/bán và báo lỗi của cả phòng sẽ về máy này.", 3, "white_check_mark"): hi = TODAY
new = {k: v for k, v in cur.items() if k not in prev}
fix = [k for k in prev if k not in cur]
opened = {k: v for k, v in prev.items() if k in cur}
if new and ntfy(f"Trưởng phòng: {len(new)} bạn có vấn đề", "\n".join(f"{NAME[k]}: {v}" for k, v in new.items()), 4, "warning"):
    opened.update({k: TODAY for k in new})
if fix and not ntfy("Trưởng phòng: đã ổn lại", "\n".join(f"{NAME[k]} chạy lại bình thường" for k in fix), 3, "white_check_mark"):
    opened.update({k: prev[k] for k in fix})   # chưa báo được thì lần sau báo lại
json.dump({"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "s": S, "bad": bad + [f"{NAME[k]}: {v}" for k, v in cur.items() if k in NAME and not S[k].get("err")], "open": opened, "hi": hi, "ev": seen},
          open(OUT, "w"), ensure_ascii=False, indent=0)
print("trưởng phòng:", "; ".join(f"{NAME[k]}: {v}" for k, v in cur.items()) or "ổn", "| chưa có khóa ntfy" if not topic else "")
