# Backtest điểm vào/ra kiểu bảng (vượt đỉnh 20 phiên / chỉnh về MA20, cắt lỗ 2×ATR tối đa 8%, chốt lời 1,5R / 3R)
# Dữ liệu: giá điều chỉnh VNDirect (cache của research.py). ATR xấp xỉ từ giá đóng cửa (×1,3).
import json, os, sys, statistics
sys.path.insert(0, os.path.dirname(__file__))
from groups import SYMS
C = os.environ.get("BT_CACHE")
FB, FS = 0.0015, 0.0025
P = {s: [x for x in json.load(open(f"{C}/{s}.json")) if x[2]] for s in SYMS if os.path.exists(f"{C}/{s}.json")}
V = dict(json.load(open(f"{C}/VNINDEX.json")))
VD = sorted(V); VI = {d: i for i, d in enumerate(VD)}
_px = {s: {x[0]: x[2] for x in d} for s, d in P.items()}
BI = {}; lvl = 1.0
for k, d in enumerate(VD):
    if k:
        p0 = VD[k - 1]; g = [_px[s][d] / _px[s][p0] for s in _px if d in _px[s] and p0 in _px[s] and _px[s][p0]]
        g = [x for x in g if 0.5 < x < 1.5]
        if g: lvl *= sum(g) / len(g)
    BI[d] = lvl
def vup(d):
    i = VI.get(d)
    if i is None or i < 50: return None
    w = [V[x] for x in VD[i - 49:i + 1]]
    return w[-1] > sum(w) / 50
def run(entry, exitm, mfilter=None, maxhold=60):
    T = []
    for s, d in P.items():
        c = [x[2] for x in d]; ds = [x[0] for x in d]; val = [x[3] for x in d]
        i = 60
        while i < len(c) - 1:
            ma20 = sum(c[i-19:i+1]) / 20; ma50 = sum(c[i-49:i+1]) / 50
            atr = 1.3 * sum(abs(c[j] - c[j-1]) for j in range(i-13, i+1)) / 14
            trend = "up" if ma20 > ma50 and c[i] > ma50 else "dn" if ma20 < ma50 and c[i] < ma50 else "flat"
            hh = max(c[i-20:i]); liq = sum(val[i-19:i+1]) / 20 / 1e9
            sig = None
            if trend == "up" and "pull" in entry and abs(c[i] / ma20 - 1) <= 0.02: sig, buy = "pull", ma20
            elif (trend != "up" or "all" in entry) and "brk" in entry and hh < c[i] <= hh * 1.03: sig, buy = "brk", hh
            if not sig or liq < 0.5 or (mfilter is not None and vup(ds[i]) is not mfilter):
                i += 1; continue
            px = c[i]; sl = max(buy - 2 * atr, buy * 0.92)
            if sl >= px: sl = px * 0.97
            r = buy - sl if buy > sl else px - sl
            tp = buy + (1.5 if exitm == "tp1" else 3) * r
            j = i + 1; out = None
            while j < len(c) and j - i <= maxhold:
                if c[j] <= sl: out = c[j]; break
                if exitm == "trail" and c[j] >= buy + 1.5 * r: sl = max(sl, buy)  # đạt TP1 thì dời cắt lỗ về hòa vốn
                if exitm in ("tp1", "tp2") and c[j] >= tp: out = c[j]; break
                if exitm == "trail":
                    m20 = sum(c[j-19:j+1]) / 20
                    if c[j] >= buy + 3 * r or (c[j] < m20 and c[j] > buy + 1.5 * r * 0 and c[j - 1] >= m20 and j - i > 5): out = c[j]; break
                j += 1
            if out is None: j = min(j, len(c) - 1); out = c[j]
            ret = (out * (1 - FS)) / (px * (1 + FB)) * 100 - 100
            bh = (c[j] / c[i] - 1) * 100
            vr = (V[ds[j]] / V[ds[i]] - 1) * 100 if ds[i] in V and ds[j] in V else None
            br = (BI[ds[j]] / BI[ds[i]] - 1) * 100 if ds[i] in BI and ds[j] in BI else None
            T.append({"s": s, "d": ds[i], "sig": sig, "r": ret, "days": j - i, "vr": vr, "br": br})
            i = j + 1
    return T
def summ(T):
    if not T: return None
    r = [t["r"] for t in T]; dd = statistics.mean(t["days"] for t in T)
    vx = [t["r"] - t["vr"] for t in T if t["vr"] is not None]
    yrs = {}
    for t in T: yrs.setdefault(t["d"][:4], []).append(t["r"])
    return {"n": len(r), "avg": round(statistics.mean(r), 2), "win": round(100 * sum(x > 0 for x in r) / len(r)), "days": round(dd, 1),
            "perday": round(statistics.mean(r) / dd, 3), "exV": round(statistics.mean(vx), 2),
            "exB": round(statistics.mean([t["r"] - t["br"] for t in T if t["br"] is not None]), 2),
            "post21": round(statistics.mean([t["r"] for t in T if t["d"] >= "2021"]), 2),
            "yr_pos": sum(1 for v in yrs.values() if statistics.mean(v) > 0), "yrs": len(yrs)}
res = []
for entry in (("brk",), ("pull",), ("brk", "pull"), ("brk", "all")):
    for ex in ("tp1", "tp2", "trail"):
        for mf in (None, True, False):
            T = run(entry, ex, mf)
            res.append({"entry": "+".join(entry), "exit": ex, "mkt": {None: "mọi lúc", True: "VNI trên MA50", False: "VNI dưới MA50"}[mf], **(summ(T) or {})})
for r in sorted(res, key=lambda r: -r.get("perday", -9)):
    print(f'{r["entry"]:9} {r["exit"]:5} {r["mkt"]:14} n={r["n"]:5} TB={r["avg"]:+5.2f}% thắng={r["win"]}% giữ={r["days"]:4} /phiên={r["perday"]:+.3f} hơnVNI={r["exV"]:+5.2f} hơnRổ={r["exB"]:+5.2f} từ2021={r["post21"]:+5.2f} năm lãi={r["yr_pos"]}/{r["yrs"]}')
json.dump(res, open(sys.argv[1] if len(sys.argv) > 1 else "/dev/null", "w"), ensure_ascii=False)
