# Tín hiệu theo backtest toàn thị trường (scripts/div_bt.py): cổ tức tiền ≥ 5% giá, đặt chờ −2% khi còn 5–20 phiên tới GDKHQ (≥ 8%: 7–25),
# bán ATC trước GDKHQ 3 phiên (không nhận cổ tức, không thuế), tối đa 2 mã cùng lúc (xem bảng Hiệu quả trên trang).
# Lấy lịch GDKHQ cổ tức tiền toàn thị trường (VNDirect) + giá, thanh khoản 20 phiên (FireAnt) -> data/signals.json
import json, os, sys, time, datetime, urllib.request, statistics
from concurrent.futures import ThreadPoolExecutor
from groups import SYMS, UA, add_sess, gia_that
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40))
        except Exception: time.sleep(2 + 2 * i)
    return None
a, b = (today - datetime.timedelta(days=3)).isoformat(), (today + datetime.timedelta(days=45)).isoformat()
ev = get(f"https://api-finfo.vndirect.com.vn/v4/events?q=type:DIVIDEND~locale:VN~effectiveDate:gte:{a}~effectiveDate:lte:{b}&size=2000&sort=effectiveDate:asc")["data"]
ev = [e for e in ev if e.get("dividend") and len(e["code"]) == 3]
# Nguồn thứ hai (26/12/2026): thông báo GDKHQ trên CafeF do Phòng Săn tin gom (scout.json → gd), chỉ thêm đợt VNDirect chưa có
# (26/12/2026 VNDirect thiếu 5 đợt: PAT, PPH, KSV, HTC, FIC)
CF = set()
try:
    for k_, v_ in (json.load(open("data/scout.json")).get("gd") or {}).items():
        s_, x_ = k_.split(":"); xd = datetime.date.fromisoformat(x_)
        if not (a <= x_ <= b) or xd.weekday() > 4 or any(e["code"] == s_ and abs((datetime.date.fromisoformat(e["effectiveDate"][:10]) - xd).days) <= 10 for e in ev): continue
        ev.append({"code": s_, "effectiveDate": x_, "dividend": sum(z[1] for z in v_), "disclosureDate": min(z[0] for z in v_), "note": "CafeF"}); CF.add((s_, x_))
