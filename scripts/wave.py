# Dấu hiệu đỉnh, đáy của thị trường và nhóm ngành đang dẫn (từ 27/12/2026) -> data/wave.json. Chỉ báo cho biết, không phải lệnh mua bán của máy.
# Bề rộng = % mã (GTGD TB 20 phiên ≥ 2 tỷ) đóng cửa trên trung bình 50 phiên, crash.py tính sẵn vào data/wave_in.json.
#   thao: bề rộng < 8%                                        · từ 2018: 5 lần, sau 60 phiên VN-Index tăng 3 lần (hai lần sai đều năm 2022, lúc tiền bị siết)
#   day:  sau "thao", bề rộng > 40% và VN-Index 2 phiên trên trung bình 50 phiên   · 5 lần, 3 lần đúng
#   dinh: VN-Index cách đỉnh 120 phiên dưới 1% mà bề rộng < 50%, cách lần trước ≥ 30 phiên  · 7 lần, 6 lần mã ở giữa giảm sau 60 phiên (TB −3,7%), VN-Index giảm 3 lần
#   yeu / khoe: VN-Index đóng cửa 2 phiên liền dưới / trên trung bình 50 phiên (khoảng 5 lần mỗi loại một năm)
#   dan:  nhóm mạnh nhất 20 phiên giữ hạng nhất 5 phiên liền, tăng và hơn VN-Index, đổi nhóm cách nhau ≥ 10 phiên (khoảng 10 lần một năm)
#         sau 20 phiên hơn trung bình các nhóm 1,5 điểm (2018–21) và 2,9 điểm (từ 2022); nhìn lại 40–60 phiên thì không hơn
# Đưa bề rộng vào luật mua của máy đã kiểm định 11 cách ngày 27/12/2026: không cách nào hơn ở cả hai giai đoạn, nên không đưa.
import json, sys, os, datetime
S = {k: v.split() for k, v in {
    "Ngân hàng": "VCB BID CTG TCB MBB VPB ACB LPB HDB STB SHB VIB TPB EIB MSB OCB SSB BAB NAB", "Chứng khoán": "SSI VND HCM VCI SHS MBS VIX FTS BSI CTS AGR VDS TCX ORS BVS",
    "Nhà Vin": "VIC VHM VRE VPL", "Bất động sản": "NVL PDR DXG KDH NLG DIG CEO HDG TCH NTL SCR KHG HDC AGG HQC", "Khu công nghiệp": "KBC IDC SZC BCM VGC PHR SIP LHG TIP D2D",
    "Thép": "HPG HSG NKG TVN SMC TLH VGS POM", "Dầu khí": "GAS PVS PVD BSR PLX OIL PVT PVC PVB", "Hoá chất, phân bón": "DGC DCM DPM BFC LAS CSV DDV",
    "Đầu tư công": "VCG HHV LCG C4G FCN CTD HBC CII KSB HT1 BCC DHA VLB", "Bán lẻ, tiêu dùng": "MWG FRT PNJ DGW MSN VNM SAB PET MCH HAG DBC", "Công nghệ, viễn thông": "FPT CMG VGI CTR FOX ELC ITD",
    "Cảng, vận tải biển": "GMD HAH VSC VOS PHP VTO SGP VIP", "Điện": "POW NT2 GEG REE PC1 QTP HND PPC BCG VSH GEX", "Thuỷ sản": "VHC ANV IDI FMC MPC ACL ASM", "Dệt may": "TNG MSH TCM GIL VGT STK",
    "Hàng không": "HVN VJC ACV AST SCS", "Khoáng sản": "KSV MSR HGM TVD NBC BMC", "Cao su": "GVR DPR TRC DRI PHR"}.items()}
