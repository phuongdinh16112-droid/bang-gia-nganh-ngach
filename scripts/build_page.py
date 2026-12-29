# Tạo index.html từ scripts/page.html, nhúng danh sách ngành và mức tham khảo hiện có. Muốn sửa trang thì sửa page.html rồi chạy tệp này, không sửa index.html.
import json
def dung():
    b = json.load(open("data/base.json"))
    B = {"asof": b["asof"], "newsAt": "", "groups": b["groups"], "base": b["base"], "dfn": b.get("dfn", {}), "rk": b.get("rk", {}), "vni": b.get("vni"), "ex": []}
    enc = lambda o: json.dumps(o, ensure_ascii=False).replace("<", "\\u003c")
    return open("scripts/page.html").read().replace("__BASE__", enc(B)).replace("__NEWS__", "[]")
if __name__ == "__main__": open("index.html", "w").write(dung())
