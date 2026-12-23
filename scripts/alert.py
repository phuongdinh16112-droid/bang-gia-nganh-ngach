# Canh bảng: báo lệnh MUA / BÁN của Phương pháp 1 (lướt cổ tức) về điện thoại qua ntfy.
# Cùng quy tắc với trang (drawTin): cổ tức tiền >= 5%, mua trong cửa sổ trước GDKHQ, tối đa 2 mã, bán ATC trước GDKHQ 3 phiên.
# Mỗi lệnh báo một lần (lưu ở data/alert_state.json). Chỉ gửi trong phiên 8:30–14:30 giờ VN.
import json, os, sys, datetime, urllib.request
VN = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)
HOL = {'2026-01-01', '2026-02-16', '2026-02-17', '2026-02-18', '2026-02-19', '2026-02-20', '2026-04-27', '2026-04-30', '2026-05-01', '2026-09-01', '2026-09-02',
       '2027-01-01', '2027-02-04', '2027-02-05', '2027-02-08', '2027-02-09', '2027-02-10', '2027-04-16', '2027-04-30', '2027-05-03', '2027-09-02', '2027-09-03'}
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
d = json.load(open("data/signals.json")); r = {"min": 5, "run": 5, **d["rule"]}
px = {}
try:
    syms = ",".join(sorted({e["s"] for e in d["ev"]}))
    for q in json.load(urllib.request.urlopen(urllib.request.Request("https://bgapidatafeed.vps.com.vn/getliststockdata/" + syms, headers={"User-Agent": "Mozilla/5.0"}), timeout=20)):
        p = q.get("lastPrice") or q.get("r")
        if p: px[q["sym"]] = p * 1000
except Exception as e: print("không lấy được giá", e)
C = []
for e in d["ev"]:
    p = px.get(e["s"]) or e["px"]; dy = e["d"] / p * 100
    if dy < r["dy"] or e["val"] < r["val"] or (e.get("fl") and len(e["fl"]) > r["flags"]): continue
    n = sess(today, e["ex"])
    if n < 1: continue
    hi, lo = (25, 7) if dy >= 8 else (20, r["min"])   # chế độ lướt T+0
    a = add(e["ex"], -hi)
    if e.get("pub") and add(e["pub"], 1) > a: a = add(e["pub"], 1)
    C.append({**e, "p": p, "dy": dy, "n": n, "a": a, "b": add(e["ex"], -lo), "sd": add(e["ex"], -3), "score": dy - (5 if e["val"] > 10 else 0) + 50 * (e.get("rg") or 0), "got": None})
pos = {}
if C:
    day = min([x["a"] for x in C] + [today])
    while day <= today:
        for s in [s for s in pos if next(x for x in C if x["s"] == s)["sd"] < day]: del pos[s]
        for x in sorted([x for x in C if x["s"] not in pos and x["a"] <= day <= x["b"] and not x["got"]], key=lambda x: -x["score"]):
            if len(pos) < 2: pos[x["s"]] = day; x["got"] = day
        day = add(day, 1)
f = lambda v: f"{v:,.0f}".replace(",", ".")
dm = lambda s: s[8:10] + "/" + s[5:7]
msgs = []
for x in C:
    if x["got"] == today:
        msgs.append((f"buy:{x['s']}:{today}", f"MUA {x['s']}", f"Đặt chờ mua −2% tham chiếu (~{f(x['p']*0.98)}), từ {dm(add(x['b'], -5))} đặt chờ giá tham chiếu, không mua ATC · cổ tức {f(x['d'])}đ ({x['dy']:.1f}%) · mua đến {dm(x['b'])} · bán ATC {dm(x['sd'])} (trước GDKHQ {dm(x['ex'])})"))
    elif x["got"] and x["got"] < today and x["sd"] == today:
        msgs.append((f"sell:{x['s']}:{today}", f"BÁN {x['s']} hôm nay", f"Đặt bán ATC hôm nay {dm(today)}, trước GDKHQ {dm(x['ex'])} (không nhận cổ tức). Giá ~{f(x['p'])}"))
st_f = "data/alert_state.json"
st = json.load(open(st_f)) if os.path.exists(st_f) else {}
st = {k: v for k, v in st.items() if v >= add(today, -30)}
topic = os.environ.get("NTFY_TOPIC")
for key, title, body in msgs:
    if key in st: continue
    print(title, "|", body)
    if not topic: continue
    try:
        payload = {"topic": topic, "title": "Cổ tức · " + title, "message": body, "priority": 4,
                   "tags": ["moneybag" if title.startswith("MUA") else "bell"], "click": "https://phuongdinh16112-droid.github.io/bang-gia-nganh-ngach/#sig"}
        urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/", data=json.dumps(payload).encode(), method="POST", headers={"Content-Type": "application/json"}), timeout=20)
        st[key] = today
    except Exception as e: print("ntfy lỗi", e)
json.dump(st, open(st_f, "w"), ensure_ascii=False, indent=0)
print("đã xét", len(C), "mã, đang giữ", list(pos))
