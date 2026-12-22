# Backtest sâu chiến lược cổ tức tiền trên toàn thị trường (mã vốn hóa >= 300 tỷ), 2014 → nay.
# Dữ liệu: giá VNDirect (giá thật + điều chỉnh), lịch công bố VNDirect (2021+). Chạy tay: python3 scripts/div_bt.py out.json
# Mốc so sánh: rổ đều toàn bộ mã trong mẫu (loại phần lãi do thị trường chung) và VN-Index.
import json, os, sys, glob, statistics, bisect, collections, datetime
C = os.environ.get("BT_CACHE", "/tmp/claude-0/s/480236190059/scratchpad/cache")
FB, FS, TAX = 0.0015, 0.0025, 0.05
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date().isoformat()
U = json.load(open(C + "/universe.json"))
P = {}
for s in U:
    f = f"{C}/{s}.json"
    if os.path.exists(f):
        d = [x for x in json.load(open(f)) if x[0] < today and x[1] and x[2]]
        if len(d) > 300: P[s] = d
V = {d: c for d, c in json.load(open(C + "/VNINDEX.json")) if d < today}
VD = sorted(V); VI = {d: i for i, d in enumerate(VD)}
def vma50(d):
    i = VI.get(d)
    if i is None or i < 50: return None
    return V[d] > sum(V[x] for x in VD[i - 49:i + 1]) / 50
# Rổ đều toàn mẫu
px = {s: {x[0]: x[2] for x in d} for s, d in P.items()}
BI, lvl = {}, 1.0
for i, d in enumerate(VD):
    if i:
        p0 = VD[i - 1]; g = [px[s][d] / px[s][p0] for s in P if d in px[s] and p0 in px[s]]
        g = [x for x in g if 0.6 < x < 1.4]
        if g: lvl *= sum(g) / len(g)
    BI[d] = lvl
def rel(T, a, b): return (T[b] / T[a] - 1) * 100 if a in T and b in T else None

# Lịch công bố (2021+): mã -> [(ngày GDKHQ, ngày công bố)]
PUB = collections.defaultdict(list)
for e in json.load(open(C + "/events_all.json")):
    if e["effectiveDate"] and e["disclosureDate"] and e["disclosureDate"] <= e["effectiveDate"]:
        PUB[e["code"]].append((e["effectiveDate"][:10], e["disclosureDate"][:10]))

