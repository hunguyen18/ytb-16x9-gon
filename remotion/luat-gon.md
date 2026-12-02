# LUẬT MINH HỌA GỌN — agent minh họa đọc file NÀY thay cho README + 6 file luat/ (chủ kênh chốt 16/11)

Đủ MỌI luật cứng; mỗi dòng ghi nguồn `[file § mục]`. Luật gốc chỉ mở khi cần tra chi tiết (VD bẫy kỹ thuật lạ). Đè lên luật
gốc khi khác nhau: cột "Ở ytb-16x9" trong `README.md § Ghi đè`.

## 1. Chuẩn đã nhận — không được đổi [agents/ytbg-minh-hoa.md; references/quy-trinh.md §4.3]
- Gói bàn giao chủ kênh đã duyệt (khoa.json) là CHUẨN: không chuẩn âm lại, không nén lại phần mặt, không sửa `words_final.json`, không tạo lại
  `face.mp4` / `face_crop.json`, không chạy lại cắt, không đổi độ dài. Tiếng final chép nguyên (`sm_overlay` tự làm).
- Độ nét là cấm kị: không hạ độ phân giải / nén lại nguồn để chạy nhanh.
- GĐ1 SỚM, trước khi chủ kênh duyệt (`anim.py prep --som`): chỉ đọc luật, viết kịch bản, code cảnh, `frames.py`, `npm run sync/verify`,
  chụp bài NEWS. KHÔNG render (kể cả nháp), KHÔNG nhận giọng. Khóa gói → `anim.py khoa` → xem lại cảnh chứa câu đổi → `retime.py`.

## 2. Bố cục video [README § Nhãn đoạn, § Hài hòa; TC-17]
- Beat ĐẦU = HOOK mặt toàn khung (`label: "FACE"`, `reason: "hook"`), mép ở chỗ hết câu. Sau hook là ANIM / NEWS / KÊNH tới
  hết video, mặt ở ô nhỏ theo `slot.json` (§6). Kết video cũng là ANIM. Có kịch bản ký hiệu → loại từng đoạn theo §6b.
- Đổi kiểu hình mỗi đoạn, không 2 đoạn liền cùng bố cục. NEWS ~1 lần / 60–90 s, không 2 NEWS liền.
- Một đoạn ANIM = MỘT ý; đoạn dài chia nhiều cảnh. Ranh giới đoạn ở chỗ ngắt câu / ngắt hơi [beat_sheet § Luật].
- Mép giữa 2 đoạn ANIM đặt ngay trước tiếng câu sau (~0,1 s) để nội dung trước mờ trong chỗ ngừng [beat_sheet].
- KHÔNG có màn hình trống: vùng nội dung trống > 1,5 s = LỖI; chỉ còn tiêu đề > 3 s = cảnh báo; mối 2 cảnh tối > 0,4 s = cảnh
  báo (`kiem_trong.py`). Hình cũ không tắt trước khi hình mới hiện [README § Tư duy; TC-17].

## 3. Tư duy người xem (ĐỊNH HƯỚNG, không chấm lỗi) [README § TƯ DUY MINH HỌA; style_youtube §1–4]
- Mỗi đoạn tự hỏi: "Người xem hiểu ý này nhanh nhất, dễ nhớ nhất bằng hình nào?" → kể bằng HÌNH (tình huống có nhân vật,
  nguyên nhân → kết quả, trước / sau, đồ vật đời thường, giao diện Claude thật). KHÔNG liệt kê từng chữ vào thẻ. Agent tự quyết.
- Ghi vào `idea` 3 câu tự kiểm: tắt tiếng có hiểu đại ý? · hình KỂ được gì hay chỉ chép chữ? · có cách đơn giản, gần gũi hơn?
- Dễ hiểu trước, đẹp sau: thứ ai cũng gặp hằng ngày (cửa sổ chat, ô nhập, bong bóng, email, icon quen, ✓/✗). Được dùng nhân vật
  tối giản (VD người que nét mảnh) khi giúp hiểu. CẤM: khối / hộp 3D trừu tượng làm ẩn dụ, figurine 3D bóng bẩy, laptop / bàn
  ghế làm cảnh, mặt hoạt hình, "?" to kiểu truyện tranh, hào nhoáng [style_youtube §3 + README ghi đè].
