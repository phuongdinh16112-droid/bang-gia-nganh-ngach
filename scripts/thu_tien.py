# Đề kiểm bộ đọc số tiền cổ tức (doctien.py): văn bản thật từng bị đọc sai. Chạy vài giây, không cần mạng: python3 scripts/thu_tien.py
# ok = 1: phải đọc đúng số và được dùng. ok = 0: số không chắc (tối đa, tiền hoặc cổ phiếu, đã trả một phần, phiếu bầu 100%...), máy không được dùng.
# Gặp ca sai mới thì thêm văn bản đó vào data/de_thu.json.gz rồi mới sửa máy đọc.
import gzip, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import doctien
sai = []
for x in json.load(gzip.open("data/de_thu.json.gz", "rt")):
    c = doctien.parse(x["t"])[0]; k, ng = doctien.chac(x["t"], c); dung = bool(c) and k >= 2 and not ng
    if "bon" in x and abs(doctien.parse(x["t"])[1] - x["bon"]) > .1: sai.append(f"{x['s']} {x['d']}: thưởng cổ phiếu đọc {doctien.parse(x['t'])[1]:g}%, đúng là {x['bon']:g}%")
    if dung != bool(x["ok"]) or (x["ok"] and abs(c - x["so"]) > .02): sai.append(f"{x['s']} {x['d']}: đọc {c:g}%, khớp {k} cách, nghi '{ng}', cần {'dùng ' + str(x['so']) if x['ok'] else 'chặn'}")
HOI_ = [("Lợi nhuận sau thuế : 48.615.680.107 - Tỷ lệ chia cỗ tức : 50% Các chỉ tiêu trích Quỹ đầu tư phát triển", True),   # BAX 11/2021: không ghi tiền hay cổ phiếu, phải nhắc đọc tay
        ("Thông qua tỷ lệ chỉ trả cỗ tức năm 2020 là 50%/vốn điều lệ, tạm ứng cỗ tức của năm 2020", True),   # BDG 12/2020
        ("Theo đó, tỷ lệ chỉ trả cổ tức bằng cổ phiếu dự kiến là 10% trên vốn điều lệ", False)]   # AGG 11/2021
for t, k in HOI_:
    if doctien.hoi_(t) != k: sai.append(f"nhắc đọc tay sai: {t[:60]}")
if doctien.parse("Thông qua phương án chuyển đổi chia cổ tức năm 2020 với tỷ lệ 12% từ hình thức chi trả bằng tiền mặt sang hình thức chi trả bằng cổ phần như sau")[0]: sai.append("ITD 11/2021: đã đổi sang trả cổ phiếu mà vẫn tính là tiền")
CHU = [("Tỷ lệ trả cổ tức bằng tiền: 9% mệnh giá (01 cổ phiếu được nhận 900 đồng)", 9, 1), ("Thông qua chia cổ tức bằng tiền mặt 100,00% 0,00% 0,00%", 0, 0), ("Tạm ứng cổ tức bằng tiền tỷ lệ 25% (2.500 đồng/cổ phiếu)", 25, 1),
       ("Chi trả cổ tức bằng tiền tỷ lệ tối đa 12% (01 cổ phiếu được nhận 1.200 đồng)", 12, 0), ("Đại hội không thông qua việc chia cổ tức bằng tiền tỷ lệ 20% (2.000 đồng/cổ phiếu)", 20, 0), ("trả cổ tức 40% (4.000 đồng/cổ phiếu) bằng tiền mặt hoặc bằng cổ phiếu", 40, 0)]
for t, so, ok in CHU:
    c = doctien.parse(t)[0]; k, ng = doctien.chac(t, c)
    if (bool(c) and k >= 2 and not ng) != bool(ok) or (ok and abs(c - so) > .02): sai.append(f"câu '{t[:60]}': đọc {c:g}%, khớp {k}, nghi '{ng}'")
for t in ("Chỉ cổ tức cho cổ đông 90%/VĐL 84,5 tỷ 76.050.000.000 (Trong đó: 47%/VĐL bằng tiền mặt, 43%/VĐL bằng cổ phiếu thưởng", "Xin ý kiến ĐHĐCĐ thực hiện chia cổ tức 20% bằng tiền hay mua vào cổ phiếu quỹ"):
    if not doctien.parse(t)[0] and not doctien.hoi_(t): sai.append(f"sót im lặng, không nhắc đọc tay: {t[:70]}")
print("đọc số tiền: ổn" if not sai else "đọc số tiền LỖI:\n" + "\n".join(sai)); sys.exit(bool(sai))
