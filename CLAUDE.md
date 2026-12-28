# Ghi nhớ khi làm việc với kho này

Kho này công khai: không ghi tài liệu riêng, mật khẩu, khoá, số tài khoản vào đây.

## Sau mỗi lần kiểm định hoặc đổi luật: rà lại toàn bộ lỗ hổng, còn lỗi thì sửa và rà lại từ đầu, sạch mới báo kết quả

1. `python3 scripts/soat.py` phải ra "sạch": vốn quá to, quá nhỏ, lỗ quá mức cắt lỗ, trùng lệnh, ngày sai, số mã, tổng vốn, số trên trang lệch nhau.
2. `python3 scripts/check.py` phải ra "ổn".
3. Độ bền: 2016-21 và từ 2022, vốn 300 triệu / 1 tỷ / 2 tỷ, trượt giá nặng, lỡ 15% lệnh, mua trễ một phiên, đổi thứ tự mua, bỏ lần thắng lớn nhất.
4. Mua bán được thật: thanh khoản, phiên trần, phiên sàn, ngày nghỉ, ngừng giao dịch. Không dùng dữ liệu có sau lúc đặt lệnh.
5. Con số kiểm định lãi kép từ 1 tỷ lên hơn 15 tỷ: luôn hỏi kết quả có còn đúng với tài khoản thật không.
6. Luật trong `alert.py`, `page.html`, nhật ký và lời mô tả phải giống nhau. Mở trang trên màn hình điện thoại, đọc từng số như người dùng.
7. Gặp loại lỗi mới thì thêm vào `soat.py`. Mục nào chưa kiểm thì nói rõ. Không để chủ trang là người phát hiện lỗi.
8. Rà soát cả phần đọc tin, văn bản, bộ lọc, tin báo và trang, không chỉ lệnh. Phần nào chưa thử bằng dữ liệu thật thì coi như chưa rà.
   - Sửa `doctien.py` hoặc `scout.py`: chạy `python3 scripts/thu_tien.py` phải ra "đọc số tiền: ổn" và `python3 scripts/thu_doc.py` phải ra "đọc văn bản: ổn". Mỗi ca sót mới thì thêm vào đó.
   - Sửa `alert.py` hoặc tab Tín hiệu: giả lập đủ ngày mua, đang cầm (mua thêm, bán phần mua thêm, giữ), ngày bán.
   - Một nguồn dữ liệu lỗi không được làm mất cả bảng trên trang.
