# Canh thời điểm cho mã đang cầm: QUAY / GIỮ / HẾT NHỊP / BÁN DẦN. Dùng: python3 scripts/chuong.py MÃ MÃ ... (chỉ in ra màn hình, không ghi tên mã vào kho)
# Chủ trang bảo 30/12/2026: chủ trang tự quay, máy đo thời điểm. Số đo ở CLAUDE.md, dòng "Chuông thời điểm". Chuông GIỮ KHÔNG phải tín hiệu mua: mua đuổi theo chuông lỗ từ 2022.
# HẾT NHỊP không dùng để bán sớm mã máy đã chọn: chồng lên nhật ký 2018–2026 mất 5–6 điểm mỗi năm; mã máy giữ luật riêng của máy.
import json, sys, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
BAT, ROI, NEN, HAN = .04, .07, .15, 10   # phiên bật, rơi từ đỉnh, biên nằm im 20 phiên, số phiên chờ sau chuông
vn = lambda x, n=0: f"{x:,.{n}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
def con_quy(d):   # số ngày làm việc còn lại tới hết quý, chưa trừ ngày lễ
    m = (d.month - 1) // 3 * 3 + 3; e = datetime.date(d.year + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1)
    return sum((d + datetime.timedelta(days=j)).weekday() < 5 for j in range(1, (e - d).days + 1))
def xet(A, V, D, p, con, moc=-1):
    """A giá đóng cửa đã điều chỉnh, V tiền khớp (tỷ), D ngày, p giá thị trường hiện tại (đồng), con phiên còn lại tới hết quý, moc: giá làm gốc tính vùng quay (−1 giá đóng cửa mới nhất cho phiên sau, −2 giá hôm trước khi đang trong phiên)"""
    n = len(A); gia = lambda x: vn(x / A[-1] * p / 1000, 2); md = sorted(V[-61:-1])[30]
    cu = [i for i in range(8, n - 1) if D[i][5:7] in ("03", "06", "09", "12") and D[i][:7] != D[i + 1][:7]][-4:]; vot = [i for i in cu if A[i] / A[i - 8] - 1 >= .15]
    im = lambda i: max(A[i - 19:i + 1]) / min(A[i - 19:i + 1]) - 1 <= NEN
    if len(vot) >= 2 and con <= 1: return "BÁN DẦN", f"còn {con} phiên hết quý, mã này có nết vọt cuối quý rồi rơi: ra hết trước khi hết quý"
    gia_ = lambda j: any(j + k < n and A[j + k] < (A[j] + A[j - 1]) / 2 for k in (2, 3))   # vọt giả: phiên 2 hoặc 3 sau chuông đóng cửa dưới nửa mức tăng; đo 30/12/2026, chỉ 1–4% còn vọt thật
    ch = next((j for j in range(max(20, n - 40), n) if not gia_(j) and im(j - 1) and A[j] / A[j - 1] - 1 >= BAT and (n - 1 - j <= HAN or max(A[j:]) >= 1.2 * A[j - 1]) and all(A[x] > (1 - ROI) * max(A[j:x + 1]) for x in range(j, n - 1))), None)
    if ch is not None:
        top = max(A[ch:]); k = f"chuông {D[ch][8:10]}/{D[ch][5:7]} (+{vn((A[ch] / A[ch - 1] - 1) * 100, 1)}%), so với nền {(A[-1] / A[ch - 1] - 1) * 100:+.0f}%"
        if A[-1] <= (1 - ROI) * top: return "HẾT NHỊP", f"{k}; đã rơi {vn((1 - A[-1] / top) * 100)}% từ đỉnh {gia(top)}: thôi giữ, chỉ khoảng 1 trong 4 lần lên lại đỉnh trong 10 phiên (mã máy đang cầm thì vẫn theo luật máy)"
        r, m, u = A[ch] / A[ch - 1] - 1, V[ch] / max(sorted(V[ch - 60:ch])[30], 1e-9) if ch >= 60 else 0, n - 1 - ch
        tran = .066 <= r < .075 or .095 <= r < .105 or r >= .14; k += " · " + ("đã qua 3 phiên và cao hơn giá chuông từ 3%: khả năng vọt thật khoảng một nửa" if u >= 3 and max(A[ch + 3:]) >= 1.03 * A[ch] else ("chuông mạnh (đóng trần, tiền trên 6 lần)" if tran and m > 6 else "chuông yếu (tiền chưa tới 1,5 lần)" if m < 1.5 and not tran else "chuông thường") + (f", là GIẢ nếu hai hoặc ba phiên sau đóng cửa dưới {gia((A[ch] + A[ch - 1]) / 2)}" if u < 3 else ""))
        return "GIỮ", f"{k}: ngừng quay, ôm hàng; hết nhịp nếu đóng cửa dưới {gia(top * (1 - ROI))}"
    if len(vot) >= 2 and con <= 10: return "GIỮ", f"còn {con} phiên hết quý, mã này {len(vot)}/{len(cu)} cuối quý gần nhất vọt từ 15%"
    if not im(n - 1): return "KHÔNG QUAY", "giá chưa nằm im: 20 phiên dao động trên 15%"
    if md < .2: return "KHÔNG QUAY", f"khớp giữa {vn(md, 2)} tỷ mỗi phiên, quá ít để quay"
    b = f"vùng mua quanh {gia(A[moc] * .95)} (−5%), bán lại đúng số đó từ hàng cũ quanh {gia(A[moc] * .95 * 1.05)}; đóng cửa từ {gia(A[moc] * (1 + BAT))} thì ngừng quay"
    return ("QUAY ĐƯỢC" if md < 2 else "QUAY YẾU"), b + ("" if md < 2 else ". Mã khớp từ 2 tỷ mỗi phiên: đo ra quay không chắc có lãi")
