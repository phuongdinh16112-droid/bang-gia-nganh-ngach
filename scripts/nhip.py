# Giữ nhịp cập nhật trong phiên (phien.yml). "dem": in danh sách lượt cần chạy tới hết phiên; "<giây>": chờ tới nhịp kế tiếp, hết phiên thì in nghi=1.
import datetime, json, os, sys, time, urllib.request
VN = datetime.timezone(datetime.timedelta(hours=7)); now = lambda: datetime.datetime.now(VN)
MO, HET = 8 * 60 + 25, 15 * 60 + 5   # 8:25 (trước giờ báo lệnh 8:30) tới 15:05
def phut(t): return t.hour * 60 + t.minute
def nhip(m, n): return 900 if 11 * 60 + 35 <= m < 12 * 60 + 55 else n   # nghỉ trưa: 15 phút/lần
def dem(t, thu=0):
    if thu: return list(range(1, min(thu, 5) + 1))
    m = phut(t)
    return [] if t.weekday() > 4 or m >= HET else list(range(1, (HET - max(m, MO)) // 5 + 2))
def cho(t, at, n):   # số giây phải chờ; None = hết phiên
    m = phut(t)
    if t.weekday() > 4 or m >= HET: return None
    if m < MO: return min(1500, (MO - m) * 60)   # tối đa 25 phút mỗi lượt, lượt sau chờ tiếp
    return max(0, min(900, nhip(m, n) - (t - at).total_seconds()))
if __name__ == "__main__":
    if sys.argv[1] == "dem":
        print("ds=" + json.dumps(dem(now(), int(os.environ.get("THU") or 0)))); sys.exit()
    n = int(sys.argv[1])
    try: at = datetime.datetime.fromisoformat(json.load(urllib.request.urlopen("https://raw.githubusercontent.com/" + os.environ["GITHUB_REPOSITORY"] + "/main/data/quotes.json", timeout=20))["at"].replace("Z", "+00:00"))
    except Exception as e: print("không đọc được giờ cập nhật cuối:", e, file=sys.stderr); at = now() - datetime.timedelta(seconds=n / 2)
    if at.tzinfo is None: at = at.replace(tzinfo=datetime.timezone.utc)
    if n < 300: time.sleep(5); print("nghi=0"); sys.exit()   # chạy thử
    s = cho(now(), at, n)
    if s is None: print("nghi=1")
    else: print(f"chờ {s:.0f} giây", file=sys.stderr); time.sleep(s); print("nghi=0")
