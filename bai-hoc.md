# BÀI HỌC — ytb-16x9-gon (đọc TRƯỚC khi edit; mới nhất ở trên mỗi mục)

Mục đích: lỗi đã gặp KHÔNG lặp lại. Mỗi bài = **lỗi · nguyên nhân · cách làm đúng** (1–3 dòng). Bảng tiêu chí đầy đủ
(TC-xx) vẫn ở `kinh-nghiem/nhat-ky.md` — file này chỉ là phần rút gọn để làm theo.
**Ghi bài mới**: sau mỗi góp ý của chủ kênh / lỗi tự phát hiện → phiên chính thêm 1 dòng vào đúng mục (Grep trước, trùng
thì thêm tên video vào dòng cũ, không thêm dòng). Lỗi script bắt được thì sửa script trước, bài học chỉ ghi "đã có script bắt".

## 1. Tiếng – khẩu hình (LUẬT TỐI THƯỢNG, TC-00)
- **01/12 · W49 cảnh 09** · khẩu hình lệch hẳn ở các phần quay màn hình + voice thu riêng (#9.1 lệch thật −0,57 s, #9.3
  −4,53 s) · `dong_bo.py --khop-dau` thấy clip câm nên ghép voice TỪ ĐẦU CLIP (lệch 0), ghi chú "clip không có tiếng"
  cũng sai (clip có rãnh tiếng −91 dB) · ĐÃ SỬA SCRIPT: clip câm / tiếng clip không phải giọng → `dong_bo.khau_hinh` đo
  theo chuyển động miệng trong webcam (tương quan + điểm bắt đầu nói, có lệch ÂM); đỉnh không rõ → `?` để chủ kênh kiểm.
  Phiên chính: thấy dòng `?  khẩu hình KHÔNG CHẮC` ở `bat_dau` → ghi vào báo cáo, nhắc chủ kênh xem đúng phần đó.
- (ytb-16x9, KB1) Tương quan báo "khớp" vẫn có thể lệch 0,1–0,3 s → soát bằng MẮT: `seg_qa.py mouth` ảnh miệng quanh
  điểm bắt đầu nói của từng đoạn.
- 01/12 · `seg_qa.py sync` (cả bản ytb-16x9) BỎ SÓT lệch âm (voice bấm ghi trước video: tìm lệch toàn bài bỏ qua L < 0)
  → dùng `dong_bo.py` (đo cả 2 chiều), không dùng `sync`.
- (ytb-16x9, gioi thieu instruction 1 / ban than 2) Voice thu riêng phải là CÙNG LẦN QUAY; offset sai 2 lần liền → hỏi.
- (ytb-16x9, Mỗi tin nhắn gửi Claude) Chỉ cắt bằng `cut_edit.py render` (mép theo pts khung nguồn); không dịch tiếng
  riêng khỏi hình.

## 2. Đúng ký hiệu kịch bản (TC-21)
- **01/12 · W49 cảnh 10 (cả 05, 06)** · đoạn không bọc (= FACE, mặt toàn khung) mà bản xem thử lại thu mặt vào ô bo góc
  · `chang_b` dựng bản xem thử bằng ô mặt cho CẢ CẢNH hễ cảnh có minh họa · ĐÃ SỬA SCRIPT: `chang_b.nen_xem_thu` gióng
  kịch bản vào bản cắt → FACE / THE = mặt toàn khung, 2D / SCREEN / 3D = ô mặt. Phiên chính: sau `sau_edit`, xem 1 khung
  ở MỖI đoạn của `doan_kich_ban.json` trước khi gửi chủ kênh.
- Dòng kịch bản chỉ là nhãn ("2,", "C2:") bị đọc thành đoạn FACE → không có lời, bỏ qua được (W49 cảnh 03, 05).
- Ghi chú riêng của chủ kênh trong thư mục cảnh (vd `noteedit.md.txt`) mâu thuẫn ký hiệu (W49 cảnh 07: kịch bản `[[ ]]`
  cả cảnh nhưng ghi chú "mặt ở trung tâm + clip nhỏ cạnh mặt") → báo chủ kênh chọn, không tự đoán.

