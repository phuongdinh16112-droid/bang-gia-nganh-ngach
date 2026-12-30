# Bộ tự kiểm (từ 27/12/2026): chạy sau mỗi lượt (Não gọi trong team.py), sai là báo điện thoại. Chạy tay: python3 scripts/check.py
# 1) mỗi phiên từ hôm nay tới 60 phiên nữa: tổng vốn mọi lệnh đã báo không quá 100%, đúng trần từng nhóm  2) ngày mua, bán là phiên giao dịch, bán sau mua
# 3) phiên đã đóng cửa gần nhất đã được tính (yếu/khoẻ, sập, mã dẫn)  4) lệnh trong sổ có tin đã gửi, không còn lệnh quá ngày bán mà chưa bán  5) lịch đợt lãi đột biến đúng 35 phiên
import json, os, re, datetime
D = datetime.date; HERE = os.path.dirname(os.path.abspath(__file__))
HOL = set(re.findall(r"'(20\d\d-\d\d-\d\d)'", open(os.path.join(HERE, "alert.py")).read().split("D = datetime.date")[0]))
is_s = lambda x: D.fromisoformat(x).weekday() < 5 and x not in HOL
def add(a, k):
    d = D.fromisoformat(a); s = 1 if k > 0 else -1; n = 0
    while n != k:
        d += datetime.timedelta(days=s); n += s * is_s(d.isoformat())
    return d.isoformat()
def rj(f):
    try: return json.load(open("data/" + f))
    except Exception: return {}
