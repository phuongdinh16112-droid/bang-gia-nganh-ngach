# Phân loại tin gốc (tiêu đề công bố thông tin của doanh nghiệp / sở) thành chất xúc tác đón sóng, dùng chung cho Phân tích và backtest
import re
_BUY = re.compile(r"(đã mua|đăng ký mua|mua vào)", re.I)
_ORG = re.compile(r"(quỹ|capital|fund|CĐL|cổ đông lớn|công ty|tập đoàn|ngân hàng|chứng khoán|investment|holding|limited|ltd|tổng công ty|nhà đầu tư)", re.I)
_PERSON = re.compile(r"\b(ông|bà|chủ tịch|tổng giám đốc|tgđ|phó|thành viên|người nội bộ|kế toán trưởng|giám đốc)\b", re.I)
_SELL = re.compile(r"(đã bán|đăng ký bán|thoái vốn|chuyển nhượng.{0,30}cổ phiếu)", re.I)
_ESOP = re.compile(r"ESOP|người lao động|lựa chọn", re.I)
_NOT = re.compile(r"trái phiếu|chứng quyền|kết quả giao dịch|không thực hiện|hủy|chưa mua|không mua hết|chuyển nhượng quyền mua", re.I)
_BON = re.compile(r"cổ phiếu thưởng|trả cổ tức bằng cổ phiếu|tăng vốn.{0,40}vốn chủ sở hữu|quyền mua cổ phiếu|chào bán.{0,50}cổ đông hiện hữu|bán ưu đãi|tỷ lệ \d+:\d+", re.I)
_CASH = re.compile(r"(trả|tạm ứng|chi trả) cổ tức.{0,40}(bằng )?tiền", re.I)
_AMT = re.compile(r"\(?([\d.]{3,6})\s*(?:đ|đồng)\s*/\s*(?:cp|cổ phiếu)", re.I)
_STRAT = re.compile(r"nhà đầu tư chiến lược|cổ đông chiến lược|hợp tác chiến lược|đối tác chiến lược|sáp nhập|hợp nhất|M&A|niêm yết.{0,25}(HOSE|Sở giao dịch chứng khoán TP)|chuyển.{0,20}sang (HOSE|niêm yết)", re.I)
_BAD = re.compile(r"(diện|bị) (cảnh báo|kiểm soát|hạn chế giao dịch|tạm ngừng)|hủy niêm yết|xử phạt|truy thu|khởi tố|thua lỗ", re.I)
def official(s, t):   # chỉ tin gốc: doanh nghiệp tự công bố ("S: ...") hoặc sở giao dịch
    return t.startswith(s + ":") or t.startswith(("HOSE:", "HNX:", "VSDC:", "SGDCK"))
def tags(s, t):
    """-> list (tag, điểm, mô tả ngắn) cho một tiêu đề"""
    if not official(s, t) or _NOT.search(t): return []
    out = []
    if _BUY.search(t) and not _SELL.search(t):
        if _ESOP.search(t): out.append(("esop", 0.5, "lãnh đạo mua ESOP"))
        elif _ORG.search(t) and not _PERSON.search(t.split(":", 1)[-1][:12]): out.append(("org", 2, "tổ chức/cổ đông lớn mua"))
        elif _PERSON.search(t): out.append(("ins", 1, "nội bộ mua"))
    elif _SELL.search(t) and (_ORG.search(t) or _PERSON.search(t)) and "đăng ký" in t.lower(): out.append(("sell", -1, "cổ đông lớn/nội bộ đăng ký bán"))
    if _BON.search(t): out.append(("bon", 1.5, "thưởng/quyền mua"))
    if _CASH.search(t):
        m = _AMT.search(t); a = None
        if m:
            try: a = float(m.group(1).replace(".", ""))
            except ValueError: a = None
        out.append(("cash", 1, f"cổ tức tiền {a:,.0f}đ/cp".replace(",", ".") if a else "cổ tức tiền", ) + ((a,) if a else ()))
    if _STRAT.search(t) and not re.search(r"địa giới|địa chỉ|đơn vị hành chính|tỉnh|xã|phường", t, re.I): out.append(("strat", 1.5, "đối tác chiến lược/M&A/lên HOSE"))   # sáp nhập tỉnh/xã: không phải M&A
    if _BAD.search(t): out.append(("bad", -2, "cảnh báo/xử phạt"))
    return out