EL = [20, 15, 10, 7, 5, 3, 2, 1]; XL = [-1, 0, 1, 2, 3, 5]
rows = []
for s, d in P.items():
    u = [x[1] * 1000 for x in d]; c = [x[2] for x in d]; ds = [x[0] for x in d]; val = [x[3] for x in d]
    evs = []
    for k in range(1, len(d)):
        adj = (c[k] / u[k]) / (c[k - 1] / u[k - 1])
        if adj < 1.002: continue
        D = u[k - 1] * (1 - 1 / adj); r = round(D / 100) * 100
        if r <= 0 or abs(D - r) > 12 or r / u[k - 1] > 0.2: continue
        evs.append((k, r))
    for j, (k, D) in enumerate(evs):
        if k < 60 or k + 6 >= len(d): continue
        pre = u[k - 1]; dy = D / pre * 100
        liq = statistics.mean(val[k - 30:k - 10]) / 1e9
        # trả cổ tức tiền đều: số năm (trong 3 năm trước) có GDKHQ tiền >= 3%
        yrs = {ds[kk][:4] for kk, DD in evs[:j] if ds[kk] < ds[k] and int(ds[k][:4]) - int(ds[kk][:4]) <= 3 and DD / u[kk - 1] * 100 >= 3}
        # đã chia đợt nào trong 9 tháng trước (lịch đoán được từ năm ngoái)
        r = {"s": s, "ex": ds[k], "dy": round(dy, 2), "liq": round(liq, 2), "reg": len(yrs), "R": {}, "B": {}, "V": {}}
        # Sau GDKHQ: mua/giữ từ giá đóng cửa phiên GDKHQ, đo 5/10/20 phiên (không còn cổ tức)
        r["pre20"] = round((c[k - 1] / c[k - 21] - 1) * 100, 2)              # chạy 20 phiên trước GDKHQ
        r["trk"] = c[k - 1] > sum(c[k - 50:k]) / 50                           # trên MA50 trước GDKHQ
        r["exd"] = round((c[k] / c[k - 1] - 1) * 100, 2)                      # phản ứng ngày GDKHQ (đã điều chỉnh)
        r["vuk"] = vma50(ds[k])
        r["post"] = {}
        for X in (5, 10, 20):
            if k + X < len(d):
                r["post"][X] = (round((c[k + X] / c[k] - 1) * 100, 2), rel(BI, ds[k], ds[k + X]))
        # ngày công bố thật (nếu có)
        for ex, pub in PUB.get(s, []):
            if ex == ds[k]:
                i = bisect.bisect_right(ds, pub)  # phiên đầu tiên SAU ngày công bố
                r["lag"] = k - i if i < k else None
        for E in EL:
            b = k - E; buy = c[b]
            r.setdefault("run", {})[E] = round((c[b] / c[b - 20] - 1) * 100, 2)        # chạy 20 phiên trước khi mua
            r.setdefault("tr", {})[E] = c[b] > sum(c[b - 49:b + 1]) / 50              # trên MA50
            r.setdefault("vu", {})[E] = vma50(ds[b])
            for X in XL:
                z = k + X; tax = TAX * D / pre if X >= 0 else 0
                key = f"{E},{X}"
                r["R"][key] = ((c[z] * (1 - FS)) / (buy * (1 + FB)) - 1 - tax) * 100
                r["B"][key] = rel(BI, ds[b], ds[z]); r["V"][key] = rel(V, ds[b], ds[z])
            # chốt sớm trước GDKHQ nếu lãi >= m × cổ tức (không nhận cổ tức, không thuế), không thì bán phiên GDKHQ
            for m in (1, 1.5, 2):
                z = next((i for i in range(b + 1, k) if c[i] / buy - 1 >= m * dy / 100), None)
                key = f"{E},tp{m}"
                if z is None: r["R"][key] = r["R"][f"{E},0"]; zz = k
                else: r["R"][key] = ((c[z] * (1 - FS)) / (buy * (1 + FB)) - 1) * 100; zz = z
                r["B"][key] = rel(BI, ds[b], ds[zz]); r.setdefault("hd", {})[key] = zz - b
        rows.append(r)
rows.sort(key=lambda r: r["ex"])
print("events", len(rows), "stocks", len(P), file=sys.stderr)

def st(rs, key, E=None):
    v = [r["R"][key] for r in rs if key in r["R"]]
    if len(v) < 15: return None
    ex = [r["R"][key] - r["B"][key] for r in rs if key in r["R"] and r["B"].get(key) is not None]
    m = statistics.mean(v); sd = statistics.pstdev(v)
    hold = statistics.mean(r.get("hd", {}).get(key, (E or 0) + int(key.split(",")[1]) if key.split(",")[1].lstrip("-").isdigit() else E) for r in rs) if E is not None else None
    return {"n": len(v), "avg": round(m, 2), "med": round(statistics.median(v), 2), "win": round(sum(x > 0 for x in v) / len(v) * 100),
            "ex": round(statistics.mean(ex), 2) if ex else None, "t": round(m / (sd / len(v) ** .5), 1) if sd else None,
            "ps": round(m / max(hold, 1), 3) if hold else None}
