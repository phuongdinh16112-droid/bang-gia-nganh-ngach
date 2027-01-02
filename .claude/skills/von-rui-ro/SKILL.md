---
name: von-rui-ro
description: Dùng khi hỏi mua bao nhiêu tiền, chia vốn, cắt lỗ ở đâu, có vay không, đang giữ mã lỗ thì làm gì, bán được không.
---

# Tiền và rủi ro

## Làm theo thứ tự
1. Tiền mua = số nhỏ nhất trong ba: vốn × 2% ÷ % cắt lỗ; trần của nhóm (5% với mã Não canh); 10% giá trị khớp mỗi phiên × 3 phiên.
2. Đếm nguyên nhân chung, không đếm số mã. Hai mã cùng nhà đi sát nhau là một lệnh.
3. Tính trường hợp xấu bằng mức cắt cộng 10–15 điểm. Mã mỏng: hỏi cần mấy phiên để ra hết.
4. Mức hoà vốn = (giá mua − giá cắt + phí) ÷ (giá chốt − giá cắt). Tin không cao hơn mức này thì chỉ theo dõi.
5. Đang lỗ từ 10%: `python3 scripts/am10.py`, mổ lại trong ngày.

## Chỗ hay sai
- Lỗ 10% bán ngay đã thử nhiều kiểu, đều lỗ hơn. Phải đọc rồi mới quyết.
- Giá khớp cuối không phải giá bán được.
- Không ghi giá, số lượng, vị thế riêng của chủ trang lên kho.

## Tự chấm (30/12/2026)
7/10. Phần này đo nhiều nhất: 30.489 lần vào lệnh.

Luật gốc ở CLAUDE.md; khác nhau thì theo CLAUDE.md.

**Đồ thị chỉ để biết đang đứng đâu** (đo 02/01/2027, 5.655 lần): phá đỉnh, đợi 3 phiên xác nhận, chạm vùng nhiều lần, thủng đáy lần hai đều không thành lợi thế. `mo.py` in dòng CẤU TRÚC GIÁ. Giá cắt nằm trên đáy gần nhất thì dễ bị quét: mua ít lại hoặc bỏ, không kéo giá cắt lại gần cho vừa tiền (đây là lý lẽ, chưa đo).
