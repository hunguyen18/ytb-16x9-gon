# Kế hoạch tối ưu ytb-16x9 — chủ kênh đã đồng ý (15/11/2026, sau video "Mỗi tin nhắn gửi Claude gồm những thông tin gì")

Trạng thái: ĐÃ ÁP DỤNG vào skill 15/11 tối (commit "tối ưu 15/11"); đang chạy test trên video "cơ che input message.MOV".

## A. Luồng mới (đã chốt)
- **Agent edit**: cắt → render 4K → chuẩn âm (1 LẦN DUY NHẤT) → chữ sub → phủ thử sub lên bản cắt → ô mặt (`face.mp4`,
  `face_crop.json`, `slot.json`, bản xem thử ô mặt đúng vị trí/kích thước trên nền tối) → xuất voice → tự kiểm → gửi cổng 1.
- **Cổng 1** (soát việc agent edit, TỐI ĐA 3 LẦN): cắt tỉa voice · mặt khớp voice (mặt toàn khung + ô mặt) · hình (lật gương,
  4K, màu, cảnh lạ, đuôi) · âm (−14 LUFS, rè/vỡ, voice khớp độ dài) · sub (chữ, chính tả, mốc, không che mặt).
  Đạt → KHÓA gói bàn giao (mã kiểm tra). Lần 3 còn lỗi đổi timeline / TC-00 → DỪNG hỏi chủ kênh; lỗi khác → ghi lại, chạy tiếp.
- **Agent minh họa** (agent MỚI, chỉ đọc gói bàn giao): kịch bản → 2D/3D + NEWS → ghép → phủ sub → giao. Kết quả agent edit
  là CHUẨN; không được đổi: không chuẩn âm lại, không nén lại phần mặt, không sửa words_final, không tạo lại face.mp4,
  không chạy lại cắt; tiếng chép nguyên, giữ đủ khung. Riêng hiệu ứng mặt thu vào/bung ra ô là việc của agent minh họa.
- **Cổng 2** (soát việc agent minh họa, TỐI ĐA 2 LẦN): script "chuẩn còn nguyên" · sub không che minh họa · minh họa + NEWS ·
  file giao. Không nghe lại phần cắt.

## B. Script tự bắt lỗi
3. `cut_edit.py`: chốt mép theo pts khung nguồn, tiếng theo số mẫu (bản sửa ở `_work\cut_edit_pts.py` video 15/11) + lệnh đo hình–tiếng. (agent edit)
4. `cut_qa`: bắt lặp chữ bị whisper gộp (chữ kéo dài bất thường → nghe riêng). (agent edit)
5. Kiểm minh họa màn hình trống: vùng nội dung chính trống > 1,5 s = LỖI; chỉ còn tiêu đề nhỏ > 3 s = CẢNH BÁO. (agent minh họa)
6. `enhance.py`: loudnorm 2 lượt, stereo; chỉ chạy 1 lần ở agent edit; bỏ bước chuẩn âm bản final. (agent edit)
7. `sm_overlay`: tiếng chép nguyên, đủ khung (dùng ở cả 2 agent).
8. `ranges --tight`: dời mép vào trong chunk 0,01 s. (agent edit)
9. Khóa gói bàn giao (mã kiểm tra). 10. Script "chuẩn còn nguyên" cho cổng 2. 11. Bản xem thử ô mặt cho cổng 1.

## Luật mới chủ kênh nêu trong review
- **NEWS / blog / tài liệu**: mỗi khung chụp bài đứng trên màn hình **4–6 s** (không < 4 s để kịp đọc, không > 6 s gây nhàm).
  Lời nói về ý đó dài hơn 6 s → tìm thêm bài/tài liệu KHÁC (vẫn đúng bậc nguồn + câu gạch KHỚP lời đang nói) để thay
  tiếp, không giữ một khung lâu. Không tìm được nguồn chuẩn → chuyển phần còn lại sang ANIM, không bịa.
  (Video 15/11: NEWS b04 đứng ~7 s → vi phạm.)
  "Khung mới" = nội dung trên màn hình đổi thật: bài khác, HOẶC cùng bài nhưng cuộn trang / phóng vào đoạn khác (chủ kênh
  xác nhận). Hiệu ứng gạch chân trên cùng một đoạn KHÔNG tính là khung mới. Miễn không dừng ở 1 nội dung > 6 s.

## Tư duy minh họa (chủ kênh yêu cầu 15/11 — QUAN TRỌNG)
- Lỗi hiện tại: agent "bám" và "liệt kê" từng từ chủ kênh nói → nhét chữ vào thẻ, nhạt, thiếu sáng tạo
  (VD 0:14–0:28 video 15/11: ví dụ tán tỉnh cô gái → 5 thẻ chữ Lời nói / Hành động / Cử chỉ / Thái độ / Quà & bill).