vn = lambda x, n=0: f"{x:,.{n}f}".replace(",", "_").replace(".", ",").replace("_", ".")
sg = lambda x, n=0: ("+" if round(x, n) > 0 else "") + vn(round(x, n) + 0.0, n).replace("-", "−") + "%"
def step(z, i, k, W, B, R):
    """Một phiên. z: trạng thái (sửa tại chỗ), i: vị trí phiên trong k (dãy ngày) và W (điểm VN-Index), B: {ngày: bề rộng}, R: {ngày: {nhóm: [% 20 phiên, 3 mã đầu]}}. Trả về các tin mới."""
    d, o = k[i], []; b = B.get(d); r = sorted(((v[0], n, v[1]) for n, v in (R.get(d) or {}).items()), key=lambda x: -x[0])
    ma = lambda j: sum(W[j - 49:j + 1]) / 50
    up = W[i] > ma(i) and W[i - 1] > ma(i - 1); dn = W[i] < ma(i) and W[i - 1] < ma(i - 1); w20 = (W[i] / W[i - 20] - 1) * 100
    wide = sum(x[0] > w20 for x in r); ds = lambda x: f"{x[1]} {sg(x[0])} ({', '.join(s for s, _ in x[2])})"; z["n"] = z.get("n", 0) + 1
    if b is not None:
        if not z.get("st") and b < 8 and not up:
            z["st"] = 1; o.append((d, "thao", "Dấu hiệu gần đáy: bán tháo", f"Chỉ còn {vn(b)}% số mã trên trung bình 50 phiên, VN-Index {vn(W[i])}. Từ 2018 có 5 lần: 3 lần đúng đáy, 2 lần năm 2022 còn rơi tiếp. Chỉ mua thử khoảng 10% vốn." + (f" Nhóm rơi sâu nhất hay bật mạnh nhất: {', '.join(x[1] for x in r[-3:][::-1])}." if len(r) > 5 else "")))
        elif z.get("st") and b > 40 and up:
            z["st"] = 0; z["tr"] = 1; o.append((d, "day", "Đáy đã được xác nhận", f"{vn(b)}% số mã trên trung bình 50 phiên, VN-Index {vn(W[i])} đứng trên trung bình 50 phiên. Từ 2018 có 5 lần, 3 lần tăng tiếp." + (f" Nhóm đang dẫn: {'; '.join(map(ds, r[:3]))}." if r else "")))
        if W[i] >= max(W[max(0, i - 119):i + 1]) * .99 and b < 50 and z["n"] - z.get("top", -99) >= 30:
            z["top"] = z["n"]; o.append((d, "dinh", "Dấu hiệu tạo đỉnh", f"VN-Index {vn(W[i])} sát đỉnh 6 tháng nhưng chỉ {vn(b)}% số mã trên trung bình 50 phiên. Từ 2018 có 7 lần: 6 lần đa số cổ phiếu giảm sau 60 phiên, VN-Index chỉ giảm 3 lần. Chốt bớt mã yếu, chưa phải lúc bán sạch."))
    if z.get("tr") is None: z["tr"] = int(W[i] > ma(i))
    elif z["tr"] and dn: z["tr"] = 0; o.append((d, "yeu", "VN-Index thủng trung bình 50 phiên", f"Hai phiên liền đóng cửa dưới {vn(ma(i))}. Máy ngừng mua cổ tức và mã 6/6."))
    elif not z["tr"] and up: z["tr"] = 1; o.append((d, "khoe", "VN-Index lên lại trên trung bình 50 phiên", f"Hai phiên liền đóng cửa trên {vn(ma(i))}. Máy được mua lại cổ tức và mã 6/6." + (f" Mới {vn(b)}% số mã khoẻ: sóng còn hẹp, chọn mã kỹ." if b is not None and b < 40 else "")))
    if len(r) >= 8:
        t = r[0]; z["c"] = z.get("c", 0) + 1 if z.get("t1") == t[1] else 1; z["t1"] = t[1]
        if t[1] != z.get("ld") and z["c"] >= 5 and z["n"] - z.get("ln", -99) >= 10 and t[0] > max(0, w20):
            z["ld"] = t[1]; z["ln"] = z["n"]; z["ls"] = d
            o.append((d, "dan", f"Nhóm dẫn mới: {t[1]}", f"20 phiên {sg(t[0])}, VN-Index {sg(w20)}. Mã mạnh nhất: {', '.join(f'{s} {sg(x)}' for s, x in t[2])}. {wide}/{len(r)} nhóm hơn VN-Index: sóng {'rộng' if wide >= len(r) / 2 else 'hẹp'}. Lợi thế thường chỉ khoảng một tháng."))
    return o
def main():
    OUT = "data/wave.json"
    try: I = json.load(open("data/wave_in.json"))
    except Exception: print("chưa có bề rộng thị trường"); sys.exit(1)
    try: P = json.load(open(OUT))
    except Exception: P = {}
    last = I["day"]
    if P.get("day") == last: print("đã tính", last); return
    import urllib.request
    from groups import UA
    from chot import chot
    D = datetime.date
    def fa():
        u = f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol=VNINDEX&startDate={(D.fromisoformat(last) - datetime.timedelta(days=420)).isoformat()}&endDate={last}"
        return {r["Date"][:10]: float(r["Close"]) for r in json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()) if r.get("Close")}
    def cf():   # dự phòng: CafeF, mỗi trang tối đa 20 phiên
        o = {}; a = D.fromisoformat(last)
        for pg in range(1, 16):
            u = f"https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol=VNINDEX&StartDate={a - datetime.timedelta(days=420):%m/%d/%Y}&EndDate={a:%m/%d/%Y}&PageIndex={pg}&PageSize=20"
            q = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read())["Data"]["Data"] or []
            o.update({datetime.datetime.strptime(r["Ngay"], "%d/%m/%Y").date().isoformat(): float(r["GiaDongCua"]) for r in q if r.get("GiaDongCua")})
            if len(q) < 20: break
        return o
    for f in (fa, cf):
        try: V = {d: c for d, c in f().items() if d <= last}
        except Exception as e: print(f.__name__, "lỗi", e); V = {}
        if len(V) >= 180 and max(V) == last and chot(last, V[last]): break
    else: print("chưa có VN-Index phiên", last); sys.exit(1)
    k = sorted(V); W = [V[d] for d in k]; z = P.get("z") or {}; ev = P.get("ev") or []; new = [i for i, d in enumerate(k) if i >= 120 and d in I["b"] and d > P.get("day", "")]
    for i in new: ev += [list(x) for x in step(z, i, k, W, I["b"], I["s"])]
    i = len(k) - 1; r = sorted(((v[0], n, v[1]) for n, v in (I["s"].get(last) or {}).items()), key=lambda x: -x[0]); w20 = (W[i] / W[i - 20] - 1) * 100
    json.dump({"day": last, "b": I["b"].get(last), "px": round(W[-1], 2), "w20": round(w20, 1), "wide": [sum(x[0] > w20 for x in r), len(r)], "top": [[n, round(x, 1), [s for s, _ in m]] for x, n, m in r[:3]], "low": [n for _, n, _ in r[-3:]],
               "z": z, "ev": ev[-20:]}, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
    print(last, "bề rộng", I["b"].get(last), "nhóm đầu", [(x[1], x[0]) for x in r[:3]], "tin mới", [e[1] + ":" + e[0] for e in ev if e[0] == last], z)
if __name__ == "__main__": main()
