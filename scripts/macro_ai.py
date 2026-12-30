# Chuyên gia AI: đọc tin vĩ mô/thế giới + số liệu thị trường → phân tích suy luận dài hạn → data/macro.json["ai"]
# Cần secret ANTHROPIC_API_KEY trong GitHub; không có thì bỏ qua (trang dùng nhận định theo luật).
import json, os, re, sys
P = sys.argv[1] if len(sys.argv) > 1 else "data/macro.json"
if not os.environ.get("ANTHROPIC_API_KEY"): print("Chưa có ANTHROPIC_API_KEY: bỏ qua"); sys.exit(0)
import anthropic
m = json.load(open(P))
ctx = {k: m.get(k) for k in ("asof", "vni", "brent", "groups", "season", "pp2")}
heads = "\n".join("- " + n["t"] for n in m.get("news", [])[:80])
prompt = f"""Bạn là trưởng phòng phân tích vĩ mô cho nhà đầu tư cổ phiếu Việt Nam. Hôm nay {m.get('asof')}.

Số liệu thị trường (JSON): {json.dumps(ctx, ensure_ascii=False)}

Tiêu đề tin 3 ngày qua (CafeF: vĩ mô, tài chính quốc tế, chứng khoán):
{heads}

Hãy phân tích như chuyên gia thật: lọc tin nào thực sự quan trọng, rồi suy luận chuỗi nhân quả dài (sự kiện → kênh truyền dẫn → tác động tới lạm phát, lãi suất, tỷ giá, dòng tiền, giá hàng hóa → ngành/nhóm cổ phiếu Việt Nam nào hưởng lợi/bất lợi, sau bao lâu). Nêu rõ kỳ hạn (1–4 tuần, 1–3 tháng, 3–12 tháng), các kịch bản có xác suất, dấu hiệu xác nhận cần theo dõi, và việc cụ thể nên làm. Không nói chung chung, không lặp lại tiêu đề; dùng số liệu khi có. Nhà đầu tư dùng 2 phương pháp: PP1 Lướt cổ tức (mua trước GDKHQ, bán trước GDKHQ 3 phiên, lướt T+0) và PP2 Cổ phiếu dẫn sóng (10 mã mạnh nhất, chỉ khi VN-Index trên MA50).

Chỉ trả về JSON (tiếng Việt, ngắn gọn từng ý):
{{"boi_canh": "2–3 câu nhận định bức tranh lớn",
 "chuoi": [{{"su_kien": "...", "suy_luan": "A → B → C → D", "ky_han": "...", "loi": ["nhóm/mã"], "hai": ["nhóm/mã"]}}],
 "kich_ban": [{{"ten": "...", "xac_suat": "..%", "dau_hieu": "...", "hanh_dong": "..."}}],
 "theo_doi": ["mốc/chỉ báo sắp tới cần canh"],
 "ket_luan": "nhận định, không ra lệnh mua bán; chỉ dựa trên tiêu đề nên phải nói rõ điều gì chưa đọc bản gốc"}}
Tối đa 5 chuỗi, 3 kịch bản."""
c = anthropic.Anthropic(timeout=600)
r = c.messages.create(model="claude-opus-5-6", max_tokens=8000, thinking={"type": "adaptive"},
                      output_config={"effort": "high"}, messages=[{"role": "user", "content": prompt}])
if r.stop_reason not in ("end_turn", "max_tokens"): print("AI dừng:", r.stop_reason); sys.exit(0)
txt = "".join(b.text for b in r.content if b.type == "text")
j = re.search(r"\{.*\}", txt, re.S)
try: ai = json.loads(j.group(0))
except Exception as e: print("Không đọc được JSON", e, txt[:300]); sys.exit(0)
ai["asof"] = m.get("asof"); m["ai"] = ai
json.dump(m, open(P, "w"), ensure_ascii=False, indent=1); print(json.dumps(ai, ensure_ascii=False)[:600])
