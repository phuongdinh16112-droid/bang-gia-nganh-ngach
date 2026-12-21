# Bảng giá ngành ngách

Bảng theo dõi 94 cổ phiếu ngành ngách Việt Nam, chia 18 nhóm ngành: % thay đổi, dòng tiền so với trung bình 20 phiên, tín hiệu lan tỏa (mã dẫn sóng kéo cả nhóm), điểm mua · cắt lỗ · chốt lời, và tin tức & ngày GDKHQ.

Xem: https://phuongdinh16112-droid.github.io/bang-gia-nganh-ngach/

## Dữ liệu cập nhật thế nào

GitHub Actions (`.github/workflows/update.yml`) tự chạy:

- **Giá** (FireAnt): mỗi 5 phút từ 9:00 đến 15:00, thứ 2–6. Lịch của GitHub có thể trễ vài phút.
- **Tin** (CafeF): mỗi 30 phút trong phiên và lúc 8:30 sáng.
- **Điểm mua, cắt lỗ, chốt lời**: tính lại lúc 8:30 sáng từ các phiên đã đóng cửa (MA20/đỉnh 20 phiên, ATR14).

Muốn cập nhật ngay: tab **Actions** → "Cập nhật giá và tin" → **Run workflow**.

## Sửa danh sách mã

Sửa `scripts/groups.py`, rồi chạy tay workflow một lần để tính lại.

Chỉ để tham khảo, không phải khuyến nghị đầu tư.