except Exception as e_: print("nguồn CafeF lỗi", e_)
if CF: print("thêm từ CafeF:", sorted(CF))
flags = {}
try: flags = json.load(open("data/screen.json")).get("flags", {})
except Exception: pass
FLOOR = {}
try: FLOOR = {x["code"]: x["floor"] for x in get("https://api-finfo.vndirect.com.vn/v4/stocks?q=type:STOCK~status:LISTED&fields=code,floor&size=3000")["data"]}
except Exception: pass
def hist(s):
    st = (today - datetime.timedelta(days=90)).isoformat()
    d = get(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate={st}&endDate={today.isoformat()}")
    if not isinstance(d, list) or not d: return s, None
    q = sorted((r["Date"][:10], r["Close"], r.get("Volume") or 0, r.get("High") or r["Close"], r.get("Low") or r["Close"]) for r in d if r.get("Close"))   # bỏ phiên thiếu giá (làm hỏng cả lượt quét)
    if len(q) < 2: return s, None
    rg = [(q[k][3] - q[k][4]) / q[k - 1][1] for k in range(max(1, len(q) - 20), len(q)) if q[k - 1][1]]
    w = [x[1] for x in q if x[0] < today.isoformat()][-20:]   # 20 phiên đã đóng cửa: biên độ (%) và vị trí giá trong biên (0 đáy - 1 đỉnh)
    bd, vt = (round((max(w) / min(w) - 1) * 100, 1), round((w[-1] - min(w)) / (max(w) - min(w)), 2) if max(w) > min(w) else 0.5) if len(w) >= 10 and min(w) > 0 else (None, None)
    return s, {"bd": bd, "vt": vt, "rg": round(statistics.mean(rg) * 100, 2) if rg else 0, "px": q[-1][1], "val": round(statistics.mean(x[1] * x[2] for x in q[-20:]) / 1e9, 2), "z": sum(1 for x in q[-20:] if not x[2]), "q": [(x[0], x[1]) for x in q]}
def runup(q, pub, ex):
    # % tăng 20 phiên tính tới điểm mua = phiên sau công bố, nhưng không sớm hơn 10 phiên trước GDKHQ (chưa tới thì tính tới hôm nay)
    ds = [x[0] for x in q]
    i = next((j for j, d in enumerate(ds) if d > pub), len(ds) - 1) if pub else len(ds) - 1
    k = next((j for j, d in enumerate(ds) if d >= ex), None)
    if k is not None: i = max(i, k - 10)
    i = min(i, len(ds) - 1)
    return round((q[i][1] / q[i - 20][1] - 1) * 100, 1) if i >= 20 else None
# Cổ phiếu thưởng / cổ tức bằng cổ phiếu (backtest 2022–2026: tỷ lệ ≥ 20%, GTGD ≥ 1 tỷ, mua ATC trước GDKHQ 7 phiên, bán cổ cũ ATC phiên GDKHQ)
bev = (get(f"https://api-finfo.vndirect.com.vn/v4/events?q=type:STOCKDIV,KINDDIV~locale:VN~effectiveDate:gte:{(today - datetime.timedelta(days=30)).isoformat()}~effectiveDate:lte:{b}&size=1000&sort=effectiveDate:asc") or {}).get("data", [])
bev = [e for e in bev if len(e["code"]) == 3 and e.get("ratio")]
with ThreadPoolExecutor(8) as ex: H = dict(ex.map(hist, sorted({e["code"] for e in ev} | {e["code"] for e in bev})))
_bm = {}
for e in bev:
    k = (e["code"], e["effectiveDate"]); x = _bm.setdefault(k, {"s": e["code"], "ex": e["effectiveDate"], "r": 0, "pub": (e.get("disclosureDate") or e["effectiveDate"])[:10], "kind": []})
    x["r"] += e["ratio"]; x["kind"].append(e.get("typeDesc") or e["type"])
# Đã vào cửa sổ mua (từ trước GDKHQ 16 phiên) mà đạt điều kiện thì khóa lại (lock): thanh khoản/cờ đổi sau đó không làm mất mã đang giữ
try: _pb = {(x["s"], x["ex"]): x for x in json.load(open(sys.argv[1] if len(sys.argv) > 1 else "data/signals.json")).get("bonus") or []}
except Exception: _pb = {}
bonus = []; T_ = today.isoformat()
for x in _bm.values():
    h = H.get(x["s"]); old = _pb.get((x["s"], x["ex"])) or {}; fl = flags.get(x["s"])
    ok = bool(h and h["px"]) and x["r"] >= 20 and h["val"] >= 1 and len(fl or []) <= 1
    if not ok and not old.get("lock"): continue
    a = max(add_sess(x["ex"], -16), add_sess(x["pub"], 1))
    bonus.append({**x, "kind": " + ".join(dict.fromkeys(x["kind"])), "px": (h or {}).get("px") or old.get("px"), "val": (h or {}).get("val") or old.get("val"),
                  "sx": FLOOR.get(x["s"]), "fl": fl, "lock": bool(old.get("lock")) or (ok and a <= T_ <= x["ex"])})
_have = {(y["s"], y["ex"]) for y in bonus}
bonus += [o for k, o in _pb.items() if o.get("lock") and k not in _have and T_ <= add_sess(o["ex"], 15)]   # rơi khỏi danh sách sự kiện mà vẫn đang giữ
bonus.sort(key=lambda x: x["ex"])
seen, out = set(), []
for e in ev:
    k = (e["code"], e["effectiveDate"], e["dividend"], (e.get("note") or "")[:40])
    if k in seen: continue
    seen.add(k); h = H.get(e["code"])
    if not h or not h["px"]: continue
    if (e["code"], e["effectiveDate"]) in CF and e["dividend"] > h["px"] * 0.5: print("bỏ, số tiền vô lý:", e["code"], e["dividend"], h["px"]); continue
    out.append({"s": e["code"], "ex": e["effectiveDate"], "pub": (e.get("disclosureDate") or "")[:10], "pay": (e.get("expiredDate") or "")[:10],
                "d": e["dividend"], "px": h["px"], "dy": round(e["dividend"] / h["px"] * 100, 2), "val": h["val"], "rg": h["rg"], "bd": h.get("bd"), "vt": h.get("vt"),
                "fl": flags.get(e["code"]), "board": e["code"] in SYMS, "sx": FLOOR.get(e["code"]), "z": h["z"],
                "run": runup(h["q"], (e.get("disclosureDate") or "")[:10], e["effectiveDate"])})
# gộp các đợt cùng mã, cùng ngày GDKHQ thành một dòng (cộng tiền)
_m = {}
for x in out:
    k = (x["s"], x["ex"])
    if k in _m: _m[k]["d"] += x["d"]; _m[k]["dy"] = round(_m[k]["d"] / _m[k]["px"] * 100, 2)
    else: _m[k] = x
out = list(_m.values())
# Phần nặng (lịch sử cổ tức toàn thị trường, lịch dự kiến, cổ tức khủng) chỉ chạy khi SIG_FULL=1 (8:30 sáng / chạy tay);
# các lần 30 phút dùng lại kết quả cũ, chỉ cập nhật lịch sắp tới + giá.
OUT = sys.argv[1] if len(sys.argv) > 1 else "data/signals.json"
prev = {}
try: prev = json.load(open(OUT))
except Exception: pass
FULL = os.environ.get("SIG_FULL") == "1" or "big" not in prev
if FULL:
    # ---- Lịch dự kiến: mã chưa công bố nhưng các năm trước hay GDKHQ cổ tức tiền vào khoảng thời gian tới ----
    past = []
    for pg in range(1, 30):
        r = get(f"https://api-finfo.vndirect.com.vn/v4/events?q=type:DIVIDEND~locale:VN~effectiveDate:gte:2021-01-01~effectiveDate:lt:{a}&size=1000&page={pg}&sort=effectiveDate:asc")
        if not r or not r.get("data"): break
        past += [x for x in r["data"] if x.get("dividend") and len(x["code"]) == 3 and x.get("effectiveDate")]
        if len(r["data"]) < 1000: break
    by, _u = {}, set()
    for x in past:   # cộng các đợt cùng ngày GDKHQ (vd VNM 03/08/2023: 950 + 1500)
        k = (x["code"], x["effectiveDate"][:10], x["dividend"], (x.get("note") or "")[:40])
        if k in _u: continue
        _u.add(k); d = by.setdefault(x["code"], {}); d[k[1]] = d.get(k[1], 0) + x["dividend"]
    announced = {x["s"] for x in out}
    def proj(d, y):  # ngày cùng tháng/ngày ở năm y
        try: return datetime.date(y, int(d[5:7]), int(d[8:10]))
        except ValueError: return datetime.date(y, int(d[5:7]), 28)
    fc = []
    horizon = today + datetime.timedelta(days=75)
    for s, evs in by.items():
        if s in announced: continue
        ds = sorted(evs)
        yrs_all = sorted({int(d[:4]) for d in ds})
        for y in (today.year, today.year + 1):
            # các đợt các năm trước có ngày (chiếu sang năm y) rơi vào [hôm nay, +75 ngày]
            hits = [d for d in ds if today <= proj(d, y) <= horizon and int(d[:4]) < y]
            if not hits: continue
            # gom theo năm: mỗi năm 1 đợt gần nhất với trung vị
            mids = sorted(proj(d, y) for d in hits); mid = mids[len(mids) // 2]
            per = {}
            for d in hits:
                if abs((proj(d, y) - mid).days) <= 25:
                    yy = int(d[:4]); per[yy] = d if yy not in per or abs((proj(d, y) - mid).days) < abs((proj(per[yy], y) - mid).days) else per[yy]
            if len(per) < 2 or max(per) < y - 2: continue   # ít nhất 2 năm, và vẫn còn chia trong 2 năm gần đây
            span = [yy for yy in yrs_all if yy < y and yy >= 2022] or [min(per)]
            last = per[max(per)]
            pdates = sorted(proj(d, y) for d in per.values())
            fc.append({"s": s, "y": y, "d": evs[last], "lo": pdates[0].isoformat(), "hi": pdates[-1].isoformat(),
                       "mid": pdates[len(pdates) // 2].isoformat(), "past": sorted(per.values()), "of": len(set(span) | set(per))})
    # giá + thanh khoản cho các mã dự kiến có cổ tức đáng kể
    codes = sorted({f["s"] for f in fc})
    Q = {}
    for i in range(0, len(codes), 80):
        try:
            for q in json.load(urllib.request.urlopen(urllib.request.Request("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(codes[i:i + 80]), headers=UA), timeout=40)):
                v = gia_that(q)
                if v: Q[q["sym"]] = v * 1000
        except Exception: pass
    fc = [f for f in fc if f["s"] in Q and f["d"] / Q[f["s"]] * 100 >= 4]
    with ThreadPoolExecutor(8) as ex: H2 = dict(ex.map(hist, sorted({f["s"] for f in fc})))
    plan = []
    for f in fc:
        h = H2.get(f["s"])
        if not h or h["val"] < 0.5 or len(flags.get(f["s"]) or []) > 1: continue
        plan.append({**f, "px": Q[f["s"]], "dy": round(f["d"] / Q[f["s"]] * 100, 2), "val": h["val"], "fl": flags.get(f["s"]), "board": f["s"] in SYMS})
    plan.sort(key=lambda f: f["mid"])
    # ---- Cổ tức khủng: lợi suất tiền mặt 12 tháng hoặc TB 3 năm >= 10% giá, chia đều >= 3/4 năm gần nhất ----
    for e in ev:
        k = (e["code"], e["effectiveDate"][:10], e["dividend"], (e.get("note") or "")[:40])
        if e["effectiveDate"][:10] <= today.isoformat() and k not in _u:
            _u.add(k); d = by.setdefault(e["code"], {}); d[k[1]] = d.get(k[1], 0) + e["dividend"]
    allc = sorted(by)
    for i in range(0, len(allc), 80):
        miss = [c for c in allc[i:i + 80] if c not in Q]
        if not miss: continue
        try:
            for q in json.load(urllib.request.urlopen(urllib.request.Request("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(miss), headers=UA), timeout=40)):
                v = gia_that(q)
                if v: Q[q["sym"]] = v * 1000
        except Exception: pass
    y0 = today.year - 1; yrs = [y0 - 2, y0 - 1, y0]
    c12 = (today - datetime.timedelta(days=365)).isoformat()
    cand = []
    for s, evs in by.items():
        px = Q.get(s)
        if not px: continue
        per = {y: sum(v for d, v in evs.items() if int(d[:4]) == y) for y in [y0 - 3] + yrs + [today.year]}
        ttm = sum(v for d, v in evs.items() if d > c12)
        n4 = max(sum(1 for y in [y0 - 3] + yrs if per[y] > 0), sum(1 for y in yrs + [today.year] if per[y] > 0))   # 3 trên 4 năm, tính cả năm nay (VIB chia 2024, 2025, 2026)
        avg = sum(per[y] for y in yrs) / 3
        if n4 < 3 or ttm / px * 100 < 5: continue
        prev = sorted(per[y] for y in yrs if per[y] > 0)
        ld = max(evs)
        cand.append({"s": s, "last": ld, "lastd": evs[ld], "px": px, "ttm": ttm, "dyT": round(ttm / px * 100, 1), "dy3": round(avg / px * 100, 1),
                     "yrs": {str(y): per[y] for y in yrs}, "n4": n4, "spike": bool(prev) and ttm > 2.5 * prev[len(prev) // 2]})
    with ThreadPoolExecutor(8) as ex: H3 = dict(ex.map(hist, sorted({c["s"] for c in cand} - set(H) - set(H2))))
    H3.update(H); H3.update(H2)
    nx = {}
    for x in out:
        if x["ex"] >= today.isoformat() and x["s"] not in nx: nx[x["s"]] = {"ex": x["ex"], "d": x["d"], "dy": x["dy"]}
    big = []
    for c in cand:
        h = H3.get(c["s"])
        # chia từ 10% giá mỗi năm: khớp từ 0,3 tỷ; chia 5-10%: phải khớp từ 2 tỷ như PP1 (29/12/2026: ngưỡng 10% bỏ sót đúng nhóm mã máy mua được, VIB, PAN, LCG, IJC)
        if not h or h["val"] < (0.3 if max(c["dyT"], c["dy3"]) >= 10 else 2) or len(flags.get(c["s"]) or []) > 1: continue
        # đoán đợt GDKHQ tới theo ngày các năm trước (3 năm gần nhất): ngày chiếu sang tương lai có nhiều năm trùng nhất (±25 ngày)
        pj = []
        for d0, v in by[c["s"]].items():
            if int(d0[:4]) < y0 - 2: continue
            for yy in (today.year, today.year + 1):
                q = proj(d0, yy)
                if today < q <= today + datetime.timedelta(days=365) and not any(abs((datetime.date.fromisoformat(d1) - q).days) <= 25 for d1 in by[c["s"]]):
                    pj.append((q, int(d0[:4]), v))
        fcx = None
        if pj and not nx.get(c["s"]):
            best = max(pj, key=lambda z: (len({w[1] for w in pj if abs((w[0] - z[0]).days) <= 25}), -(z[0] - today).days))
            grp = sorted(w for w in pj if abs((w[0] - best[0]).days) <= 25)
            ny = len({w[1] for w in grp})
            if ny >= 2:
                fcx = {"lo": grp[0][0].isoformat(), "hi": grp[-1][0].isoformat(), "mid": grp[len(grp) // 2][0].isoformat(), "ny": ny,
                       "d": max(grp, key=lambda w: (w[1], w[0]))[2]}   # số tiền lấy lần trả gần nhất, không lấy mức giữa các năm (29/12/2026: 2.629 đợt, khi cổ tức giảm dần mức giữa đoán cao hơn thật 58% số lần, lần gần nhất 21%)
        big.append({**c, "val": h["val"], "fl": flags.get(c["s"]), "nx": nx.get(c["s"]), "fc": fcx, "board": c["s"] in SYMS})
    big.sort(key=lambda c: -min(c["dyT"], c["dy3"] * 1.5))
    # Chia từ 10% giá trong 12 tháng mà không vào bảng: ghi kèm lý do để Não mở giấy tờ (29/12/2026: TRC, HPA, MSH bị loại im lặng). Chỉ để đọc, không hiện trang.
    ro = {}
    for s, evs in by.items():
        t_ = sum(v for d, v in evs.items() if d > c12)
        if Q.get(s) and t_ / Q[s] * 100 >= 10 and s not in {c["s"] for c in big}: ro[s] = t_
    with ThreadPoolExecutor(8) as ex: H5 = dict(ex.map(hist, sorted(set(ro) - set(H3))))
    H5.update(H3); kh = []; cs_ = {c["s"] for c in cand}
    for s, t_ in ro.items():
        h = H5.get(s)
        if not h: print("chia lớn mà không đủ phiên khớp:", s); continue
        if h["val"] < 0.3: continue
        ly = "chưa đủ 3 trên 4 năm chia" if s not in cs_ else "nhiều hơn một cờ xấu: " + ", ".join(flags.get(s) or []) if len(flags.get(s) or []) > 1 else "khớp ít"
        kh.append({"s": s, "ttm": t_, "dy": round(t_ / Q[s] * 100, 1), "val": h["val"], "ly": ly})
    kh.sort(key=lambda c: -c["dy"])
    # ---- PP1: điểm mua theo lịch công bố các năm trước (backtest 2016–2026, ngày công bố thật HOSE/CafeF) ----
    # Mã trả cổ tức tiền >= 5% giá cùng mùa 2 năm liền: mua từ 10 phiên trước ngày dự kiến công bố (= ngày công bố năm trước + 1 năm),
    # có tin thì giữ như PP1 thường; quá 5 phiên chưa có tin thì bán. Chỉ dùng chỗ trống, tối đa 1 mã chưa công bố (trang + alert.py).
    pubm = {}
    for x in past:
        if x.get("disclosureDate"): pubm.setdefault((x["code"], x["effectiveDate"][:10]), x["disclosureDate"][:16].replace("T", " "))
    try:   # giờ đăng thật trên HOSE / CafeF (chính xác hơn VNDirect)
        for s_, m_ in json.load(open("data/pubcal.json")).items():
            for ex_, p_ in m_.items(): pubm[(s_, ex_)] = p_
    except Exception: pass
    D_ = datetime.date.fromisoformat
    pre, void = [], []
    for s, evs in by.items():
        p0 = Q.get(s)
        if not p0: continue
        for exq, dq in evs.items():
            pq = pubm.get((s, exq))
            if not pq or dq / p0 * 100 < 5: continue
            P = D_(pq[:10]) + datetime.timedelta(days=365)
            if not (today - datetime.timedelta(days=12) <= P <= today + datetime.timedelta(days=30)): continue
            if not any(300 <= (D_(exq) - D_(z)).days <= 430 and v / p0 * 100 >= 5 for z, v in evs.items()): continue   # năm trước nữa cũng chia >= 5%
            if any((D_(z) - D_(exq)).days >= 300 and z < today.isoformat() for z in evs): continue   # mùa này đã chia xong
            ld = [z for z in evs if exq < z < today.isoformat() and 0 <= (P - D_(z)).days <= 114 and not any(abs((D_(z) - D_(y)).days - 365) <= 45 for y in evs if y < z)]
            if ld: void.append({"s": s, "ex": max(ld), "d": evs[max(ld)]}); continue   # đợt này đã chia sớm (QTP: tạm ứng 2026 chia 05/11/2026 thay vì tháng 1/2027): lý do chờ công bố không còn
            pre.append({"s": s, "qex": exq, "qpub": pq, "P": P.isoformat(), "d": dq, "px": p0})
    with ThreadPoolExecutor(8) as ex: H4 = dict(ex.map(hist, sorted({p["s"] for p in pre} - set(H3))))
    H4.update(H3)
    pre = [{**p, "val": H4[p["s"]]["val"], "rg": H4[p["s"]]["rg"], "dy": round(p["d"] / p["px"] * 100, 2), "fl": flags.get(p["s"]), "sx": FLOOR.get(p["s"]), "board": p["s"] in SYMS}
           for p in pre if H4.get(p["s"]) and H4[p["s"]]["val"] >= 2]   # chỉ mã giao dịch từ 2 tỷ/phiên (25/12/2026)
    pre.sort(key=lambda p: p["P"])

else:
    plan, big, pre, void = prev.get("fc", []), prev.get("big", []), prev.get("pre", []), prev.get("void", [])
    kh = prev.get("kh", [])
    print("dùng lại lịch dự kiến + cổ tức khủng từ lần chạy sáng")
# Đã đọc nghị quyết, kế hoạch cổ tức bản gốc thì dùng số đó thay cho số đoán (data/cotuc.json, bỏ khi đợt đó đã chốt xong)
try:
    CT_ = json.load(open("data/cotuc.json"))
    TM_ = {s_: z_ for s_, z_ in CT_.items() if z_.get("them")}   # mã chia lớn mà bộ lọc bỏ qua, Não đã đọc giấy tờ và thêm tay (TRC, HPA, MSH 29/12/2026)
    big[:] = [c_ for c_ in big if not c_.get("tay")]
    TM_ = {s_: z_ for s_, z_ in TM_.items() if s_ not in {c_["s"] for c_ in big}}
    for q_ in (get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(TM_)) if TM_ else None) or []:
        p_, h_ = float(q_.get("lastPrice") or 0) or float(q_.get("r") or 0), TM_[q_["sym"]]["them"]
        if p_: big.append({"s": q_["sym"], "last": h_["last"], "lastd": h_["lastd"], "px": p_ * 1000, "ttm": h_["ttm"], "dyT": round(h_["ttm"] / p_ / 10, 1), "dy3": 0, "yrs": {}, "n4": 0, "spike": False, "val": h_["val"], "fl": [], "nx": None, "fc": None, "board": False, "tay": 1})
    for c_ in big:   # lịch cũ chưa đủ hai năm nhưng sổ đã đọc có ngày thì vẫn hiện (VIB 29/12/2026)
        z = CT_.get(c_["s"])
        if z and not c_.get("fc") and z.get("mid") and c_["last"] <= z["xem"]: c_["fc"] = {"lo": z["lo"], "hi": z["hi"], "mid": z["mid"], "ny": 1, "d": z["d"]}
    for L_ in (plan, [{"s": c_["s"], "_": c_["fc"]} for c_ in big if c_.get("fc")]):
        for x in L_:
            z, f_ = CT_.get(x["s"]), x.get("_", x)
            if not z or any(c_["s"] == x["s"] and c_["last"] > z["xem"] for c_ in big): continue
            f_.update({k_: z[k_] for k_ in ("d", "k", "nb", "lo", "hi", "mid") if k_ in z})
            if "dy" in f_ and f_.get("px"): f_["dy"] = round(f_["d"] / f_["px"] * 100, 2)
except Exception as e: print("đọc sổ cổ tức lỗi", e)
# Sàn hiện tại lấy trực tiếp từ bảng giá VPS (mã chuyển sàn, như HNX -> HOSE từ 28/12/2026, cập nhật ngay; VNDirect có thể chậm)
try:
    sy_ = sorted({x["s"] for L_ in (out, bonus, pre) for x in L_ if isinstance(x, dict) and x.get("s")})
    for i_ in range(0, len(sy_), 80):
        for q_ in get("https://bgapidatafeed.vps.com.vn/getliststockdata/" + ",".join(sy_[i_:i_ + 80])) or []:
            m_ = {"10": "HOSE", "02": "HNX", "03": "UPCOM"}.get(q_.get("mc"))
            if m_: FLOOR[q_["sym"]] = m_
    for L_ in (out, bonus, pre):
        for x in L_:
            if isinstance(x, dict) and x.get("s") in FLOOR and "sx" in x: x["sx"] = FLOOR[x["s"]]
except Exception as e: print("sàn VPS lỗi", e)
# Mã có nguy cơ huỷ niêm yết (cảnh báo, kiểm soát, hạn chế, đình chỉ): không ra lệnh mua. Mã đang cầm thì giữ nguyên để vẫn báo ngày bán.
try:
    from risk import risk
    T0_ = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date().isoformat()
    try: HOLD_ = {b_[0] for b_ in json.load(open("data/book.json"))["buys"] if b_[1] <= T0_ <= b_[2]}
    except Exception: HOLD_ = set()
    RK = risk(sorted({x["s"] for L_ in (out, plan, pre) for x in L_ if x.get("dy", 0) >= 4 and x.get("val", 0) >= 1}))
    for L_ in (out, plan, pre):
        for x in L_:
            if x["s"] in RK and x["s"] not in HOLD_: x["rk"] = RK[x["s"]]
            else: x.pop("rk", None)
    print("nguy cơ huỷ niêm yết:", RK)
except Exception as e: print("lọc nguy cơ huỷ lỗi", e)
json.dump({"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
           "rule": {"dy": 5, "val": 2, "flags": 1, "win": 10, "min": 6, "run": 5, "pre": 0}, "ev": out, "fc": plan, "big": big, "bonus": bonus, "pre": pre, "void": void, "kh": kh},
          open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
if FULL: print("cổ tức khủng:", [(c["s"], c["dyT"], c["dy3"], c["spike"]) for c in big])
ok = [x for x in out if x["dy"] >= 5 and x["val"] >= 0.5]
if FULL: print("PP1 theo lịch năm trước:", [(p["s"], p["P"], p["dy"]) for p in pre])
if FULL: print("dự kiến:", [(f["s"], f["mid"], f["dy"], len(f["past"]), f["of"]) for f in plan])
print(len(out), "sự kiện,", len(ok), "đạt:", [(x["s"], x["ex"], x["dy"]) for x in ok])