OUT = {"n": len(rows), "stocks": len(P)}
F = lambda **kw: (lambda r: all(f(r) for f in kw.values()))
# 1) Lưới ngưỡng cổ tức × E × X
grid = {}
for th in (3, 4, 5, 6, 7, 8, 10):
    rs = [r for r in rows if r["dy"] >= th and r["liq"] >= 0.5]
    for E in EL:
        for X in XL:
            v = st(rs, f"{E},{X}", E)
            if v: grid[f"{th}|{E}|{X}"] = v
OUT["grid"] = grid
# 2) Lát cắt tại dy>=5, mua E, bán X=0
def slices(E):
    k = f"{E},0"; base = [r for r in rows if r["dy"] >= 5 and r["liq"] >= 0.5]
    S = {"all": st(base, k, E)}
    for a, b in ((0.5, 2), (2, 10), (10, 1e9)): S[f"liq {a}-{b}"] = st([r for r in base if a <= r["liq"] < b], k, E)
    for a, b in ((-99, -5), (-5, 0), (0, 5), (5, 15), (15, 999)): S[f"run {a}..{b}"] = st([r for r in base if a <= r["run"][E] < b], k, E)
    S["trên MA50"] = st([r for r in base if r["tr"][E]], k, E); S["dưới MA50"] = st([r for r in base if not r["tr"][E]], k, E)
    S["VNI trên MA50"] = st([r for r in base if r["vu"][E]], k, E); S["VNI dưới MA50"] = st([r for r in base if r["vu"][E] is False], k, E)
    for g in (0, 1, 2, 3): S[f"đều {g} năm"] = st([r for r in base if r["reg"] == g], k, E)
    for a, b in ((5, 6), (6, 8), (8, 10), (10, 99)): S[f"dy {a}-{b}"] = st([r for r in base if a <= r["dy"] < b], k, E)
    for m in (1, 1.5, 2): S[f"chốt sớm {m}×cổ tức"] = st(base, f"{E},tp{m}", E)
    S["năm"] = {y: st([r for r in base if r["ex"][:4] == y], k, E) for y in sorted({r["ex"][:4] for r in base})}
    return S
OUT["slices"] = {E: slices(E) for E in (10, 5, 3)}
# 2b) Sau GDKHQ: giảm hay tăng tiếp, nhóm nào hồi
def pst(rs, X):
    v = [r["post"][X] for r in rs if X in r["post"] and r["post"][X][1] is not None]
    if len(v) < 20: return None
    a = [x[0] for x in v]; e = [x[0] - x[1] for x in v]
    return {"n": len(v), "avg": round(statistics.mean(a), 2), "up": round(sum(x > 0 for x in a) / len(a) * 100),
            "ex": round(statistics.mean(e), 2), "beat": round(sum(x > 0 for x in e) / len(e) * 100)}
def pgroups(base):
    G = {"tất cả": base}
    G["trên MA50"] = [r for r in base if r["trk"]]; G["dưới MA50"] = [r for r in base if not r["trk"]]
    for a, b in ((-99, -5), (-5, 0), (0, 5), (5, 15), (15, 999)): G[f"chạy trước {a}..{b}%"] = [r for r in base if a <= r["pre20"] < b]
    for a, b in ((-99, -2), (-2, 0), (0, 2), (2, 99)): G[f"phiên GDKHQ {a}..{b}%"] = [r for r in base if a <= r["exd"] < b]
    for a, b in ((0, 3), (3, 5), (5, 8), (8, 99)): G[f"cổ tức {a}-{b}%"] = [r for r in base if a <= r["dy"] < b]
    G["VNI trên MA50"] = [r for r in base if r["vuk"]]; G["VNI dưới MA50"] = [r for r in base if r["vuk"] is False]
    for a, b in ((0.5, 2), (2, 10), (10, 1e9)): G[f"thanh khoản {a}-{b} tỷ"] = [r for r in base if a <= r["liq"] < b]
    G["trên MA50 + chạy trước ≥5%"] = [r for r in base if r["trk"] and r["pre20"] >= 5]
    G["trên MA50 + VNI trên MA50"] = [r for r in base if r["trk"] and r["vuk"]]
    G["dưới MA50 + VNI dưới MA50"] = [r for r in base if not r["trk"] and r["vuk"] is False]
    return {g: {X: pst(rs, X) for X in (5, 10, 20)} for g, rs in G.items()}
