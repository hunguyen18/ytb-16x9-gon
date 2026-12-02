# Minh họa 2D/3D + chèn bài báo (NEWS) cho video loại A (chỉ quay mặt)

> Agent minh họa đọc `luat-gon.md` (đủ mọi luật cứng, ~10 KB) thay cho file này + `luat/`; file này là luật GỐC để tra.

Clone từ repo `D:\Projects\Claude-Remotion-YouTube` (chủ kênh đã góp ý nhiều ở đó, 02–11/11/2026). Luật gốc chép NGUYÊN VĂN ở `luat/`
và được áp dụng ĐỦ: `beat_sheet.md`, `face_slot.md`, `style_youtube.md`, `youtube_conventions.md`, `assemble.md`,
`scene_revision.md` (README/cut.md của repo thay bằng quy trình cắt của skill). Mẫu cảnh đã qua góp ý: `vi-du/` (đọc
`NOTES_giao-tiep-hieu-qua.md` mục "V2 bản 3D" = những gì chủ kênh đã sửa). File này chỉ ghi những chỗ KHÁC với luật gốc.

## Chỉ áp cho loại A
Video có màn hình máy tính (loại B/C) không dựng minh họa.

## Ghi đè luật gốc (cho ytb-16x9)
| Luật gốc | Ở ytb-16x9 |
|---|---|
| User duyệt beat sheet trước khi code | Agent MINH HỌA tự quyết. Ghi `reason` + `idea` từng đoạn vào `beats.json`; agent soát chấm lại (TC-17…19) |
| Không phụ đề | CÓ sub karaoke, phủ SAU khi ghép (`sm_overlay`). Nội dung minh họa giữ trong y ≤ 860 (`tokens.ts CONTENT`) |
| 1920×1080 | Dựng 1920×1080, render `--scale 2` → clip 3840×2160 ghép lên bản cắt 4K. `face_crop.json` quy về 1920 |
| Cắt bằng tools/cut của repo | Dùng bản cắt của skill (`cut_16x9_enh.mp4`, −14 LUFS) qua `scripts/anim.py prep` |
| 2 option 2D/3D để user chọn | Không làm 2 bản. Theo bản 3D V2 đã chốt: khung/giao diện 2D đứng yên, khối bên trong có chiều sâu 3D kín đáo + bóng nhẹ (`kit.tsx Pop3D`), cảnh minh họa đời thường 2D sinh động, ít nhãn chữ |
| Chuyển ANIM → FACE khi FACE ≥ 7s; ANIM ~40–60% | Chỉ HOOK đầu video là mặt toàn khung (≤ 12%), còn lại toàn minh họa — luật "≥ 7s" và "60–90s liền" của beat_sheet.md không áp dụng |
| Màu nhấn do user chọn | Chủ đề Claude/Anthropic → bộ màu chính thức (Slate/Ivory/Clay, `tokens.ts`); chủ đề khác → chỉ trắng/xám |
| `style_youtube.md` mục 2–3: "hình ĐÚNG sự việc trong câu", "không nhân vật kiểu đồ chơi, không vẽ mặt hoạt hình" | **TƯ DUY NGƯỜI XEM** (chủ kênh chốt 15/11) — xem mục dưới. Được dùng nhân vật (VD người que nét mảnh) khi làm ý dễ hiểu hơn, cùng phong cách tối giản của video. Vẫn KHÔNG: khối 3D trừu tượng, figurine 3D bóng bẩy, laptop/bàn ghế làm cảnh, hào nhoáng (những thứ bị chê 03/11) |
| `frames.py` tạo `face.mp4`; `assemble.py crop` dò khung mặt | Ô mặt (`face.mp4`, `face_crop.json`, `slot.json`) do **AGENT EDIT** làm (`scripts/o_mat.py`), chủ kênh duyệt rồi KHÓA (`khoa.py`). `anim.py prep` nối vào; `frames.py` chỉ ghi f0/f1, không nén lại; KHÔNG chạy `assemble.py crop` |
| `render.py`; xem thử bằng `npx remotion still` | `node render_all.mjs` (mọi cảnh trong 1 tiến trình, TEMP=TMP thư mục tạm tuần trên E:, dọn bản photo face.mp4 sau mỗi cảnh). Xem thử = NHÁP ĐIỂM `node render_all.mjs --nhap` (1080p, đầu · đủ bố cục · cuối mọi cảnh, 1 tiến trình → `qa/nhap_luoi_*.jpg`) rồi 4K 1 lần + `cong-cu/kiem_trong.py --luoi`. CẤM `npx remotion still` / render từng cảnh bằng lệnh riêng: mỗi lần gọi Remotion chép face.mp4 2,7 GB ra thư mục tạm (15/11: 121 GB ở E:, 40 GB ở C:) |
| Đoạn NEWS dài 4–10s | MỖI KHUNG bài báo / blog / tài liệu đứng **4–6 s** (chủ kênh chốt 15/11). Lời về ý đó dài hơn → thêm khung: cuộn / phóng sang đoạn khác của cùng bài (câu gạch ở đó vẫn KHỚP lời) hoặc bài khác (đúng bậc nguồn). Ghi frame đổi khung vào beat `khung: [f, …]` (tính từ đầu đoạn); hiệu ứng gạch chân KHÔNG tính khung mới. `verify` báo lỗi khung < 4 s / > 6 s. **Vùng `<< >>` của kịch bản (beat `vung: true`, 25/11): KHÔNG áp 4–6 s — 1 bài suốt vùng, câu gạch đổi theo từng câu nói (`gach` + `anchors[1 + i]`)** |

