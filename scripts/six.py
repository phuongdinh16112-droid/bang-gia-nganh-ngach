# Tiền nhàn rỗi · Mã đạt 6/6 (thêm 26/12/2026) -> data/six.json. Chỉ đọc file có sẵn nên chạy trước mỗi lượt báo lệnh.
# Mã lãi quý tăng ≥ 50% hoặc từ lỗ sang lãi, qua đủ 6 câu mổ xẻ (scripts/review.py, danh sách "six" của analyst.py), GTGD ≥ 2 tỷ, không trùng nhóm lãi đột biến:
# mua cùng ngày với lãi đột biến, tối đa 4 mã lãi tăng mạnh nhất × 10% vốn (từ 27/12/2026, trước là 8 mã × 5%; dùng phần còn lại sau lãi đột biến), chỉ mua khi VN-Index trên trung bình 50 phiên; mã ra báo cáo trễ thì mua bổ sung. Bán cùng ngày với lãi đột biến.
# Kiểm định thật 2016–2026 (vốn 1 tỷ, cả tài khoản, gồm cả luật chờ phiên xanh khi mua lúc sập): 24,9 → 26,3%/năm, từ 2022 22,2 → 22,9%, sụt −13,1 → −12,8%.
import json, os, datetime, re
now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)
if os.environ.get("SIX_NOW"): now = datetime.datetime.fromisoformat(os.environ["SIX_NOW"])
today, hm, N, W = now.date().isoformat(), now.hour * 100 + now.minute, 4, 0.10
HOL = set(re.findall(r"'(20\d\d-\d\d-\d\d)'", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alert.py")).read().split("D = datetime.date")[0]))
def load(f, d):
    try: return json.load(open(f))
    except Exception: return d
E, A, P, SENT, MH = load("data/earn.json", {}), load("data/analyst.json", {}), load("data/six.json", {}), load("data/sent.json", {}), load("data/market.json", {}).get("h") or {}
def main():
    if not E.get("buy") or not E.get("q"): return print("chưa có lịch lãi đột biến")
    old = P.get("picks") or [] if P.get("q") == E["q"] else []; ln = {x["s"] for x in E.get("picks") or []}
    held = [x for x in old if x.get("d")]
    for x in held:   # ngày mua đã qua mà máy chưa báo được: không tính là đã mua
        if x["d"] < today and not x.get("ok") and not x.get("no"): x["ok" if f"S6:{x['s']}:{E['q']}" in SENT else "no"] = 1
    new = [dict(s=z["s"], pg=z["pg"], liq=z["lq"], p=z["px"], sx=z.get("sx")) for z in sorted(A.get("six") or [], key=lambda z: -z["pg"]) if z["q"] == E["q"] and z["s"] not in ln and z["s"] not in {x["s"] for x in held}][:N - len(held)]
    if today < E["buy"]: picks = new
    elif today < E["sell"] and now.weekday() < 5 and today not in HOL and 830 <= hm <= 1400:
        k = [d for d in MH if d < today]; weak = MH[max(k)] if k else 1
        picks = held + [{**x, "d": today, **({"no": 1} if weak else {})} for x in new]   # VN-Index yếu đúng ngày mua: bỏ hẳn mã đó, như kiểm định
    else: picks = held
    o = {"at": now.strftime("%Y-%m-%dT%H:%M:%S"), "q": E["q"], "buy": E["buy"], "sell": E["sell"], "w": W, "picks": picks}
    if {k: v for k, v in o.items() if k != "at"} != {k: v for k, v in P.items() if k != "at"}: json.dump(o, open("data/six.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print("mã 6/6:", E["q"], [(x["s"], x.get("d"), "bỏ" if x.get("no") else "") for x in picks])
main()
