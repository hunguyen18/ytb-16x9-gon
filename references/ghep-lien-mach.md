# Ghép liền mạch + kiểm duyệt sâu (chủ kênh chốt 2026-11-12, video KB1)

Bối cảnh: video hướng dẫn YouTube = quay màn hình (có khung webcam góc phải dưới, phần mềm quay **tự zoom**) + voice thu
riêng bằng điện thoại. Bản đầu bị chủ kênh bắt hàng loạt lỗi:
- lặp chữ ở mối nối;
- câu nói lại 3 lần vẫn sót;
- tua nhanh thừa;
- cú zoom vô nghĩa;
- khẩu hình lệch;
- lộ thư mục riêng tư;
- cắt mất tiếng cười;
- "nghe/nhìn ra rõ chỗ cắt".

Bản cuối đạt "khá tiến bộ" nhờ các quy tắc dưới đây.

## 1. Vì sao người xem nhận ra mối cắt

| Lộ ra do | Cách sửa (seamless.py) |
|---|---|
| Khoảng nghỉ đều tăm tắp 0.2s | Nghỉ theo NGHĨA: hết câu 0.48s · phẩy / câu nối tiếp 0.28s · giữa cụm từ 0.14s |
| Mất tiếng hít hơi; mối nối im tuyệt đối | Lấy khoảng lặng/hơi thở thật quanh câu; thiếu thì lấp TIẾNG PHÒNG thật; 1 lớp tiếng phòng chạy suốt bài |
| Cắt cứng → tiếng "tách" | Fade 25ms ở mọi mép |
| Ghép nửa câu của 2 lần nói → vênh ngữ điệu | Ưu tiên lấy TRỌN câu từ 1 lần nói (kể cả có ngập ngừng nhỏ) |
| Cắt cả những quãng ngừng tự nhiên trong 1 lần nói | Đoạn liền nhau trong nguồn (lặng < 1s, không có tiếng khác) → giữ nguyên |
| Mặt trong webcam nhảy vị trí | Hòa vùng webcam 6 khung (~0.1s) ở mỗi mối; phần màn hình cắt gọn |
| Hình khựng ở mọi mối (giữ khung cuối để khớp miệng) | DỊCH cả đoạn hình theo độ trễ d; chỉ giữ khung khi phần đệm dính cú zoom/đổi cảnh |
| Cú zoom tự động của phần mềm quay lọt vào mép đoạn | Dò độ lệch so với khung mép (bắt cả zoom chậm, bắt đầu TRƯỚC chữ cuối) → giữ khung |

## 2. Quy trình (quay màn hình + voice riêng)

```
S="<skill>/scripts"
python "$S/seg_qa.py"   sync     "<video>" "<voice>" "<work>" --webcam 1462,800,300,280   # → synced.mov (lệch + trôi đồng hồ)
python "$S/sm_overlay.py" transcribe "<work>/synced.mov" --model medium -o "<work>/src_words.json"
python "$S/cut_edit.py" analyze  "<work>/synced.mov" "<work>/src_words.json" -o "<work>"
#   viết cut.json như thường (4b/4c) — rồi:
python "$S/seamless.py" from-cut "<work>"                                # → keep.json (sửa tay tiếp từ đây)
python "$S/seg_qa.py"   isolate  "<work>/synced.mov" "<work>"            # NGHE RIÊNG từng đoạn → bỏ lần nói trước, câu bỏ dở
#   sửa keep.json (bỏ/trim đoạn) → isolate lại tới khi sạch
python "$S/seg_qa.py"   mouth    "<work>/synced.mov" "<work>" --at <mốc bắt đầu của từng đoạn>   # khẩu hình bằng MẮT
#   ghi "d" từng đoạn (mặc định 0.15; đoạn miệng mở chậm hơn → 0.22–0.33)
python "$S/seamless.py" plan     "<work>" "<work>/synced.mov"            # đọc LỜI QUANH TỪNG MỐI → ghi "kind" end/comma/mid
python "$S/seamless.py" render   "<work>" "<work>/synced.mov" --webcam 1440,770
python "$S/seg_qa.py"   joints   "<work>/seamless.mkv" "<work>/seamless_timeline.json"   # mỗi mối phải là lời liền mạch
python "$S/seg_qa.py"   zoomscan "<work>/seamless.mkv" "<work>/seamless_timeline.json"  # xem ảnh mọi dòng báo
#   sub: transcribe seamless.mkv (medium) → sửa chính tả → words_final.json → sm_overlay (plan chỉ có sub) → chuẩn âm
```

