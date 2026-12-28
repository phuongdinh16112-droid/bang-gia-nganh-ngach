# Giá đóng cửa đã chốt chưa: so VN-Index của nguồn lịch sử với chỉ số Sở truyền qua VPS (mã 10 = VNINDEX). Chưa khớp thì chưa tính, lượt sau chạy lại.
# 28/12/2026: 15:23 nguồn lịch sử còn ghi 1.552,82 (chưa có đợt ATC), giá chốt là 1.556,94; máy tính một lần rồi giữ số sai cả ngày.
import json, datetime, urllib.request
def chot(ngay, px, now=None, idx=None):
    now = now or datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)
    if ngay != now.date().isoformat(): return True   # phiên cũ: đã chốt từ lâu
    if now.hour * 100 + now.minute < 1500: return False
    try:
        q = idx or json.load(urllib.request.urlopen(urllib.request.Request("https://bgapidatafeed.vps.com.vn/getlistindexdetail/10", headers={"User-Agent": "Mozilla/5.0"}), timeout=20))[0]
        if abs(float(q["cIndex"]) - px) < 0.02: return True
        print(f"giá đóng cửa chưa chốt: nguồn {px}, Sở {q['cIndex']}"); return False
    except Exception as e: print("không so được chỉ số Sở", e); return now.hour >= 17   # Sở không trả lời: đợi tới 17:00
def fa(ngay):   # VN-Index đóng cửa phiên đó theo FireAnt
    try: return {r["Date"][:10]: float(r["Close"]) for r in json.load(urllib.request.urlopen(urllib.request.Request(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol=VNINDEX&startDate={ngay}&endDate={ngay}", headers={"User-Agent": "Mozilla/5.0"}), timeout=30))}.get(ngay) or 0
    except Exception: return 0