- Chữ trên màn hình chỉ là nhãn ngắn (1–4 từ); chữ là chính chỉ khi chữ CHÍNH LÀ thứ đang minh họa (ô chat, bài báo, lời gõ).
- Không tự thêm số liệu / kết luận ngoài lời nói; số trên màn hình lấy từ lời [style_youtube § Không làm; conventions].
- Một hình xuyên suốt cho chủ đề chính, lặp qua nhiều đoạn để nối mạch [style_youtube § Look].

## 4. Kho khối hình [chủ kênh 16/11; `src/kho/`]
- NGHĨ CÁCH KỂ TRƯỚC, rồi mới xem kho — đọc `src/kho/DANH_MUC.md` (02/12: tên · việc · props · ảnh mẫu; KHÔNG đọc mã nguồn
  khoi.tsx trừ khi cần props lạ): Paper hồ sơ, ClaudeNode, Bubble ô chat, ClaudeRow, Win, Cursor, Stick người que, Tray khay,
  Spin, FileCard, ModelMenu, LockBadge; tiện ích `tienich.tsx` không tính.
- Khối từ kho ≤ 50 % tổng số khối hình; ≥ 50 % TỰ SÁNG TẠO MỚI (component tên viết hoa trong `src/scenes/` hoặc file mới
  trong `src/components/`). `npm run verify` đếm và báo lỗi. Khối mới tốt → phiên chính cất vào kho sau cổng 2.

## 5. Look [style_youtube § Look, § Font, § Chuyển động; README ghi đè]
- 02/12 BỘ PHONG CÁCH (chủ kênh chốt): mặc định video dùng 3 phong cách XEN KẼ — `so-tay-ho-phach` (dạy: giải thích, quy
  trình, số liệu; ĐẦU bộ = phong cách của SCREEN / NEWS / FACE) · `mau-khoi-nhip` (nhấn: câu chốt, con số, danh sách ngắn, chuyển
  chương; nền khối màu bằng `nen_mau`) · `dem-cam` (trình diễn: giới thiệu tính năng, tăng trưởng, kết nối). Mỗi beat ANIM ghi
  `phong_cach` trong beats.json theo TÍNH CHẤT ý; đổi theo CỤM Ý (2–3 đoạn liền cùng phong cách), không đổi giật từng đoạn.
  Đọc `anim/phong_cach.md` (gộp README cả bộ: nhìn, chuyển động, 2D / 3D, không). Cả 3 hợp 2D lẫn 3D `(( ))`.
  Trong cảnh: `const f = useCurrentFrame(); const C = mau(ID, f); const T = chuPC(ID);` (`src/lib/phong_cach.ts`) — `C.clay` =
  nhấn chính, `C.nhan2` / `C.nhan3` màu phụ, `T.mono` / `T.nghieng` font; KHÔNG gõ mã màu tay, KHÔNG tô nền toàn khung.
- 02/12 PHONG CÁCH = TOÀN BỘ (chủ kênh): không chỉ màu + font mà HÌNH KHỐI, COMPONENT, CHUYỂN ĐỘNG, CHUYỂN CẢNH của video mẫu.
  Cảnh của beat phong cách X DỰNG BẰNG bộ component của X: `src/phong_cach/so_tay.tsx` · `mau_khoi.tsx` · `dem_cam.tsx` (danh
  sách + trình tự gốc ở đầu mỗi file và trong `anim/phong_cach.md`), chuyển cảnh trong đoạn `VaoRa` (`chuyen_canh.tsx`), số lăn /
  gõ chữ / lò xo `chung.tsx`. Nền đổi GIỮA đoạn (phóng vào chấm màu, quét, cắt theo nhịp) = `nen_doi` trong beats.json (Stage vẽ
  toàn khung). Mọi mốc component = `at(ID, "cụm lời")`. VÍ DỤ ĐỦ: `src/kho/xem_reel.tsx` (reel 15 s mỗi phong cách, ảnh / video ở
  `E:\YTB\_he_thong\phong_cach\<tên>\reel.mp4`). Component thiếu cho ý đang kể → tự dựng MỚI theo đúng ngôn ngữ của phong cách.
  verify `!! PC`: tên sai / ≥ 6 đoạn mà 1 phong cách / cảnh khác đầu bộ chưa gọi `mau(ID…)` / cảnh không import bộ component
  của phong cách beat. Video 1 phong cách: `--phong-cach claude-toi`.