## TƯ DUY MINH HỌA — đặt mình vào NGƯỜI XEM (chủ kênh chốt 15/11, áp dụng LINH HOẠT)
Lỗi cần tránh: "bám" và "liệt kê" từng từ chủ kênh nói, nhét chữ vào các thẻ → nhạt, thiếu sáng tạo (VD video 15/11, 0:14–0:28:
ví dụ tán tỉnh cô gái thành 5 thẻ chữ Lời nói / Hành động / Cử chỉ / Thái độ / Quà & bill).
- Mỗi đoạn tự hỏi: **"Nếu tôi là người xem, hình nào giúp tôi hiểu ý này nhanh nhất, dễ nhớ nhất?"** rồi chọn cách kể đơn giản,
  sáng tạo, gần gũi: một tình huống có nhân vật, nguyên nhân → kết quả, trước / sau, đồ vật đời thường, giao diện thật của
  Claude… Agent TỰ QUYẾT hình thức, không có khuôn cố định.
- Ví dụ của chủ kênh (CHỈ là ví dụ, không phải luật, không áp người que cho mọi chỗ): ví dụ tán tỉnh → người que nam tán tỉnh
  người que nữ, icon cho hành động / cử chỉ / thái độ / tiền; hỏng một thứ → cô gái giận dỗi bỏ đi.
- Chữ trên màn hình chỉ là nhãn ngắn hỗ trợ — lời đã có giọng + sub lo. Chữ là chính khi chữ CHÍNH LÀ thứ đang minh họa (ô chat,
  bài báo, lời nhắn gõ vào Claude).
- Tự kiểm mỗi đoạn trước khi code (ghi vào `idea`): tắt tiếng chỉ nhìn hình người xem có hiểu đại ý? · hình có KỂ được điều gì
  hay chỉ chép lại chữ? · có cách nào đơn giản, gần gũi hơn?
- Không có ngưỡng / lỗi bắt buộc cho mục này ở cổng 2 — đây là định hướng.
- Không có khoảng trống: hình cũ không tắt trước khi hình mới hiện (`kiem_trong.py`: vùng nội dung trống > 1,5 s = lỗi; chỉ còn
  tiêu đề > 3 s = cảnh báo, tự xem và quyết).

## Nhãn đoạn (beats.json)
| Nhãn | Khi nào | Ghi |
|---|---|---|
| **HOOK** | Đầu video: câu mở, lời hứa, câu hỏi gây tò mò, giới thiệu bản thân. MẶT TOÀN KHUNG, không minh họa. Dài TỐI ĐA 12% thời lượng video (chủ kênh chốt 15/11), mép rơi vào chỗ hết câu | `label: "FACE"`, `reason: "hook"` — beat ĐẦU TIÊN, duy nhất có mặt toàn khung |
| ~~FACE~~ | KHÔNG dùng giữa / cuối video (chủ kênh chốt 15/11): sau hook là minh họa liên tục, mặt luôn ở ô nhỏ bên phải. Đoạn quan điểm, cảm xúc, câu chốt, kêu gọi cũng dựng ANIM (hình tối giản: chữ chốt serif, icon, ô chat…) | — |
| **ANIM** | Giải thích cơ chế, các bước, so sánh, danh sách ≥ 3 mục, ví dụ cụ thể, con số | `label: "ANIM"` + `idea`, `anchors` |
| **NEWS** | Lời nói là SỰ KIỆN / SỐ LIỆU / TRÍCH DẪN / tin tức kiểm chứng được và bài báo làm luận điểm thuyết phục hơn | `label: "ANIM"`, `kind: "news"`, `anchors: [lúc hiện trang, lúc gạch chân]`, `source`, `quote` |