## 3. Cắt lời (TC-01, 02, 03, 12, 16)
- Nói lại → giữ lần SAU, trừ khi lần sau bị ngắt giữa câu (ngừng > 1 s) → giữ lần trọn câu, ghi `_notes` (W49 cảnh 04).
- Phần nói thuộc cảnh khác (trùng nội dung cảnh trước) → bỏ nhưng PHẢI ghi vào báo cáo để chủ kênh quyết (W49 cảnh 04).
- (ytb-16x9) Nghe RIÊNG từng đoạn (`seg_qa isolate`): nghe cả bản thì whisper gộp mất câu nói lại 2–3 lần.
- (ytb-16x9) Lặp qua mối nối ("ở ‖ ở"), vấp đầu câu ("và hai… và hai") hay lọt → `cut_qa repeats` + đọc toàn văn.
- (ytb-16x9) Mép ra không đặt ở chỗ trũng giữa chữ (lẹm "Memory", "Instruction") → chữ cuối nói TRỌN rồi mới cắt.
- Luật "ngừng > 0,6 s" thắng "đoạn ≥ 2 s": mẩu < 2 s giữa 2 quãng ngừng được đứng riêng, ghi `_notes` (W49: 03, 05, 06,
  10, 11). Chủ kênh chưa chốt ngược lại.
- (ytb-16x9) Giữ thao tác cố ý (Enter, Save, Show more, tiếng cười); đuôi +0,5 s sau chữ cuối, bỏ thao tác thừa cuối.

## 4. Nhận giọng / chữ (TC-14)
- large-v3 bỏ sót trọn 1 lần nói lại / cả đoạn 27 s, hoặc "ảo giác" chữ ở vùng nói đi nói lại (W49: 05, 07, 09, 11; W48: 3 video) → vùng
  nghi ngờ nhận lại bằng medium / theo từng vùng tiếng; đừng tin chunks khi độ dài lời ≠ độ dài tiếng.
- "Cloud / Cloth" → "Claude" lặp ở mọi cảnh: từ điển `references/sua-chinh-ta.json` đã sửa cho SUB; `src_words.json`
  (dùng để cắt) vẫn phải sửa tay nếu cần đọc chunks.
- Số / năm nghe khác kịch bản (W49 cảnh 08: "2006/2016" ↔ 2026) → KHÔNG sửa sub cho khớp kịch bản mà báo chủ kênh nghe.
- `subs.py sua` trên Git Bash: chữ có "/" bị đổi thành đường dẫn → đặt `MSYS_NO_PATHCONV=1`.
- `subs.py sua` sửa dấu câu 1 chữ bị bỏ qua khi trong 1,5 s có chữ trùng mặt chữ → ghi kèm chữ đứng sau.

## 5. Âm thanh (TC-06)
- `enhance.py` ra −14,7 LUFS (trượt ±0,5) hoặc −12,9 / −12,8 (nguồn có tiếng video demo to hơn giọng ~15 dB, LRA 24) →
  agent chạy tay / bản chép có limiter; `chang_b --tu enhance` chạy lại sẽ GHI ĐÈ về số sai → sau mọi lần sửa cắt, xem
  lại LUFS (W49: 06, 09 ×2; W48). Tiếng video demo to hơn giọng → ghi vào báo cáo để chủ kênh quyết có hạ không.
- Quay màn hình chờ Claude chạy (không lời) bị cắt sạch theo luật ngừng > 0,6 s (W49 cảnh 09: 76 s và 105 s) → ghi mốc
  nguồn vào báo cáo; chủ kênh muốn thấy cảnh chờ thì giữ ~2 s (TC-09 cũ: đoạn chờ → 2 s).

## 6. Công cụ / quy trình
- `$E/cut_edit.py` (preview) gộp đoạn < 2 s qua chỗ ngừng dài; `$S/cut_edit.py` (chang_b) thì không → nghe kiểm trên
  bản dựng bằng `$S/cut_edit.py --preview` cho giống bản cuối.
- `wordsnap` với `pause_words` trả mép rỗng khi lặng nằm trọn giữa 2 chữ → ghi `drop_ranges` theo lặng đo được.
- Bản xem thử vào `3_ban_cat\` do `dieu_phoi.py sau_edit` của phiên chính tạo — agent không cần chép / không báo thiếu.
- Phiên chính: ghi chú "lưu ý riêng" trong lời giao lịch tự chạy có thể SAI (W49: "clip không có tiếng") → đo thật
  (`ffmpeg -af volumedetect`, xem 1 khung) trước khi chép vào báo cáo.
- Sub .srt có thể để dòng mồ côi 1 chữ (W49 cảnh 03: "dùng.", ~0,3 s) → đọc lại .srt trước khi gửi, báo chủ kênh hoặc gộp vào dòng trước.
- chot4k dò lại mặt trên 4K có thể ra khung ô mặt khác hẳn bản duyệt (W49 cảnh 03: lệch 264 px, mất nửa mặt) → thấy dòng `? face_crop 4K lệch` thì xem ảnh, trả x/y/w/h về `_xt/face_crop.json` rồi `khoa.py tao` TRƯỚC chang_c.
