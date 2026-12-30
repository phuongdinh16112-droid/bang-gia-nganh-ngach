---
name: ra-soat
description: Dùng khi sửa trang, sửa chương trình, sửa dữ liệu của kho bảng giá, trước khi commit, hoặc khi được hỏi có lỗi gì không.
---

# Rà soát trước khi nói xong

## Làm theo thứ tự
1. Nhìn chính con số trên trang, từng bảng: có vô lý với cột bên cạnh không, giấy tờ mới nhất nói gì.
2. Tìm mọi chỗ cùng kiểu sai, cả mã hiện thừa lẫn mã bị bỏ sót.
3. Sửa ở gốc. Trang chỉ sửa `scripts/page.html` rồi `python3 scripts/build_page.py`.
4. `check.py` "ổn", `soat.py` "sạch", `khoa.py` "luật chưa bị đổi", trả lại `data/risk.json`.
5. Có đổi trang: `node scripts/soi_trang.js` với 360, 390, 1280 đều "sach", rồi tự nhìn ảnh.
6. Chạy giả cả ngày mai và ngày phải bán.
7. Lỗi mới thì thêm phép kiểm để máy tự bắt lần sau.

## Chỗ hay sai
- Máy báo sạch chưa phải là hết lỗi; chỗ chưa kiểm thì nói rõ.
- Đổi luật xong phải rà mọi lệnh đang mở và mọi bạn trong máy.
- Không in bí mật, tên kênh báo tin, thông tin riêng vào kho.

## Tự chấm (30/12/2026)
6/10. Máy kiểm tốt; vẫn có lỗi do chủ trang phát hiện trước.

Luật gốc ở CLAUDE.md; khác nhau thì theo CLAUDE.md.
