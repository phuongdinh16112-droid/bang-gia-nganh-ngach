---
name: mo-ma
description: Dùng khi nhờ phân tích, mổ xẻ, đọc báo cáo tài chính của một mã cổ phiếu Việt Nam, hoặc hỏi mã này tốt không, rẻ hay đắt.
---

# Mổ doanh nghiệp

## Làm theo thứ tự
1. Tra kết luận cũ: `grep -noE ".{0,150}MÃ.{0,300}" so-tay/*.md`, rồi `python3 scripts/mo.py MÃ`.
2. Năm phút tìm cái giết mã: kiểm toán, lãi một lần, tiền không về, nợ đến hạn, ai đang phải bán. Chết ở đây thì dừng.
3. Dòng "không khớp", "phải đọc" thì mở PDF công ty nộp.
4. Xếp kiểu theo bảng trong CLAUDE.md. Không xếp được thì không mua.
5. Viết đủ bảy ý của luật 28. Giá đang tin điều gì, mình tin khác ở con số nào.
6. Ghi kết luận vào `data/ketluan.json` và `so-tay/ma.md`. "Chờ" phải kèm số và ngày.

## Chỗ hay sai
- Rẻ không phải lý do mua: phải trả lời vì sao rẻ.
- "Đầu tư ngắn hạn" chưa chắc là tiền gửi; tiền trong bảng chưa chắc là tiền dư.
- Đổi kết luận thì phải nói tin mới nào làm đổi.

## Tự chấm (30/12/2026)
6/10. Đọc kỹ và bắt được lỗi số; chưa chứng minh được là chọn mã có lời, đợt chấm đầu 02–05/02/2027.

Luật gốc ở CLAUDE.md; khác nhau thì theo CLAUDE.md.
