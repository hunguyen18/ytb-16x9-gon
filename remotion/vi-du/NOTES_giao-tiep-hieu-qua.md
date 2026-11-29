# 111126_giao-tiep-hieu-qua — Video 1: Cách giao tiếp hiệu quả với Claude (2 option 2D / 3D, có sub)

## Đầu vào
- Video mặt đã cắt sạch bằng vtool-01 (phiên khác): `D:\Projects\VDMMO\skill\BO-SKILL-EDIT-VIDEO-HMT-SRC\ket-qua-video\vtool-01_cat-ghep-phu-chu\20261110_144425000_iOS__11112026\_work\cut_16x9_enh.mp4`
  (98,8s, 1920×1072, yuvj420p, ma trận BT.601, −14 LUFS). **Bỏ bước 0 (cắt)** của repo.
- `_cut/face_cut.mp4`: phóng 1920×1072 → 1936×1080 rồi cắt giữa 1920×1080 (mất 8px mỗi bên, không méo); đổi ĐÚNG ma trận màu
  BT.601 full-range → BT.709 limited (`scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=full:out_range=limited`) → giữ màu gốc,
  không chỉnh màu. Tiếng copy nguyên (`-c:a copy`), qua `frames.py` và `assemble.py build` cũng copy nguyên.

## Lời nói / mốc từng từ
- `words_final.json` của vtool-01 sai nhiều (bịa câu, thiếu đoạn) → nhận giọng lại bằng `tools/cut/transcribe.py --model large-v3`
  (`_cut/words_v3.json`) — khớp lời hơn hẳn. Sửa chính tả bằng `scripts/fix_words.py` → `_cut/words_final.json` (23 chỗ):
  Cloud → Claude (19 lần), giữ kiện → dữ kiện, bút trì → bút chì, chuẩn sát → chuẩn xác, mạng thời trang → mảng thời trang.
- **Tự quyết:** "thiết kế banner cho chương trình *trại* quảng cáo" — chữ "trại" nghe không rõ (vtool ghi "sản phẩm cáo") → bỏ khỏi sub,
  thời gian nhập vào chữ trước. Sub: "…cho chương trình quảng cáo được".

## Beat sheet (tự quyết, không qua bước duyệt bảng — user ngủ, giao 2 option để chọn)
| id | mốc | nhãn | nội dung | hình |
|---|---|---|---|---|
| b01 | 0:00–0:10.5 | FACE | mở đầu, nêu chủ đề | — |
| b02 | 0:10.5–0:23.7 | ANIM | ví dụ "trời mưa mang gì?"; Claude học quy luật ngôn ngữ + kiến thức; tìm kiếm website | khung chat gõ đúng câu hỏi; 3 nhãn icon |
| b03 | 0:23.7–0:41.2 | ANIM | dựa vào manh mối, dự đoán từng chữ (ô, áo mưa, ô tô, bút chì) | "trời mưa" gạch chân = manh mối; 4 thẻ chữ ứng viên; ✓ ô/áo mưa, ✗ ô tô/bút chì |
| b04 | 0:41.2–1:04.9 | FACE | giới hạn là manh mối; dữ kiện càng cụ thể càng tốt; dữ kiện là gì | — |
| b05 | 1:04.9–1:17.5 | ANIM | kinh nghiệm cá nhân + lời khuyên Anthropic → dữ kiện cơ bản → chất lượng đầu ra | logo Anthropic chính thức |
| b06 | 1:17.5–1:28.2 | ANIM | dữ kiện 01: vai trò; kế toán ≠ thiết kế banner | thẻ Kế toán → Thiết kế banner ✗; "Vai trò có đúng chuyên môn" ✓ |
| b07 | 1:28.2–1:38.8 | ANIM | ví dụ chuyên viên marketing TMĐT → chuyên gia marketing 15 năm mảng thời trang | ô nhập gõ đúng lời, gạch chân cụm chính |

ANIM ≈ 65s / 98,8s (66%). Lý do: b04 dài 24s giữ FACE (quan điểm); b05–b07 nối liền tới cuối video (FACE cuối < 7s → ANIM theo luật).
Chuyển cảnh: b02 vào `sweep` (mở phần ví dụ), b03 ra `blur`, b05 vào `slot`.
Nhịp gộp theo luật nhịp cuối ≥ 24 frame: b03 "lý tưởng" nói sát cuối → kết luận hiện từ "suy luận".

## 2 option
- **2D** (`B0xName`): giao diện phẳng tối giản đúng `style_youtube.md`, nghiêng phối cảnh kín đáo.
- **3D** (`B0xName3D`): CÙNG nội dung + nhịp, CSS 3D thật — camera xoay quanh ~15–20°, khung/thẻ có độ dày, các lớp tách theo chiều sâu,
  logo Anthropic đùn khối, sàn lưới mờ. Một code cảnh chạy 2 chế độ (`src/components/kit.tsx`, prop `mode`).
