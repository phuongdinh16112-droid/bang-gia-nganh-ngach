# Bảng "Cổ tức sắp tới": mã nào vừa có giấy tờ mới mà chưa đọc (từ 29/12/2026, sau khi bỏ sót nghị quyết CAP ngày 30/11).
# python3 scripts/cotuc.py → liệt kê văn bản mới hơn ngày đã xem ("xem" trong data/cotuc.json). Đọc bản gốc xong thì sửa số tiền, ngày và "xem" trong sổ đó. Chỉ đọc, không đổi lệnh.
import datetime as D, json, os, re, urllib.request
from concurrent.futures import ThreadPoolExecutor
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"); rj = lambda f: json.load(open(os.path.join(H, f)))
K = re.compile(r"nghị quyết|cổ tức|đại hội|đhđcđ|đhcđ|khởi tố|kiểm soát|cảnh báo|tạm ứng", re.I); BO = re.compile(r"người có liên quan|hạn mức tín dụng|kiểm toán|con dấu", re.I)
def tin(s, tu):
    o = {}
    for c in (0, 1, 2, 3, 4, 5):
        h = urllib.request.urlopen(urllib.request.Request(f"https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx?symbol={s}&floorID=0&configID={c}&PageIndex=1&PageSize=30&Type=2", headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8", "ignore")
        for x in re.findall(r"<li.*?</li>", h, re.S):
            t = re.sub(r" +", " ", re.sub(r"<.*?>|\s+", " ", x)).strip(); m = re.match(r"(\d\d)/(\d\d)/(\d{4})", t)
            if m and K.search(t) and not BO.search(t) and (d := f"{m[3]}-{m[2]}-{m[1]}") > tu: o[t[17:].strip()[:150]] = d
    return sorted(((d, t) for t, d in o.items()), reverse=True)
def main():
    C, S = rj("cotuc.json"), rj("signals.json"); han = (D.date.today() + D.timedelta(days=190)).isoformat(); cu = (D.date.today() - D.timedelta(days=60)).isoformat()
    M = sorted({c["s"] for c in S.get("big") or [] if c.get("fc") and c["fc"]["mid"] <= han and c["fc"]["d"] / c["px"] >= .05} | {f["s"] for f in S.get("fc") or [] if f["d"] / f["px"] >= .05} | set(C))
    def w(s):
        try: return s, tin(s, C.get(s, {}).get("xem", cu)), None
        except Exception as e: return s, [], type(e).__name__
    n = 0
    for s, L, e in ThreadPoolExecutor(4).map(w, M):
        if e: print(f"{s}: chưa kiểm được ({e})"); n += 1
        elif L: n += 1; print(f"{s}: phải đọc" + ("" if s in C else " (chưa có trong sổ)")); [print("   ", d, t) for d, t in L[:5]]
        elif s not in C: print(f"{s}: chưa đọc nghị quyết nào, số tiền đang là đoán"); n += 1
    print(f"soi {len(M)} mã, {n} mã phải xem" if n else f"soi {len(M)} mã: không có văn bản mới")
if __name__ == "__main__": main()
