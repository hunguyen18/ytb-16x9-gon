# Nhật ký kinh nghiệm & TIÊU CHÍ KIỂM DUYỆT — ytb-16x9

File này là NGUỒN DUY NHẤT của tiêu chí chất lượng. Agent edit, agent minh họa (tự kiểm duyệt) và agent soát (kiểm duyệt chéo theo CỔNG) đều
chấm video theo mục TIÊU CHÍ dưới đây.

## Quy tắc ghi — KHÔNG trùng lặp
1. Mỗi tiêu chí chỉ có MỘT dòng trong bảng, kèm mã TC.
2. Lỗi mới khớp tiêu chí đã có → KHÔNG thêm tiêu chí. Tăng cột "Bị bắt", thêm tên video vào cột đó. Nếu cần, sửa câu
   chữ hoặc cách kiểm của chính dòng đó cho rõ hơn.
3. Chỉ thêm tiêu chí mới khi lỗi không thuộc dòng nào. Thêm vào `luat-cho-duyet.md` trước, chủ kênh duyệt rồi mới chép
   vào bảng.
4. Mục NHẬT KÝ chỉ ghi sự kiện: ngày · video · mốc · mã TC · ai bắt. Không chép lại nội dung luật.
5. Trước khi ghi, tìm (Grep) xem đã có dòng tương tự chưa.

## TIÊU CHÍ

Cột **Cổng** (skill gọn): **1** = tiêu chí BẢN CẮT (bản cắt, sub chữ, ô mặt, voice) — KHÔNG có agent soát: agent edit TỰ KIỂM
theo các dòng này trước khi trả CHỜ CHỦ KÊNH DUYỆT, rồi CHỦ KÊNH duyệt; **2** = cổng 2 (agent ytbg-soat) soát việc MINH HỌA
(minh họa, NEWS, sub trên hình, file giao, "chuẩn còn nguyên") — tối đa 2 lần, KHÔNG nghe / chấm lại phần chủ kênh đã duyệt
(chỉ chạy `khoa.py final`).