Video quay bằng camera (tiếng trong máy): bỏ `sync`. `d` = 0. Không cần `--webcam`. Mối nối vẫn tự nhiên như trên.
Nguồn HDR/Dolby Vision: seamless nén qua `colorkeep`. Bước hòa webcam tự bỏ qua với Dolby Vision.

## 3. keep.json

```jsonc
{"segments": [
  {"s": 12.20, "e": 13.01, "kind": "comma"},                  // "Ok," → nối tiếp câu
  {"s": 82.00, "e": 88.03, "ff_after": true},                 // sau "…xem kết quả nhé" là đoạn chờ Claude → tua 2s
  {"s": 192.82, "e": 204.55, "d": 0.15, "kind": "end",
   "note": "lấy trọn 1 lần nói thay vì ghép 2 lần"},
  {"s": 489.17, "e": 490.95, "keep_to": 490.95, "kind": "end", "note": "giữ tiếng cười sau 'mình lười'"}
]}
```
- `kind`: dùng cho mối nối NGAY SAU đoạn đó. Whisper hầu như không chấm câu, nên phải đọc lời trong `plan` rồi đánh tay.
- Đoạn gộp (liền nhau < 1s) lấy `kind`/`ff_after` của đoạn CUỐI trong nhóm.

## 4. Kiểm duyệt — những gì KHÔNG được tin

- **Nghe lại cả bản cắt ≠ sạch.** Whisper có ngữ cảnh nối các lần nói lại thành 1 câu trơn tru. KB1 sót "Ở bên dưới là
  các chỉ thị…" nói 3 lần, "mẫu prompt" 2 lần, "Ok ở đây bạn có thể thấy" thừa. → `seg_qa isolate` (nghe RIÊNG từng đoạn).
- **`cut_qa lost --fix` có thể NHẬP LẠI chính lần nói hỏng.** Quãng nó coi là "mất tiếng" thường là lần nói lại. Mọi chỗ nó
  nhập phải nghe riêng.
- **Mốc whisper khi cả file chỉ có 1 lần nói / ít chữ thì hay sai.** Tách "đảo tiếng" theo năng lượng âm rồi nghe từng đảo.
- **Tương quan chuyển động miệng báo "khớp" vẫn có thể lệch 0.1–0.3s.** Trước khi giao, luôn xem `seg_qa mouth` (môi mở
  0–0.1s TRƯỚC tiếng là đúng).
- **Chữ ảo của whisper trên đoạn lặng**: "Hãy subscribe cho kênh Ghiền Mì Gõ…", "Cảm ơn mọi người", "Bắn lên!" → không
  phải lời thật.

## 5. Quy định riêng của chủ kênh (YouTube hướng dẫn)
- Chỉ xuất bản NGANG 16:9.
- Sub: chỉ sub karaoke của engine (từ đang nói đổi màu); không tiêu đề / chữ nhấn / minh họa / SFX.
  - `plan.json`: `{"words_file", "accent", "punch": false, "emphasis": [], "illustrations": [], "sub_zones": [{"start":0,"end":<dài>,"y":0.952}]}`.
  - `y` 0.952 đặt sub vào dải tối dưới taskbar, không che webcam.
- Tua nhanh CHỈ ở đoạn chờ Claude chạy mà chủ kênh giữ. Mọi đoạn tua khác bị coi là "thừa" → nối thẳng.
- Giữ phản ứng tự nhiên (cười, cái gật đầu) sau câu → `keep_to`.
- Che / tránh mọi cửa sổ lộ thư mục, đường dẫn riêng tư (hộp thoại Open của Windows…). Ưu tiên cắt khỏi video; nếu
  bắt buộc giữ thì làm mờ vùng đó.
- Làm lại bản mới → THAY THẲNG bản giao, KHÔNG giữ backup video cũ (chủ kênh 25/11: bản sửa sau luôn ưng hơn).
- Giao kèm `.srt` (sửa chính tả) và WAV voice theo timeline mới (người dùng tự xử lý âm thanh).
