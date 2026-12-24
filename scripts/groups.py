# Danh sách 94 mã theo 18 nhóm ngành ngách.
G = {"Than": ["TVD", "NBC", "THT", "HLC", "MDC", "CST", "TMB", "CLM"], "Cao su tự nhiên": ["GVR", "PHR", "DPR", "DRI", "TRC", "TNC"], "Cảng biển": ["GMD", "VSC", "PHP", "SGP", "CDN", "DVP", "VGR"], "Vận tải biển": ["HAH", "VOS", "PVT", "VTO", "VIP", "GSP"], "Phân bón & hóa chất": ["DPM", "DCM", "BFC", "LAS", "DGC", "CSV"], "Thủy sản": ["VHC", "ANV", "IDI", "FMC", "MPC", "ACL"], "Dệt may & sợi": ["TCM", "MSH", "STK", "TNG", "GIL", "ADS"], "Đường mía": ["SBT", "LSS", "QNS", "SLS"], "Nhựa": ["BMP", "NTP", "AAA"], "Khu công nghiệp": ["KBC", "IDC", "SZC", "BCM", "LHG", "SIP"], "Điện tái tạo & thủy điện": ["GEG", "HDG", "REE", "VSH", "SBA", "PC1", "VCP"], "Dầu khí thượng nguồn": ["PVS", "PVD", "BSR", "PVC", "PVB"], "Gỗ": ["PTB", "GDT", "TTF", "ACG"], "Dịch vụ hàng không": ["ACV", "SCS", "AST", "NCT", "SGN"], "Chăn nuôi": ["DBC", "BAF", "HAG", "MML"], "Dược phẩm": ["DHG", "IMP", "DBD", "DMC", "TRA"], "Đá & VLXD": ["KSB", "DHA", "VLB"], "Danh mục theo dõi": ["PCB", "VEC", "AMS"]}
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