allp = [r for r in rows if r["liq"] >= 0.5]
OUT["post"] = pgroups(allp)
OUT["post_test"] = {"<2021": pgroups([r for r in allp if r["ex"] < "2021"]), ">=2021": pgroups([r for r in allp if r["ex"] >= "2021"])}
# Giữ qua GDKHQ có điều kiện: mua E10 (dy>=5), tới GDKHQ nếu điều kiện đúng thì giữ thêm H phiên, không thì bán
def cond_hold(cond, H, E=10):
    v = []
    for r in rows:
        if r["dy"] < 5 or r["liq"] < 0.5 or H not in r["post"] or r["post"][H][1] is None: continue
        a = r["R"][f"{E},0"]; b = r["B"][f"{E},0"]
        if b is None: continue
        if cond(r):  # giữ: nhân thêm lợi nhuận sau GDKHQ
            a = ((1 + a / 100) * (1 + r["post"][H][0] / 100) - 1) * 100; b = ((1 + b / 100) * (1 + r["post"][H][1] / 100) - 1) * 100
        v.append((a, b, r["ex"]))
    f = lambda vv: {"n": len(vv), "avg": round(statistics.mean(x[0] for x in vv), 2), "ex": round(statistics.mean(x[0] - x[1] for x in vv), 2)} if vv else None
    return {"all": f(v), "<2021": f([x for x in v if x[2] < "2021"]), ">=2021": f([x for x in v if x[2] >= "2021"])}
OUT["hold"] = {f"{n} · giữ {H}": cond_hold(c, H) for H in (5, 10, 20) for n, c in (
    ("bán ngay", lambda r: False), ("giữ tất cả", lambda r: True), ("giữ nếu trên MA50", lambda r: r["trk"]),
    ("giữ nếu trên MA50 và VNI trên MA50", lambda r: r["trk"] and r["vuk"]), ("giữ nếu phiên GDKHQ tăng", lambda r: r["exd"] > 0))}
