Backtest bot VN30F1M bằng chính mã bot (live_core.js + paper_engine.js trong kho vn30f-signal-bot).
1. Tải dữ liệu: python3 dl.py derivative VN30F1M 1 m1.json; python3 dl.py index VN30 5 ix5.json; python3 dl.py derivative VN30F2M 1 f2.json
2. Chép paper_engine.js, live_core.js, config.json, td-hist.json của bot vào cùng thư mục.
3. node bt.js 2025-01-01 2025-12-31 '{"cost":0.9}'   ·   bash grid.sh 'ten={"cost":0.9}'  (mỗi năm bắt đầu lại 500tr)
Không có hệ số S&P 500 (không có lịch sử). DNSE thiếu nến 1 phút tháng 4–9/2023.