9. Mỗi mã đang cầm có một ô riêng, hiện đúng một việc: MUA THÊM, BÁN PHẦN MUA THÊM, hoặc GIỮ; tin điện thoại cũng tách từng mã (chủ trang yêu cầu 28/12/2026).
10. Tab Tín hiệu có mục Canh mua (mã thanh khoản thấp có văn bản chia tiền ≥10% giá): chỉ báo, không phải lệnh, không ghi sổ. Số tiền bất thường phải mở văn bản gốc kiểm trước khi tin.
11. Kiểm định là để đo bộ lọc, không để nhật ký đẹp. Lần nào cũng báo đủ: lệnh lãi, lệnh lỗ, và các mã tăng mạnh cùng thời gian mà bộ lọc bỏ lỡ, kèm lúc còn sớm nó bị chặn ở điều kiện nào. Bắt được nhiều mã hơn chỉ tính là tốt hơn khi lãi cả tài khoản tăng trên mọi mã, không chỉnh cho vừa vài mã đã biết.
12. **Chủ trang nhắc lại nhiều lần (28/12/2026), không được quên.** Kiểm định phải cho đủ mọi mã vào chạy, kể cả mã ít thanh khoản và mã chủ trang nêu tên. Chủ trang hỏi "sao mã này không có trong nhật ký" thì việc phải làm là chạy bộ lọc trên mọi mã có mã đó rồi báo số, không phải ngồi giải thích vì sao không có, cũng không trả lời "điền vào là làm đẹp nhật ký". Bộ lọc bắt được đúng lúc còn sớm thì là bộ lọc tốt hơn; không bắt được thì nói rõ chặn ở đâu và thử cách sửa. Nhật ký kiểm định khác sổ lệnh thật: chỉ sổ lệnh thật mới cấm điền lùi.
13. Thanh khoản trong kiểm định phải tính bằng giá gốc × khối lượng khớp của phiên đó, không dùng giá đã điều chỉnh cổ tức (lỗi 28/12/2026: có mã bị ghi thấp gần 4 lần nên bị xếp nhầm là khó mua).
14. Chủ trang bảo lưu hay nhớ điều gì thì ghi ngay vào tệp này trước khi làm việc khác, đẩy lên rồi mới báo đã lưu. Không để phải nhắc lần hai.
15. Học được điều gì thì phải tự đào tới cùng (chủ trang nhắc lại 28/12/2026): hiểu vì sao nó đúng → viết thành luật máy đo được → kiểm định trên mọi mã, ghép vào cả tài khoản → đạt thì trình chủ trang đưa vào máy, không đạt thì ghi lý do bỏ và tự nghĩ cách khác. Không dừng ở ghi chú hay mục để xem, không đợi nhắc.
16. **Mẫu kiểm định phải lấy cả lần hụt.** Đừng chỉ lấy đợt đã chia tiền thật, mã đã tăng thật. Ví dụ 28/12/2026: "đọc văn bản cổ tức lúc thị trường yếu" thử trên đợt đã chia thật thì tài khoản lên 34,9%/năm; lấy ngẫu nhiên mọi văn bản, chốt luật trước (44 lần) thì trung vị −0,7%, tài khoản còn 32,3%/năm, sụt −15,1%. **Đã loại, không đề nghị lại** nếu không có dữ liệu mới. Đoán sớm từ lãi chưa chia trong báo cáo tài chính (4.497 lần) cũng đã loại. **Mua khi văn bản chia tiền ≥10% giá: đã đo hết và đã loại 28/12/2026.** 3.625 văn bản từ 2016, 36 lần đủ điều kiện: mua ngay 28 lần, trung vị −1,1%, tài khoản 33,2 → 33,0%/năm; chờ hồi 5% chỉ 9 lần, 33,6%, bỏ 3 lệnh thắng lớn nhất còn 33,1%; mua phiên đầu mua được 35 lần, 33,4%, sụt sâu hơn (−12,6); giữ qua ngày chốt 31,8 đến 32,5%. Mục Canh mua chỉ để báo tin. Bài học: lượt đầu bỏ qua 197 văn bản vì đoán "công ty ít lãi để dành thì không chia lớn", sót đúng ca xấu VOC 28/02/2023 (chia 42% giá, một tuần sau hoãn). Không được loại văn bản nào khi chưa đọc.
17. **Tin cổ phiếu: phải đọc nội dung tài liệu gốc, không lọc theo tiêu đề** (chủ trang dặn nhiều lần, nhắc lại 28/12/2026). Tiêu đề chỉ dùng để tìm ra tài liệu. Chọn mã dựa vào con số bên trong: chia bao nhiêu, bằng tiền hay cổ phiếu, tiền lấy từ đâu, khi nào. Lọc tin họp theo tiêu đề đã thử (từ 2022: 291 lần, TB −2,6%), cộng thêm giá vượt đỉnh và nội bộ mua cũng không đạt: đừng thử lại.
18. **Không còn chức Giám đốc: "Não" (phiên Claude đang làm) chịu trách nhiệm cao nhất** (chủ trang quyết 28/12/2026). `team.py` chỉ dò và báo lỗi, không được tự ghi "ổn"; máy chạy đúng giờ chưa phải là làm đúng việc, phải kiểm nội dung (văn bản nói trả cổ tức tiền mà không thấy số, tệp hỏng, văn bản còn đọc bằng bản cũ → `scout.json` mục `sot`, `cu`). Sửa cách đọc trong `scout.py` thì tăng số bản `v` và kiểm sổ đã đọc có được đọc lại thật không (TMB 09/11/2026 từng kẹt ở 0 đồng vì 6 máy tìm sổ sai thư mục). Luật mua bán vẫn do chủ trang quyết.
19. **Chưa chạy xong thì không đưa số cho chủ trang** (chủ trang dặn 28/12/2026: "mắc gì vội"). Phải đọc, chạy hết mẫu (từ 98%), đủ 30 lần mua, soát xong lỗ hổng rồi mới gửi: danh sách từng lệnh lãi lỗ và một câu chốt nên dùng hay bỏ. Bài chấm phải tự từ chối in kết quả khi mẫu chưa đủ. `duyet.py` chặn theo `doc_du`, `soat_lo`, `so_lenh`.
20. **Sửa `scout.py` xong phải chạy cả dây chuyền tại chỗ trước khi đưa lên**: máy đọc (`ONLY=TMB,KSV SHARD=0/1 python3 scripts/scout.py /tmp/p/part_0.json`), gộp (`MERGE=/tmp/p`), rồi `team.py`. Chỉ thử từng hàm là chưa đủ (28/12/2026: gọi `num` trước khi khai báo, cả 6 máy hỏng và số TMB, CLM về 0). Đưa lên xong phải xem lượt chạy thật có xanh không.
21. **Sửa trang hoặc nhật ký xong phải soi mọi tab trước khi đưa lên**: `for w in 360 390 1280; do node scripts/soi_trang.js $w & done; wait`, cả ba phải ra "sach", rồi tự nhìn ảnh chụp như người đọc lần đầu. Không đợi chủ trang chỉ ra (28/12/2026: lệnh VIC mua 24/03/2025 bán 29/01/2026 hiện "24/03 → 29/01", nhìn như bán trước khi mua). Văn bản đã đọc tay thì ghi vào `data/doctay.json` để thôi nhắc.
22. **Số tiền cổ tức chỉ có một bộ đọc: `scripts/doctien.py`, và phải khớp hai cách ghi mới được dùng** (28/12/2026: DGW đọc nhầm phiếu bầu 100% thành cổ tức 10.000đ; phòng Đọc tài liệu lệch 84/185 văn bản nên đã bỏ). Số chưa chắc (tối đa, tiền hoặc cổ phiếu, đã trả một phần, chỉ một cách ghi) thì tự chuyển sang "Cần đọc tay"; đọc xong ghi vào `data/doctay.json` ({đường dẫn: {s, cash % mệnh giá, n}}). Gặp ca sai mới: thêm văn bản vào `data/de_thu.json.gz` trước, rồi mới sửa máy đọc, tăng `VER`. Giá trị khớp luôn tính bằng giá chưa điều chỉnh × khối lượng khớp.
23. **Trong phiên máy tự giữ nhịp** (28/12/2026: GitHub bỏ 7/8 số lượt hẹn giờ, có lúc im 60 phút): `phien.yml` gọi nối tiếp `update.yml` 5 phút/lần, giờ chờ tính ở `scripts/nhip.py`. Đừng quay lại kiểu hẹn */5.
24. **Kiểm tra độc lập: `python3 scripts/doclap.py`**, chạy ngoài GitHub theo tác vụ hẹn giờ của Claude, không dùng chung mã với bộ máy, chỉ đọc và báo. Sửa tệp này thì phải đưa số sai vào thử xem có bắt được không (giá lệch, giá trễ, sai ngày hoặc số tiền cổ tức, giá trị khớp sai).
25. **Đối chiếu phải lấy số ở trang Sở trước** (HOSE `api.hsx.vn`, HNX `hnx.vn`; chủ trang đã dặn nhiều lần, nhắc lại 28/12/2026). CafeF, FireAnt chỉ dùng khi Sở không lấy được, và phải nói rõ mã nào, vì sao. Không tắt kiểm tra chứng chỉ để vào trang Sở. Văn bản gốc HOSE lấy được: danh sách mã `l/api/v1/1/securities/stock`, tin từng mã `n/api/v1/1/news/securities/{id}/1`, tệp đính kèm `m/api/v1/1/mediafiles/1/{id tin}` rồi tải ở `staticfile.hsx.vn` (ảnh quét, phải nhận chữ). Trang HNX chưa vào được vì thiếu chứng chỉ trung gian.
26. **Không làm ẩu** (28/12/2026: sửa thẳng index.html, máy dựng lại từ khuôn cũ làm mất Canh mua, Danh sách chờ, ô từng mã; VN-Index lấy lúc 15:23 chưa chốt giá; vẫn trả lời "không có lỗi"). Sửa trang chỉ sửa `scripts/page.html` rồi chạy `python3 scripts/build_page.py`. Số đóng cửa chỉ dùng khi `scripts/chot.py` xác nhận khớp chỉ số của Sở. Trước khi nói "không có lỗi" hay "bản mới nhất": mở trang thật, xem ảnh cả 4 tab, đối chiếu từng mục chủ trang đã yêu cầu và so số giữa các mục, không chỉ dựa vào bộ kiểm tự động.