# 3) Thực tế: mua phiên sau ngày công bố (2021+), bán phiên GDKHQ
real = [r for r in rows if r.get("lag") is not None and r["dy"] >= 5 and r["liq"] >= 0.5 and r["lag"] >= 1]
OUT["lag"] = {"n": len(real), "med": statistics.median(r["lag"] for r in real) if real else None,
              "dist": dict(collections.Counter(min(r["lag"], 25) // 5 * 5 for r in real))}
def realst(rs, Ecap, X=0):
    v = []
    for r in rs:
        E = min([e for e in EL if e <= min(r["lag"], Ecap)], default=None, key=lambda e: -e)
        if E is None: continue
        v.append((r["R"][f"{E},{X}"], r["B"][f"{E},{X}"], E))
    if not v: return None
    a = [x[0] for x in v]
    return {"n": len(v), "avg": round(statistics.mean(a), 2), "win": round(sum(x > 0 for x in a) / len(a) * 100),
            "ex": round(statistics.mean(x[0] - x[1] for x in v if x[1] is not None), 2), "E": round(statistics.mean(x[2] for x in v), 1)}
OUT["real"] = {f"mua ngay khi công bố, tối đa {c} phiên trước": realst(real, c) for c in (20, 15, 10, 7, 5, 3)}
OUT["real_th"] = {th: realst([r for r in real if r["dy"] >= th], 10) for th in (5, 6, 7, 8)}
# 4) Chọn trên 2014-2020, kiểm tra 2021+
cands = []
for th in (4, 5, 6, 7, 8):
    for E in (15, 10, 7, 5, 3):
        for X in (0, 1, 2):
            for liq in (0.5, 2):
                for runmax in (999, 15, 5):
                    for reg in (0, 1, 2):
                        f = lambda r: r["dy"] >= th and r["liq"] >= liq and r["run"][E] < runmax and r["reg"] >= reg
                        tr = st([r for r in rows if r["ex"] < "2021" and f(r)], f"{E},{X}", E)
                        te = st([r for r in rows if r["ex"] >= "2021" and f(r)], f"{E},{X}", E)
                        if tr and te and tr["n"] >= 40: cands.append({"th": th, "E": E, "X": X, "liq": liq, "run": runmax, "reg": reg, "train": tr, "test": te})
cands.sort(key=lambda x: -x["train"]["ex"])
OUT["wf_top"] = cands[:12]
OUT["wf_rank_corr"] = None
if cands:
    import math
    a = [x["train"]["ex"] for x in cands]; b = [x["test"]["ex"] for x in cands]
    ra = {v: i for i, v in enumerate(sorted(a))}; rb = {v: i for i, v in enumerate(sorted(b))}
    xa = [ra[v] for v in a]; xb = [rb[v] for v in b]; ma, mb = statistics.mean(xa), statistics.mean(xb)
    OUT["wf_rank_corr"] = round(sum((p - ma) * (q - mb) for p, q in zip(xa, xb)) / math.sqrt(sum((p - ma) ** 2 for p in xa) * sum((q - mb) ** 2 for q in xb)), 2)
# 5) Mô phỏng danh mục: N phần vốn, vào theo thứ tự tín hiệu, lãi kép
def sim(f, E, X, slots=5, start="2014"):
    sig = [r for r in rows if f(r) and r["ex"] >= start]
    ent = []
    for r in sig:
        ds = [x[0] for x in P[r["s"]]]; k = ds.index(r["ex"])
        ent.append((ds[k - E], ds[k + X], r["R"][f"{E},{X}"]))
    ent.sort(); free = [("0000", 1.0 / slots)] * slots; eq_hist = []
    taken = 0
    for a, b, ret in ent:
        free.sort(key=lambda x: x[0])
        if free[0][0] > a: continue
        _, cap = free.pop(0); free.append((b, cap * (1 + ret / 100))); taken += 1
    total = sum(c for _, c in free)
    yrs = (datetime.date.fromisoformat(VD[-1]) - datetime.date.fromisoformat(f"{start}-01-02")).days / 365.25
    vni = V[VD[-1]] / V[next(d for d in VD if d >= start)]
    bi = BI[VD[-1]] / BI[next(d for d in VD if d >= start)]
    return {"trades": taken, "of": len(ent), "x": round(total, 2), "cagr": round((total ** (1 / yrs) - 1) * 100, 1),
            "vni_cagr": round((vni ** (1 / yrs) - 1) * 100, 1), "ro_cagr": round((bi ** (1 / yrs) - 1) * 100, 1)}
OUT["sim"] = {}
for name, f, E, X in [("dy>=5 E10 X0", lambda r: r["dy"] >= 5 and r["liq"] >= 0.5, 10, 0),
                      ("dy>=5 E5 X0", lambda r: r["dy"] >= 5 and r["liq"] >= 0.5, 5, 0),
                      ("dy>=6 E10 X0", lambda r: r["dy"] >= 6 and r["liq"] >= 0.5, 10, 0),
                      ("dy>=7 E10 X0", lambda r: r["dy"] >= 7 and r["liq"] >= 0.5, 10, 0)]:
    for sl in (3, 5, 10):
        OUT["sim"][f"{name} · {sl} phần"] = sim(f, E, X, sl)
import pickle; os.environ.get("DUMP") and pickle.dump(rows, open(os.environ["DUMP"], "wb"))
json.dump(OUT, open(sys.argv[1] if len(sys.argv) > 1 else "/dev/stdout", "w"), ensure_ascii=False, indent=1)