## Hài hòa — tự kiểm trước khi dựng
- Đầu video luôn là HOOK (mặt toàn khung) ≤ 12% thời lượng. Sau hook: TOÀN BỘ là ANIM / NEWS / KÊNH tới hết video (`verify` báo lỗi nếu sai).
- Minh họa chiếm ≥ 88% thời lượng. Vì mặt luôn ở ô nhỏ, nhịp hình phải đa dạng: đổi kiểu hình mỗi đoạn, không 2 đoạn liền nhau cùng một bố cục.
- NEWS tối đa khoảng 1 lần mỗi 60–90s, xen giữa các đoạn ANIM. Không 2 NEWS liền nhau.
- Kết video: câu chốt / kêu gọi cũng là ANIM (chữ chốt lớn, nút đăng ký tối giản…), mặt vẫn ở ô.
- In bảng beat (id · mốc · nhãn · lý do · ý tưởng hình / nguồn) vào `_work\beats_bang.md` để agent soát đọc.

## NEWS — luật nguồn và cách chèn (kiểu Nick Saraev)
1. Chỉ chèn khi bài báo chứng minh ĐÚNG điều đang nói (con số, sự kiện, phát ngôn). Không chèn cho quan điểm cá nhân.
2. **Nguồn: theo ĐÚNG file của skill viết kịch bản** (chủ kênh đã duyệt từng nguồn, nguồn duy nhất — không chép sang đây):
   `D:/Projects/Claude-YouTube-Script/.claude/skills/youtube-kich-ban-ai/references/nguon-uy-tin.md`. Đọc file đó mỗi lần
   làm NEWS. Thứ tự ưu tiên khi chọn bài để chiếu lên màn hình:
   1. **Bậc 1 — Anthropic** (8 nguồn chính thức: tài liệu nền tảng, Trung tâm Trợ giúp, trang giá, anthropic.com/news, chính
      sách quyền riêng tư, Claude Academy, GitHub anthropics, kênh YouTube Anthropic). Mọi điều về tính năng / giá / mô hình
      Claude PHẢI lấy ở bậc 1; hai nguồn bậc 1 khác nhau → lấy bài có ngày mới hơn.
   2. **Bậc 3 — tổ chức, dữ liệu, báo chí** (Epoch AI, Artificial Analysis, Stanford AI Index, …; báo chí cho tin ngành / gọi vốn /
      doanh thu). Báo chí: chỉ bài có tác giả + tên báo + ngày; báo kể lại nguồn khác → chiếu NGUỒN GỐC. Danh sách báo CHƯA chốt:
      chỉ Reuters "đạt"; MIT Technology Review "đạt một phần"; TechCrunch "chưa đạt"; The Verge, Ars Technica, AP, WIRED,
      Bloomberg "chưa tra được" → báo ngoài Reuters ghi "nguồn mới, chờ chủ kênh duyệt" trong beats_bang.md và báo ở lời giao.
   3. **Bậc 2 — người và kênh** (Nick Saraev, Ruben Hassid, Simon Willison, Ethan Mollick, …): là Ý KIẾN, không làm bằng chứng cho dữ kiện. Chỉ
      chiếu khi lời nói chính là "theo X thì…", và phải là bài viết của họ (kênh YouTube bậc 2: chỉ dùng video, không chiếu web).
   Chỉ dùng 3 bậc trên (chủ kênh chốt 15/11: KHÔNG dùng "nguồn công nghệ bổ sung" và "nguồn ngoài danh sách" cho NEWS).
   Mâu thuẫn với bậc 1 về tính năng Claude → theo bậc 1. Không có nguồn trong 3 bậc → không chèn NEWS.
