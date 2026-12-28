# Thử phần đọc văn bản sớm (early_docs.py) bằng hồ sơ thật đã từng bị sót. Sửa early_docs.py thì phải chạy: python3 scripts/thu_doc.py
# Mỗi ca: trang công bố, số tiền phải đọc ra (đồng/cp). Gặp ca sót mới thì thêm vào đây.
import os, sys, time
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ".")
s = open("early_docs.py").read()
exec(s[:s.index("# Lịch sử cổ tức")] + s[s.index("DIVW = "):s.index("DONE = re.compile")].replace('open(CACHE_F, "w")', 'open(os.devnull, "w")'))
PC = {}; OCR_END = time.time() + 600
B = "https://cafef.vn/du-lieu/"
CA = [("TMB tài liệu họp", B + "TMB-3017653/tmb-tai-lieu-hop-dai-hoi-dong-co-dong.chn", True, 24141),
      ("TMB nghị quyết", B + "TMB-3033827/tmb-nghi-quyet-dai-hoi-dong-co-dong-bat-thuong-nam-2026.chn", True, 24141),
      ("KSV nghị quyết", B + "KSV-3043809/ksv-nghi-quyet-dai-hoi-dong-co-dong-bat-thuong-lan-2-nam-2026.chn", True, 1713),
      ("CLM nghị quyết", B + "CLM-3028187/clm-nghi-quyet-dai-hoi-dong-co-dong-bat-thuong-nam-2026.chn", True, 25409),
      ("CMD tạm ứng", B + "CMD-3039078/cmd-nghi-quyet-hoi-dong-quan-tri-chot-danh-sach-co-dong-chi-tra-tam-ung-co-tuc-dot-2-nam-2026-bang-tien.chn", False, 1600)]
CHU = [("24.141,88 đồng/cổ phiếu", [24141]), ("cash dividend per share VND 24,141.88", [24141]), ("1.713,43 đồng/01 cổ phiếu", [1713]), ("900đ/cp", [900]), ("1.234.567 đồng/cổ phiếu", []), ("trả bằng tiền: 254,0932% trên vốn điều lệ", [25409]), ("mệnh giá 10.000 đồng/cổ phiếu", [])]
loi = [f"chữ: {a} ra {exact(a)}" for a, b in CHU if exact(a) != b]
def go(c):
    r = read_doc(c[1], "2026-12-28", c[2]); a = r["amt"]; return "văn bản sớm", c, max(set(a), key=a.count) if a else 0
S = {"__name__": "thu", "__file__": os.path.abspath("scout.py"), "sys": sys}   # phòng săn tin (scout.py): cùng hồ sơ, đọc bằng cách riêng
z = open("scout.py").read()
exec(z[:z.index("SHARD, MERGE =")] + z[z.index("def get("):z.index("try:   # toàn thị trường")] + z[z.index("HAVE = all"):z.index("# đọc trước tài liệu")], S)
CS = [(n, u, 0, v) for n, u, _, v in CA] + [
    ("ICN nghị quyết (1,000 đồng)", B + "ICN-3043420/icn-nghi-quyet-hoi-dong-quan-tri-tam-ung-co-tuc-dot-2-nam-2026-bang-tien.chn", 0, 1000), ("FIC nghị quyết (bản tiếng Anh)", B + "FIC-3044076/fic-nghi-quyet-hoi-dong-quan-tri-tam-ung-co-tuc-nam-2026.chn", 0, 300), ("BCM trả bằng cổ phiếu", B + "BCM-3045015/bcm-nghi-quyet-hdqt-ve-ngay-chot-danh-sach-co-dong-de-thuc-hien-quyen-tra-co-tuc-nam-2025-bang-co-phieu.chn", 0, 0)]
def gs(c): return "săn tin", c, int(S["read"](c[1])["cash"] * 100 + 1e-6)
with ThreadPoolExecutor(4) as ex:
    for f_ in [ex.submit(go, c) for c in CA] + [ex.submit(gs, c) for c in CS]:
        ten, c, a = f_.result()
        ok = abs(a - c[3]) <= 1; print("đúng" if ok else "SAI", ten, "·", c[0], "cần", c[3], "đọc ra", a, flush=True)
        if not ok: loi.append(f"{ten} {c[0]}")
print("đọc văn bản: ổn" if not loi else "đọc văn bản LỖI: " + "; ".join(loi)); sys.exit(bool(loi))