- Yêu cầu: đặt mình vào vị trí NGƯỜI XEM, chọn cách tạo hình đơn giản, sáng tạo, hiệu quả, gần gũi, dễ hiểu nhất; kể bằng
  hình (tình huống, nhân vật, nguyên nhân → kết quả) thay vì đưa chữ vào thẻ. Agent TỰ QUYẾT hình thức từng đoạn.
- Ví dụ của chủ kênh (CHỈ là ví dụ, KHÔNG phải luật, không áp người que cho mọi chỗ): người que nam tán tỉnh người que nữ,
  icon cho hành động / cử chỉ / thái độ / tiền; hỏng một thứ → cô gái giận dỗi bỏ đi.
- Cần sửa `remotion/luat/style_youtube.md`: mục 3 hiện CẤM "nhân vật kiểu đồ chơi, vẽ mặt hoạt hình" (chốt 03/11 sau khi
  figurine 3D + laptop bị chê "như phim hoạt hình cho trẻ con") → viết lại: tư duy người xem, agent tự quyết hình thức,
  không liệt kê chữ vào thẻ, được dùng nhân vật cùng phong cách tối giản, vẫn cấm khối 3D trừu tượng / figurine 3D bóng
  bẩy / hào nhoáng; tự kiểm 3 câu mỗi đoạn. ÁP DỤNG LINH HOẠT — KHÔNG thêm tiêu chí "liệt kê chữ" cho cổng 2 (chủ kênh 15/11).

## Dọn dẹp (đã chốt)
- Đầu mỗi video: TEMP/TMP của MỌI công cụ (node, python, ffmpeg, whisper) → thư mục tạm không dấu của tuần trên E:.
- `don_tam.py`: chỉ xóa trong thư mục tạm của tuần (đường dẫn cố định, có kiểm tra), agent gọi lệnh này thay vì tự viết rm.
- Cuối mỗi video (sau khi giao): `don_tam.py` dọn thư mục tạm tuần + quét C:\Users\AD\AppData\Local\Temp tìm
  remotion-v*, react-motion-render*, puppeteer_dev_chrome_profile* → báo dung lượng, xóa. GIỮ model whisper (~5 GB
  huggingface, dùng mỗi video). File video lớn trong `_work` chỉ xóa khi chủ kênh chốt video.

- Đầu luồng: kiểm video gốc (OneDrive) đã có trên máy chưa; "chỉ trên mây" → tải về trước, báo thời gian (chủ kênh bật
  Storage Sense cho OneDrive 30–60 ngày).
- Sau khi chủ kênh CHỐT video: xóa file video lớn trong `_work` (bản cắt, face.mp4, clip cảnh, bundle) — hỏi xác nhận;
  giữ file nhỏ (cut.json, words_final, beats, code cảnh, log, báo cáo) để sửa sau / ghép voice cải thiện.

## C, D (chưa review)
C. `render_all.mjs` vào skill (1 tiến trình, TEMP=TMP ASCII trên E:, chốt an toàn, dọn sau mỗi cảnh) · vòng sửa cắt chỉ xuất tiếng.
D. Tiến trình nền chết bất thường → báo, không tự chạy lại; kiểm ổ C: trước bước nặng.

## Vòng tối ưu 2 (sau test v2, 16/11) — đang review, CHƯA sửa skill
- [CHỐT] Minh họa: NHÁP ĐIỂM mọi cảnh ở 1080p trong 1 tiến trình: ~1 s đầu · ~1 s ngay trước lúc nội dung bắt đầu mờ /
  mặt phóng to (bố cục hoàn chỉnh nhất) · ~0,5 s cuối; cảnh < 3 s nháp trọn. Xem lưới → sửa lỗi chung → render 4K 1 lần.
  Màn hình trống giữa cảnh để `kiem_trong.py` tự bắt trên 4K. Ghi log số cảnh có lỗi riêng mỗi lần (≥ 6 thường xuyên →
  cân nhắc nháp trọn).
- [CHỐT] Agent edit: nghe kỹ large-v3 + `pauses.py` trên bản CHỈ-TIẾNG ở vòng sửa cuối, TRƯỚC render 4K (thay vì sau).
  `subs.py build` DÙNG LẠI kết quả đó nếu mã kiểm tra `cut.json` không đổi (khác → tự nghe lại). Không thêm thời gian;
  có lỗi sót thì tiết kiệm ~5' (render 4K lại + sub lại + sửa cắt).
- [CHỐT] Cổng 1: chạy `seg_qa isolate` trong NỀN, song song với đo TC-00 + ảnh lưới miệng (CPU) — không song song với nhận
  giọng / render khác; đọc kết quả isolate trước khi kết luận. Thêm tùy chọn ghi kết quả isolate/repeats ra thư mục tạm của
  agent soát (không ghi đè file agent edit). Agent edit giữ tuần tự như cũ. Tiết kiệm ~5'.
