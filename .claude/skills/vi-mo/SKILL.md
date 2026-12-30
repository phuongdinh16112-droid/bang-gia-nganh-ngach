---
name: vi-mo
description: Dùng khi hỏi về lãi suất, tỷ giá, tín dụng, lạm phát, giá dầu, Fed, GDP, hay tin kinh tế ảnh hưởng thế nào tới một mã hoặc thị trường chứng khoán Việt Nam.
---

# Vĩ mô chạm vào công ty

## Làm theo thứ tự
Vĩ mô không trả lời "VN-Index lên hay xuống", mà trả lời "lãi của công ty này đổi bao nhiêu".
1. Tiền rẻ hay đắt, ở kỳ hạn nào: qua đêm, một tháng, ba tháng. Nhìn kèm tín dụng so với huy động, tỷ giá.
2. Do mùa vụ hay thiếu thật: căng trước Tết là thường, sau Tết còn căng mới là thiếu.
3. Chạm vào dòng nào của báo cáo: `python3 scripts/mo.py MÃ`, đọc dòng NHẠY.
4. Vào sổ quý nào: hàng tồn giá cũ còn bao lâu, nợ đến hạn tính lại lãi ngày nào.
5. Giá đã trả chưa: so với dòng GIÁ ĐANG TIN.

## Chỗ hay sai
- Đứt ở bước nào thì dừng, không nhảy thẳng từ tin tới mã.
- Đã đo và không đạt: ngành theo pha kinh tế, dầu giảm mua nhựa lốp hàng không, hàng hoá lúc lãi ở đáy.
- `python3 scripts/tien.py`: dấu hiệu tiền quay lại, chỉ để đọc.
- `python3 scripts/vay.py`: mỗi quý xem người mua cổ phiếu đang vay nhiều tới đâu, chỉ để đọc.
- Thứ tự: thị trường chung → ngành (`python3 scripts/nganh.py`) → mã (`mo-ma`). Nói rõ số nào khớp, số nào ngược nhau.
- Dầu Brent lần đầu từ 100 USD: 7/9 lần VN-Index giảm sau 120 phiên, ít lần nên chỉ là lời nhắc đọc lại thị trường và mã vay nhiều.
- `python3 scripts/pha.py`: chu kỳ đang ở pha nào. Tên pha không đoán được hướng VN-Index (đo 51 quý).

## Tự chấm (30/12/2026)
5/10. Nối được tin với số của công ty; chưa có lời đoán vĩ mô nào tới hạn chấm.

Luật gốc ở CLAUDE.md; khác nhau thì theo CLAUDE.md.
