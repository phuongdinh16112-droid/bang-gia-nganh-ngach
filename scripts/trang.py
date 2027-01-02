# Canh trang đứng yên: kho đã có bản mới mà trang công khai còn bản cũ thì nhắn điện thoại (02/01/2027: trang đứng một ngày không ai biết).
# scout.yml gọi đầu bước gộp, cả cuối tuần: lúc đó kho đang giữ bản của lượt TRƯỚC, đáng ra đã lên trang từ lâu.
import datetime, json, os, sys, time, urllib.request
URL = os.environ.get("TRANG", "https://phuongdinh16112-droid.github.io/bang-gia-nganh-ngach")
TEP = ("scout.json", "signals.json", "sieu.json")
def luc(s): return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
def cu(kho, trang, nay, cho=60):   # bản trong kho đã hơn `cho` phút mà trang vẫn cũ hơn nó
    return luc(trang) < luc(kho) and (nay - luc(kho)).total_seconds() > cho * 60
def main():
    nay, hong = datetime.datetime.now(datetime.timezone.utc), []
    for f in TEP:
        try: k = json.load(open("data/" + f))["at"]
        except Exception: continue
        try: t = json.load(urllib.request.urlopen(f"{URL}/data/{f}?t={time.time():.0f}", timeout=25))["at"]
        except Exception as e: print("không mở được", f, type(e).__name__); hong.append(f"{f}: không mở được"); continue
        if cu(k, t, nay): hong.append(f"{f}: trang {luc(t) + datetime.timedelta(hours=7):%H:%M %d/%m}, kho {luc(k) + datetime.timedelta(hours=7):%H:%M %d/%m}")
    print("trang:", "; ".join(hong) or "mới"); topic = os.environ.get("NTFY_TOPIC")
    if hong and topic: urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/", data=json.dumps({"topic": topic, "title": "Trang đang đứng yên", "message": "Chưa nhận dữ liệu mới, đừng làm theo số trên trang. " + "; ".join(hong), "priority": 4, "tags": ["warning"]}).encode(), method="POST", headers={"Content-Type": "application/json"}), timeout=20)
    return hong
if __name__ == "__main__": main()