- Nền do Remotion vẽ (`Stage`). Một màu nhấn chính mỗi khung. Không emoji; icon chỉ `lucide-react` nét ~1,4.
- 02/12 CHỮ TRÊN HÌNH: mọi chữ hiện trên hình qua `chu(ID, "khoa", "mặc định")` (`src/lib/chu.ts`) — chủ kênh sửa ở storyboard /
  `chu.json` không tốn agent; verify báo `!! CHU` khi chữ viết thẳng (project có chu.json). Chữ gõ theo lời (`span`) giữ nguyên.
- 2D phẳng là chính; chiều sâu kín đáo (nghiêng 3–6°, trôi 2–3 %, bóng mềm, `kit.tsx Pop3D`) — người xem không để ý "3D".
- Font: Be Vietnam Pro + serif Playfair Display (có dấu). Chữ đủ dấu tiếng Việt. NGOẠI LỆ (16/11): tên file hiển thị trong
  minh họa (chip tệp, cửa sổ thư mục) được để kiểu tên file thật, không dấu ("tai-lieu-hop.docx") — không tính lỗi.
- Chuyển động mượt `Easing.inOut(Easing.cubic)`, fade + dịch nhẹ, mỗi chuyển động mang nghĩa. Không SFX, không nhạc.

## 6. Ô mặt + vùng an toàn [face_slot.md; README ghi đè]
- Ô mặt theo `slot.json` (nguồn duy nhất, không gõ số tay; 20/11: video có ô riêng → `slot_rieng.json`, `FACE_ZONE` trong `tokens.ts` tự tính theo slot) — **26/11 chủ kênh chốt mặc định: GÓC DƯỚI PHẢI, 250×256 (nhỏ hơn 20% ô cũ), bo góc** (17/11: dưới trái) (theo video
  tham khảo Nhật Anh AI). **02/12 (chủ kênh W49) THAY luật trên: MẶC ĐỊNH minh họa TOÀN KHUNG** (Stage không co nữa; beat `day_khung: false` = kiểu co cũ). Ô mặt góc dưới phải được ĐÈ lên NỀN minh họa, nhưng KHÔNG được che hình chuyển động / chữ người xem cần xem → bố cục đặt phần chính ngoài vùng ô mặt (slot + 24 px); kiem_de: nội dung chính đang thoại dưới ô mặt = `!! MAT`, phần tử khác giao ô = `?` (xem nháp quyết). Beat `slot: false` (chỉ có voice) = toàn khung, không ô mặt. **LUẬT CỨNG 26/11 (chủ kênh, video Memory): mặt KHÔNG BAO GIỜ đè khung minh họa** — `Stage` co cả lớp nội dung (khung ảo 1920×1080, toạ độ cảnh giữ nguyên) vào `KHUNG_AN_TOAN` (`src/lib/khung_an_toan.ts`) phía kia ô mặt, cách ô ≥ 32 px, cắt mép; mọi thứ vẽ TRONG `<Stage>`; `render_all --kiem-de` đo MỌI cảnh → giao ô mặt + 24 px = `!! MAT`. Cảnh không cần tự né. (Trước 17/11: cột phải
  x 1640–1920 — khối kho cũ canh theo cột phải vẫn dùng được vì nằm trong vùng nội dung mới.)
- Nội dung trong `x 80–1840`, `y ≤ 860` (`tokens.ts CONTENT`, tâm `cx 960`) — chừa dải sub karaoke phủ SAU khi ghép.

