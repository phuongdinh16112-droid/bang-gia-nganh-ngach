# Cùng nhà: một công ty chia tiền lớn thì soi ngay mọi công ty cùng công ty mẹ (CLAUDE.md điều 27, bước 2 và 3). Chỉ liệt kê cho Não đọc, không phải tín hiệu mua.
# python3 scripts/cung_nha.py        → tự lấy mã có văn bản chia tiền từ 10% giá trong 60 ngày (data/scout.json)
# python3 scripts/cung_nha.py TMB    → soi nhà của mã này
# python3 scripts/cung_nha.py tat_ca → soi mọi công ty có nhà nước nắm từ 50%, kèm công bố 90 ngày gần nhất (khoảng 1 phút; chạy sau mỗi mùa báo cáo và mỗi tối thứ Sáu)
# Lãi treo phải trừ tài sản thuế hoãn lại: đó là lãi trên giấy, không chia được (MDC 29/12/2026: 63 tỷ lãi treo chính là 63 tỷ thuế hoãn lại, biên bản đại hội 24/4/2026).
# Ghi data/nha.json: {"at": ngày quét cổ đông, "me": {mã: [công ty mẹ, %]}, "soi": {công ty mẹ: {"d": ngày soi, "goi": mã gợi ra, "ma": [...]}}}
import datetime, html, json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from review import rows, last, vn
F = "data/nha.json"; T = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
TREO, QUY = "302011101", "3020108"   # lãi các năm trước chưa chia · quỹ đầu tư phát triển
NN = r"(?i)UBND|ủy ban nhân dân|^Bộ |kinh doanh vốn nhà nước|than - khoáng sản|hóa chất việt nam|năng lượng quốc gia|dầu khí|khí việt nam|điện lực|phát điện|dệt may|cao su việt nam|xăng dầu|petrolimex|thép việt nam|xi măng|lắp máy|hàng hải việt nam|dược việt nam|đường sắt|lương thực|sông đà|thuốc lá|xuất bản giáo dục|cấp nước|phát triển nhà và đô thị|hạ tầng đô thị|viễn thông|bưu chính|hàng không việt nam|quân đội|dầu việt nam"
CB = re.compile(r"(?i)cổ tức|tạm ứng|bất thường|phân phối|hoàn nhập|thoái|thanh tra|lấy ý kiến|khởi tố|tạm giam|bị bắt|từ chối kiểm toán")
def cong_bo(s):   # công bố 90 ngày gần nhất có thể là cớ chia tiền, hoặc là lý do phải tránh
    try: t = urllib.request.urlopen(urllib.request.Request(f"https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx?symbol={s}&floorID=0&configID=0&PageIndex=1&PageSize=30&Type=2", headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read().decode("utf-8", "replace")
    except Exception: return ["chưa lấy được công bố"]
    lo = (T - datetime.timedelta(days=90)).isoformat()
    return [f"{d} {html.unescape(x)[:110]}" for d, x in (("-".join(reversed(a.split("/"))), b) for a, b in re.findall(r'timeTitle">(\d\d/\d\d/\d{4})[^<]*</span>.*?title="([^"]*)"', t, re.S)) if d >= lo and CB.search(x)][:4]
def web(u, n=3):
    for i in range(n):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read())
        except Exception: pass
CN = r"(?i)^(?:tổng )?(?:công ty|tập đoàn|ctcp|ngân hàng|quỹ|ủy ban|ubnd|nhà nước|bộ|scic|vinacomin|tnhh)|tập đoàn|tổng công ty|công ty|ủy ban nhân dân|nhà nước"
def me(s):   # cổ đông là tổ chức giữ nhiều cổ phiếu nhất; trả None nếu nguồn hỏng
    d = web(f"https://cafef.vn/du-lieu/Ajax/PageNew/CoCauSoHuu.ashx?Symbol={s}")
    if d is None: return s, None
    L = [(int(re.sub(r"\D", "", x["AssetVolume"] or "0") or 0), float((x["AssetRate"] or "0").replace(",", ".")), x["Name"].strip()) for x in (d.get("Data") or {}).get("CoDongSoHuu") or []]
    L = [x for x in L if re.search(CN, x[2])]
    return s, ([max(L)[2], max(L)[1]] if L and max(L)[1] >= 35 else [])   # từ 35%: đủ sức phủ quyết ở đại hội
def quet():
    U = sorted({x["stock_code"] for x in web("https://bgapidatafeed.vps.com.vn/getlistallstock") if x.get("type") == "S" and re.fullmatch(r"[A-Z0-9]{3}", x.get("stock_code") or "")})
    with ThreadPoolExecutor(16) as ex: r = dict(ex.map(me, U))
    hong = [s for s, v in r.items() if v is None]
    if len(hong) > 0.05 * len(U): sys.exit(f"nguồn cổ đông hỏng {len(hong)}/{len(U)} mã, chưa ghi")
    print(f"quét {len(U)} mã, hỏng {len(hong)}", hong[:10]); return {s: v for s, v in r.items() if v}
def treo(s, k):   # lãi treo và quỹ so với vốn hoá
    B = rows(s, 1, k, 1); i = web(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialInfo?symbol={s}") or {}
    q = (web(f"https://bgapidatafeed.vps.com.vn/getliststockdata/{s}") or [{}])[0]; px = float(q.get("lastPrice") or 0) or float(q.get("r") or 0)
    v = lambda c: next((x for x in (B[0].get(c) or {}).values() if x is not None), None) if B and B[0] else None
    th = sum(x for i, y in (B[0].items() if B and B[0] else []) if re.search(r'(?i)tài sản thuế thu nhập.*hoãn lại', B[1][i]) for x in y.values() if x)
    con = any(re.search(r'(?i)không kiểm soát', B[1][i]) and any(x for x in y.values()) for i, y in (B[0].items() if B and B[0] else []))   # có công ty con thật: lãi treo hợp nhất chưa phải tiền công ty mẹ chia được
    cap = px * 1000 * (i.get("SharesOutstanding") or 0)
    return dict(s=s, px=px, cap=round(cap / 1e9), treo=round((v(TREO) - max(th, 0)) / 1e9) if v(TREO) is not None else None, thue=round(th / 1e9), con=con, quy=round(v(QUY) / 1e9) if v(QUY) is not None else None)
if __name__ == "__main__":
    J = json.load(open(F)) if os.path.exists(F) else {}
    if not J.get("me") or (T - datetime.date.fromisoformat(J["at"])).days >= 14: J.update(me=quet(), at=T.isoformat())
    M = J["me"]; sc = json.load(open("data/scout.json")); lo = (T - datetime.timedelta(days=60)).isoformat()
    if sys.argv[1:] == ["tat_ca"]:
        A = sorted(s for s, v in M.items() if v[1] >= 50 and re.search(NN, v[0])); k = last(T)
        with ThreadPoolExecutor(14) as ex: R = [r for r in ex.map(lambda s: treo(s, k), A)]
        ko = [r["s"] for r in R if r["treo"] is None or not r["cap"]]
        R = sorted((r for r in R if r["treo"] is not None and r["cap"] and 100 * r["treo"] / r["cap"] >= 15), key=lambda r: -r["treo"] / r["cap"])
        with ThreadPoolExecutor(8) as ex: H = list(ex.map(lambda r: cong_bo(r["s"]), R))
        print(f"{len(A)} mã nhà nước nắm từ 50% · {len(R)} mã lãi treo từ 15% vốn hoá · {len(ko)} mã chưa có báo cáo quý {k[1]}/{k[0]}: {' '.join(ko)}")
        for r, h in zip(R, H): print(f"  {r['s']}: giá {vn(r['px'], 2)} · vốn hoá {r['cap']} tỷ · lãi treo {r['treo']} tỷ ({round(100 * r['treo'] / r['cap'])}%){' · có công ty con, phải xem sổ công ty mẹ' if r['con'] else ''} · {M[r['s']][0]}" + "".join("\n      " + x for x in h))
        J["nn"] = {"d": T.isoformat(), "ma": R}; json.dump(J, open(F, "w"), ensure_ascii=False, separators=(",", ":")); sys.exit()
    big = {}
    for x in (sc.get("items") or []) + (sc.get("canh") or []):
        if x.get("dy", 0) >= 10 and x["d"] >= lo: big.setdefault(x["s"], x["d"])
    goi = sys.argv[1:] or list(big); k = last(T); nha = {}
    for s in goi:
        if s not in M: print(f"{s}: không có công ty mẹ giữ từ 35%"); continue
        nha.setdefault(M[s][0], []).append(s)
    for p, g in nha.items():
        A = sorted(s for s, v in M.items() if v[0] == p)
        with ThreadPoolExecutor(4) as ex: R = list(ex.map(lambda s: treo(s, k), A))
        for r in R: r["pt"] = round(100 * r["treo"] / r["cap"]) if r["treo"] is not None and r["cap"] else None; r["cong"] = big.get(r["s"])
        R.sort(key=lambda r: -(r["pt"] if r["pt"] is not None else -999))
        print(f"\n== {p} · {', '.join(g)} gợi ra · {len(A)} mã cùng nhà")
        for r in R:
            if not r['px']: continue   # mã đã sáp nhập, ngừng giao dịch
            print(f"  {r['s']}: giá {vn(r['px'], 2)} · vốn hoá {r['cap']} tỷ · lãi treo {r['treo'] if r['treo'] is not None else 'chưa có số'} tỷ ({r['pt'] if r['pt'] is not None else '?'}% vốn hoá) · quỹ {r['quy']} tỷ · thuế hoãn lại {r['thue']} tỷ · {'có công ty con, phải xem sổ công ty mẹ · ' if r['con'] else ''}{'đã có văn bản chia lớn ' + r['cong'] if r['cong'] else 'chưa có văn bản chia từ 10% giá'}")
        J.setdefault("soi", {})[p] = {"d": T.isoformat(), "goi": g, "ma": R}
    json.dump(J, open(F, "w"), ensure_ascii=False, separators=(",", ":"))
    print("\nMã chưa có văn bản mà lãi treo lớn: tự mở giấy tờ tìm cớ buộc chia (thanh tra, tập đoàn, luật). Có lãi treo mà không có cớ thì chưa phải lý do mua.")
