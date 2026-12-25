# Báo về điện thoại qua app GitHub khi chưa có khóa NTFY_TOPIC: mỗi ngày 1 issue "Lệnh dd/mm" (nhắc tên chủ repo để GitHub đẩy thông báo),
# mỗi lệnh / báo lỗi là 1 bình luận. Dùng GITHUB_TOKEN có sẵn của workflow (quyền issues: write), không cần khóa riêng.
import json, os, datetime, urllib.request
TOKEN = os.environ.get("GH_TOKEN"); REPO = os.environ.get("GITHUB_REPOSITORY", "")
F = "data/gh_issue.json"
PAGE = "https://phuongdinh16112-droid.github.io/bang-gia-nganh-ngach/#sig"
def on(): return bool(TOKEN and REPO)
def _api(method, path, data=None):
    r = urllib.request.Request("https://api.github.com" + path, data=json.dumps(data).encode() if data is not None else None, method=method,
                               headers={"Authorization": "Bearer " + TOKEN, "Accept": "application/vnd.github+json", "User-Agent": "bang-gia-nganh-ngach"})
    return json.load(urllib.request.urlopen(r, timeout=20))
def send(title, body):
    if not on(): return False
    try:
        vn = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
        today = vn.isoformat()
        try: S = json.load(open(F))
        except Exception: S = {}
        if S.get("d") != today or not S.get("n"):
            if S.get("n"):
                try: _api("PATCH", f"/repos/{REPO}/issues/{S['n']}", {"state": "closed"})   # đóng issue hôm trước
                except Exception: pass
            owner = REPO.split("/")[0]
            n = _api("POST", f"/repos/{REPO}/issues", {"title": f"Lệnh {vn:%d/%m/%Y}",
                     "body": f"@{owner} lệnh mua/bán và báo lỗi hôm nay, mỗi việc là một bình luận bên dưới.\nTrang: {PAGE}\n\nĐang báo qua GitHub vì chưa có khóa NTFY_TOPIC. Bật thông báo của app GitHub trên điện thoại để nhận."})["number"]
            S = {"d": today, "n": n}; json.dump(S, open(F, "w"))
        _api("POST", f"/repos/{REPO}/issues/{S['n']}/comments", {"body": f"**{title}**\n\n{body}"})
        return True
    except Exception as e:
        print("GitHub báo lỗi", e); return False
