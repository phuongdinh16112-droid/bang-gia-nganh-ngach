# Cổng duyệt luật mới: chưa ra "ĐẠT" thì không được khuyên chủ trang đổi luật.
# python3 scripts/duyet.py ket_qua.json · {"cu": {mục: [lãi 16-21, sụt, lãi 22+, sụt, lãi cả, sụt]}, "moi": {...}, "xac_nhan": {...}}
import json, sys
MUC = {"goc": "vốn 1 tỷ", "truot": "trượt giá nặng", "v300": "vốn 300 triệu", "v2ty": "vốn 2 tỷ", "tre": "mua trễ một phiên", "lo": "lỡ lệnh ngẫu nhiên",
       "bo_lon": "bỏ lệnh lãi lớn nhất của nhóm được sửa", "tham_so_1": "đổi thông số lên", "tham_so_2": "đổi thông số xuống"}
XN = {"dung_ngay": "luật thử xét đúng phiên mà máy thật sẽ xét", "cho_lenh_moi": "sau khi bỏ một lệnh, đã thử cả cách đợi rồi tìm lại", "khong_nhin_truoc": "phá giá sau ngày T, lệnh tới T không đổi"}
def duyet(d):
    loi, cu, moi, x = [], d.get("cu", {}), d.get("moi", {}), d.get("xac_nhan", {})
    for k, n in MUC.items():
        a, b = cu.get(k), moi.get(k)
        if not (isinstance(a, list) and isinstance(b, list) and len(a) == len(b) == 6): loi.append(f"chưa thử: {n}"); continue
        for i, g in ((0, "2016-21"), (2, "từ 2022")):
            if b[i] < a[i]: loi.append(f"{n}: lãi {g} giảm {a[i]} → {b[i]}")
        if b[5] < a[5] - 0.05: loi.append(f"{n}: sụt sâu hơn {a[5]} → {b[5]}")
        if k == "goc" and not (b[0] > a[0] and b[2] > a[2]): loi.append("lãi phải hơn ở cả hai giai đoạn")
    return loi + [f"chưa xác nhận: {n}" for k, n in XN.items() if x.get(k) is not True]
if __name__ == "__main__":
    l = duyet(json.load(open(sys.argv[1]))); print("ĐẠT" if not l else "KHÔNG ĐẠT\n- " + "\n- ".join(l)); sys.exit(bool(l))
