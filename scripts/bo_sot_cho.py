# Đối chiếu ngoài cho Danh sách chờ (từ 29/12/2026): tự quét mọi mã khớp từ 4 tỷ phiên này, lãi công ty mẹ quý mới nhất tăng từ 50% (đúng ngưỡng câu 1), không dựa vào tin hay earn.json,
# rồi chấm lại 6 câu. Mã đạt đủ 6 mà analyst.json không có thì báo BỎ SÓT. Chỉ đọc. Chạy trong giờ hoặc sau phiên: python3 scripts/bo_sot_cho.py
import datetime, json, os, sys
from concurrent.futures import ThreadPoolExecutor
import review
from review import get, last, prev, rows
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"); T = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date(); K = last(T)
S = json.load(open(os.path.join(H, "cotuc_uni.json")))["a"]; P = {}   # mọi mã ba sàn
def gia(i):
    for q in get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(S[i:i + 80])) or []: P[q["sym"]] = (float(q.get("lastPrice") or 0) or float(q.get("r") or 0)) * q["lot"] / 1e5
def lai(s):
    a = rows(s, 2, K, 5); v = (a[0].get("21") or a[0].get("19") or {}) if a else {}
    if K not in v or prev(K, 4) not in v: return s, None
    return s, v[K] >= 5e9 and (v[prev(K, 4)] <= 0 or v[K] / v[prev(K, 4)] >= 1.5)
if __name__ == "__main__":
    list(ThreadPoolExecutor(4).map(gia, range(0, len(S), 80))); U = [s for s in S if P.get(s, 0) >= 4]
    R = dict(ThreadPoolExecutor(10).map(lai, U)); C = [s for s, v in R.items() if v]; A = {x["s"] for x in json.load(open(os.path.join(H, "analyst.json")))["items"]}
    J = dict(ThreadPoolExecutor(6).map(lambda s: (s, review.review(s, T)), C)); Z = [s for s, r in J.items() if r and sum(r["ok"]) == 6 and s not in A]
    for s, r in sorted(J.items(), key=lambda z: -sum((z[1] or {"ok": [0]})["ok"])): print(("BỎ SÓT " if s in Z else "") + s, "có trong sổ" if s in A else "", f"{sum(r['ok'])}/6 · " + " · ".join(r["ly"][:3]) if r else "không chấm được (ngân hàng hoặc thiếu số)")
    print(f"quét {len(S)} mã, {len(U)} mã khớp từ 4 tỷ, {sum(v is None for v in R.values())} mã không có dòng lãi (ngân hàng, chứng khoán mẫu khác hoặc chưa nộp): chưa soi; {len(C)} mã lãi tăng từ 50%; bỏ sót {len(Z)}")