- [BỎ QUA đợt này] Tóm gọn chunks/med_words cho agent edit (rủi ro sót lỗi cắt) — đo lại token sau video tới rồi mới xét.
- [CHỐT] Tên file hiển thị trong minh họa (chip tệp, cửa sổ thư mục) được để KIỂU TÊN FILE thật, không dấu
  ("tai-lieu-…", "mau-ket-qua.docx") — không tính lỗi thiếu dấu. Chữ thường (nhãn, tiêu đề, câu) vẫn phải đủ dấu.
- [CHỐT] 5.1 `cut_qa edges` bỏ qua mép do `--tight` tạo · 5.2 từ điển "trị dưỡng"→"chỉ dẫn" · 5.3 NewsCard hiện trang từ
  khung đầu (mờ vào, không đen 14 khung) · 5.4 `kiem_trong` cảnh báo mối giữa 2 cảnh tối > 0,4 s · 5.5 `render_all.log`
  ghi tổng thời gian + từng cảnh.
- [CHỐT] A. `cong1.py` / `cong2.py`: script chạy hết các phép đo của cổng, in 1 báo cáo gọn (đạt / lỗi / chỗ nghi + ảnh lưới);
  agent soát chỉ nghe/xem chỗ bị đánh dấu + phần BẮT BUỘC tự làm (tự nhận giọng large-v3, đọc toàn văn như người xem,
  xem lưới mọi đoạn). Giữ độc lập: script do skill viết, đo trên sản phẩm + nguồn, tự dựng bản đồ đoạn ↔ nguồn khi được,
  không đọc tự kiểm / _notes; báo rõ khi không đo được. Bộ BÀI THỬ LỖI (video mẫu có lỗi biết trước, lấy từ bản v1) — sửa
  skill thì chạy, bắt đủ mới dùng. Dự kiến −140k token, −4' (so với sau đợt 2).
- [CHỐT] B1. Luật minh họa gọn ~10 KB (đủ MỌI luật cứng, mỗi luật ghi nguồn file/mục), luật gốc chỉ mở khi cần tra.
- [CHỐT] B2. Kho khối hình dùng chung (chỉ KHỐI NHỎ: người que, hồ sơ, ô chat, khay, menu model, ổ khóa…; KHÔNG chứa cả
  cảnh dựng sẵn). Luật (chủ kênh 16/11): khối lấy từ kho ≤ 50% tổng số khối hình dùng trong video, ≥ 50% còn lại BẮT BUỘC
  tự sáng tạo mới. Nghĩ cách kể trước, rồi mới xem kho. Đo bằng script: đếm khối import từ kho vs khối viết mới trong
  src/scenes → `verify` báo lỗi nếu kho > 50%. Khối mới đạt cổng 2 → cất vào kho.
- [CHỐT] C. Agent minh họa bắt đầu ngay khi agent edit xong, SONG SONG cổng 1: chỉ đọc luật, viết kịch bản, code cảnh,
  verify, chụp bài NEWS — KHÔNG render (kể cả nháp), KHÔNG nhận giọng. Khóa gói xong: script so words_final lúc bắt đầu với
  bản khóa → in câu thêm/bỏ/đổi lời → agent BẮT BUỘC xem lại cảnh chứa câu đó; dời mốc bằng retime.py; rồi mới render.
  Phần cứng (i7-14650HX 24 luồng, RTX 4060 8 GB, RAM 15,7 GB): RAM sát → script kiểm RAM trống trước bước nặng (< 3 GB → chờ);
  cổng 1 không chạy 2 lần nhận giọng cùng lúc. Tiết kiệm ~12–16' thời gian, token ~0.
- [CHỐT] E. Script in gọn mặc định: 1 dòng tổng kết + MỌI dòng !!/??/lỗi/cảnh báo (không bao giờ cắt) + đường dẫn file
  đầy đủ; dòng bình thường chỉ ghi file. Có cờ in đầy đủ. Áp dụng cho listen, isolate, pauses, edges, lost, repeats, subs,
  render_all, ffmpeg/whisper (ẩn tiến trình). Dự kiến −40–60k token.
- [CHƯA LÀM] D. Script đề xuất chọn lần nói — đụng quyết định cắt, rủi ro giữ lần nói kém hơn khó bắt. Xét lại khi cổng 1
  ổn định 0 lỗi vài video, ở chế độ "chỉ gợi ý" (đánh dấu cặp nghi nói lại, agent tự quyết).
- [BỎ] Model rẻ cho agent soát — giữ Opus cho mọi agent (chủ kênh 16/11).
TỔNG dự kiến sau đợt 2 + 3: ~1 giờ 40–1 giờ 45, ~470–530k token (test v2: 2 giờ 24, 816k). Chờ chủ kênh lệnh sửa skill + test 3.