- **Tự quyết:** CSS 3D thay vì three.js (logo vẫn là SVG gốc đúng màu, render nhanh); bản 3D dùng 3D rõ hơn mức "kín đáo" của luật
  vì user yêu cầu 1 option 3D để so sánh.
- Màu: nền Slate `#141413`, chữ Ivory `#FAF9F5`, nhấn Clay `#D97757` (màu Claude) — cùng bộ màu chính thức của video giới thiệu
  (nguồn: press kit Anthropic, xem `111126_claude-intro/NOTES.md`). Avatar Claude = spark chính thức.

## Sub
- `sm_overlay.py render` (skill vtool-01) với `sub_plan.json` chỉ có `words_file` + `proper_nouns` → sub 2–3 từ, chữ trắng ngà `#F5EFE3`,
  từ đang nói vàng `#F4C80F`, viền 1px + bóng nhẹ, 50px, tâm ở 87% chiều cao. Nội dung animation giữ y ≤ 860 nên không đè.
- **Tự quyết:** màu từ đang nói giữ vàng mặc định của kênh (dễ đọc trên nền mặt) thay vì Clay.
- `sm_overlay` trộn một kênh SFX rỗng + limiter vào tiếng → sau khi phủ sub **ghép lại tiếng gốc của face.mp4 (copy nguyên)**.

## Lệnh
```
python scripts/variant.py 2d   # hoặc 3d — render.py lấy Composition khai báo sau cùng mỗi beat
python ../tools/assemble/render.py .  &&  python ../tools/assemble/assemble.py build . -o out/final_<2D|3D>_nosub.mp4
python C:/Users/AD/.claude/skills/vtool-01/scripts/sm_overlay.py render out/final_2D_nosub.mp4 sub_plan.json -o out/_sub.mp4
ffmpeg -i out/_sub.mp4 -i face.mp4 -map 0:v -map 1:a -c copy out/final_2D.mp4
```

## Kết quả (11/11)
- OneDrive: `video1_giao-tiep-hieu-qua_2D.mp4`, `video1_giao-tiep-hieu-qua_3D.mp4` (= out/final_2D.mp4, out/final_3D.mp4; bản chưa sub: out/final_*_nosub.mp4).
- build: 2964 frame khớp face.mp4, soát nháy OK cả 2 bản. Tiếng: MD5 luồng tiếng final = face.mp4 (copy nguyên).
- Còn biết: bản 3D cảnh b03 nhãn "MANH MỐI" nằm sát mép trên khung do camera nghiêng (vẫn đọc được).

## V2 bản 3D (góp ý user 11/11) → `out/final_3D_v2.mp4`, OneDrive `video1_giao-tiep-hieu-qua_3D_v2.mp4`
Bản 3D cũ giữ nguyên (`out/final_3D.mp4`, clip `out/3d/`), bản 2D không đổi (`out/final_2D.mp4`, clip `out/2d/`; bảng chia đoạn cũ: `_cut/beats_v1.json`).
Góp ý → cách làm:
1. **Khung chat 2D đứng yên, khối bên trong 3D + bóng nhẹ, không tràn khung** → `B02RainV2`, `B03PredictV2` (`src/scenes/v2/`):
   Scene `still` (không nghiêng/xoay/trôi), khối `Pop3D` (kit.tsx): lật dựng khi hiện, có độ dày, lắc nhẹ, bóng đổ mềm; đặt bằng toạ độ trong
   khung với lề ≥ 50px. Tự quyết: áp cho cả b03 vì cùng một khung chat nối tiếp.
2. **Khó phân biệt tin của người dùng** → `UserMsg`: tin người dùng bên phải, nhãn "BẠN" + avatar người, bong bóng sáng hơn; Claude bên trái có spark.
3. **Cảnh Vai trò sinh động, 2D, bớt badge/chữ** → `B06RoleV2`: người kế toán (icon người + máy tính bỏ túi) vẽ banner ra nét nguệch ngoạc,
   lắc đầu, dấu hỏi nhỏ, ✗; tới "đúng chuyên môn": người thiết kế (bút, viền Clay) thay vào, banner gọn gàng. Chỉ còn nhãn "Kế toán", "Đúng chuyên môn".
4. **Bỏ mặt full** (giữa video 0:41–1:05, rồi cả đầu video) → toàn bộ video là ANIM, mặt ở ô nhỏ:
   - b01 `B01IntroV2`: "Tiếp theo · Giao tiếp hiệu quả với" + logo Claude chính thức; Suy luận → Trả lời; "… và bất cứ mô hình AI nào khác".
   - b04 chia 2: `B04Limit` (vòng kiến thức Claude "không phải giới hạn"; ô "Manh mối bạn đưa ra" = giới hạn; thêm dữ kiện → vùng dự đoán thu hẹp
     → "Chất lượng hơn · Chuẩn xác hơn") và `B04bQuestion` ("Dữ kiện ở đây cụ thể là gì?"; vô vàn thẻ dữ kiện/manh mối → đổ vào "Phiên làm việc với Claude").
   - Bỏ chuyển cảnh FACE ↔ ANIM (không còn đoạn FACE). Video ANIM liên tục 98,8s (vượt mức ~60–90s của luật — theo yêu cầu user).
