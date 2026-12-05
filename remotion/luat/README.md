# Workflow — từ video quay mặt đến video hoàn chỉnh

Đầu vào: **video gốc** user gửi (có mặt và tiếng; lời nói là nguồn nội dung, có thể còn vấp/ngập ngừng). Không có kịch bản làm đầu vào. Đầu ra: **một video hoàn chỉnh `out/final.mp4`**, không phụ đề (YouTube tự tạo phụ đề), user chỉ review rồi upload. Mọi thứ khác là sản phẩm trung gian.

Project mẫu đã chạy trọn quy trình: `021126_video-test-3-v4/` (mới nhất, hình tối giản user chốt 03/11 — `src/components/minimal.tsx`, `chat.tsx`; các bản cũ hơn dùng khối 3D trừu tượng, không lấy hình) — dự án mới copy `src/lib`, `src/components`, `scripts/sync-data.mjs`, `package.json`, `slot.json` từ đó rồi sửa (không import xuyên project).

0. **Cắt lỗi nói** theo quy trình cắt của skill (`references/quy-trinh.md`) → `_cut/face_cut.mp4` (đã cắt sạch, −14 LUFS) + `_cut/words_final.json` (mốc từng chữ đã sửa chính tả — chỉ dùng nội bộ để chia đoạn và neo animation, không xuất phụ đề).
1. **Phiên âm + mốc.** Dùng lại `_cut/words_final.json` — không nhận giọng lần nữa. Tên riêng còn nghi ngờ thì hỏi user cùng lúc trình beat sheet.
2. **Beat sheet.** Cắt thành đoạn, gắn nhãn ANIM / FACE / SCREEN theo `beat_sheet.md`. Trình bảng cho user duyệt **trước khi code**.
   - 2b. **Chốt mốc frame**: `python tools/cut/frames.py <project>` → `face.mp4` (= bản cắt, **giữ nguyên tốc độ giọng** — không giảm tốc, user chốt 02/11; mã hóa lại khung khóa mỗi 1s, không B-frame để Remotion tua nhanh, không lỗi "No frame found"), `_cut/words_face.json`, và `f0`/`f1` (frame nguyên) trong `beats.json`. Từ đây mọi bước dùng `face.mp4` và f0/f1.
   - 2c. **Khung mặt**: `python tools/assemble/assemble.py crop <project>` → `face_crop.json`.
   - **Không để máy đứng chờ duyệt**: ngay khi trình beat sheet, chạy sẵn 2b + 2c + `npm run sync` + render các cảnh **dùng lại** (`render.py --only …`). User sửa bảng thì chạy lại (vài giây / thời gian máy). Không viết sẵn cảnh mới trước khi user duyệt.
3. **Scene plan cho từng đoạn ANIM đã duyệt.** Mỗi đoạn: một ý, chọn 2D hay 3D (`style_youtube.md`), mốc neo vào cụm từ trong lời, bố cục chừa ô mặt (`face_slot.md`).
4. **Code + verify.** Mỗi đoạn một Composition (`youtube_conventions.md`). `npm run sync` rồi `npm run verify` trước khi render.
5. **Render.** `python tools/assemble/render.py <project>` — mọi đoạn ANIM theo `Root.tsx`, tuần tự, tự chạy lại khi lỗi, Chrome chạy trên GPU NVIDIA (`youtube_conventions.md`). Clip đã chứa mặt user trong ô + chuyển cảnh thu nhỏ/phóng to (`assemble.md`).
6. **Ghép tự động**: `python tools/assemble/assemble.py build <project>` → `out/final.mp4`, tự soát nháy từng frame (`assemble.md`).
7. **Review & revise** theo `scene_revision.md`.
   - Ghi giờ từng công đoạn vào `<project>/time_log.txt` (để đo và tối ưu tốc độ).
8. **Lưu bản chốt**: khi user chốt video, copy `out/final.mp4` vào `root-video/<DDMMYY>/<tên-video>/output/<tên-video>_final.mp4` (cạnh video gốc). Chốt lại bản mới → ghi đè file trong `output/`.

Luật mới rút ra khi làm video chỉ ghi vào `Resource/` **sau khi user xem kết quả và đồng ý**; trước đó ghi vào file nháp trong project.
