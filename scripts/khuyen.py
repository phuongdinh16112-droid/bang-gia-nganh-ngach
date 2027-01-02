# Chặn khuyến nghị làm ẩu (chủ trang dặn 29/12/2026, CLAUDE.md luật 29): mã Não canh mua phải có đủ tám bước trong data/khuyen.json, kèm kiểu động cơ (loai) và điều giá chưa trả, mắt yếu nhất (chua) từ 30/12/2026, mỗi bước ghi BẰNG CHỨNG, không ghi "đã làm".
# Thiếu bước, quá 45 ngày, hoặc chưa tự tìm chỗ sai (sai) thì máy không gửi tin "CANH MUA" và check.py báo lỗi. Chạy: python3 scripts/khuyen.py [MÃ]
import json, os, sys, datetime
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
B = {"doc": "đọc tin gốc", "trao": "trao đổi với chủ trang", "tich": "phân tích báo cáo", "luan": "suy luận vì sao", "loai": "nhận dạng kiểu động cơ", "chua": "điều giá chưa trả và mắt xích yếu nhất", "mach": "mạch từ tầng trên: tiền, chu kỳ, ngành chạm mã này ở dòng nào, tầng nào làm lý do chết, chung nguyên nhân với mã nào đang giữ", "moc": "ngày mốc, và sau mốc ai còn mua lại", "ra": "cần mấy phiên để bán hết", "sau": "đào sâu lý do ngược lại", "kiem": "kiểm định nguồn thứ hai", "bt": "backtest", "tk": "thống kê", "sai": "tự tìm chỗ sai, chỗ chưa kiểm"}
def rj(f):
    try: return json.load(open(os.path.join(D, f)))
    except Exception: return {}
def thieu(s, hom=None):   # danh sách bước còn thiếu của một mã; rỗng là đủ
    x = rj("khuyen.json").get(s)
    if not x: return ["chưa có hồ sơ"]
    o = [t for k, t in B.items() if len(str(x.get(k) or "").strip()) < 15]
    hom = hom or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).date()
    if (hom - datetime.date.fromisoformat(x["d"])).days > 45: o.append("hồ sơ quá 45 ngày, phải đọc lại")
    return o
from nao import hv   # mức hoà vốn đã tính phí
DU = 5   # mức tin phải hơn hoà vốn ít nhất 5 điểm: ước lượng của Não thường lệch cỡ đó
def loi(): return [f"{x['s']} canh mua mà thiếu bước: {', '.join(t)}" for x in rj("nao.json").get("t") or [] if x.get("ok") and x["st"] == "canh" for t in [thieu(x["s"])] if t] + [f"{x['s']} canh mua mà xác suất Não ({x.get('xn')}%) chưa hơn mức hoà vốn {hv(x):.0f}% đủ {DU} điểm" for x in rj("nao.json").get("t") or [] if x.get("ok") and x["st"] == "canh" and not (x.get("xn") or 0) >= hv(x) + DU]
def quy(d):   # ngày Não đọc -> báo cáo quý mới nhất lúc đó, báo cáo ra sau khi hết quý khoảng 20 ngày
    d = datetime.date.fromisoformat(d) - datetime.timedelta(days=20); q = (d.month - 1) // 3
    return f"Q{q or 4}/{d.year if q else d.year - 1}"
def y(s, q=None, ngay=None):   # Não nói gì về mã này: "mua" (đang canh mua và đủ tám bước), "thôi" (đã đọc, bảo chờ hoặc bỏ), "chưa" (chưa đọc). Bạn nào nhắn điện thoại cũng phải hỏi hàm này
    # q: báo cáo quý đang xét, ngay: ngày văn bản đang xét; Não đọc trước báo cáo hay văn bản đó thì coi như chưa đọc
    n = rj("nao.json"); t = [x for x in n.get("t") or [] if x["s"] == s and x["st"] in ("canh", "giữ")]
    if any(x.get("ok") for x in t): return "mua" if not thieu(s) else "chưa"
    L = t + [x for x in (n.get("doc") or []) + (rj("ykien.json").get("m") or []) if x["s"] == s]
    return "thôi" if any((not q or (x.get("q") or quy(x["d"])) == q) and (not ngay or x["d"] >= ngay) for x in L) else "chưa"
if __name__ == "__main__":
    if len(sys.argv) > 1:
        for s in sys.argv[1:]: print(s, "đủ tám bước" if not thieu(s) else "CHƯA ĐƯỢC KHUYÊN, thiếu: " + ", ".join(thieu(s)))
    else: print(loi() or "ổn")