3. **KHỚP LỜI NÓI — mục đích duy nhất của gạch chân là CHỨNG MINH đúng điều chủ kênh đang nói** (chủ kênh chốt 15/11: gạch
   lệch ý / lạc đề = vô nghĩa, coi là lỗi). Làm theo thứ tự:
   a. Chép NGUYÊN VĂN câu chủ kênh nói (từ words_final.json) và tách ra luận điểm: chủ thể · hành động/sự kiện · con số/mốc ·
      thời gian.
   b. Tìm (WebSearch → WebFetch) câu trên trang chứa ĐÚNG các phần đó: cùng chủ thể, cùng sự kiện; lời có con số thì câu gạch
      PHẢI có đúng con số đó (hoặc tương đương: "10 tỷ USD" = "$10 billion"); lời có mốc thời gian thì câu cũng khớp mốc.
   c. Tự hỏi: "Người xem nghe câu A, đọc câu gạch B → B có chứng minh A không, không cần giải thích thêm?". Không chắc → tìm câu
      khác / bài khác. Câu chỉ "liên quan" (cùng chủ đề nhưng nói chuyện khác) → KHÔNG dùng.
   d. Gạch NGẮN và trúng: chỉ phần câu mang dữ kiện (≤ 2 dòng), không gạch cả đoạn.
   e. Ghi vào beat `khop`: "Lời: <câu nói> → Gạch: <câu gạch> → Khớp ở: <chủ thể / con số / sự kiện>".
   Chụp bằng
   `scripts/chup_bai.py` (ảnh thật, ngày thật). Script báo không thấy câu → bỏ nguồn đó, không sửa câu cho khớp.
4. Ngày bài báo phải phù hợp lời nói (tin "mới" thì bài mới). Không có nguồn đạt chuẩn → dùng ANIM, KHÔNG bịa.
5. `anchors[0]` = cụm vừa nhắc tới sự kiện (trang hiện), `anchors[1]` = cụm nói đúng luận điểm (gạch chân). Từ gạch chân đến
   hết đoạn ≥ 2,5s để kịp đọc (`verify` báo lỗi nếu thiếu). Mỗi khung bài đứng 4–6 s (bảng ghi đè ở trên, beat `khung`).
6. Bài tiếng Anh vẫn dùng được: gạch chân giúp người xem biết đọc câu nào; lời nói tiếng Việt đã diễn giải.
7. Ghi `source` (url đầy đủ), `quote`, `bac` (bậc nguồn theo file trên) vào beat để agent soát kiểm lại.
8. **KÊNH YOUTUBE** (chủ kênh chốt 15/11, mẫu: phần đầu kênh Nick Saraev, giao diện tối): khi lời nói NHẮC TỚI một người bậc 2
   chỉ có kênh YouTube (file nguồn ghi "chỉ dùng video"), chèn giao diện kênh của họ 3–5s ngay lúc nhắc tên:
   `python <skill>/scripts/chup_kenh.py @handle <P> <beat> [--gach "627 N người đăng ký"]` → beat `kind: "news"`, `loai: "kenh"`,
   `anchors: [lúc bắt đầu nhắc, lúc nói tên]`. Mặc định gạch tên kênh; lời nói nhắc số người đăng ký thì gạch đúng dòng đó.
   Hiển thị (chủ kênh chốt 15/11): KHÔNG phóng / trượt camera — hiện TRỌN khối thông tin kênh (ảnh đại diện → nút Đăng ký, không
   ảnh bìa, không hàng tab) vừa vặn giữa khung, như ảnh mẫu (NewsCard tự làm khi `loai: "kenh"`).
   Người có cả bài viết (Simon Willison, Ruben Hassid…) mà lời nói dẫn ý của họ → chiếu bài viết (mục 1–7); chỉ nhắc tên → kênh.

## Lệnh
`python <skill>/scripts/anim.py prep <W>` (GĐ1 sớm: `--som`; không `--som` chỉ chạy được khi gói đã KHÓA sau khi chủ kênh duyệt) rồi `anim.py duong <W>` in ra đủ chuỗi lệnh
(frames → sync/verify → render_all → kiem_trong --luoi → build). Build báo nháy hoặc lệch số frame → sửa, không giao. Tiếng của
final chép nguyên từ bản cắt; `khoa.py final` (cổng 2) kiểm tiếng trùng từng mẫu + mặt trong ô đúng khung → TC-00.
