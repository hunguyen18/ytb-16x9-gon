# Ký hiệu kịch bản (chủ kênh chốt 17/11/2026; `<< >>` 25/11)

Chủ kênh gửi kịch bản .docx kèm video. Kịch bản **chỉ để biết HƯỚNG EDIT** từng đoạn:
- Sub luôn **theo voice**, không lấy từ kịch bản.
- Ý tưởng hình cụ thể: agent minh họa tự nghĩ.
- Lời nói khớp kịch bản khoảng 80 % chữ, đúng 100 % ý và thứ tự. Mọi phép so đều theo **ý + thứ tự**, không đòi khớp từng chữ.

**Chia cảnh (30/11, thư mục tuần):** 1 kịch bản cho cả video; mỗi cảnh mở bằng 1 dòng riêng `#01`, `#02`… (được thêm tên:
`#02 Skill là gì`). Số cảnh = số đầu tên thư mục `2_nguyen_lieu\02 …\`. Trong thư mục cảnh: video quay chính không tiền tố;
`S<k>[-<bước>]_…` = mẫu cho khối `[[ ]]` thứ k CỦA CẢNH (đếm trong cảnh, không đếm cả kịch bản); `D<k>_…` = ảnh gợi ý khối
`// \\` thứ k (tùy chọn). Cảnh chỉ 1 khối `[[ ]]` → không cần tiền tố S. Máy đối chiếu trước khi chạy và báo chỗ thiếu.