MAXW = {"LN": 0.15, "CQ": 0.10, "S6": 0.10, "DD": 0.05, "SAP": 0.06, "PP1": 0.125}
MAXN = {"LN": 8, "CQ": 3, "S6": 4, "DD": 1, "SAP": 5, "PP1": 4}
def run(now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7); today = now.date().isoformat(); hm = now.hour * 100 + now.minute; o = []
    T, SW, E, Q, S6, Z = rj("live.json").get("t") or {}, rj("sent.json"), rj("earn.json"), rj("qend.json"), rj("six.json"), rj("crash.json")
    o += [f"own.json lộ trường riêng của chủ trang: {k}" for z in rj("own.json").get("t") or [] for k in z if k not in ("s", "b", "p", "e", "x")]   # kho công khai: không ghi giá định bán, số lượng
    R = []   # (nhóm, mã, mua, bán, % vốn)
    for k, v in T.items():
        if v[8] not in ("chờ", "khớp"): continue
        g = v[11] if len(v) > 11 else "PP1"; R.append((g, v[0], v[1], v[2], v[6] or 0))
        if len(v) > 11 and k not in SW and v[2] >= today: o.append(f"{v[0]} có trong sổ nhưng chưa báo")
        if v[8] == "khớp" and v[7] is None and v[2] < add(today, -4): o.append(f"{v[0]} quá ngày bán {v[2][8:]}/{v[2][5:7]} chưa có giá bán")
        if not is_s(v[1]) or (v[2][0] != "9" and (not is_s(v[2]) or v[2] <= v[1])): o.append(f"{v[0]} ngày mua/bán không phải phiên giao dịch")
    if Q.get("buy", "9") < "2026-12-25": R += [("CQ", x["s"], Q["buy"], Q["qe"], Q.get("w", 0.05)) for x in Q.get("picks") or [] if f"CQ:{x['s']}:{Q['qe']}" not in T]
    for k, a in rj("surfv.json").items():   # phần mua thêm khi giảm 6%
        if a[1] and not a[3]: R.append(("LUOT", k.split(":")[1], k.split(":")[2], a[2], a[0]))
        if a[1] and a[5] is None and a[2] < add(today, -4): o.append(f"phần mua thêm {k} quá hạn chưa có giá bán")
    d = today
    for _ in range(60):
        H = [r for r in R if r[2] <= d < r[3]]; t = sum(r[4] for r in H)
        if t > 1.002: o.append(f"tổng vốn {t * 100:.0f}% ngày {d[8:]}/{d[5:7]}"); break
        if len({r[1] for r in H}) > 12: o.append(f"{len({r[1] for r in H})} mã cùng lúc, quá 12"); break
        if any(r[4] < 0.039 and r[0] not in ("SAP", "LUOT") for r in H): o.append("có lệnh dưới 4% vốn: " + ", ".join(sorted({r[1] for r in H if r[4] < 0.039 and r[0] not in ("SAP", "LUOT")}))); break
        lt = {r[1] for r in H if r[0] == "LUOT"}; qua = sorted(m for m in lt if sum(r[4] for r in H if r[1] == m) > 0.202)
        if qua: o.append("mã mua thêm quá 20% vốn: " + ", ".join(qua)); break
        for g in MAXN:
            G = [r for r in H if r[0] == g]
            if len(G) > MAXN[g]: o.append(f"nhóm {g} có {len(G)} mã"); break
            if any(r[4] > MAXW[g] + 0.001 for r in G): o.append(f"nhóm {g} vượt trần vốn mỗi mã"); break
        d = add(d, 1)
    if E.get("buy") and E.get("sell"):
        if not is_s(E["buy"]) or not is_s(E["sell"]) or (E["buy"] >= "2027-01-01" and add(E["buy"], 35) != E["sell"]): o.append(f"ngày bán lãi đột biến {E['sell']} không đúng 35 phiên")
        if S6.get("q") == E.get("q") and (S6.get("buy"), S6.get("sell")) != (E["buy"], E["sell"]): o.append("mã 6/6 lệch ngày với lãi đột biến")
    if Q.get("buy") and not (is_s(Q["buy"]) and is_s(Q["qe"])): o.append("ngày cuối quý không phải phiên giao dịch")
    if Z.get("buy") and not (is_s(Z["buy"]) and add(Z["buy"], 15) == Z["sell"]): o.append("ngày mua lúc sập sai")
    ST = rj("stop.json").get("t") or {}
    for k, z in ST.items():   # lệnh cắt lỗ: sổ phải đổi ngày bán theo, qua ngày bán phải có giá bán
        v = T.get(k)
        if v and v[7] is None and z["sell"] >= today and v[2] > z["sell"]: o.append(f"{z['s']} chạm cắt lỗ nhưng sổ chưa đổi ngày bán")
        if not is_s(z["sell"]): o.append(f"ngày cắt lỗ {z['s']} không phải phiên giao dịch")
    B = {f"{b[0]}:{b[1]}": b for b in rj("book.json").get("buys") or []}
    for k, b in B.items():
        if b[1] >= "2026-12-28" and b[1] < today and k not in T: o.append(f"{b[0]} đã báo mua nhưng chưa vào sổ")
        if b[3] and b[2] >= b[3]: o.append(f"{b[0]} bán sau ngày GDKHQ")
        if k in T and T[k][8] == "khớp" and T[k][7] is None and T[k][2] != b[2] and max(T[k][2], b[2]) >= today: o.append(f"{b[0]} ngày bán lệch giữa hai sổ")
    WK = rj("market.json").get("h") or {}   # lệnh còn mở mà trái luật đang chạy (30/12/2026: VPL mua lúc VN-Index yếu theo luật cũ, đổi luật xong vẫn nằm trên trang)
    for k, v in T.items():
        g = v[11] if len(v) > 11 else "PP1"; tr = max((d for d in WK if d < v[1]), default=None)
        if g in ("DD", "S6", "PP1") and v[7] is None and v[8] in ("chờ", "khớp") and tr and WK[tr]: o.append(f"{v[0]} báo mua {v[1][8:]}/{v[1][5:7]} lúc VN-Index yếu: trái luật đang chạy, hỏi chủ trang bỏ hay giữ")
    LP = rj("lead.json").get("pos") or {}; lk = T.get(f"DD:{LP.get('s')}:{LP.get('buy')}")
    if LP and lk and lk[8] in ("huỷ", "không khớp"): o.append(f"{LP['s']} đã {lk[8]} trong sổ mà trang vẫn ghi đang giữ")
    if add(today, 60)[:4] > max(HOL)[:4]: o.append(f"chưa có lịch nghỉ năm {add(today, 60)[:4]}, cần thêm vào alert.py")
    for g in ("LN", "S6"):   # nhóm mua theo đợt: tới 14:30 ngày mua mà chưa báo mã nào
        J = E if g == "LN" else S6; P_ = [x for x in J.get("picks") or [] if not x.get("no") and (x.get("d") or J.get("buy")) == today]
        if P_ and is_s(today) and hm >= 1430 and not any(f"{g}:{x['s']}:{J['q']}" in SW or f"LN:{x['s']}:{J['q']}" in SW for x in P_): o.append(f"hôm nay là ngày mua nhóm {'lãi đột biến' if g == 'LN' else '6/6'} mà chưa báo được mã nào")
    last = today if is_s(today) and hm >= 1800 else add(today, -1)   # tối vẫn chưa tính xong phiên hôm nay, hoặc trong giờ mà thiếu phiên trước
    if is_s(today) and 915 <= hm:
        for f, n in (("market.json", "yếu/khoẻ"), ("crash.json", "thị trường sập"), ("lead.json", "mã dẫn chỉ số"), ("wave.json", "đỉnh đáy và nhóm dẫn")):
            if (rj(f).get("day") or "") < last: o.append(f"chưa tính {n} phiên {last[8:]}/{last[5:7]}")
    try:   # trang phải đúng bằng khuôn dựng ra, và còn đủ các mục chủ trang yêu cầu (28/12/2026: sửa thẳng index.html, máy dựng lại từ khuôn cũ làm mất Canh mua, Danh sách chờ, ô từng mã)
        from build_page import dung
        tr = open("index.html").read()
        if tr != dung(): o.append("trang lệch với khuôn page.html: có sửa đổi sẽ bị mất khi dựng lại")
        mat = [m for m in ("Việc hôm nay", "Canh mua", "Danh sách chờ", "BÁN PHẦN MUA THÊM", "Nhật ký lệnh") if m not in tr]
        if mat: o.append("trang mất mục: " + ", ".join(mat))
    except Exception as e: o.append(f"không so được trang với khuôn {e}")
    px = {}   # cùng một phiên thì VN-Index mọi nơi phải bằng nhau
    for f, d_, p_ in (("market.json",) + tuple(rj("market.json").get(k) for k in ("day", "px")), ("wave.json",) + tuple(rj("wave.json").get(k) for k in ("day", "px")), ("macro.json",) + tuple((rj("macro.json").get("vni") or {}).get(k) for k in ("d", "px")), *((("daily.json", r["d"], r.get("px")) for r in (rj("daily.json").get("d") or [])[-1:]))):
        if d_ and p_: px.setdefault(d_, {})[f] = round(p_, 2)
    for d_, v in px.items():
        if max(v.values()) - min(v.values()) > 0.02: o.append(f"VN-Index phiên {d_[8:]}/{d_[5:7]} không thống nhất: {v}")
    try:
        from soat import soat, luat
        so = soat("data/") + luat()
        if so: o.append(f"nhật ký kiểm định có {len(so)} lỗi: {so[0]}")
    except Exception as e: o.append(f"bộ soát nhật ký lỗi {e}")
    try:
        import mo; o += mo.thieu()   # mã trong Canh mua của Não phải qua đủ đối soát
    except Exception as e: o.append(f"bộ soát hồ sơ mổ lỗi {e}")
    try:
        import khuyen; o += khuyen.loi()   # mã canh mua phải đủ tám bước
    except Exception as e: o.append(f"bộ chặn khuyến nghị lỗi {e}")
    try:   # bảng cổ tức sắp tới: một đợt đoán không được lớn hơn cả 12 tháng qua khi chưa đọc giấy tờ (CAP, DRC 29/12/2026)
        CT, SG = rj("cotuc.json"), rj("signals.json"); T_ = add(today, 262)
        for c in SG.get("big") or []:
            f = c.get("fc") or {}
            if not f or c["s"] in CT: continue
            if f["d"] > c["ttm"] * 1.02 and f["mid"] <= T_: o.append(f"{c['s']}: cổ tức dự kiến {f['d']:.0f}đ lớn hơn cả 12 tháng qua {c['ttm']:.0f}đ, chưa có giấy tờ")
        for s_, z in CT.items():
            for c in SG.get("big") or []:
                if c["s"] == s_ and c.get("fc") and c["last"] <= z["xem"] and c["fc"]["d"] != z["d"]: o.append(f"{s_}: trang ghi cổ tức {c['fc']['d']:.0f}đ, giấy tờ ghi {z['d']}đ")
    except Exception as e: o.append(f"bộ soát bảng cổ tức lỗi {e}")
    try:   # tiêu đề tin bị cắt ở dấu ngoặc kép (30/12/2026: 84 trên 6.660 tin mất phần sau)
        H_ = os.path.dirname(os.path.abspath(__file__)); xau = 'title="([^' + '"]*)"'
        o += [f"{f} đọc tiêu đề kiểu cũ, sẽ bị cắt ở dấu ngoặc kép" for f in sorted(os.listdir(H_)) if f.endswith(".py") and xau in open(os.path.join(H_, f)).read()]
    except Exception as e: o.append(f"bộ soát cách đọc tiêu đề lỗi {e}")
    try:   # mọi kết luận sau khi đọc phải vào sổ chấm, kể cả "không nên" (30/12/2026)
        KL = {x["s"] for x in rj("ketluan.json")["t"]}; o += [f"{x['s']}: có kết luận trong nao.json mà chưa vào ketluan.json" for x in rj("nao.json")["doc"] + rj("nao.json")["t"] if x["s"] not in KL]
        o += [f"{s}: đã đọc mà chưa vào ketluan.json" for s in rj("doc_truoc.json").get("doc") or {} if s not in KL]
    except Exception as e: o.append(f"bộ soát sổ kết luận lỗi {e}")
    try:   # VN-Index ở nhật ký lãi đột biến phải bằng tích các đợt giữ lệnh trong năm (30/12/2026: hai số VN-Index cùng năm, khác nghĩa, chung một nhãn)
        B_ = rj("earn_bt.json"); tich = {}
        for w in B_.get("w") or []: tich[w[0][:4]] = tich.get(w[0][:4], 1) * (1 + w[3] / 100)
        o += [f"lãi đột biến {y}: VN-Index ghi {v}%, cộng các đợt ra {(tich[y] - 1) * 100:.1f}%" for y, v in (B_.get("vy") or {}).items() if y in tich and abs((tich[y] - 1) * 100 - v) > 0.6]
        if "VN-Index cùng đợt" not in open("scripts/page.html").read(): o.append("nhật ký lãi đột biến thiếu chữ 'cùng đợt', dễ nhầm với VN-Index cả năm")
    except Exception as e: o.append(f"bộ soát VN-Index theo đợt lỗi {e}")
    try:   # sổ luật rút gọn 30/12/2026: không phình lại, còn đủ 32 luật, còn bản đầy đủ
        M_ = open("CLAUDE.md").read()
        if len(M_) > 35000: o.append(f"CLAUDE.md {len(M_)} ký tự, quá 35.000: chuyển chuyện kể sang so-tay")
        o += [f"CLAUDE.md thiếu luật {i}" for i in range(1, 33) if not re.search(rf"^{i}\. ", M_, re.M)]
        if not os.path.exists("so-tay/luat-goc.md"): o.append("thiếu so-tay/luat-goc.md")
    except Exception as e: o.append(f"bộ soát sổ luật lỗi {e}")
    try:   # tám kỹ năng (30/12/2026) phải còn đủ và chỉ trỏ vào tệp có thật
        import re as r_; K8 = ("khung-nao", "vi-mo", "san-tin", "mo-ma", "von-rui-ro", "kiem-dinh", "khuyen-nghi", "cham-minh", "ra-soat")
        for k_ in K8:
            p_ = f".claude/skills/{k_}/SKILL.md"
            if not os.path.exists(p_): o.append(f"thiếu kỹ năng {k_}"); continue
            o += [f"kỹ năng {k_} trỏ vào tệp không có: {x}" for x in set(r_.findall(r"(?:scripts|data|so-tay)/[\w-]+\.\w+", open(p_).read())) if not os.path.exists(x)]
    except Exception as e: o.append(f"bộ soát kỹ năng lỗi {e}")
    try:
        import khoa; o += khoa.loi()
    except Exception as e: o.append(f"bộ khoá luật lỗi {e}")
    return list(dict.fromkeys(o))
if __name__ == "__main__": print(run() or "ổn")
