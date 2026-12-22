# Tạo index.html từ scripts/page.html, nhúng danh sách ngành và mức tham khảo hiện có.
import json
b = json.load(open("data/base.json"))
B = {"asof": b["asof"], "newsAt": "", "groups": b["groups"], "base": b["base"], "dfn": b.get("dfn", {}), "vni": b.get("vni"), "ex": []}
enc = lambda o: json.dumps(o, ensure_ascii=False).replace("<", "\\u003c")
open("index.html", "w").write(open("scripts/page.html").read().replace("__BASE__", enc(B)).replace("__NEWS__", "[]"))