| Ký hiệu | Loại | Dựng thế nào |
|---|---|---|
| (không bọc) | **FACE** | Chỉ cắt voice + video, mặt toàn khung, **vẫn có sub karaoke**. Không minh họa. Luôn có video. |
| `// … \\` | **2D** | Minh họa 2D theo lời. Có video thì có ô mặt, chỉ có voice thì không. |
| `[[ … ]]` | **SCREEN** | Mô phỏng thao tác trên màn hình Claude từ ảnh chụp và / hoặc video quay màn hình (thư mục tuần: file `S<k>-1_chat.png`, `S<k>-2_menu_cong.png`, `S<k>-3_upload.mp4`… trong thư mục cảnh; kiểu cũ: `anh_man_hinh\` cạnh video). Xem chi tiết bên dưới. |
| `(( … ))` | **3D** | Minh họa 3D theo luật hiện tại (`remotion/luat-gon.md`). Chủ kênh ít dùng. Có video thì có ô mặt. |
| `<( … )>` | **THẺ** | (26/11) Mặt **toàn khung, KHÔNG thu nhỏ** + thẻ sticker 2D bên PHẢI người, NGANG ĐỈNH ĐẦU (giấy kem viền đậm, bóng chấm bi, băng dính, nhãn cam + hàng ô biểu tượng). Xem chi tiết bên dưới. |
| `<< … >>` | **NEWS** | (25/11) Bọc 1 hoặc nhiều câu liền nhau = hiện bài viết suốt vùng bọc. Link ngay sau `>>` = nguồn đã duyệt; không link → agent `ytbg-news` tìm nguồn. Xem chi tiết bên dưới. |
| link `http(s)://…` | **NEWS** | (cách cũ, vẫn chạy) Câu **ngay trước** link hiện bài viết đó. Link do chủ kênh đưa = nguồn đã duyệt. |

## Video nói không kịch bản — chỉ định SAU khi cắt (20/11)
- `bat_dau --cho-kich-ban`; chủ kênh duyệt bản cắt rồi chỉ định trong chat.
- Cả video một kiểu: `dieu_phoi.py kich_ban <O> --toan-bo 2D|SCREEN|3D|FACE` — script bọc lời ĐÃ CẮT (`words_final.txt`)
  bằng ký hiệu đó → `kich_ban_tu_ban_cat.txt` → `kich_ban.json` như khi nạp ở `bat_dau`. `--toan-bo 2D` = KHÔNG có đoạn
  mặt toàn khung, kể cả hook.
- `--toan-bo FACE` = video KHÔNG minh họa: không GĐ1, final = bản cắt 4K + sub (`sau_cong1`), không cổng 2.
- Từng đoạn khác nhau: phiên chính chép `words_final.txt` ra `kich_ban_tu_ban_cat.txt`, bọc ký hiệu theo lời chủ kênh
  (hoặc chủ kênh tự sửa file đó), rồi `--file <.txt>`. Mốc `[m:ss.s]` đầu dòng được giữ: `kich_ban.py doc` tự bỏ mốc, bỏ
  phần đầu trước dòng có mốc đầu tiên và từ dòng `--- … ---` trở đi (phần hỏi chủ kênh). `{ … }` sau câu = gợi ý hình
  (trường `y`), không tính vào lời. Phần chú thích đầu file phải nhắc `<< … >>` = NEWS. Phải nạp TRƯỚC chặng C; GĐ1 cũ (nếu đã chạy không kịch bản) bị thay.

## THẺ (`<( … )>`, chủ kênh 26/11)
- **Dùng khi:** cả video quay mặt, chỉ vài đoạn (vd kêu gọi like / subscribe / chia sẻ) cần thêm hình 2D mà KHÔNG được thu mặt vào ô.
- **Dựng:** `the_phu.py` (do `dieu_phoi.py sau_cong1` chạy) — dò mặt trên chính bản cắt → đặt thẻ sát lề phải, đỉnh thẻ quanh
  đỉnh đầu, không chạm vùng mặt + tóc → Remotion dựng thẻ trên nền trong suốt (`remotion/khuon/src/the/`) → phủ lên bản cắt 4K
  đã khóa → phủ sub. Ngoài vùng thẻ điểm ảnh giữ nguyên (script đo), tiếng chép nguyên.
- **Ô biểu tượng** hiện đúng lúc nói chữ khóa: like · subscribe / đăng ký · chia sẻ / share · chuông / thông báo · bình luận
  (lấy lần nói CUỐI của mỗi loại trong đoạn). **Tiêu đề:** gợi ý `{ … }` sau câu; không có → "Ủng hộ mình nhé"; đoạn không có chữ
  khóa thì BẮT BUỘC có `{ … }`.
- **Luồng:** kịch bản chỉ có FACE + THẺ → không GĐ1 / chặng C / cổng 2 (như `--toan-bo FACE`); final xong gửi chủ kênh
  `_work\the_luoi.jpg`. Trộn THẺ với `//`, `[[ ]]`, `(( ))`, `<< >>` trong cùng video: **chưa hỗ trợ** → `kich_ban` từ chối.

## SCREEN (`[[ ]]`)
- **Mục tiêu:** chủ kênh không phải quay demo, nhưng người xem vẫn hiểu thao tác thế nào, ở đâu trên màn hình. Mô phỏng **giống ảnh nhất có thể**.
- **Nền:** giữ là màn hình làm việc với Claude. Được thêm hiệu ứng / thẻ / viền nhấn cho dễ hiểu.
  - Ngoại lệ: 1–2 câu hook đầu video được dựng 2D.
- **Zoom:** vào / ra tùy nội dung đang nói, không phải lúc nào cũng full màn hình (kiểu kênh Nhật Anh AI, video tham khảo youtube `xOt-IeTRTsQ` ~2:12).
- **Dữ liệu:** KHÔNG làm mờ thông tin riêng. Thay bằng **dữ liệu mô phỏng** (`kho_giao_dien/du_lieu_mo_phong.json`), dùng lại giữa các video.
- **Cách dựng:** dựng lại bằng code theo ảnh mẫu, nét ở 4K. KHÔNG phóng to ảnh chụp (~1920 px) làm nền.
- **Video quay màn hình** (chủ kênh 17/11; thay cho nhiều ảnh với thao tác nhiều bước):
  - Chỉ là **MẪU**, không đưa vào thành phẩm (độ phân giải ~1920 px, có dữ liệu thật).
  - `khung_mau.py` lấy mỗi trạng thái màn hình thành 1 khung, kèm lưới và mốc các lần màn hình đổi (= thứ tự bấm).
  - Khi quay: không cần tiếng; thao tác chậm, dừng ~1 s ở mỗi trạng thái; hiện con trỏ; dữ liệu thật hiện lên không sao.
- **Kho giao diện** `remotion/khuon/src/kho_giao_dien/`: dùng lại **không giới hạn**.
  - Đọc `DANH_MUC.md` trước.
  - Màn hình thiếu mới dựng, xong cất kho.
  - Ảnh mẫu lưu ở `E:\YTB\_he_thong\kho_giao_dien\anh_mau\`.

## NEWS (`<< … >>`, chủ kênh 25/11; link sau câu vẫn chạy)
- **Bọc:** `<< … >>` bọc 1 hoặc nhiều câu liền nhau, được qua nhiều dòng / đoạn, mở / đóng giữa câu được.
  - Đặt được trong `// \\`, `[[ ]]`, `(( ))` hoặc đoạn không bọc.
  - Hết `>>` thì phần sau dựng lại theo ký hiệu của đoạn chứa nó.
  - Không lồng `<<` trong `<<`. Không mở / đóng `//`, `[[`, `((` bên trong `<< >>`. Sai → `kich_ban.py doc` báo `!!`.
- **Link:** đặt ngay sau `>>` (cùng dòng hoặc dòng ngay sau) = nguồn đã duyệt cho cả vùng. Link nằm trong vùng (ngay trước
  `>>`) cũng nhận. 1 vùng = 1 bài.
- **Không link:** `kich_ban.json` ghi `news: "?"`. `dieu_phoi kich_ban` / `sau_edit` ghi vùng đó vào `news_can_nguon.json`
  (kèm `cau_moc` từng câu). GĐ1 đổi `beat` theo id → phiên chính chạy `dieu_phoi.py news` → agent `ytbg-news` tìm nguồn.
- **Dựng:** cả vùng = **1 beat NEWS** (`kind: "news"`, `vung: true`), giữ **1 bài suốt vùng bọc**, không giới hạn 6 s.
  - Vùng dài hơn 6 s: câu gạch chân **đổi theo từng câu nói**. Mỗi câu nói 1 câu gạch: `chup_bai.py <url> "q1 || q2 || …"`
    → `gach`; `anchors[0]` = trang hiện, `anchors[1 + i]` = lúc gạch câu i.
  - Mỗi câu gạch vẫn phải **khớp lời nói** của câu đó: cùng chủ thể, sự kiện, con số. Lệch ý = lỗi (TC-18).
  - `doan_kich_ban.json`: vùng = 1 đoạn có `vung`, `cau_moc` (mốc từng câu nói), `can_nguon` khi chưa có link.
- **Cách cũ (link ngay sau câu):** riêng câu đó là NEWS.
  - Câu gạch: câu trên trang khớp nội dung đang nói (số liệu, ý chính).
  - Độ dài: NEWS kết thúc cùng lúc câu nói về bài. Ngắn hơn 4 s được, khi đó gạch chân hiện ngay. Tối đa 6 s; câu dài hơn
    thì hiện ở phần số liệu / ý chính, phần còn lại theo ký hiệu đoạn chứa nó.
  - Link nằm trong đoạn `//` hoặc `[[ ]]`: riêng câu đó là NEWS.
- **Link lỗi** (không mở được, phải đăng nhập, không có câu khớp): KHÔNG thay nguồn khác. Báo phiên chính, đoạn đó để quay mặt.
- **Link không phải trích dẫn** (vd link tải ở mô tả video) mà lời nói không nêu số liệu / trích dẫn: hỏi chủ kênh, không tự hiện.

## Chỉ có voice (không quay mặt)
- Chủ kênh 17/11: chỉ có voice thì **không có khung mặt** ở đoạn `//`, `[[ ]]`, `(( ))`.
- Đoạn không bọc luôn đi kèm video. Nếu vẫn gặp đoạn không bọc trong chế độ chỉ có voice → dựng **2D** và báo chủ kênh.
- Luồng: `voice_nen.py` (SKILL.md §3, loại V).

## Thứ tự ưu tiên
Luật cứng (TC-00 khớp tiếng–khẩu hình, độ nét, chữ không che mặt) **>** ký hiệu của chủ kênh **>** quy tắc mặc định (hook ≤ 12 %, kho ≤ 50 %…) **>** agent tự quyết.

## Trường hợp đặc biệt
| Trường hợp | Cách xử lý |
|---|---|
| Ranh giới phần rơi vào câu bị cắt | Dời sang câu kế tiếp còn giữ. |
| Câu nói thêm ngoài kịch bản | Theo ký hiệu của phần chứa nó. Agent edit vẫn giữ nếu trọn ý. |
| Phần kịch bản không nói / bị cắt hết | Ghi vào báo cáo. |
| Đoạn gióng khớp < 50 % | Agent nghe / đọc lời rồi tự gióng. |
| Ký hiệu lạ, mở mà chưa đóng, lồng nhau (kể cả `<< >>`) | `kich_ban.py doc` báo `!!` → phiên chính hỏi chủ kênh trước khi chạy. |

## Script
| Lệnh | Ai chạy | Làm gì |
|---|---|---|
| `kich_ban.py doc <docx\|txt> <thư mục kết quả>` | phiên chính | Đọc kịch bản → `_work\kich_ban.json/.txt`. |
| `kich_ban.py kiem <W>` | agent edit (qua `kiem_tieng.py`) | Ý lặp 2 lần / ý chưa có trong bản cắt. Kịch bản chỉ dùng để chọn lần nói + bắt lặp, mất ý. |
| `kich_ban.py gioi <W>` | `anim.py prep` tự gọi | Gióng kịch bản vào `words_final` → `doan_kich_ban.json`. |
| `kich_ban.py soat <W>` | agent minh họa + `cong2.py` (TC-21) | Kiểm `beats.json` đúng ký hiệu. |
