# Công cụ kiểm định

Bản sao công cụ đo và backtest, cất ngày 30/12/2026. Chép cả thư mục ra chỗ nháp rồi chạy ở đó, đừng chạy trong kho. Bản cất này CHƯA chạy lại từ đầu: lần đầu dùng phải dựng dữ liệu rồi chạy bản chuẩn, ra đúng số chuẩn mới được đo biến thể.

- Dựng dữ liệu: `xz -dk ms1.json.xz ms1r.json.xz`; `mkdir ohlc fin gtk533 raw30`; `getoh.py` → `ohlc/`; `getfin.py`, `getfin2.py` → `fin/`; `tai533.py`, `tai535.py` → `gtk533/`; `sg3.py` (nếu cần) → `sg3.json`. `raw30/MÃ.json` là giá gốc từ `Companies/HistoricalQuotes` của FireAnt, chưa có lệnh tải riêng: viết lại theo cách `rl30.py` đọc. Tải tối đa 8 luồng.
- Cả tài khoản: `OMP_NUM_THREADS=1 OP='{"nhip":["M",50,0,1],"dl":0}' OUTF=x.json python3 eng539.py x 0`. Số chuẩn 30/12/2026: 33,1%/năm, sụt sâu nhất −17,9%.
- Đo sự kiện so với rổ cùng ngày mua: theo khung của `hoi589.py`, `chay606.py`.
- `cd428.py`: hàm `G(url)` tải trang CafeF. `gui510.py MÃ`: tải và đọc ảnh báo cáo quý 3.
- Soi trang: `ngay360.js`, `bu429.js`, `mai500.js <giờ ISO> <png> <rộng>` (cần máy chủ cổng 8341), `mua501.js <png> <rộng>`, `tab483.js`, `chup496.js <url> <png> <rộng>`.
- **Dùng cái này trước (02/01/2027):** `tk_tai.py` rồi `tk.py`, tính cả tài khoản từ nhật ký trong vài giây, 33,3%/năm và −18,6% (bản chuẩn 33,1 và −17,9), tương quan 0,99. Chỉ thử được cỡ tiền, trượt giá, lỡ lệnh, tiền rảnh; không thử được cách chọn mã mới. `eng539.py` không chạy lại được vì bản cất thiếu thư mục `bn1/` (đầu vào nhóm cổ tức).
