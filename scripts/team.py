# Trưởng phòng: sau mỗi lượt chạy, soát lại các bước tự động (giờ chạy cuối, kết quả) -> data/team.json
# Trang (tab Bộ máy) so giờ chạy cuối với lịch từng bạn để báo đúng giờ / trễ / lỗi.
import json, os, sys, datetime as dt

OUT = sys.argv[1] if len(sys.argv) > 1 else "data/team.json"
NOW = dt.datetime.now(dt.timezone.utc)
TODAY = (NOW + dt.timedelta(hours=7)).date().isoformat()


def load(f):
    try: return json.load(open("data/" + f))
    except Exception: return None


def stamp(d, k="at"):   # giờ chạy cuối, chuẩn ISO UTC
    v = (d or {}).get(k)
    if not v: return None
    return v + "T01:30:00Z" if len(v) == 10 else v   # chỉ có ngày -> coi như lượt 8:30 sáng


S, bad = {}, []
def put(k, d, n, ok=True, why="", key="at"):
    S[k] = {"at": stamp(d, key), "n": n}
    if not ok: S[k]["err"] = why; bad.append(why)


q = load("quotes.json"); qq = (q or {}).get("q") or {}
nq = sum(1 for v in qq.values() if v and (v[3] or v[0]) > 0)
put("gia", q, f"{nq} mã", nq >= 0.8 * max(len(qq), 1) and nq > 0, f"Bảng giá chỉ có {nq}/{len(qq)} mã có giá")

b = load("base.json"); nb = len((b or {}).get("base") or {})
put("nen", b, f"{nb} mã", nb > 0, "Dữ liệu nền trống", "asof")

n = load("news.json"); it = (n or {}).get("items") or []
d24 = (NOW - dt.timedelta(hours=24)).timestamp()
def ts(p):
    try: return dt.datetime.fromisoformat(p).timestamp()
    except Exception: return 0
n24 = sum(1 for x in it if ts(x.get("p", "")) >= d24)
put("tin", n, f"{n24} tin 24 giờ · {len((n or {}).get('tags') or {})} mã có tin đáng chú ý", bool(it), "Không lấy được tin")

e = load("early.json"); ne = len((e or {}).get("items") or [])
put("doc", e, f"{ne} mã có cổ tức trong tài liệu", e is not None, "Đọc tài liệu lỗi")

sc = load("screen.json"); fl = (sc or {}).get("flags") or {}
put("loc", sc, f"{len(fl)} mã đã soát, {sum(1 for v in fl.values() if v)} mã có cờ", bool(fl), "Lọc cờ trống")

r = load("research.json"); bt = load("backtest.json")
put("ng", r, f"{(r or {}).get('n', 0):,} đợt cổ tức từ {str((r or {}).get('from', ''))[:4]}".replace(",", "."), bool(r and bt), "Backtest lỗi")

g = load("signals.json"); ev = (g or {}).get("ev") or []
put("sig", g, f"{len(ev)} mã sắp GDKHQ đang theo dõi", g is not None, "Tín hiệu lỗi")

m = load("macro.json"); br = (m or {}).get("brent") or {}
put("vm", m, f"Brent {br.get('px', '—')} USD · VN-Index {'trên' if (m or {}).get('vni', {}).get('up') else 'dưới'} MA50" if isinstance(br, dict) else "", m is not None, "Vĩ mô lỗi", "at" if (m or {}).get("at") else "asof")

st = load("alert_state.json") or {}
key = bool(os.environ.get("NTFY_TOPIC"))
S["bao"] = {"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "n": f"{sum(1 for v in st.values() if v == TODAY)} lệnh đã báo hôm nay", "key": key}
if not key: S["bao"]["err"] = "Chưa có khóa NTFY_TOPIC trong GitHub Secrets"; bad.append(S["bao"]["err"])

json.dump({"at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "s": S, "bad": bad}, open(OUT, "w"), ensure_ascii=False, indent=0)
print("trưởng phòng:", "ổn" if not bad else "; ".join(bad))
