# Khoá luật máy (chủ trang chốt 28/12/2026; cùng ngày chủ trang mở khoá một lần: cuối quý 10%/mã, mua lúc sập 30% tiền rảnh, rồi khoá lại): chỉ sửa lỗi, không đổi luật, tới khi đủ lệnh thật để chấm. check.py gọi loi(), luật bị đổi thì báo ngay.
# python3 scripts/khoa.py → tiến độ. Sửa lỗi mà phải viết lại một dòng trong LUAT thì sửa LUAT cùng lần đăng, giá trị giữ nguyên.
import json, os, collections
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "..", "data")
LUAT = {
    "alert.py": ["(25, 7) if dy >= 8 else (20, r[\"min\"])", "\"sd\": add(e[\"ex\"], -3)", "0 if weak(day) else 0.0625 if pre else 0.125", "MAXS, MINW = 12, 0.04", "CAPM = 0.20 ", "ROOM / len(WA), CAPM - hs",
                 'BUYK = ("buy", "pre-buy", "dip-buy", "ln-buy", "hh-buy", "cq-buy", "sap-buy", "six-buy", "lead-buy", "surf-wait")'],
    "signals.py": ["\"rule\": {\"dy\": 5, \"val\": 2, \"flags\": 1, \"win\": 10, \"min\": 6, \"run\": 5, \"pre\": 0}"],
    "earn.py": ["if pg > 0.5 and rg > 0 and bs < 0.6 and pc >= 5e9 and sh >= 0.3:", "c[\"val\"] >= 1", "c.get(\"adv\", 0) >= 10", "c[\"pe\"] >= 15", "for c in cand[:8] if c.get(\"dinh\", 0) >= -30"],
    "six.py": ["now.hour * 100 + now.minute, 4, 0.10"],
    "qend.py": ["K, Q, X, N, LQ, W = 8, 6, 0.15, 3, 0.3, 0.10"],
    "crash.py": ["= 10, -0.12, 0.015, 10, 15, 5, 0.3, 20, -0.03, 5; LQM = 2"],
    "lead.py": ["= 10, 120, 0.2, 50, 20, 0.05, 0.06, 0.15", "if not pos and OKS and not ban and KHOE:"],
    "surf.py": ["DN, UP, MAX = 0.06, 0.08, 10"],
    "live.py": ["CUT, NEW = 0.20, False", "if g not in (\"PP1\", \"S6\")"],
    "market.py": ["sum(c[i - 49:i + 1]) / 50"],
    "check.py": ["{\"LN\": 0.15, \"CQ\": 0.10, \"S6\": 0.10, \"DD\": 0.05, \"SAP\": 0.06, \"PP1\": 0.125}", "{\"LN\": 8, \"CQ\": 3, \"S6\": 4, \"DD\": 1, \"SAP\": 5, \"PP1\": 4}"],
}
def rj(f):
    try: return json.load(open(os.path.join(D, f)))
    except Exception: return {}
def khoa(): return bool(rj("khoa.json").get("khoa"))
def loi():
    if not khoa(): return []
    return [f"luật đang khoá nhưng {f} bị đổi: {z[:60]}" for f, L in LUAT.items() for t in [open(os.path.join(H, f)).read()] for z in L if z not in t]
def tien_do():   # chỉ đếm lệnh thật đã khớp và đã có giá bán
    n, dot, lan = 0, collections.defaultdict(list), set()
    for k, v in (rj("live.json").get("t") or {}).items():
        if v[8] != "khớp": continue
        g = v[11] if len(v) > 11 else "PP1"
        n += v[7] is not None   # mọi nhóm
        if v[7] is not None: lan.add((g, v[1]))   # cùng nhóm, mua cùng ngày: một lần đặt cược
        if g == "LN": dot[k.split(":", 2)[2]].append(v[7] is not None)
    return n, sum(all(x) for x in dot.values()), len(lan)
if __name__ == "__main__":
    K, (n, d, c) = rj("khoa.json"), tien_do()
    print("ĐANG KHOÁ" if khoa() else "không khoá", "từ", K.get("tu"), f"· lệnh đã đóng {n}/{K.get('lenh')} ({c} lần mua khác nhau) · đợt lãi đột biến đã đóng {d}/{K.get('ln')}"); print("\n".join(loi()) or "luật chưa bị đổi")
    if n >= K.get("lenh", 1e9) and d >= K.get("ln", 1e9): print("đủ điều kiện mở khoá: hỏi chủ trang")
