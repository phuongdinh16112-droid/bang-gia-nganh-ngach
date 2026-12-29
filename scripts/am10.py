# Lệnh đang giữ lỗ từ 10%: Não phải mổ lại trong ngày (chủ trang dặn 30/12/2026). Không phải lệnh bán: kiểm định cho thấy bán ngay ở mức này lỗ nhiều hơn giữ tới hạn.
# python3 scripts/am10.py → "không có" hoặc danh sách phải đọc. cham.py gọi mỗi tối.
import json, os, urllib.request
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"); MUC = -0.10
def rj(f):
    try: return json.load(open(os.path.join(D, f)))
    except Exception: return {}
def gia(S):
    u = "https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(S)
    return {q["sym"]: float(q.get("lastPrice") or q.get("r") or 0) * 1000 for q in json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read())}
def am10(L=None, P=None, M=None):   # L: sổ lệnh thật, P: giá, M: hồ sơ mổ
    L = [v for v in (rj("live.json").get("t") or {}).values()] if L is None else L; M = rj("mo.json") if M is None else M
    L = [v for v in L if v[8] == "khớp" and v[10]]
    if not L: return []
    P = P or gia(sorted({v[0] for v in L})); o = []
    for v in L:
        s, p = v[0], P.get(v[0])
        if not p: o.append(f"{s}: không lấy được giá, phải tự xem"); continue
        r = p / v[10] - 1; m = M.get(s) or {}
        if r > MUC: continue
        # giá chưa cộng cổ tức đã nhận: mã vừa chia tiền thì tự cộng lại trước khi kết luận
        moi = m.get("am10") if (m.get("am10") or {}).get("mua") == v[9] else None
        o.append(f"{s} lỗ {-r * 100:.1f}% (mua {v[9]}, giá {v[10]:.0f} → {p:.0f}): " + (f"đã đọc {moi['d']}, {moi['v']}" if moi else f"PHẢI ĐỌC HÔM NAY: rơi theo thị trường hay rơi một mình, lý do mua còn không; ghi vào mo.json mục {s}.am10 = {{mua, d, v}}"))
    return o
if __name__ == "__main__": print("\n".join(am10()) or "không có lệnh nào đang lỗ từ 10%")
