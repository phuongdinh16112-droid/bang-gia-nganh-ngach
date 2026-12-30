# Dấu hiệu tiền quay lại (đo 30/12/2026): VN-Index mất từ 5% trong 60 phiên MÀ khớp trung bình 20 phiên từ 1,2 lần 60 phiên trước đó.
# Từ 2007 mới 11 lần, 8 lần tăng sau 20 phiên, trung bình +9,4%, có lần thủng thêm 10%. Chỉ để Não đọc mỗi tối (cham.py gọi), KHÔNG phải luật mua.
import json, time, urllib.request
def tien(d=None):   # d: [(ngày, điểm, khối lượng)] cũ -> mới; trả về (tỷ lệ tiền, % 60 phiên, bật hay chưa)
    if d is None:
        g = time.gmtime(time.time() + 7 * 3600); f = lambda k: time.strftime("%Y-%m-%d", time.gmtime(time.time() + 7 * 3600 - k * 86400))
        # FireAnt chỉ tính khớp lệnh, đúng như lúc đo; entrade cộng cả thoả thuận nên cho số cao hơn thật (0,90 so với 0,78 ngày 29/12/2026)
        u = f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol=VNINDEX&startDate={f(200)}&endDate={f(0)}"
        x = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read())
        d = sorted((r["Date"][:10], r["Close"], r["Volume"]) for r in x if r.get("Volume"))
        if d[-1][0] == f(0) and g.tm_hour < 15: d = d[:-1]   # phiên đang chạy thì khối lượng chưa đủ
        if (time.time() - time.mktime(time.strptime(d[-1][0], "%Y-%m-%d"))) > 12 * 86400: raise ValueError("số cũ")
    v = [c * k for _, c, k in d]
    if len(v) < 81: raise ValueError("thiếu phiên")
    q = sum(v[-20:]) / 20 / (sum(v[-80:-20]) / 60); r = (d[-1][1] / d[-61][1] - 1) * 100
    return q, r, q >= 1.2 and r <= -5
def dong():
    q, r, b = tien(); return f"Tiền quay lại: {'BẬT, đọc lại ngay' if b else 'chưa'} (tiền {q:.2f} lần, cần từ 1,2; VN-Index 60 phiên {r:+.1f}%)".replace(".", ",")
if __name__ == "__main__": print(dong())
