# Lưu kết quả lượt "Tính lại toàn bộ" (chạy ~30 phút, trong lúc đó lượt cập nhật giá đã lưu thêm bản mới).
# Trước 25/12/2026 dùng "git pull --rebase -X ours": khi trùng file thì giữ bản cũ trên kho, làm mất signals.json, macro.json vừa tính.
# Nay: lấy bản mới nhất trên kho, đặt các file vừa tính lên trên, rồi mới lưu.
import json, os, shutil, subprocess, sys, time, datetime
run = lambda *a, ck=True: subprocess.run(a, check=ck, capture_output=True, text=True)
KEEP = ("fc", "big", "pre", "void")   # phần chỉ lượt toàn bộ mới tính; phần còn lại lượt cập nhật giá tính mới hơn
run("git", "add", "data")
F = [f for f in run("git", "-c", "core.quotepath=off", "diff", "--cached", "--name-only", "--diff-filter=AM", "--", "data").stdout.split("\n") if f]
if not F: print("Không có thay đổi"); sys.exit()
T = os.path.join(os.environ.get("RUNNER_TEMP") or "/tmp", "full_out"); shutil.rmtree(T, ignore_errors=True)
for f in F: os.makedirs(os.path.dirname(f"{T}/{f}"), exist_ok=True); shutil.copy2(f, f"{T}/{f}")
msg = "Tính lại toàn bộ " + (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).strftime("%d/%m %H:%M")
for i in range(6):
    run("git", "fetch", "-q", "origin", "main"); run("git", "reset", "-q", "--hard", "FETCH_HEAD")
    for f in F:
        if f == "data/signals.json":
            try:
                a, b = json.load(open(f"{T}/{f}")), json.load(open(f))
                if b["at"] > a["at"]:
                    json.dump({**b, **{k: a[k] for k in KEEP if k in a}}, open(f, "w"), ensure_ascii=False, separators=(",", ":")); continue
            except Exception as e: print("ghép signals.json lỗi, dùng bản vừa tính:", e)
        os.makedirs(os.path.dirname(f), exist_ok=True); shutil.copy2(f"{T}/{f}", f)
    r = run(sys.executable, "scripts/build_page.py", ck=False)
    if r.returncode: print("::warning::Dựng trang lỗi", r.stderr[-300:]); run("git", "checkout", "--", "index.html")
    run("git", "add", "data", "index.html")
    if not run("git", "diff", "--cached", "--name-only").stdout.strip(): print("Kho đã có đủ"); sys.exit()
    run("git", "commit", "-q", "-m", msg)
    p = run("git", "push", "-q", "origin", "HEAD:main", ck=False)
    if p.returncode == 0: print("Đã lưu:", " ".join(F)); sys.exit()
    print("lưu bị chen, thử lại", i + 1); time.sleep(3 + 4 * i)
print("::error::Không lưu được kết quả tính lại"); sys.exit(1)
