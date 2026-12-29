# Danh sách 111 mã theo 18 nhóm ngành ngách. 29/12/2026 thêm 17 mã cùng ngành khớp từ 1 tỷ mỗi phiên (và TD6 cho đủ họ than); không thêm UEM, OIL vì đang bị cảnh báo.
G = {"Than": ["TVD", "NBC", "THT", "HLC", "MDC", "CST", "TMB", "CLM", "TD6"], "Cao su tự nhiên": ["GVR", "PHR", "DPR", "DRI", "TRC", "TNC"], "Cảng biển": ["GMD", "VSC", "PHP", "SGP", "CDN", "DVP", "VGR", "DXP", "CQN"], "Vận tải biển": ["HAH", "VOS", "PVT", "VTO", "VIP", "GSP", "PVP"], "Phân bón & hóa chất": ["DPM", "DCM", "BFC", "LAS", "DGC", "CSV", "DDV", "PLC"], "Thủy sản": ["VHC", "ANV", "IDI", "FMC", "MPC", "ACL"], "Dệt may & sợi": ["TCM", "MSH", "STK", "TNG", "GIL", "ADS", "VGT"], "Đường mía": ["SBT", "LSS", "QNS", "SLS"], "Nhựa": ["BMP", "NTP", "AAA", "VTZ", "TDP", "PCH"], "Khu công nghiệp": ["KBC", "IDC", "SZC", "BCM", "LHG", "SIP", "VGC"], "Điện tái tạo & thủy điện": ["GEG", "HDG", "REE", "VSH", "SBA", "PC1", "VCP"], "Dầu khí": ["PVS", "PVD", "BSR", "PVC", "PVB", "GAS", "PLX"], "Gỗ": ["PTB", "GDT", "TTF", "ACG"], "Dịch vụ hàng không": ["ACV", "SCS", "AST", "NCT", "SGN"], "Chăn nuôi": ["DBC", "BAF", "HAG", "MML", "HPA"], "Dược phẩm": ["DHG", "IMP", "DBD", "DMC", "TRA"], "Đá & VLXD": ["KSB", "DHA", "VLB", "NNC", "HT1", "CTI"], "Danh mục theo dõi": ["PCB", "VEC", "AMS"]}
SYMS = [s for v in G.values() for s in v]
SECTOR = {s: k for k, v in G.items() for s in v}
UA = {"User-Agent": "Mozilla/5.0"}

# Ngày nghỉ sàn (như trang và alert.py) và cộng/trừ phiên giao dịch
HOL = {'2026-01-01', '2026-02-16', '2026-02-17', '2026-02-18', '2026-02-19', '2026-02-20', '2026-04-27', '2026-04-30', '2026-05-01', '2026-09-01', '2026-09-02', '2026-11-24',
       '2027-01-01', '2027-02-04', '2027-02-05', '2027-02-08', '2027-02-09', '2027-02-10', '2027-04-16', '2027-04-30', '2027-05-03', '2027-07-27', '2027-09-02', '2027-09-03', '2027-11-24'}
def add_sess(a, k):
    import datetime
    d = datetime.date.fromisoformat(str(a)[:10]); s = 1 if k > 0 else -1; n = 0
    while n != k:
        d += datetime.timedelta(days=s)
        if d.weekday() < 5 and d.isoformat() not in HOL: n += s
    return d.isoformat()

# Giá dùng được từ bảng VPS (nghìn đồng). VGR 29/12/2026: đầu phiên một lệnh 100 cổ khớp 180,4 (trần), trong khi mua cao nhất 145,1 và bán thấp nhất 173,9.
# Khớp dưới 1.000 cổ mà giá nằm ngoài giá mua/bán đang chờ quá 2%, hoặc mua/bán cách nhau trên 5% và giá lệch tham chiếu trên 3%, thì không tin: lấy tham chiếu, kẹp trong khoảng mua/bán.
def gia_that(q):
    r, p = float(q.get("r") or 0), float(q.get("lastPrice") or 0)
    try: b, a = float(str(q.get("g1")).split("|")[0]), float(str(q.get("g4")).split("|")[0])
    except ValueError: b = a = 0   # đang ATO/ATC
    if p > 0 and r > 0 and 0 < b < a and float(q.get("lot") or 0) * 10 < 1000 and (p > a * 1.02 or p < b * .98 or (a > b * 1.05 and abs(p / r - 1) > .03)): return min(max(r, b), a)
    return p or r
