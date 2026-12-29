# Thử Săn tin (scout.py, doctien.py) tải và đọc hồ sơ thật từng bị sót. Sửa hai file đó thì phải chạy: python3 scripts/thu_doc.py
# Mỗi ca: trang công bố, số tiền phải đọc ra (đồng/cp). Gặp ca sót mới thì thêm vào đây.
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ".")
B = "https://cafef.vn/du-lieu/"
CA = [("TMB tài liệu họp", B + "TMB-3017653/tmb-tai-lieu-hop-dai-hoi-dong-co-dong.chn", True, 24141),
      ("TMB nghị quyết", B + "TMB-3033827/tmb-nghi-quyet-dai-hoi-dong-co-dong-bat-thuong-nam-2026.chn", True, 24141),
      ("KSV nghị quyết", B + "KSV-3043809/ksv-nghi-quyet-dai-hoi-dong-co-dong-bat-thuong-lan-2-nam-2026.chn", True, 1713),
      ("CLM nghị quyết", B + "CLM-3028187/clm-nghi-quyet-dai-hoi-dong-co-dong-bat-thuong-nam-2026.chn", True, 25409),
      ("CMD tạm ứng", B + "CMD-3039078/cmd-nghi-quyet-hoi-dong-quan-tri-chot-danh-sach-co-dong-chi-tra-tam-ung-co-tuc-dot-2-nam-2026-bang-tien.chn", False, 1600)]
loi = []
S = {"__name__": "thu", "__file__": os.path.abspath("scout.py"), "sys": sys}   # phòng săn tin (scout.py): cùng hồ sơ, đọc bằng cách riêng
z = open("scout.py").read()
exec(z[:z.index("SHARD, MERGE =")] + z[z.index("def get("):z.index("try:   # toàn thị trường")] + z[z.index("HAVE = all"):z.index("# đọc trước tài liệu")], S)
EP = {"CST họp theo công văn 7788 của TKV", "KSV nghị quyết"}
CS = [("CST họp theo công văn 7788 của TKV", B + "CST-3016157/cst-nghi-quyet-hoi-dong-quan-tri-to-chuc-dai-hoi-dong-co-dong-bat-thuong-nam-2026.chn", 0, 0)] + [(n, u, 0, v) for n, u, _, v in CA] + [
    ("ICN nghị quyết (1,000 đồng)", B + "ICN-3043420/icn-nghi-quyet-hoi-dong-quan-tri-tam-ung-co-tuc-dot-2-nam-2026-bang-tien.chn", 0, 1000), ("FIC nghị quyết (bản tiếng Anh)", B + "FIC-3044076/fic-nghi-quyet-hoi-dong-quan-tri-tam-ung-co-tuc-nam-2026.chn", 0, 300), ("MVB nghị quyết (17.074 là giá trị sổ sách, cổ tức ở tệp sau)", B + "MVB-3046388/mvb-nghi-quyet-dai-hoi-dong-co-dong-bat-thuong-nam-2026.chn", 0, 340), ("MKP phát hành cho nhân viên (15.000 là giá bán)", B + "MKP-3044842/mkp-nghi-quyet-hdqt-trien-khai-phuong-an-phat-hanh-co-phieu-theo-chuong-trinh-lua-chon-cho-nguoi-lao-dong-nam-2026.chn", 0, 0),
    ("IDV tài liệu họp (25% gồm 15% tiền, 10% cổ phiếu)", B + "IDV-3047145/idv-tai-lieu-hop-dai-hoi-dong-co-dong.chn", 0, 1500),
    ("SFC nghị quyết (18%/VĐL, bản quét mất dấu)", "https://cafef.vn/du-lieu/SFC-3048781/sfc-bien-ban-hop-va-nghi-quyet-dhdcd-thuong-nien-nam-2026.chn", 0, 1800),
    ("BCM trả bằng cổ phiếu", B + "BCM-3045015/bcm-nghi-quyet-hdqt-ve-ngay-chot-danh-sach-co-dong-de-thuc-hien-quyen-tra-co-tuc-nam-2025-bang-co-phieu.chn", 0, 0)]
def gs(c): r = S["read"](c[1]); return f"săn tin (khớp {r['ch']} cách{', nghi: ' + r['ng'] if r['ng'] else ''})", c, int(r["cash"] * 100 + 1e-6), r.get("ep", "")
with ThreadPoolExecutor(4) as ex:
    for f_ in [ex.submit(gs, c) for c in CS]:
        ten, c, a, e = f_.result()
        ok = abs(a - c[3]) <= 1; print("đúng" if ok else "SAI", ten, "·", c[0], "cần", c[3], "đọc ra", a, flush=True)
        if not ok: loi.append(f"{ten} {c[0]}")
        if bool(e) != (c[0] in EP): print("SAI ai buộc chia", c[0], e[:120]); loi.append("ai buộc chia " + c[0])   # CST ghi công văn 7788, KSV ghi Kết luận 466 và công văn 7370 của TKV; các hồ sơ còn lại không có
r = S["read"](B + "LDG-786355/ldg-nghi-quyet-dhdcd-thong-qua-phuong-an-phat-hanh-co-phieu-de-tra-co-tuc.chn", "LDG", "2016-08-03", "LDG: Nghị quyết ĐHĐCĐ thông qua phương án phát hành cổ phiếu để trả cổ tức")   # tệp CafeF không có: phải tự sang Sở HOSE lấy bản gốc
ok = r.get("ngu") == "HOSE" and not r["hong"]; print("đúng" if ok else "SAI", "lấy ở Sở HOSE khi CafeF hỏng"); loi += [] if ok else ["không sang được Sở HOSE"]
print("đọc văn bản: ổn" if not loi else "đọc văn bản LỖI: " + "; ".join(loi)); sys.exit(bool(loi))
