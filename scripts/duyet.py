# Cổng duyệt luật mới: chưa ra "ĐẠT" thì không được khuyên chủ trang đổi luật.
# python3 scripts/duyet.py ket_qua.json · {"loai": "sua" hoặc "them", "cu": {mục: [lãi 16-21, sụt, lãi 22+, sụt, lãi cả, sụt]}, "moi": {...}, "xac_nhan": {...}, "van_ban": true/false, "mau": {...}}
import json, sys
MUC = {"goc": "vốn 1 tỷ", "truot": "trượt giá nặng", "v300": "vốn 300 triệu", "v2ty": "vốn 2 tỷ", "tre": "mua trễ một phiên", "lo": "lỡ lệnh ngẫu nhiên",
       "bo_lon": "bỏ lệnh hoặc đợt lãi lớn nhất của nhóm được sửa", "tham_so_1": "đổi thông số lên", "tham_so_2": "đổi thông số xuống"}
XN = {"doc_du": "đã đọc, chạy hết mẫu (từ 98%), không lấy kết quả giữa chừng", "soat_lo": "đã soát lỗ hổng: tài liệu đọc ra 0, mã thiếu giá, ngày GDKHQ thiếu", "dung_ngay": "luật thử xét đúng phiên mà máy thật sẽ xét", "cho_lenh_moi": "sau khi bỏ một lệnh, đã thử cả cách đợi rồi tìm lại", "khong_nhin_truoc": "phá giá sau ngày T, lệnh tới T không đổi"}
# Ý dựa vào văn bản, tin, sự kiện ("van_ban": true) phải kèm "mau". Chỉ lần CHƯA TỪNG XEM GIÁ mới được dùng để xét đậu.
MAU = {"hat": "số khởi tạo ngẫu nhiên, ghi trước khi chạy", "can_lay": "số văn bản cần lấy, ghi trước khi chạy", "da_lay": "số văn bản đã lấy", "chua_xem": "số lần mua ở nhóm chưa từng xem giá",
       "hon_ro": "phần hơn VN-Index cùng số ngày giữ (điểm %), nhóm chưa từng xem", "doi_chung": "số lần mua ở mẫu đối chứng (lúc điều kiện không có)", "hon_doi_chung": "phần hơn mẫu đối chứng (điểm %)",
       "so_thang": "số tháng khác nhau có lệnh", "nguong_ty": "mức khớp dùng để xét đậu (tỷ)", "moc": "ngày lấy VN-Index để xét điều kiện", "doc_sai": "số đọc sai trong 30 văn bản mở tay"}
def mau(d):
    if d.get("van_ban") is False: return []
    if d.get("van_ban") is not True: return ["chưa ghi van_ban: ý này có dựa vào văn bản, tin, sự kiện không (true/false)"]
    m = d.get("mau") or {}
    t = [f"mẫu thiếu: {n}" for k, n in MAU.items() if (not isinstance(m.get(k), str) if k == "moc" else isinstance(m.get(k), bool) or not isinstance(m.get(k), (int, float)))]
    dn = m.get("doi_nhe")
    if not (isinstance(dn, list) and len(dn) >= 3 and all(isinstance(z, (int, float)) and not isinstance(z, bool) for z in dn)): t.append("mẫu thiếu: doi_nhe, phần hơn VN-Index khi mua muộn 5 phiên, giữ ngắn hơn, giữ dài hơn (từ 3 số)")
    if t: return t
    if min(dn) <= 0: t.append(f"mẫu: đổi nhẹ ngày mua hoặc số phiên giữ là hết lãi ({min(dn)}), kết quả chưa chắc")
    if m["da_lay"] != m["can_lay"]: t.append(f"mẫu: lấy {m['da_lay']} văn bản, đã hẹn {m['can_lay']}. Không lấy thêm hay bớt sau khi thấy số")
    if m["chua_xem"] < 30: t.append(f"mẫu: nhóm chưa từng xem giá mới có {m['chua_xem']} lần, dưới 30: CHƯA KẾT LUẬN, chấm tiếp bằng văn bản mới")
    if m["hon_ro"] <= 0: t.append("mẫu: nhóm chưa từng xem không hơn VN-Index")
    if m["doi_chung"] < m["chua_xem"]: t.append("mẫu: đối chứng ít hơn nhóm được thử")
    if m["hon_doi_chung"] <= 0: t.append("mẫu: không hơn đối chứng, điều kiện không có ích")
    if m["so_thang"] < 12: t.append(f"mẫu: lệnh chỉ rơi vào {m['so_thang']} tháng, dưới 12")
    if m["nguong_ty"] < 1: t.append("mẫu: phải xét đậu ở mức khớp từ 1 tỷ, mức thấp hơn chỉ để tham khảo")
    if m["moc"] != "ngay_van_ban": t.append("mẫu: VN-Index phải lấy giá đóng cửa ngày ra văn bản (moc = ngay_van_ban)")
    if m["doc_sai"] > 3: t.append(f"mẫu: đọc sai {m['doc_sai']}/30 văn bản, quá 3")
    return t
SAI, SUT, TRAN = 0.3, 0.5, 15   # kém tới 0,3 điểm lãi coi như bằng · luật sửa: sụt sâu thêm tối đa 0,5 điểm · nhóm thêm mới: cả tài khoản sụt không quá 15%
def duyet(d):   # "loai": "sua" (sửa luật có sẵn) hoặc "them" (thêm một nhóm lệnh, luôn làm sụt sâu hơn đôi chút)
    loi, cu, moi, x, them = [], d.get("cu", {}), d.get("moi", {}), d.get("xac_nhan", {}), d.get("loai") == "them"
    for k, n in MUC.items():
        a, b = cu.get(k), moi.get(k)
        if not (isinstance(a, list) and isinstance(b, list) and len(a) == len(b) == 6): loi.append(f"chưa thử: {n}"); continue
        for i, g in ((0, "2016-21"), (2, "từ 2022")):
            if round(a[i] - b[i], 2) > SAI: loi.append(f"{n}: lãi {g} giảm {a[i]} → {b[i]}")
        if (b[5] < -TRAN) if them else round(a[5] - b[5], 2) > SUT: loi.append(f"{n}: sụt quá sâu {a[5]} → {b[5]}")
        if k == "goc" and round(max(b[0] - a[0], b[2] - a[2]), 2) <= SAI: loi.append(f"lãi thêm không đáng kể: {a[0]} → {b[0]}, từ 2022 {a[2]} → {b[2]}")
    if not isinstance(d.get("so_lenh"), int) or d["so_lenh"] < 30: loi.append("chưa đủ 30 lần mua, chưa được kết luận")
    if not isinstance(d.get("so_cach"), int): loi.append("chưa ghi so_cach: đã thử tất cả bao nhiêu cách cho ý này")
    return loi + mau(d) + [f"chưa xác nhận: {n}" for k, n in XN.items() if x.get(k) is not True]
if __name__ == "__main__":
    l = duyet(json.load(open(sys.argv[1]))); print(("ĐẠT, nhưng luật đang khoá: chỉ ghi lại, chưa đưa vào máy" if __import__("khoa").khoa() else "ĐẠT") if not l else "KHÔNG ĐẠT\n- " + "\n- ".join(l)); sys.exit(bool(l))