## 6b. Kịch bản ký hiệu + cảnh SCREEN [references/ky-hieu-kich-ban.md; chủ kênh 17/11]
- Có `_cut/doan_kich_ban.json` → LOẠI ĐOẠN theo kịch bản: không bọc = FACE · `//` = ANIM 2D · `[[ ]]` = ANIM `kieu: "SCREEN"` ·
  `(( ))` = ANIM `kieu: "3D"` · câu ngay trước link = NEWS đúng link đó (dài bằng câu, ≤ 6 s) · vùng `<< >>` (`doan_kich_ban.json` `vung`) = 1 beat
  NEWS `vung: true` giữ 1 bài SUỐT vùng (không giới hạn 6 s), mỗi câu nói 1 câu gạch (`cau_moc` → `anchors[1 + i]`, ảnh
  `chup_bai.py <url> "q1 || q2 || …"` → `gach`). Luật hook ≤ 12 % bỏ.
  `kich_ban.py soat` phải 0 `!!`.
- SCREEN: mô phỏng màn hình Claude GIỐNG ẢNH MẪU (`anh_man_hinh\`) nhất có thể; dựng bằng code (nét 4K), KHÔNG phóng ảnh chụp
  làm nền; dữ liệu mô phỏng `kho_giao_dien/du_lieu_mo_phong.json` (không dữ liệu thật); `Camera` zoom vào chỗ đang nói,
  `ConTro` bấm đúng chữ đang nói, `GoChu`, `VongNhan`, `TheNoi`; nền giữ là màn hình làm việc (1–2 câu hook đầu: 2D được).
  Đọc `kho_giao_dien/DANH_MUC.md` trước — có thì dùng lại, thiếu mới dựng + cất kho (không giới hạn, không tính luật 50 %).
- Mọi scene bọc `<Stage id={ID}>` (nền + lớp mặt + chuyển cảnh); scene KHÔNG tự vẽ mặt / ô mặt [conventions].

## 7. Nhịp + neo [beat_sheet § Luật; conventions; verify.ts]
- Mốc hiện hình lấy từ cụm từ trong lời `at(id, "cụm")` (cụm ghi ở `anchors` của beat — một nguồn), không gõ số frame.
- Hình đi trước chữ 4 frame (`LEAD`). 2 nhịp cách ≥ 15 frame; nhịp cuối còn ≥ 24 frame trước khi mờ / mặt phóng to; cụm nói
  liền gộp 1 nhịp. Nói nhanh → hình ĐƠN GIẢN hơn, không giảm tốc giọng.
- Đuôi ANIM trước FACE: cụm cuối sát hết đoạn → dời mép lấn ~0,5 s (sửa end_cut/start_cut, chạy lại `frames.py`).
- Chuyển cảnh FACE ↔ ANIM (chủ kênh chốt 30/11, KIỂU B — mọi mối): mặt thu nhỏ vào ô góc dưới phải và CÙNG LÚC minh họa
  phóng to từ ô ra toàn khung (ngược lại khi về mặt toàn khung), 24 frame = 0,8 s, nhịp in-out bậc 4. Khuôn tự làm (`Stage`
  + `timing.transIn/Out` luôn "slot") — KHÔNG ghi `trans_in` / `trans_out` / `trans_focus` (bị bỏ qua). ANIM → ANIM: nội dung
  mờ 10 frame cuối, mặt giữ trong ô.

## 8. NEWS / bài báo / kênh [README § NEWS; TC-18]
- Chỉ chèn khi bài CHỨNG MINH đúng điều đang nói (sự kiện, con số, phát ngôn); không cho quan điểm cá nhân.
- Nguồn theo ĐÚNG `D:/Projects/Claude-YouTube-Script/.claude/skills/youtube-kich-ban-ai/references/nguon-uy-tin.md` (đọc mỗi
  lần): bậc 1 Anthropic (tính năng / giá / model Claude PHẢI bậc 1; 2 nguồn bậc 1 → lấy bài mới hơn) → bậc 3 tổ chức / báo chí
  (chỉ Reuters "đạt"; báo khác ghi "nguồn mới, chờ chủ kênh duyệt" trong beats_bang.md + lời trả về; báo kể lại → chiếu nguồn
  gốc) → bậc 2 người / kênh (ý kiến, chỉ khi lời là "theo X…"). Không dùng nguồn ngoài 3 bậc. Không có nguồn → ANIM, KHÔNG bịa.
- Câu gạch KHỚP lời: chép nguyên văn câu nói → tách chủ thể · sự kiện · con số · thời gian → câu gạch phải cùng chủ thể, cùng sự
  kiện, đúng con số / mốc. Câu chỉ "liên quan" = KHÔNG dùng. Gạch ngắn ≤ 2 dòng. Ghi `khop` "Lời → Gạch → Khớp ở".
- Ảnh thật bằng `scripts/chup_bai.py` (mã 2 = câu không có → bỏ nguồn, không sửa câu). Ngày thật, hợp lời. Ghi `source`,
  `quote`, `bac`. Bài tiếng Anh được.
- `anchors[0]` = lúc trang hiện, `anchors[1]` = lúc nói luận điểm (gạch); từ gạch tới hết đoạn ≥ 2,5 s. Trang hiện ngay từ khung
  đầu đoạn (NewsCard mờ vào 8 khung).
- (Không phải vùng `<< >>`) MỖI KHUNG bài đứng 4–6 s; lời dài hơn → cuộn / phóng sang đoạn khác (câu gạch vẫn khớp) hoặc bài khác đúng bậc; ghi `khung`
  [frame đổi]. Gạch chân KHÔNG tính khung mới. `verify` báo lỗi.
- Nhắc tên người bậc 2 chỉ có YouTube → giao diện kênh 3–5 s (`chup_kenh.py @handle`, `loai: "kenh"`), hiện TRỌN khối thông tin
  vừa khung, không phóng; gạch tên (hoặc dòng số đăng ký nếu lời nhắc).

## 9. Code [youtube_conventions § Quy tắc code, § Bẫy]
- Mỗi đoạn ANIM = 1 Composition trong `Root.tsx` (`SCENES: { id, beat, component }`, bản khai SAU CÙNG thắng), 1920×1080,
  30 fps, `durationInFrames = f1 − f0`. NEWS dùng sẵn `NewsScene`.
- Mọi animate từ `useCurrentFrame()`; không useState + timer, CSS animation, rAF, `useFrame`. Random = `random(seed)`.
- Bẫy: `pathLength` trên `<rect>` không chạy → `<path>`; gạch thẳng dùng `<div>`; `transformBox: fill-box` làm chữ nháy;
  `OffthreadVideo` dùng `trimBefore`; `verify.ts` không import `remotion`; cài gói `npm i --save-exact`.
- Sửa cảnh sau góp ý: tạo version mới (`B02StepsV2`), không ghi đè [scene_revision].

## 10. Render + ghép [README § Lệnh; render_all.mjs; assemble.md]
- Đầu mỗi lệnh nặng: `export TMP=…; export TEMP="$TMP"` (thư mục tạm tuần, ổ E:, không dấu). `python ram.py cho` trước bước nặng.
- CẤM `npx remotion still` / render từng cảnh bằng lệnh riêng / `render.py` (mỗi lần chép face.mp4 2,7 GB ra tạm).
- NHÁP ĐIỂM: `node render_all.mjs --nhap` (1080p, đầu · đủ bố cục · cuối mọi cảnh, 1 tiến trình) → xem `qa/nhap_luoi_*.jpg` →
  sửa lỗi CHUNG → ghi số cảnh có lỗi vào log_buoc → `node render_all.mjs` 4K MỘT LẦN → `kiem_trong.py --luoi` → sửa cảnh
  nào chỉ render lại cảnh đó (`node render_all.mjs b06,b14`).
- Frame là đơn vị duy nhất: đoạn sau bắt đầu ĐÚNG frame đoạn trước kết thúc; clip đúng `f1 − f0` khung; `assemble.py build`
  soát nháy từng frame — báo lỗi thì không giao.
- Phủ sub `sm_overlay.py render` (không `--preview`) → `khoa.py final` PHẢI OK.
- Tiến trình nền chết bất thường → báo phiên chính, không tự chạy lại; chỉ kill đúng PID, không `taskkill /IM`. Không `rm -rf`.
