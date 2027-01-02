# Toàn cảnh (chủ trang giao 02/01/2027) -> data/sieu.json, trang vẽ ở tab "Toàn cảnh". Chỉ báo cho biết, không phải lệnh của máy.
# Đã đo (so-tay/da-thu.md, 02/01/2027): khoảng 20 phiên của VN-Index trúng 83% (2016–21) và 82% (từ 2022). Hướng lên xuống, cảnh báo sốc theo độ dao động,
# ngành có tiền vào mạnh: đều KHÔNG báo trước được, nên chỉ tả hiện trạng, không xếp hạng "nên mua".
import json, math, os, statistics as st, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from groups import UA, add_sess
from wave import S
OUT = "data/sieu.json"
Z = {"lo": -1.732, "lo5": -.732, "mid": .153, "hi5": .932, "hi": 1.747}   # phân vị 10, 25, 50, 75, 90 của (20 phiên sau ÷ độ dao động 20 phiên), VN-Index 2007–2026; tính lại mỗi năm
P7 = 18   # % số ngày từ 2022 mà trong 20 phiên sau có phiên đóng cửa thấp hơn 7% trở lên
BO = ("cảnh báo/xử phạt", "thưởng/quyền mua", "lãnh đạo mua ESOP")   # phạt thuế, chia thưởng: không đổi việc làm ăn của ngành
BRENT = {1: (["Dầu khí"], ["Hàng không", "Cảng, vận tải biển"]), -1: (["Hàng không", "Cảng, vận tải biển"], ["Dầu khí"])}   # giá dầu tăng / giảm mạnh: ngành được, ngành thiệt (chi phí nhiên liệu, giá bán)
def doc(f, d=None):
    try: return json.load(open(f))
    except Exception: return d
def nen(s, loai="stock", ngay=60):
    t = int(time.time())
    for k in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(f"https://services.entrade.com.vn/chart-api/v2/ohlcs/{loai}?resolution=1D&symbol={s}&from={t - ngay * 86400}&to={t}", headers=UA), timeout=20))
        except Exception: time.sleep(1 + k)
    return None
def khoang(c):   # c: giá đóng cửa VN-Index, ít nhất 21 phiên
    r = [math.log(b / a) for a, b in zip(c[-21:-1], c[-20:])]; sg = st.stdev(r) * 20 ** .5
    return {k: round(c[-1] * math.exp(z * sg)) for k, z in Z.items()}
def gia_mua(x):   # giá cao nhất mà xác suất Não tin vẫn hơn mức hoà vốn 5 điểm (cùng công thức hv trong nao.py); không vượt mép trên vùng mua
    if not x.get("xn"): return None
    return min(x["hi"], math.floor(((x["xn"] - 5) / 100 * (x["tp"] - x["sl"]) + x["sl"]) / 1.004 * 10) / 10)
def tin_nganh(tu):   # tin 7 ngày gần nhất theo ngành
    C = (doc("data/tin_cat.json") or {}).get("c", {}); o = {}
    for g, L in S.items():
        a = [(x[0], s, x[2], x[3], x[5]) for s in L for x in C.get(s, []) if x[0] >= tu and x[3] not in BO]
        da, b = set(), []
        for x in sorted(a, reverse=True):
            if (x[1], x[3]) not in da: da.add((x[1], x[3])); b.append(x)
        if b: o[g] = {"d": round(sum(x[2] for x in b), 1), "t": [[x[1], x[3], 1 if x[2] > 0 else -1, x[4]] for x in b[:4]]}
    return o
def main():
    import datetime
    cu, gio = doc(OUT) or {}, datetime.datetime.now(datetime.timezone.utc)   # lịch gọi 5 phút một lần: cùng phiên và mới tính dưới 55 phút thì thôi
    if "moi" not in sys.argv and cu.get("day") == (doc("data/market.json") or {}).get("day") and cu.get("at") and (gio - datetime.datetime.fromisoformat(cu["at"].replace("Z", "+00:00"))).total_seconds() < 3300: return print("toàn cảnh: mới tính xong", cu["at"])
    ma = [s for L in S.values() for s in L]
    with ThreadPoolExecutor(8) as ex: V = ex.submit(nen, "VNINDEX", "index", 120); R = dict(zip(ma, ex.map(nen, ma))); V = V.result()
    if not V or len(V["c"]) < 40: sys.exit("thiếu VN-Index, giữ bản cũ")
    ng = lambda t: (datetime.datetime.fromtimestamp(t, datetime.timezone.utc) + datetime.timedelta(hours=7)).strftime("%Y-%m-%d")
    day = doc("data/market.json", {}).get("day") or ng(V["t"][-1]); K = [(ng(t), c) for t, c in zip(V["t"], V["c"]) if ng(t) <= day]   # chỉ dùng phiên đã chốt
    if K[-1][0] != day: sys.exit(f"VN-Index mới tới {K[-1][0]}, chưa có {day}, giữ bản cũ")
    s = {}
    for m, r in R.items():
        if not r: continue
        q = [(c, c * v / 1e6) for t, c, v in zip(r["t"], r["c"], r["v"]) if ng(t) <= day]   # giá nghìn đồng, tiền tỷ đồng
        if len(q) >= 21: s[m] = [round(sum(x[1] for x in q[-20:]) / 20, 2), q[-5][0], q[-6][0]]
    if len(s) < .9 * len(ma): sys.exit(f"chỉ lấy được {len(s)}/{len(ma)} mã, giữ bản cũ")
    kh = khoang([c for _, c in K]); han = add_sess(day, 20); so = (doc(OUT) or {}).get("so", []); D = dict(K)
    if not any(x[0] == day for x in so): so.append([day, round(K[-1][1], 2), kh["lo"], kh["hi"], han, None])
    for x in so:
        if x[5] is None and x[4] in D: x[5] = 1 if x[2] <= D[x[4]] <= x[3] else 0
    br = ((doc("data/macro.json") or {}).get("hh") or {}).get("brent"); wv = doc("data/wave.json") or {}
    vm = None if br is None or abs(br) < 5 else {"n": f"Dầu Brent {'+' if br > 0 else '−'}{abs(br):.1f}% trong 20 phiên".replace(".", ","), "loi": BRENT[1 if br > 0 else -1][0], "hai": BRENT[1 if br > 0 else -1][1]}
    gm = [{"s": x["s"], "mua": gia_mua(x), "sl": x["sl"], "tp": x["tp"], "cho": x.get("dk") or x.get("cho") or ""} for x in (doc("data/nao.json") or {}).get("t", []) if x["st"] == "canh" and gia_mua(x)]
    json.dump({"at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "day": day, "px": round(K[-1][1], 2), "kh": kh, "han": han, "p7": P7, "b": wv.get("b"), "g": {g: [m for m in L if m in s] for g, L in S.items()}, "s": s,
               "tin": tin_nganh((datetime.date.fromisoformat(day) - datetime.timedelta(days=7)).isoformat()), "vm": vm, "gm": gm, "so": so[-400:]}, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
    print("toàn cảnh", day, kh, f"{len(s)}/{len(ma)} mã", [(x["s"], x["mua"]) for x in gm])
if __name__ == "__main__": main()
