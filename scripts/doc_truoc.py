# Danh sách PHẢI ĐỌC trước mùa báo cáo (chủ trang giao 30/12/2026: sửa chỗ yếu "phát hiện muộn", bài học VCP).
# python3 scripts/doc_truoc.py → data/doc_truoc.json. cham.py in mỗi tối mã chưa đọc. KHÔNG phải danh sách mua: đã đo, mua máy móc các mã này chỉ hơn mặt bằng 0,4 và 0,9 điểm.
# Nhặt: ba quý liền lãi tăng từ 30%, hai quý có doanh thu tăng từ 10%, lãi quý từ 10 tỷ, giá chưa tăng quá 15% trong 60 phiên. Không loại vì ít thanh khoản, chỉ ghi ra.
# Xếp trước mã có dấu lãi quý sau còn tăng (đo 8.582 lần): nền quý sau thấp, và quý này nhảy khỏi mức thường.
import json, os, statistics as st, sys, time, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from groups import UA
D = os.path.join(H, "..", "data"); F = os.path.join(D, "doc_truoc.json")
T = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
def get(u, n=3):
    for i in range(n):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25))
        except Exception: time.sleep(1 + 2 * i)
def lui(y, q, n): z = y * 4 + q - 1 - n; return z // 4, z % 4 + 1
def quy():   # quý gần nhất đã qua hạn báo cáo (30 ngày)
    y, q = lui(T.year, (T.month - 1) // 3 + 1, 1); e = datetime.date(y, 3 * q, 31 if q in (1, 4) else 30)
    return (y, q) if (T - e).days >= 31 else lui(y, q, 1)
def loc(ni, rv, Q):   # trả về None nếu không đạt, không thì các số để xếp
    g = []
    for k in range(3):
        a, b, c, d = ni.get(lui(*Q, k)), ni.get(lui(*Q, k + 4)), rv.get(lui(*Q, k)), rv.get(lui(*Q, k + 4))
        if not a or not b or b <= 0 or a / b < 1.3 or not c or not d or d <= 0: return None
        g.append((round((a / b - 1) * 100), round((c / d - 1) * 100)))
    if ni[Q] < 1e10 or sum(x[1] >= 10 for x in g) < 2: return None
    nen = ni.get(lui(*Q, 3)); tr = [ni.get(lui(*Q, k)) for k in (4, 5, 6)]; b4 = [ni.get(lui(*Q, k)) for k in (1, 2, 3, 4)]
    return {"g": g, "ni": round(ni[Q] / 1e9), "n4": sum(ni.get(lui(*Q, k)) or 0 for k in range(4)) / 1e9,
            "nen": None if nen is None or None in tr else nen < st.mean(tr), "nhay": None if None in b4 else ni[Q] >= 1.3 * st.mean(b4)}
def fin(s, Q):
    d = get(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={s}&type=2&year={Q[0]}&quarter={Q[1]}&count=8")
    if not isinstance(d, list): return s, "lỗi"
    m = {str(r.get("ID")): {(v["Year"], v["Quarter"]): v["Value"] for v in r["Values"] if v.get("Value") is not None} for r in d}
    return s, loc(m.get("21") or m.get("19") or {}, m.get("3") or {}, Q)
def gia(s):
    r = get(f"https://www.fireant.vn/api/Data/Companies/HistoricalQuotes?symbol={s}&startDate={T - datetime.timedelta(days=150)}&endDate={T}")
    r = sorted((x for x in r or [] if x.get("AdjClose") and x.get("PriceClose")), key=lambda x: x["Date"])
    if len(r) < 62 or (T - datetime.date.fromisoformat(r[-1]["Date"][:10])).days > 12: return None
    v = [x["AdjClose"] * (x.get("AdjRatio") or 1) * (x.get("DealVolume") or 0) / 1e9 for x in r]; m = st.median(v[-61:-1])
    return {"p": r[-1]["PriceClose"], "r60": round((r[-1]["AdjClose"] / r[-61]["AdjClose"] - 1) * 100), "tk": round(m, 2), "vao": bool(v[-1] >= 2 and m and v[-1] >= 5 * m)}
def main(R=None, Q=None):   # R: earn.py đưa sẵn số báo cáo đêm nào cũng tải, khỏi tải lại
    Q = Q or quy()
    if R is None:
        L = sorted({x["stock_code"] for x in get("https://bgapidatafeed.vps.com.vn/getlistallstock") or [] if x.get("type") == "S" and len(x.get("stock_code", "")) == 3})
        with ThreadPoolExecutor(10) as ex: R = dict(ex.map(lambda s: fin(s, Q), L))
    hong = [s for s, v in R.items() if v == "lỗi"]
    if len(R) < 1000 or len(hong) > 60: print(f"doc_truoc: có {len(R)} mã, hỏng {len(hong)}: giữ danh sách cũ"); return
    C = {s: v for s, v in R.items() if isinstance(v, dict)}
    with ThreadPoolExecutor(8) as ex: P = dict(zip(C, ex.map(gia, C)))
    o, bo = [], {}
    for s, v in C.items():
        p = P[s]
        if not p: bo[s] = "không có đủ giá"; continue
        if p["r60"] > 15: bo[s] = f"giá đã tăng {p['r60']}% trong 60 phiên"; continue
        o.append({"s": s, **v, **p, "n4": round(v["n4"]), "dau": bool(v["nen"]) + bool(v["nhay"])})
    o.sort(key=lambda x: (-x["dau"], -x["ni"])); cu = json.load(open(F)) if os.path.exists(F) else {}
    json.dump({"d": T.isoformat(), "q": f"Q{Q[1]}/{Q[0]}", "t": o, "bo": bo, "hong": hong, "doc": cu.get("doc", {}) if cu.get("q") == f"Q{Q[1]}/{Q[0]}" else {}}, open(F, "w"), ensure_ascii=False, indent=1)
    print(len(R), "mã,", len(C), "đạt lãi,", len(o), "phải đọc, hỏng", len(hong))
def tu_earn(F_, Q):   # F_ của earn.py: {mã: (lãi, doanh thu, bảng) hoặc None}
    if sum(v is None for v in F_.values()) > .3 * len(F_): print("doc_truoc: thiếu quá nhiều báo cáo, giữ danh sách cũ"); return
    main({s: loc(v[0], v[1], Q) if v else None for s, v in F_.items()}, Q)
def dong():   # một dòng cho bảng chấm mỗi tối
    if not os.path.exists(F): return "Phải đọc trước mùa báo cáo: chưa lập danh sách"
    J = json.load(open(F)); N_ = json.load(open(os.path.join(os.path.dirname(F), "nao.json"))); da = set(J["doc"]) | {x["s"] for x in N_["doc"] if x.get("q") == J["q"]} | {x["s"] for x in N_["t"]}; c = [x for x in J["t"] if x["s"] not in da]; c.sort(key=lambda x: x["tk"] < 1); k = [x["s"] for x in c if x["vao"]]
    return f"Phải đọc trước mùa báo cáo ({J['q']}, lập {J['d']}): còn {len(c)}/{len(J['t'])} mã" + (": " + ", ".join(x["s"] for x in c[:6]) if c else "") + (" · TIỀN VỪA VÀO, ĐỌC NGAY: " + ", ".join(k) if k else "") + (" · danh sách cũ quá 7 ngày, chạy lại doc_truoc.py" if (T - datetime.date.fromisoformat(J["d"])).days > 7 else "")
if __name__ == "__main__": main(); print(dong())
