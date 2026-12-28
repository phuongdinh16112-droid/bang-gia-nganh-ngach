# Cổng duyệt luật mới: chưa ra "ĐẠT" thì không được khuyên chủ trang đổi luật.
# python3 scripts/duyet.py ket_qua.json · {"loai": "sua" hoặc "them", "cu": {mục: [lãi 16-21, sụt, lãi 22+, sụt, lãi cả, sụt]}, "moi": {...}, "xac_nhan": {...}}
import json, sys
MUC = {"goc": "vốn 1 tỷ", "truot": "trượt giá nặng", "v300": "vốn 300 triệu", "v2ty": "vốn 2 tỷ", "tre": "mua trễ một phiên", "lo": "lỡ lệnh ngẫu nhiên",
       "bo_lon": "bỏ lệnh hoặc đợt lãi lớn nhất của nhóm được sửa", "tham_so_1": "đổi thông số lên", "tham_so_2": "đổi thông số xuống"}
XN = {"doc_du": "đã đọc, chạy hết mẫu (từ 98%), không lấy kết quả giữa chừng", "soat_lo": "đã soát lỗ hổng: tài liệu đọc ra 0, mã thiếu giá, ngày GDKHQ thiếu", "dung_ngay": "luật thử xét đúng phiên mà máy thật sẽ xét", "cho_lenh_moi": "sau khi bỏ một lệnh, đã thử cả cách đợi rồi tìm lại", "khong_nhin_truoc": "phá giá sau ngày T, lệnh tới T không đổi"}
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
    return loi + [f"chưa xác nhận: {n}" for k, n in XN.items() if x.get(k) is not True]
if __name__ == "__main__":
    l = duyet(json.load(open(sys.argv[1]))); print(("ĐẠT, nhưng luật đang khoá: chỉ ghi lại, chưa đưa vào máy" if __import__("khoa").khoa() else "ĐẠT") if not l else "KHÔNG ĐẠT\n- " + "\n- ".join(l)); sys.exit(bool(l))