| Mã | Cổng | Tiêu chí (video giao phải đạt) | Cách kiểm | Bị bắt |
|---|---|---|---|---|
| **TC-00** | 1 + 2 | **LUẬT TỐI THƯỢNG — tiếng và khẩu hình khớp 100%**: miệng nói chữ nào thì tiếng đúng chữ đó, ở MỌI đoạn, MỌI mối nối, cả mặt trong ô minh họa. Voice thu riêng phải là cùng lần quay. Lỗi này luôn là lỗi nặng nhất | Cổng 1 — loại A: `cong1.py` đo lệch hình–tiếng TỪNG đoạn (khung bản cắt ↔ khung nguồn + tương quan tiếng, ngưỡng ±25 ms) + lưới miệng ở mối nối; `cut_edit.py render` chốt mép theo pts khung nguồn (hình cắt theo khung, tiếng theo số mẫu cùng mốc); so khung bản cắt với khung nguồn theo chỉ số + ảnh lưới miệng ở các mối nối; ô mặt trên `xem_thu_cong1.mp4`. Loại B/C: mtime cặp file; `seg_qa sync` lệch theo cửa sổ phải đồng thuận; `seg_qa mouth`. Cổng 2: `khoa.py final` (tiếng trùng từng mẫu + mặt trong ô đúng khung). Ghép voice cải thiện: `voice.py mux` báo lệch 0 ms | 5 — KB1, gioi thieu instruction 1, Gioi_thieu_instruction_ban_than_2, Geleximco, Mỗi tin nhắn gửi Claude (cut_edit làm tròn khung → lệch tới +100 ms) |
| **Âm thanh / lời** |||||
| TC-01 | 1 | Không còn lần nói lại, vấp, nói hụt, lặp chữ (kể cả lặp ở đầu câu: "và hai… và hai"; lặp qua mối nối "ở ‖ ở") | `cut_qa repeats` (lặp bị nhận giọng gộp: chữ kéo dài bất thường → nghe riêng); `seg_qa isolate` đọc từng dòng; **BỘ ĐO CHUNG (17/11)**: agent edit `kiem_tieng.py` (trước mọi render) = cổng 1 `cong1.py`: lặp qua mối, chữ vắt qua quãng lặng (2 chữ lặp bị large-v3 gộp), ý lặp / mất theo kịch bản; đọc toàn văn sub như người xem; nghe ±2s quanh mọi chỗ nghi ngờ | 15 — KB1 ×3, cơ che input message ×2, gioi thieu instruction 1, demo memory, Mỗi tin nhắn gửi Claude ×6, Claude nhận được gì v3 ×2 (lặp qua mối 1:49, 2:00) |
| TC-02 | 1 | Không còn chỗ ngừng > 0.6s. Không còn chỗ ngắt ≥ 0.2s tách đôi một cụm từ giữa câu ("mức độ … nỗ lực") | `cut_edit review`; `pauses.py` (agent edit: qua `kiem_tieng.py`, chữ large-v3 CÒN KHỚP mã cắt, ngưỡng CHẶT HƠN cổng 1 — phẩy > 0,45 s = !!, 0,40–0,45 = ?; cổng 1: `cong1.py` → `pauses.py --soat`) → nghe MỌI dòng "!!" / "?"; ngắt giữa câu dùng `ranges.py cut --tight` | 12 — cơ che input message ×2, KB1, Mỗi tin nhắn gửi Claude ×6, Claude nhận được gì v3 ×3 (tự kiểm: 0,42–0,57 s giữa 2 vế) |
| TC-03 | 1 | Mối nối không lẹm chữ, không mất chữ, không dư chữ lẻ; chữ cuối được nói TRỌN rồi mới cắt; số liệu khớp lời gốc | `cut_qa lost`, `listen` (joints.txt), `edges`; `try` ở mép nghi ngờ | 2 — gioi thieu Instruction 0 (0:07 "Instruction"), Lưu ý khi dùng tính năng Memory (0:08 "Memory" — mép ra đặt ở chỗ trũng −37 dB giữa chữ, cổng 1 bắt) |
| TC-04 | 1 | Không có quãng câm khi miệng vẫn mấp máy; mối nối không im tuyệt đối, không có tiếng "tách" | xem ảnh miệng ở quãng nghi ngờ; nghe mối nối | 1 — KB1 p2 |
| TC-05 | 1 | Giữ phản ứng tự nhiên và thao tác cố ý: tiếng cười, Enter gửi prompt, nút Save, Show more, bôi chọn mà lời nhắc tới | đối chiếu lời ↔ hình ở mọi chỗ đã cắt gần thao tác | 4 — KB1 (tiếng cười), KB1 p2 (Enter, Show more), gioi thieu Instruction 0 (Save) |
| TC-06 | 1 | Âm lượng −14 LUFS ±1, đỉnh ≤ −1 dBTP, stereo; độ dài tiếng = độ dài hình (không mất khung cuối); voice.wav dài bằng video | `enhance.py` tự đo lại (báo "!!" nếu lệch); `ffmpeg -af ebur128=peak=true`; `ffprobe -count_packets` | 1 — Mỗi tin nhắn gửi Claude (−16,8 LUFS) |
| TC-16 | 1 | Không có 3 câu liền nhau trở lên mở đầu cùng một từ đệm ("Ok", "và", "thì"); dưới 3 câu thì giữ nguyên, không lược | đọc toàn văn sub, đếm từ đầu câu | 0 |
| **Hình** |||||
| TC-07 | 1 | Không có cảnh lạ / không liên quan chen vào; không lộ danh sách thư mục riêng (email của chủ kênh, ảnh nhỏ taskbar: được) | trích 1 khung giữa MỖI đoạn (segments.json) và xem hết; quét kỹ đoạn có hộp thoại / Explorer | 2 — demo memory (Settings 3:46), KB1 (hộp thoại Open) |
| TC-09 | 1 | Không tua nhanh thừa (chỉ đoạn chờ Claude → 2s, sau lúc bấm gửi); không có cú zoom tự động vô nghĩa ở mép đoạn | `seg_qa zoomscan`; xem khung quanh mọi mối nối | 3 — KB1 ×2, Geleximco |
| TC-10 | 1 | Chỉ 16:9, không zoom; màu giữ gốc (cùng color_transfer / primaries / pix_fmt, có DOVI nếu nguồn có). Loại A (chỉ có mặt): lật gương THEO CHẬU CÂY (chủ kênh chốt 26/11) — chậu cây bên PHẢI khung nguồn → lật, bên TRÁI → không lật, không rõ → hỏi chủ kênh; nên trên bản cắt chậu cây LUÔN ở bên TRÁI; giữ độ phân giải gốc. Loại B/C (quay màn hình): KHÔNG lật, đã nâng lên 3840×2160 (up4k) | `ffprobe` so với nguồn; so 1 khung với nguồn. Lật: `chau_cay.py` (bat_dau quyết → `chau_cay.json` + lời giao; `sau_edit` từ chối cut.json lệch; `cong1.py` dò cây trên bản cắt: bên PHẢI → !! TC-10). Loại A từ 17/11: cổng 1 soát BẢN XEM THỬ 1080p (màu + lật gương); độ phân giải gốc do `chot4k.py` kiểm sau cổng 1 (4K = bản đã duyệt: số khung, tiếng MD5, hình khớp) | 3 — gioi thieu ban than (9:16), cơ che input message (mirror), Giới thiệu tính năng Memory (cây bên trái mà vẫn lật) |
| TC-11 | 1 | (quay màn hình) Lời nhắc tới mục nào thì màn hình đang chiếu / bôi đúng mục đó | xem khung tại mốc từng từ khóa | 1 — gioi thieu Instruction 0 |
| TC-12 | 1 | Đuôi video: +0.5s sau chữ cuối, hoặc ~1s sau thao tác cuối; không giữ thao tác thừa (đóng cửa sổ, về trang chủ) | xem / nghe 3s cuối | 1 — huong dan cai instruction |
| TC-20 | 1 | (loại A) Ô mặt cho minh họa: đúng vị trí + kích thước `slot.json` (mặc định GÓC DƯỚI PHẢI 250×256, bo góc — chủ kênh chốt 26/11; video có `slot_rieng.json` → theo ô riêng đó), khung đầu + vai không cụt cằm / đỉnh đầu, khẩu hình khớp tiếng | `o_mat.py` báo số khung = bản cắt; xem `xem_thu_cong1.mp4` (ô mặt + sub) vài khung | 0 |
| **Sub** |||||
| TC-13 | 1 (không che mặt) · 2 (không đè minh họa) — CHỈ khi in sub (`--sub-in`); mặc định .srt: không áp dụng | Sub (`sm_overlay`) chỉ là karaoke bình thường (2–3 chữ, chữ đang nói đổi vàng): không tiêu đề/hook, chữ nhấn, SFX của sm_overlay; sub không che mặt, không đè nội dung minh họa; tiếng sau khi phủ sub chép nguyên, đủ khung | `sm_overlay snap` 3 khung (có khung 0s: không tiêu đề); `sm_overlay render` báo `khung n/n`; cổng 2: ảnh lưới quanh mỗi đoạn ANIM | 3 — gioi thieu ban than (chữ nhấn, 3D của sm_overlay), KB1 (sub trắng thường) |
| TC-14 | 1 | Sub đủ câu, đúng chính tả, đúng tên riêng (Claude, Anthropic…); chữ hiện đúng lúc nói | `subs.py build` (bù câu, từ điển); đọc toàn văn; đối chiếu `seg_isolated.txt` | 3 — cơ che input message (thiếu 2 câu), Lưu ý khi dùng tính năng Memory (0:11 sub có "là" không nói — do `subs.py sua` chèn chữ, cổng 1 bắt) |
| **Minh họa (chỉ loại A)** |||||
| TC-17 | 2 | (Không có kịch bản ký hiệu) Mặt toàn khung CHỈ ở HOOK đầu video, dài ≤ 12% thời lượng — có kịch bản thì theo TC-21; sau hook toàn bộ là minh họa (ANIM / NEWS / kênh), mặt ở ô nhỏ; mỗi đoạn ANIM đúng MỘT ý; KHÔNG có màn hình trống (vùng nội dung trống > 1,5 s); tối giản, không hào nhoáng; chữ đủ dấu tiếng Việt (tên file hiển thị kiểu tên file thật, không dấu: được); không đè dải sub; **LUẬT CỨNG (chủ kênh chốt 26/11): ô mặt KHÔNG BAO GIỜ đè khung minh họa** — mọi cảnh 2D / 3D / NEWS / SCREEN, mọi khung, không phần tử nội dung nào chạm ô mặt + lề (ô ở bên phải → nội dung dồn / co sang trái và ngược lại); khối từ kho ≤ 50 % tổng khối hình. Tư duy người xem (remotion/README.md) là định hướng, không chấm lỗi | `cong2.py`: `npm run verify` (hook ≤ 12%, không FACE sau hook, kho ≤ 50 %, khung nội dung an toàn cách ô mặt ≥ 24 px — !! MAT); `render_all --kiem-de` (chạy trong `chang_c nhap`, MỌI cảnh ANIM: phần tử nội dung giao ô mặt + 24 px → `!! MAT` → cong2 `!! TC-17`; thiếu cảnh / đo cũ hơn file cảnh → `!!`; KHÔNG có mức `?`); xem lưới quanh góc ô mặt; `kiem_trong.py` (trống = lỗi, chỉ tiêu đề > 3 s / mối 2 cảnh tối > 0,4 s = cảnh báo) + `--luoi`; đọc `_work\beats_bang.md` | 6 — Mỗi tin nhắn gửi Claude (màn hình trống 2,5–3,4 s ×4), Yếu tố giúp Claude hiểu bạn hơn (đầu b04 tối 1,6 s — `cong2.py` không báo !!, agent soát bắt), Giới thiệu tính năng Memory (ô mặt góc dưới phải đè khung NEWS + hộp SCREEN — không phép đo nào bắt, chủ kênh bắt) |
| TC-18 | 2 | NEWS: nguồn đúng thứ tự bậc trong `Claude-YouTube-Script/.claude/skills/youtube-kich-ban-ai/references/nguon-uy-tin.md` (tính năng Claude → bậc 1; báo ngoài Reuters → ghi "chờ duyệt"), câu gạch chân là ẢNH THẬT, nguyên văn, KHỚP lời nói: cùng chủ thể, cùng sự kiện, cùng con số/mốc — đọc câu gạch là thấy ngay nó chứng minh câu đang nói (lệch ý / chỉ "liên quan" = lỗi); nhắc tên người bậc 2 chỉ có YouTube → có giao diện kênh (tối, đúng người, đủ khối thông tin như mẫu, vừa khung, không phóng; gạch tên / số đăng ký); ngày thật, hợp lời nói; gạch chân hiện đúng lúc nói luận điểm và còn ≥ 2,5s để đọc; chữ bài báo đọc được; **mỗi khung bài đứng 4–6 s** (dài hơn → cuộn / phóng sang đoạn khác của bài hoặc bài khác); **vùng `<< >>` của kịch bản (25/11): 1 bài giữ suốt vùng, câu gạch đổi theo từng câu nói, mỗi câu gạch khớp câu nói đó** | `npm run verify` (khung NEWS 4–6 s; beat `vung`: vùng > 6 s phải ≥ 2 câu gạch `gach` + đủ `anchors[1 + i]`); đặt câu nói (words_final, mốc anchors[1]) cạnh câu gạch, so từng phần chủ thể · sự kiện · con số; đọc trường `khop` của beat nhưng tự kết luận; chạy lại `chup_bai.py <source> "<quote>"` vào thư mục tạm (thoát mã 2 = câu không có thật); xem khung lúc gạch chân xong | 0 |
| TC-19 | 2 | Ghép minh họa không lỗi + CHUẨN CÒN NGUYÊN: không nháy mặt toàn khung giữa 2 đoạn ANIM, số khung final = bản cắt, tiếng final trùng từng mẫu tiếng đã duyệt (không chuẩn âm lại), gói bàn giao không bị đổi, chuyển cảnh FACE ↔ ANIM đan xen, không trùng 2 mối liền nhau | `assemble.py build` báo OK; `khoa.py final <W> <final>`; xem khung quanh mỗi mối | 1 — Mỗi tin nhắn gửi Claude (sm_overlay mất 1 khung, tiếng qua limiter trễ 5 ms) |
| TC-21 | 2 | (Có kịch bản ký hiệu, chủ kênh chốt 17/11) Mỗi đoạn dựng ĐÚNG ký hiệu: không bọc = mặt toàn khung (chỉ cắt + sub); `// \\` = 2D; `[[ ]]` = SCREEN — mô phỏng thao tác trên màn hình Claude giống ảnh mẫu nhất có thể, con trỏ / bấm / gõ đúng lúc nói, zoom theo nội dung, DỮ LIỆU MÔ PHỎNG (không lộ dữ liệu thật), nền là màn hình làm việc (1–2 câu hook đầu được 2D), KHÔNG component nào đè chồng nhau (lớp nổi trên cùng, tin nhắn không chồng, viền nhấn không cắt chữ, nội dung chính đang thoại không dưới sub / ô mặt — sub nổi đè chữ giao diện khác là bình thường); `(( ))` = 3D; `<< >>` = NEWS: 1 beat NEWS giữ 1 bài suốt vùng bọc, hết `>>` theo ký hiệu đoạn chứa nó (25/11); câu ngay trước link = NEWS đúng link đó, dài bằng câu nói (≤ 6 s). Ô mặt (theo `slot.json`) không che chỗ đang thao tác | `kich_ban.py soat` (qua `cong2.py`); `render_all --kiem-de` (trong `chang_c nhap`, đo DOM mọi khung → `anim/qa/kiem_de.json`, `cong2.py` đọc: 0 `!!`); xem lưới cảnh SCREEN cạnh ảnh `anh_man_hinh\`; NEWS: link trong `doan_kich_ban.json` = `source` của beat; vùng `<< >>` (`vung`): `kich_ban.py soat` đòi 1 beat NEWS phủ ≥ 90 % vùng, vùng > 6 s đủ 1 + số câu `anchors` | 1 — Cách dùng và tạo skill Claude AE (thanh chat đè menu "+", viền cam đè chữ, bong bóng đè dòng trả lời) |
| **Giao** |||||
| TC-15 | 1 (voice) · 2 (thư mục) | Kết quả ở `E:\Claude YTB\<dd.mm - dd.mm>\<tên>\`, có `<tên>_16x9_final.mp4` + `<tên>_voice.wav` (tiếng đã cắt, chưa chuẩn âm, khớp timeline); KHÔNG có backup video cũ (`*_backup.mp4`, `backup_vN\`) — bản sửa thay thẳng bản giao; thư mục tạm tuần đã dọn (`don_tam.py don`) | `ls` thư mục (không có `*_backup.mp4`); `voice.py` báo khớp; `don_tam.py quet` | 0 |

## NHẬT KÝ (mới nhất ở trên — chỉ sự kiện, không chép luật)
- 2026-11-29 · (chủ kênh chốt) · sub ra file `<tên>_sub.srt` thay vì in vào hình (mặc định; `--sub-in` = như cũ) → TC-13 chỉ áp dụng khi in sub, TC-14 chấm trên chữ sub / .srt · bước CHỦ KÊNH DUYỆT bản cắt sau cổng 1 (`duyet` / `sua_nhanh`) · nói lại luôn giữ lần CUỐI · việc sửa skill hoãn sang `viec_hoc.md` (`dieu_phoi.py hoc`).
- 2026-11-26 · Giới thiệu tính năng Memory của Claude · nguồn có chậu cây bên TRÁI mà vẫn bị lật · TC-10 · chủ kênh bắt sau khi giao → (chủ kênh chốt) lật THEO CHẬU CÂY: chau_cay.py trong bat_dau, sau_edit từ chối cut.json lệch, cong1 TC-10 dò cây trên bản cắt, bài thử lat_cay.
- 2026-11-26 · Giới thiệu tính năng Memory của Claude · ô mặt góc dưới PHẢI đè khung NEWS (x 416–1917) + hộp SCREEN; kiem_de / verify / cổng 2 không bắt · TC-17 · chủ kênh bắt sau khi giao → (chủ kênh chốt, luật cứng) Stage co nội dung vào KHUNG_AN_TOAN phía kia ô mặt; kiem_de đo MỌI cảnh (giao ô mặt + lề → !! MAT); verify kiểm hình học; cong2 MAT → !! TC-17; chang_c đồng bộ lõi khuôn; bài thử mat_de.
- 2026-11-25 · (chủ kênh chốt) · không lưu backup video cũ nữa, bản sửa sau luôn ưng hơn · TC-15 · chủ kênh yêu cầu → voice.py mux thay thẳng bản giao, bỏ luật backup ở ghep-lien-mach.md.
- 2026-11-25 · Giới thiệu chỉ dẫn cá nhân Instruction · (chủ kênh chốt) ký hiệu NEWS riêng `<< >>` bọc 1 hay nhiều câu, link sau `>>` hoặc để ytb-news tìm; vùng > 6 s giữ 1 bài, gạch đổi theo câu · TC-18, TC-21 · chủ kênh yêu cầu → kich_ban.py, chup_bai `||`, NewsCard `gach`, verify `vung`, bài thử news_vung.
- 2026-11-20 · Lưu ý khi dùng tính năng Memory (IMG_0096) · 0:08 lẹm "Memory" · TC-03; 0:11 sub "là" thừa · TC-14 · cổng 1 lần 1 bắt.
- 2026-11-20 · Yếu tố giúp Claude hiểu bạn hơn (IMG_0092) · đầu b04 tối 1,6 s · TC-17 · cổng 2 lần 1 bắt (script chưa tự bắt).
- 2026-11-20 · Yếu tố giúp Claude hiểu bạn hơn (IMG_0092) · bỏ "rất nhiều" thừa ý ở 0:51; ô mặt góc dưới PHẢI ×0,85 cho riêng
  video này · góp ý nội dung / bố cục của chủ kênh (không phải lỗi TC) → có lệnh `dieu_phoi.py gop_y` / `o_mat`.

- 2026-11-19 · lần E IMG_0165 · large-v3 nghe 'description' thành 'phần này'; sub sửa tay mất khi đổi mã cắt → vòng do_xong ↔ sua-cat không khép · TC-14 · lỗi công cụ → thêm `subs.py sua` (sửa sub bền theo mốc nguồn) + cong1 bỏ chữ ảo dài 0 s dồn mốc · phiên thiết kế.
- 2026-11-19 · lần E IMG_0165 final · cảnh SCREEN b02/b05/b07/b08/b09: component đè chồng (thanh chat đè đáy menu "+", viền cam đè "Created by you", dòng trả lời đè bong bóng tin nhắn); cổng 2 lần 1 bắt sub đè Settings · TC-21 / TC-13 · chủ kênh bắt sau giao → thêm `render_all --kiem-de` (đo DOM, tự chạy trong nháp) + cong2 đọc số đo; sửa font delayRender hết giờ ở lượt > 118 s.

- 2026-11-16 · (chủ kênh chốt vòng tối ưu 2) · cong1.py / cong2.py đo hết + bộ bài thử lỗi (bai_thu.py, lỗi v1) · nháp điểm 1080p trước 4K · nghe kỹ large-v3 + pauses trước 4K · minh họa song song cổng 1 · luật minh họa gọn · kho khối ≤ 50 % → TC-00, 02, 17 (cách kiểm); tên file hiển thị không dấu được → TC-17.

- 2026-11-15 · (chủ kênh chốt) · luồng 2 cổng: agent edit (cắt, sub chữ, ô mặt, voice) → cổng 1 (≤ 3 lần) → khóa gói → agent minh họa → cổng 2 (≤ 2 lần, không chấm lại cổng 1) → cột Cổng + TC-20; NEWS mỗi khung 4–6 s → TC-18; màn hình trống → TC-17; tư duy người xem (định hướng) → remotion/README.md.
- 2026-11-15 · Mỗi tin nhắn gửi Claude · cut_edit làm tròn khung (lệch tới +100 ms) · TC-00 · soát bắt → sửa cut_edit.py (pts).
- 2026-11-15 · Mỗi tin nhắn gửi Claude · 1:52, 2:00, 2:33, 2:37, 2:48 lặp chữ; 1:47 vấp "Và hai th…" · TC-01 ×6 · soát bắt → cut_qa repeats.
- 2026-11-15 · Mỗi tin nhắn gửi Claude · 6 chỗ ngừng / ngắt giữa câu · TC-02 ×6 · soát bắt → ranges --tight dời mép vào trong câu.
- 2026-11-15 · Mỗi tin nhắn gửi Claude · −16,8 LUFS · TC-06 · soát bắt → enhance.py 2 lượt + stereo.
- 2026-11-15 · Mỗi tin nhắn gửi Claude · 0:55, 1:55, 2:10, 2:47 màn hình trống · TC-17 ×4 · soát bắt → kiem_trong.py.
- 2026-11-15 · Mỗi tin nhắn gửi Claude · sm_overlay mất 1 khung + limiter trễ 5 ms · TC-19 · agent edit tự phát hiện → sm_overlay chép nguyên tiếng.
- 2026-11-15 · (chủ kênh chốt) · video quay mặt: mặt toàn khung chỉ ở HOOK ≤ 12% thời lượng, còn lại toàn minh họa → sửa TC-17 + verify.
- 2026-11-15 · (chủ kênh chốt) · giao diện kênh YouTube: hiện trọn khối thông tin vừa khung, không phóng → TC-18.
- 2026-11-15 · (chủ kênh chốt) · câu gạch chân phải KHỚP ý lời nói (cùng chủ thể / sự kiện / con số), lệch ý là lỗi → làm rõ TC-18.
- 2026-11-15 · (chủ kênh chốt) · NEWS chỉ dùng bậc 1, 3, 2 (bỏ "nguồn công nghệ bổ sung" và "ngoài danh sách"); bậc 2 thêm Ruben Hassid; nhắc người chỉ có YouTube → chèn giao diện kênh (chup_kenh.py) → sửa TC-18.
- 2026-11-15 · (chủ kênh chốt) · nguồn NEWS theo file nguon-uy-tin.md của skill viết kịch bản (thứ tự bậc) → sửa TC-18.
- 2026-11-15 · (chủ kênh chốt) · video quay mặt thêm minh họa 2D/3D (clone repo Remotion) + chèn bài báo kiểu Nick Saraev → TC-17, 18, 19; TC-13 làm rõ; soát tối đa 2 lần.
- 2026-11-15 · (chủ kênh chốt) · khớp tiếng–khẩu hình là LUẬT TỐI THƯỢNG → TC-08 gộp lên thành TC-00, soát trước tiên.
- 2026-11-15 · (chủ kênh chốt) · từ đệm chỉ lược khi ≥ 3 câu liền nhau trùng → TC-16 mới; lật gương / 4K theo loại
  nguồn → sửa TC-10; sub không có hook → làm rõ TC-13.
- 2026-11-15 · (hệ thống) · tách thành agent edit + agent soát; tiêu chí gom vào bảng trên.
- 2026-11-15 · demo memory · 3:46 · TC-07 · chủ kênh bắt.
- 2026-11-13 · cơ che input message · 1:36, 1:54 · TC-02 ×2 · chủ kênh bắt.
- 2026-11-13 · cơ che input message · 1:56 "và hai", 2:45 "Và bạn không…" · TC-01 ×2 · chủ kênh bắt.
- 2026-11-13 · cơ che input message · sub thiếu 2 câu · TC-14 · tự phát hiện.
- 2026-11-13 · cơ che input message · lật gương · TC-10 · chủ kênh yêu cầu.
- 2026-11-13 · gioi thieu Instruction 0 · 0:07 · TC-03; cuối video nút Save · TC-05; mục được bôi · TC-11 · chủ kênh bắt.
- 2026-11-13 · gioi thieu ban than · chữ nhấn + 3D, 9:16 · TC-13, TC-10 · chủ kênh bắt.
- 2026-11-13 · gioi thieu instruction 1 · voice khác lần quay · TC-00 · chủ kênh bắt.
- 2026-11-13 · huong dan cai instruction · đuôi thừa · TC-12 · chủ kênh bắt.
- 2026-11-12 · KB1 p1/p2 · lặp ×3 · TC-01; tua thừa, zoom vô nghĩa · TC-09 ×2; tiếng cười, Enter, Show more · TC-05;
  hộp thoại Open · TC-07; quãng mute · TC-04; sub trắng · TC-13; khẩu hình · TC-00; ngắt giữa câu · TC-02 · chủ kênh bắt.
- 2026-11-12 · Gioi_thieu_instruction_ban_than_2 · offset sai 2 lần · TC-00 · chủ kênh bắt.
- 2026-11-09 · Geleximco · zoom nhảy ở mối nối · TC-09; khẩu hình · TC-00 · chủ kênh bắt.
