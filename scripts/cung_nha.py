# Cùng nhà: một công ty chia tiền lớn thì soi ngay mọi công ty cùng công ty mẹ (CLAUDE.md điều 27, bước 2 và 3). Chỉ liệt kê cho Não đọc, không phải tín hiệu mua.
# python3 scripts/cung_nha.py        → tự lấy mã có văn bản chia tiền từ 10% giá trong 60 ngày (data/scout.json)
# python3 scripts/cung_nha.py TMB    → soi nhà của mã này
# Lãi treo phải trừ tài sản thuế hoãn lại: đó là lãi trên giấy, không chia được (MDC 29/12/2026: 63 tỷ lãi treo chính là 63 tỷ thuế hoãn lại, biên bản đại hội 24/4/2026).
# Ghi data/nha.json: {"at": ngày quét cổ đông, "me": {mã: [công ty mẹ, %]}, "soi": {công ty mẹ: {"d": ngày soi, "goi": mã gợi ra, "ma": [...]}}}
import datetime, json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from review import rows, last, vn
F = "data/nha.json"; T = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
TREO, QUY = "302011101", "3020108"   # lãi các năm trước chưa chia · quỹ đầu tư phát triển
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
    cap = px * 1000 * (i.get("SharesOutstanding") or 0)
    return dict(s=s, px=px, cap=round(cap / 1e9), treo=round((v(TREO) - max(th, 0)) / 1e9) if v(TREO) is not None else None, thue=round(th / 1e9), quy=round(v(QUY) / 1e9) if v(QUY) is not None else None)
if __name__ == "__main__":
    J = json.load(open(F)) if os.path.exists(F) else {}
    if not J.get("me") or (T - datetime.date.fromisoformat(J["at"])).days >= 14: J.update(me=quet(), at=T.isoformat())
    M = J["me"]; sc = json.load(open("data/scout.json")); lo = (T - datetime.timedelta(days=60)).isoformat()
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
            print(f"  {r['s']}: giá {vn(r['px'], 2)} · vốn hoá {r['cap']} tỷ · lãi treo {r['treo'] if r['treo'] is not None else 'chưa có số'} tỷ ({r['pt'] if r['pt'] is not None else '?'}% vốn hoá) · quỹ {r['quy']} tỷ · thuế hoãn lại {r['thue']} tỷ · {'đã có văn bản chia lớn ' + r['cong'] if r['cong'] else 'chưa có văn bản chia từ 10% giá'}")
        J.setdefault("soi", {})[p] = {"d": T.isoformat(), "goi": g, "ma": R}
    json.dump(J, open(F, "w"), ensure_ascii=False, separators=(",", ":"))
    print("\nMã chưa có văn bản mà lãi treo lớn: tự mở giấy tờ tìm cớ buộc chia (thanh tra, tập đoàn, luật). Có lãi treo mà không có cớ thì chưa phải lý do mua.")
