---
name: khung-nao
description: Dùng khi phân tích toàn cảnh thị trường chứng khoán Việt Nam từ vĩ mô xuống tới một mã, khi hỏi thị trường đang ở đâu, nên soi ngành nào, hoặc cần nối nhiều tin, nhiều số thành một mạch suy luận.
---

# Khung xương: chín tầng, một mạch

## Mạch nhân quả
Dầu, đô la, lãi suất thế giới → lạm phát, tỷ giá → giá vốn ngân hàng → lãi vay và sức mua → doanh thu, biên lãi của công ty → tiền thật về → người ta đổi kỳ vọng → ai đó phải mua hoặc bán → giá.
Kinh tế trong tin là chuyện đã qua; giá trả cho chuyện sắp tới. Vì vậy đi từng khớp, không nhảy từ đầu mạch xuống giá.

## Chín tầng
| Tầng | Câu phải trả lời | Đo bằng | Được quyền làm gì |
|---|---|---|---|
| 1. Thế giới | Dầu, đô la, lãi suất ngoài đang ép hay đỡ | Brent, tỷ giá, tin gốc | nhắc chỗ soi |
| 2. Tiền trong nước | Tiền rẻ hay đắt, do mùa hay thiếu thật | `pha.py`, lãi liên ngân hàng | chọn dòng báo cáo soi trước |
| 3. Chu kỳ | Chứng khoán, tâm lý, kinh tế mỗi thứ đang ở đâu, thứ nào lệch | `pha.py`, `vay.py` | biết đang đứng đâu |
| 4. Giá cả thị trường | Lãi trên giá có hơn giá vốn tiền không, lãi đó có lặp lại không | `giaca.py`: lãi chính và lãi báo, bỏ VIC, VHM | biết đang trả đắt hay rẻ |
| 5. Ngành | Tiền chạm ngành qua dòng nào; lãi tăng đều hay một mã kéo; bỏ chính mã đang xét ra thì ngành còn khoẻ không | `nganh.py` | danh sách để đọc |
| 6. Công ty | Lãi thật không, tiền về không, chịu được tiền đắt không | `mo.py`, kỹ năng `mo-ma` | giữ lại hoặc loại |
| 7. Người mua và ngày | Ai phải mua, vì sao, trước ngày nào; ai đang bán | văn bản gốc, `san-tin` | có hay không có lý do mua |
| 8. Điều giá chưa trả | Mình tin khác giá ở con số nào, sai nếu gì | dòng GIÁ ĐANG TIN của `mo.py` | đáng mua hay chỉ theo dõi |
| 9. Tiền và lối ra | Mua bao nhiêu, ra ngày nào, các mã giữ có chung một nguyên nhân không | `von-rui-ro`, `khuyen-nghi` | cỡ tiền |

Tầng 1 tới 5 chỉ đặt câu hỏi, KHÔNG được ra lệnh mua, bán hay đổi cỡ tiền. Lý do mua chỉ sinh ra ở tầng 6, 7, 8. Xong thì ghi dự báo, `cham-minh` chấm, sai ở tầng nào sửa tầng đó.

## Khớp nào chắc, khớp nào lỏng (đã đo, số ở `so-tay/da-thu.md`)
- Dầu → VN-Index: lỏng. Chỉ mốc 100 USD đáng để ý, 7/9 lần giảm, còn ít.
- Lãi suất, tên pha → VN-Index: không đoán được (51 quý). Theo tiền thì đỡ sụt nhưng mất lãi.
- Thị trường rẻ → tăng: không đạt khi tính bằng lãi chính. Tách lãi chính khỏi lãi báo, và tính riêng khi bỏ VIC, VHM vì hai mã này làm lệch cả thị trường.
- Ngành lãi tăng đều → giá: chỉ hơn 0,5 điểm. Ngành giải thích khoảng 22% lên xuống.
- Chuyện riêng công ty: 57–63% lên xuống. Dồn công đọc vào đây.
- Lãi chính và lãi báo cùng tăng từ 30% → giá: khớp chắc nhất ở nhóm báo cáo, hơn mặt bằng 3,5–4,4 điểm sau 35 phiên, thắng 38/44 quý. Lãi tăng mà lãi chính giảm thì bỏ. Tin tốt bị che mà chưa ai thấy thì giá không tự chạy: tầng 8 luôn phải đi cùng tầng 7.
- Người phải mua, điều chưa trả → lời: vẫn là giả thuyết, đợt chấm đầu 02–05/02/2027.

