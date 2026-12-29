# data/nao.json: mã Não đã mổ báo cáo gốc và kết luận đáng canh, chủ trang bảo cho vào nhật ký 28/12/2026.
# Ghi TRƯỚC khi biết kết quả, lãi lỗ đều giữ, không xoá. Tính riêng, không vào sổ máy (live.json), không đặt lệnh, không dùng vốn của máy.
# Mỗi mã: vùng mua lo–hi, giá chốt tp, giá cắt sl, hạn canh han (nghìn đồng); ok=false là còn chờ điều kiện (cho), ex = ngày GDKHQ thì bán phiên liền trước.
# w: tối đa % vốn (vào nhỏ trước, thêm khi báo cáo quý sau xác nhận); xs: [% khả năng giá về vùng tới hạn, % chạm giá chốt trước giá cắt], ghi trước để chấm sau; xn: xác suất Não tự tin chạm chốt trước cắt, phải cao hơn mức hoà vốn hv() mới được canh mua; p0: giá đóng cửa ngày kết luận. Chấm: scripts/cham_nao.py
import json, os, datetime, urllib.request
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "nao.json"); VN = datetime.timezone(datetime.timedelta(hours=7))
def nen(s, tu):   # [(ngày, mở, cao, thấp, đóng)] sau ngày tu, bỏ phiên không khớp
    a = int(datetime.datetime.fromisoformat(tu + "T00:00:00+07:00").timestamp()) - 20 * 86400; b = int(datetime.datetime.now(VN).timestamp())
    d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://services.entrade.com.vn/chart-api/v2/ohlcs/stock?resolution=1D&symbol={s}&from={a}&to={b}", headers={"User-Agent": "Mozilla/5.0"}), timeout=20))
    return [(datetime.datetime.fromtimestamp(t, VN).date().isoformat(), o, h, l, c) for t, o, h, l, c, v in zip(d["t"], d["o"], d["h"], d["l"], d["c"], d["v"]) if v > 0]
HAN = 60   # số phiên giữ tối đa, đúng bằng cách tính xs
def hv(x): return (x["hi"] - x["sl"] + .004 * x["hi"]) / (x["tp"] - x["sl"]) * 100   # phải đúng bao nhiêu % số lần mới hoà vốn, đã tính phí thuế 0,4%
def lech(x, K, r=None):   # giá bị điều chỉnh vì chia tiền, chia cổ phiếu: giá cũ đã lưu khác giá cũ vừa tải, hoặc giá tham chiếu hôm nay lệch xa giá đóng cửa đã lưu
    if not x.get("lc"): return False
    d, c = x["lc"]; m = {k[0]: k[4] for k in K}
    return (d in m and abs(m[d] / c - 1) > .015) or (r is not None and max([d] + list(m)) == d and abs(r / c - 1) > .08)
def tham():   # giá tham chiếu hôm nay của các mã đang theo dõi, nghìn đồng
    s = ",".join(sorted({x["s"] for x in json.load(open(F))["t"]}))
    q = json.load(urllib.request.urlopen(urllib.request.Request("https://bgapidatafeed.vps.com.vn/getliststockdata/" + s, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))
    return {z["sym"]: float(z["r"]) for z in q if float(z.get("r") or 0) > 0}
def chay(x, K):   # K: nến mới theo thứ tự ngày; đi từng phiên một
    for i, (d, o, h, l, c) in enumerate(K):
        if d <= x["last"] or x["st"] in ("bán", "bỏ"): continue
        x["last"] = d
        if x["st"] == "canh":
            if d > x["han"] or (x.get("ex") and d >= x["ex"]): x["st"] = "bỏ"
            elif x["ok"] and l <= x["hi"]:
                if o <= x["sl"]: x["st"] = "bỏ"   # mở cửa đã dưới giá cắt: lý do mua hỏng trước khi mua
                else: x.update(st="giữ", b=d, p=min(o, x["hi"]), n=0)
            continue
        x["n"] += 1
        if x["n"] < 3: continue   # hàng về chiều T+2, tính bán từ phiên sau cho chắc
        cuoi = x.get("ex") and d < x["ex"] and datetime.date.fromisoformat(x["ex"]) - datetime.date.fromisoformat(d) <= datetime.timedelta(days=3 if datetime.date.fromisoformat(x["ex"]).weekday() == 0 else 1)
        if l <= x["sl"]: x.update(st="bán", e=d, x=min(o, x["sl"]))   # cùng phiên chạm cả hai thì tính là cắt lỗ
        elif h >= x["tp"]: x.update(st="bán", e=d, x=max(o, x["tp"]))
        elif cuoi or x["n"] >= HAN: x.update(st="bán", e=d, x=c)
    return x
if __name__ == "__main__":
    J = json.load(open(F)); now = datetime.datetime.now(VN); hom = now.date().isoformat(); xong = now.hour * 100 + now.minute >= 1515
    try: R = tham()
    except Exception as e: R = {}; print("::warning::Não tự chọn: chưa lấy được giá tham chiếu", type(e).__name__)
    for x in J["t"]:
        if x["st"] in ("bán", "bỏ"): continue
        x.setdefault("last", x["d"])   # mã mới thêm: chỉ tính từ phiên sau ngày ghi, khớp với tin báo điện thoại
        try:
            K = [k for k in nen(x["s"], x["last"]) if k[0] < hom or xong]
            if x.get("dc") or lech(x, K, R.get(x["s"])): x["dc"] = 1; print("::warning::Não tự chọn: giá", x["s"], "đã điều chỉnh, dừng máy, đọc tay rồi tính lại vùng mua, chốt, cắt"); continue   # xoá dc và lc sau khi sửa
            chay(x, K)
            if K: x["lc"] = [K[-1][0], K[-1][4]]
        except Exception as e: print("::warning::Não tự chọn: chưa lấy được giá", x["s"], type(e).__name__)
        print(x["s"], x["st"], x["last"])
    json.dump(J, open(F, "w"), ensure_ascii=False, indent=1)