## Trước khi khuyên đổi luật: phải qua `scripts/duyet.py`

- Ghi kết quả luật cũ và luật mới vào một tệp JSON rồi chạy `python3 scripts/duyet.py <tệp>`. Chưa ra "ĐẠT" thì không khuyên, không hỏi chủ trang có đổi không; chỉ được nói "đang thử, chưa kết luận".
- Viết luật thử đúng như máy chạy thật trước khi đo, nhất là phiên nào được dùng để xét. Đã từng sai: 27/12/2026 xét VN-Index sớm một phiên, khuyên đổi luật mã dẫn rồi phải rút lại.
- Chủ trang không phải nhắc "backtest". Nếu họ phải nhắc thì bước này đã bị bỏ qua.

## Luật máy đang khoá (chủ trang chốt 28/12/2026)

- Không đổi luật mua bán, tỷ trọng, cắt lỗ. Chỉ được sửa lỗi. Danh sách và tiến độ: `python3 scripts/khoa.py`.
- Mở khoá khi đủ 30 lệnh thật đã đóng (mọi nhóm) và 2 đợt lãi đột biến thật đã đóng, và phải do chủ trang quyết. Chủ trang đòi đổi luật sớm hơn thì nhắc đang khoá, hỏi có mở khoá không rồi mới làm.
- Khi chấm phải nêu cả số lần mua khác nhau (cùng nhóm, mua cùng ngày tính một lần); nhóm nào ít lần quá thì ghi "chưa đủ để kết luận".
- Ý mới vẫn được kiểm định, nhưng để riêng, không đưa vào máy. Chủ trang đã mở khoá một lần ngày 28/12/2026 cho hai thay đổi (nhóm cuối quý 3 mã × 10% từ kỳ 31/3/2027; mua lúc sập tổng 30% tiền rảnh, mỗi mã tối đa 6%), rồi khoá lại.

## Luật chung

- Thước đo duy nhất là lãi của cả tài khoản và mức sụt sâu nhất. Không khuyên gì khi chưa có số kiểm định.
- Trang không hiện giao ban, KPI và bảng hiệu quả backtest (chủ trang bỏ 28/12/2026). `daily.py` vẫn ghi sổ ngầm mỗi phiên.
- Trang không có chú thích dài. Trả lời ngắn, tiếng Việt, đơn giản.
- Lệnh thật chỉ ghi từ lúc đã báo, không điền lùi, không xoá lệnh lỗ.