if __name__ == "__main__":
    U = {"User-Agent": "Mozilla/5.0"}; get = lambda u: json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=U), timeout=30).read())
    now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7); ds = [s.upper() for s in sys.argv[1:]]
    try: L = {x["sym"]: x for x in get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(ds))}
    except Exception: L = {}; print("không lấy được giá đang khớp, dùng giá đóng cửa gần nhất")
    def mot(s):
        try:
            q = sorted((x for x in get(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={now.date() - datetime.timedelta(days=400)}&endDate={now.date()}") if x.get("Close")), key=lambda x: x["Date"])
            A = [x["Close"] / (x.get("AdjRatio") or 1) for x in q]; V = [x["Volume"] * x["Close"] / 1e9 for x in q]; D = [x["Date"][:10] for x in q]; p = q[-1]["Close"]; l = L.get(s) or {}; lp, lot = float(l.get("lastPrice") or 0) * 1000, float(l.get("lot") or 0) * 10
            song = now.weekday() < 5 and now.hour >= 9 and lp > 0 and lot > 0 and D[-1] < now.date().isoformat()
            if song: A.append(A[-1] * lp / (float(l["r"]) * 1000)); V.append(lot * lp / 1e9); D.append(now.date().isoformat()); p = lp   # so với giá tham chiếu nên ngày chia quyền không báo nhầm
            if len(A) < 100: return f"{s}: chưa đủ 100 phiên"
            c = con_quy(now.date()); t, ly = xet(A, V, D, p, c, -2 if song else -1); t0 = xet(A[:-1], V[:-1], D[:-1], p * A[-2] / A[-1], c + 1)[0]   # trạng thái cuối phiên trước, để biết có vừa đổi không
            thap = float(l.get("lowPrice") or 0) * 1000 if song else 0; r0 = float(l["r"]) * 1000 if song else 0
            them = (f" · VỪA ĐỔI, phiên trước là {t0}" if t0 != t else "") + (f" · ĐÃ CHẠM VÙNG MUA {vn(r0 * .95 / 1000, 2)} hôm nay (thấp nhất {vn(thap / 1000, 2)}), bán lại hàng cũ quanh {vn(r0 * .95 * 1.05 / 1000, 2)}" if song and t0 == "QUAY ĐƯỢC" and 0 < thap <= r0 * .95 else "") + (" · đang trong phiên, chuông chỉ chắc khi đóng cửa" if song else "")
            return f"{s} {vn(p / 1000, 2)} ({D[-1][8:10]}/{D[-1][5:7]}{' đang khớp' if song else ' đóng cửa'}): {t} · {ly}{them}"
        except Exception as e: return f"{s}: KHÔNG LẤY ĐƯỢC SỐ, chưa kết luận ({type(e).__name__})"
    with ThreadPoolExecutor(6) as ex: print("\n".join(ex.map(mot, ds)))