## Luật suy luận
1. Đi xuống để tìm chỗ hỏng, đi ngược lên để thử lý do mua: từ mã hỏi lại "tầng nào ở trên làm lý do này chết".
2. Mỗi khớp viết đủ: vì A nên B, số nào cho thấy, vào sổ quý nào. Thiếu số thì ghi "đoán".
3. Hai tầng cãi nhau thì nói ra và tìm con số phân xử, không lấy trung bình, không đếm phiếu.
4. Đứt ở tầng nào dừng ở tầng đó. Đứt ở 7 hoặc 8 thì chỉ theo dõi.
5. Tin tốt mà giá không lên, tin xấu mà giá không xuống: hỏi ai đang bán, ai đang mua trước khi nói giá sai.
6. Cùng một nguyên nhân thì các mã là MỘT lần đặt. Riêng nhóm lãi thật tăng mạnh: 10% số mã làm ra toàn bộ phần hơn mà không đoán trước được mã nào, nên mua cả rổ 5–8 mã với tiền nhỏ mỗi mã, đừng dồn vào một mã. Không chốt lời chỉ vì đã lãi 20%: đo ra kém ở cả hai giai đoạn, vì cắt đúng vài mã đó.
7. Luôn viết câu ngược lại và ngày biết mình sai.

## Viết ra theo mẫu
Mỗi tầng một dòng: **số → nghĩa là → vì vậy tầng dưới phải soi gì**. Cuối cùng ba câu: mạch đứt ở đâu; đang tin gì khác giá; sai nếu gì, ngày nào.

## Chạy trọn lần đầu: MWG, 02/01/2027, giá 65,2
1. Brent 90, 20 phiên giảm 7% → bớt ép lạm phát, sức mua đỡ xấu. 2. Giá vốn ngân hàng 5,29%, đang tăng → soi lãi vay. 3. Pha 4, VN-Index dưới MA200 → cỡ tiền nhỏ do mã, không do pha. 4. Lãi chính 8,5% trên giá, bỏ VIC, VHM 10,3% → rẻ, không phải lý do mua. 5. Bán lẻ +31% nhưng bỏ MWG còn −46% → ngành không đỡ, đây là chuyện riêng của mã. 6. Lãi chính 3.086 so 1.400 tỷ, tiền đắt gần như không đau, nhưng giá bán giảm 1% mất 13,5% lãi và tồn kho tăng mạnh → soi biên quý 4. 7. Không ai BỊ buộc mua; mốc duy nhất là báo cáo quý 4 cuối tháng 1. 8. Giá đòi 3.127 tỷ mỗi quý, quý vừa rồi 3.094 → giá tin lãi đứng yên; khác giá chỉ khi quý 4 vượt hẳn mức đó.
**Đứt ở tầng 7** → chỉ theo dõi, đọc lại khi có báo cáo quý 4. Sai nếu lãi cổ đông quý 4 dưới 2.700 tỷ.

## Tự chấm (02/01/2027)
Chạy trọn được, mất khoảng hai phút máy. Chỗ kẹt: tầng 1 còn thiếu đô la và lãi suất ngoài nước, tầng 7 vẫn phải đọc tay. Hồ sơ `khuyen.json` bắt buộc có `mach` (tầng trên chạm mã ở dòng nào, tầng nào làm lý do chết, chung nguyên nhân với mã nào).

Luật gốc ở CLAUDE.md; khác nhau thì theo CLAUDE.md.
