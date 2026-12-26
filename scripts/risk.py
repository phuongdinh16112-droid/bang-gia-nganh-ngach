# Mã có nguy cơ huỷ niêm yết: Sở đưa vào diện cảnh báo, kiểm soát, hạn chế, đình chỉ trong 1 năm gần nhất, chưa có tin ra khỏi diện.
# Thêm: lỗ 2 năm liền. Nguồn: tiêu đề công bố chính thức trên CafeF ("MÃ: ..."). Mọi kiểu lệnh (cổ tức, lãi đột biến, cuối quý) đều loại các mã này (26/12/2026).
# Kiểm định 2016–2026: loại ra gần như không đổi lãi; cờ có trước khi FLC, ROS, HBC, HNG, ITA bị huỷ.
import json, re, html, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
F = "data/risk.json"
BAD = re.compile(r"(?i)cảnh báo|(diện|bị|vào) kiểm soát|kiểm soát đặc biệt|hạn chế giao dịch|diện hạn chế|đình chỉ giao dịch|bị đình chỉ|tạm ngừng giao dịch|hủy niêm yết bắt buộc|(xem xét|khả năng|nguy cơ|bị) h[uủ][ỷyỹ] niêm yết")
SKIP = re.compile(r"(?i)trái phiếu|chứng quyền|chuyển nhượng|cổ phiếu quỹ|quyền mua|tỷ lệ sở hữu|ban kiểm soát|kiểm soát viên")
OUT = re.compile(r"(?i)ra khỏi|gỡ|hủy bỏ|chấm dứt|trở lại")
now = lambda: datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)
def titles(s, lo):
    L = []
    for p in range(1, 13):
        t = None
        for _ in range(3):
            try:
                t = urllib.request.urlopen(urllib.request.Request(f"https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx?symbol={s}&floorID=0&configID=0&PageIndex={p}&PageSize=30&Type=1", headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8", "replace"); break
            except Exception: pass
        if t is None: return None   # nguồn lỗi: không kết luận là sạch
        z = [("-".join(reversed(d.split("/"))), html.unescape(x).strip()) for d, x in re.findall(r'timeTitle">(\d\d/\d\d/\d{4})[^<]*</span>.*?title="([^"]*)"', t, re.S)]
        n = [x for x in z if x not in L]; L += n
        if not n or min(x[0] for x in z) < lo: break
    return L
def judge(s, L, lo):
    r = None
    for d, t in sorted(L, key=lambda x: (x[0], not OUT.search(x[1]))):   # cùng ngày: tin "ra khỏi" xét trước, tin còn cảnh báo xét sau
        if d >= lo and t.startswith(s + ":") and BAD.search(t) and not SKIP.search(t): r = None if OUT.search(t) else [d, t[len(s) + 1:].strip()[:140]]
    return r
def loss(s, n):   # lỗ 2 năm liền (8 quý gần nhất, mỗi 4 quý cộng lại đều lỗ)
    y, q = n.year, (n.month - 1) // 3 + 1
    for _ in range(3):
        try:
            d = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={s}&type=2&year={y}&quarter={q}&count=10", headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()); break
        except Exception: d = None
    if not isinstance(d, list): return None
    rows = [r for r in d if "lợi nhuận sau thuế" in (r.get("Name") or "").lower()]
    ni = [r for r in rows if "công ty mẹ" in r["Name"].lower()] or [r for r in rows if "không kiểm soát" not in r["Name"].lower()]
    v = sorted(((x["Year"], x["Quarter"]), x["Value"]) for x in ni[0]["Values"] if x.get("Value") is not None)[-8:] if ni else []
    a, b = sum(x[1] for x in v[:4]), sum(x[1] for x in v[4:])
    return ["{}Q{}".format(*v[-1][0]), f"Lỗ 2 năm liền ({a / 1e9:.0f} và {b / 1e9:.0f} tỷ)"] if len(v) == 8 and a < 0 and b < 0 else None
def risk(syms):   # {mã: [ngày, tiêu đề]} cho mã có nguy cơ; mỗi mã chỉ tải 1 lần/buổi
    n = now(); key = n.strftime("%Y-%m-%d") + ("s" if n.hour < 12 else "c"); lo = (n.date() - datetime.timedelta(days=365)).isoformat()
    try: M = json.load(open(F))
    except Exception: M = {}
    todo = [s for s in dict.fromkeys(syms) if (M.get(s) or [None])[0] != key]
    def one(s):
        L = titles(s, lo); return s, (M.get(s) or ["", None]) if L is None else [key, judge(s, L, lo) or loss(s, n)]
    with ThreadPoolExecutor(8) as ex: M.update(ex.map(one, todo))
    M = {s: v for s, v in M.items() if v[0][:10] >= (n.date() - datetime.timedelta(days=20)).isoformat()}
    json.dump(M, open(F, "w"), ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    return {s: M[s][1] for s in syms if M.get(s) and M[s][1]}
if __name__ == "__main__":
    import sys; print(risk(sys.argv[1:]))