5. Cảnh không bị góp ý giữ bản 3D: b05 (render lại vì bỏ chuyển cảnh vào), b07 (dùng lại clip `out/3d/b07_slot.mp4`, khung không đổi).
Render V2: `python scripts/variant.py 3D_V2` → render.py → build → sub → ghép lại tiếng gốc (MD5 tiếng = face.mp4). Clip V2: `out/3d_v2/`.

- 11/11: theo yêu cầu user đã XOÁ bản 3D cũ (final_3D*.mp4, clip out/3d/) và bản trung gian v2a — chỉ giữ 3D V2 (out/final_3D_v2*.mp4, out/3d_v2/) và bản 2D.

## Sửa tiếng (user 11/11) — cắt lại từ bản gốc, dựng lại cả 2D + 3D V2
- Góp ý + lý do từng mép cắt: `_cut/recut_mods.json`. Công cụ: `tools/cut/recut.py` (cắt lại từ `src.mp4` của vtool-01 theo `segments.json` đã sửa,
  mép theo frame) → `tools/cut/enhance.py` (loudnorm 2 lượt, −14 LUFS — bản cũ chỉ −15,x). Soi vấp/lặp: `tools/cut/helpers/probe_win.py`, `fine.py`
  (nhận giọng cửa sổ ngắn + năng lượng 10ms — nhận giọng cả bản gốc bị bịa/lặp câu nên không dùng được).
- Chia đoạn lại giữ nguyên cấu trúc: `tools/cut/helpers/rebeat.py` → `beats_2d.json` (cấu trúc bản 2D, có FACE) và `beats_3d.json` (bản 3D V2).
  `beats.json` = bảng đang dùng (copy từ 1 trong 2 trước khi render). Dựng 1 option: `tools/cut/helpers/rebuild_all.sh <P> 2d|3d`.
- `Root.tsx` chỉ đăng ký Composition có beat trong bảng hiện tại (bảng 2D không có b04b).
- Kết quả video 1: 97,8s. Thêm luật chính tả "dự kiện" → "dữ kiện". Nay nghe "cho chương trình chạy quảng cáo" (sub hiện "chạy").

## Lượt góp ý 2 (user 11/11)
- 0:37 lặp "nó": gốc nói "Claude nó sẽ… nó sẽ suy luận"; lượt trước chỉ bỏ "sẽ" đầu → nay cắt từ sau "Claude" (gốc 47.87) tới lần nói lại (48.44).
  Máy nhận giọng gộp mất "nó" ở mối này → `fix_words.py` chèn lại "nó" (đã nghe cửa sổ ngắn: có "Nó sẽ suy luận").
- Cảnh "Giới hạn nằm ở đây" → `B04LimitV2` (bản 1 `B04Limit` giữ nguyên): ô "Manh mối bạn đưa ra" có chip **"trời mưa"** (manh mối của ví dụ
  "Hôm nay trời mưa thì tôi cần phải mang gì?"), sau đó 2 ô "+" dữ kiện. Cảnh này chỉ có ở bản 3D (bản 2D đoạn đó là FACE).
- Độ dài mới 97,6s. Bảng chia đoạn cũ lượt trước: `_cut/beats_{2d,3d}_r1.json`.

## Voice user tự cải thiện (12/11)
- User xử lý bản `_voice_chua-xu-ly.wav` → `youtube video 1/<tên>_voice_chua-xu-ly-enhanced-v2.wav` (−28 LUFS, đỉnh −7 dBFS; độ dài khớp, lệch 0).
- User nhờ nâng âm lượng: `volume=+~14dB, alimiter limit=0.84 (−1,5 dB) attack 5ms release 60ms` → −14,2 LUFS, đỉnh −1,4 dB; bù trễ 5 ms
  của limiter (bỏ 239 mẫu đầu, đệm cuối) → tiếng khớp file user 0 mẫu. Limiter: trung vị 0 dB, 90% thời gian ép ≤ ~2,5–3 dB, đỉnh lớn nhất ~9–10 dB.
- Ghép: hình copy nguyên (`final_3D_v2.mp4` / `final_2D.mp4`), tiếng AAC 320 kbps → `out/final_{3D_v2,2D}_voice-enh-v2_14lufs.mp4`;
  OneDrive `da edit/<tên>_{3D,2D}_voice-enh-v2.mp4`. File tiếng nâng: `_voice_lift/` ở gốc repo.
