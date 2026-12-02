---
name: ytb-16x9-gon
description: BẢN GỌN của ytb-16x9 — edit video YouTube NGANG 16:9 của kênh, chủ kênh tự duyệt bản cắt (không có cổng soát bản cắt). ytbg-edit (cắt ghép theo luật giai đoạn A của vtool-01 — không sub in / hook / hiệu ứng; 1 lệnh chang_b.py ra bản xem thử, chuẩn âm, words_final + .srt, ô mặt, voice) → ytbg-minh-hoa GĐ1 sớm → CHỦ KÊNH DUYỆT bản cắt + STORYBOARD (góp ý → agent sửa) → render 4K + khóa gói → ytbg-minh-hoa (minh họa 2D/3D + NEWS + màn hình Claude bằng Remotion, theo kịch bản ký hiệu // \ · [[ ]] · (( )) · << >> · <( )>) → chặng C → CỔNG 2 (ytbg-soat). Điều phối bằng scripts/dieu_phoi.py; làm việc theo THƯ MỤC TUẦN E:\YTB\<năm>-W<tuần> <tên video>\ (1_kich_ban · 2_nguyen_lieu theo cảnh #NN · 3_ban_cat · 4_thanh_pham). Dùng khi người dùng gọi /ytb-16x9-gon hoặc nói "edit bản gọn", "ytb gọn". KHÔNG dùng cho video dọc, Reels, Shorts.
---

# ytb-16x9-gon — edit video YouTube ngang (bản gọn, chủ kênh tự duyệt bản cắt)

Bản sao của `ytb-16x9` với 2 thay đổi (chủ kênh chốt 29/11):
1. **Agent edit = vtool-01 giai đoạn A** (`agents/ytbg-edit.md`, script cắt chép nguyên ở `edit/scripts/`) — bỏ mọi phần sub
   in, tiêu đề hook, chữ nhấn, hiệu ứng, SFX. Phần máy sau cắt (xem thử 1080p, −14 LUFS, words_final/.srt, ô mặt, voice) =
   1 lệnh `scripts/chang_b.py` như cũ, để gói bàn giao cho minh họa giữ đúng dạng.
2. **Không có cổng soát bản cắt**: chủ kênh xem bản xem thử rồi "duyệt" hoặc góp ý; góp ý → agent edit sửa đúng chỗ.
   Bản cắt CapCut của chủ kênh (`3_ban_cat\#NN cut.mp4`) cũng được nhận làm chuẩn (mục BẢN CẮT CAPCUT).
   Agent minh họa giữ nguyên mọi luật ký hiệu kịch bản. **02/12:** cảnh có minh họa → minh họa GĐ1 chạy NGAY sau khi cắt xong
   (chưa render 4K), chủ kênh duyệt bản cắt + STORYBOARD (ảnh nháp từng cảnh) trong 1 lần; 4K + chặng C chỉ sau "duyệt".
   Chữ trên hình qua `chu()` → chủ kênh sửa không tốn agent (`chu.json`).

Phiên chính (bạn) là NGƯỜI ĐIỀU PHỐI: chạy `dieu_phoi.py` ở mỗi ranh giới, gọi agent với ĐÚNG lời giao nó in ra, rồi chờ.
Agent: `ytbg-edit`, `ytbg-minh-hoa`, `ytbg-news`, `ytbg-sua-canh`, `ytbg-soat` (chỉ cổng 2). File `agents/*.md` đã là system
prompt — KHÔNG bảo agent đọc lại. `S` = `<skill>/scripts`. Luôn `export PYTHONIOENCODING=utf-8`.
Tiêu chí cổng 2: bảng TIÊU CHÍ trong `kinh-nghiem/nhat-ky.md` (dòng Cổng 2).
**BÀI HỌC** (`bai-hoc.md`, 01/12): lỗi đã gặp + cách làm đúng — agent edit đọc trước khi cắt; sau MỖI góp ý của chủ kênh /
lỗi tự phát hiện, phiên chính thêm 1 dòng vào đúng mục (Grep trước, trùng thì thêm tên video). Phiên chính sau `sau_edit`:
xem 1 khung ở MỖI đoạn `doan_kich_ban.json` (FACE = mặt toàn khung) và mọi dòng `?  khẩu hình` của `bat_dau` trước khi gửi.

> **Tiếng và khẩu hình khớp 100%** — mọi đoạn, mọi mối nối, cả mặt trong ô minh họa.
> **Phần chủ kênh đã duyệt là CHUẨN, bị khóa** (`khoa.json`); agent minh họa làm khớp chuẩn đó, cổng 2 chỉ soát minh họa.
> **Độ nét là cấm kị**: không nén lại / hạ độ phân giải nguồn. Bản xem thử 1080p không vào thành phẩm; 4K render 1 lần sau duyệt.
> **Kịch bản ký hiệu (.docx) THẮNG mặc định:** không bọc = FACE · `// \` = 2D · `[[ ]]` = SCREEN · `(( ))` = 3D · `<< >>` =
> NEWS (link ngay sau `>>`; không link → ytbg-news tìm) · `<( )>` = THẺ. Bảng đủ: `references/ky-hieu-kich-ban.md`. Sub theo voice.
> **File tạm chỉ ở ổ E:** (`E:\YTB\_he_thong\tam\<cảnh>`, riêng từng cảnh). Không `rm -rf` (dùng `don_tam.py`), không `taskkill /IM`.

## THƯ MỤC TUẦN (chủ kênh chốt 30/11) — mỗi tuần 1 video, nhiều cảnh, KHÔNG ghép các cảnh
```
E:\YTB\<năm>-W<tuần> <tên video>\        (máy tạo từ kịch bản — xem "Chủ kênh gửi kịch bản" dưới)
  1_kich_ban\     kich_ban.docx — 1 file; mỗi cảnh mở bằng 1 dòng riêng #01, #02… (hoặc "#02 Tên cảnh")
  2_nguyen_lieu\  "02 Skill la gi\" … — mỗi cảnh 1 thư mục, tên BẮT ĐẦU bằng số cảnh:
                    video quay chính = file video KHÔNG tiền tố (giữ tên iPhone) · S<k>[-<bước>]_… = mẫu khối [[ ]] thứ k
                    của cảnh · D<k>_… = ảnh gợi ý khối // \ thứ k · cảnh chỉ 1 khối [[ ]] thì không cần tiền tố S
  3_ban_cat\      <NN>_xem_thu.mp4 (máy đặt, liên kết cứng) · <NN>_capcut.mp4 (chủ kênh tự cắt — chưa nhận tự động)
  4_thanh_pham\   <tên cảnh>.mp4 · _voice.wav · .srt (máy đặt sau ket_thuc, liên kết cứng)
  _may\<NN>\      = <O> của cảnh (bên trong _work\). Chủ kênh chốt xong → hỏi rồi `dieu_phoi.py don_canh "<O>"` (xóa file ≥ 5 MB)
E:\YTB\_he_thong\  tam\ · dem\ (đệm nhận giọng, hạn mức) · kho_giao_dien\anh_mau\
```
**LOẠI NGUỒN ≠ CÁCH EDIT (chủ kênh chốt 30/11).** Loại nguồn máy tự nhận từng cảnh (`tuan.nhan_nguon`; `--loai` chỉ để ghi
đè): A quay camera (thẻ Apple hoặc mặt ≥ 10 % khung) · B quay màn hình có webcam · C quay màn hình không webcam · V chỉ voice;
+ 1 file tiếng trong thư mục cảnh = voice thu riêng song song. Loại nguồn CHỈ quyết kỹ thuật (đồng bộ voice: quay camera →
`dong_bo.py` ghép sẵn, độ khớp thấp → hỏi; quay màn hình → luồng B/C của agent). CÁCH EDIT do ký hiệu kịch bản quyết cho mọi
nguồn; cảnh không ký hiệu = GIỮ HÌNH GỐC, không minh họa (thay luật cũ "loại A tự minh họa, hook ≤ 12 %"). KHÔNG lật gương
(chủ kênh tự lật). Mối nối mọi nguồn: nghỉ theo nghĩa câu 0,48 / 0,28 / 0,14 s + tiếng phòng (`cut_edit.py`).
CHƯA làm: minh họa trên nguồn quay màn hình (ô mặt lấy từ khung webcam đúng cỡ gốc) — cảnh B/C có ký hiệu → làm hình gốc + báo.

**Chủ kênh gửi kịch bản (file .docx đính kèm / đường dẫn) → máy TẠO THƯ MỤC, chủ kênh không tự tạo** (30/11):
`python $S/tuan.py tu_kich_ban "<kịch bản.docx>" [--ten "<tên video>"]` (không --ten → lấy tên file, bỏ chữ "kịch bản") → tạo
thư mục tuần + `2_nguyen_lieu\NN <tên cảnh>\` theo từng dòng `#NN`, CHUYỂN kịch bản vào `1_kich_ban\` (bản cũ → `_cu\`) → gửi
chủ kênh NGUYÊN danh sách nó in (mỗi cảnh cần bỏ gì: video quay, S1…/S2… cho từng `[[ ]]`, D1… tùy chọn). Kịch bản sửa → chạy
lại: cảnh đã có giữ nguyên, chỉ thêm cảnh mới. `!!` chưa có dòng `#NN` → nhắc chủ kênh thêm.
`bat_dau --tuan … --canh NN` tự đối chiếu kịch bản ↔ thư mục cảnh: thiếu thư mục / video quay / mẫu S<k> → `!!` → HỎI chủ kênh
1 lần (không chạy nửa chừng). Dữ liệu cũ ở `E:\Claude YTB\` để nguyên; `--video <file>` vẫn chạy kiểu cũ.

## 0. Phiên chạy
- Mỗi ranh giới đúng 1 lệnh `dieu_phoi.py` → gọi agent → lệnh kế. Trả lời chủ kênh ≤ 3 dòng. Không sửa skill trong phiên
  chạy: góp ý lộ lỗi skill → `python $S/dieu_phoi.py hoc "<O>" --noi-dung "…"` rồi chạy tiếp.
- `python $S/dieu_phoi.py han_muc` trả % hạn mức; ở `bat_dau` thêm `--that <% 5 giờ> <% tuần>` (số thật của app).

## LUỒNG
0. **Chuẩn bị**: `python $S/cai_agent.py --check` → "KHÁC" thì `python $S/cai_agent.py`. Danh sách agent của phiên chưa có
   `ytbg-edit` / `ytbg-minh-hoa` / `ytbg-soat` / `ytbg-news` / `ytbg-sua-canh` → DỪNG, nhờ chủ kênh mở phiên mới (KHÔNG thay
   bằng agent đa năng).
1. **Nhận việc**: hỏi gộp 1 lần những gì chưa biết (§2). Rồi (chạy nền — nhận giọng nguồn ~1'):
   `python $S/dieu_phoi.py bat_dau --tuan "<thư mục tuần>" --canh NN --loai A|B|C|V [--voice …] [--ten-rieng "…"] [--yeu-cau "…"] [--cho-kich-ban] [--khong-minh-hoa] [--phong-cach a,b,c]`
   → quét cảnh (video quay, mẫu S/D, phần kịch bản #NN) + tạm cảnh + nhận giọng large-v3 → in LỜI GIAO
   edit. Mỗi cảnh = 1 luồng riêng (<O> = `<tuần>\_may\NN`); nhiều cảnh → mỗi cảnh 1 phiên riêng (mục CẢ TUẦN), cùng phiên thì
   lần lượt. Tùy chọn `--phong-cach <tên>` (mục PHONG CÁCH).
2. **Agent edit**: `Agent(subagent_type: "ytbg-edit", prompt: <lời giao>)`. Chờ `TRẠNG THÁI: CHỜ CHỦ KÊNH DUYỆT` (`CẦN HỎI` →
   hỏi chủ kênh, trả lời bằng SendMessage). Thư mục cảnh cố định (không đổi tên).
3. `python $S/dieu_phoi.py sau_edit "<O>"` → kiểm đủ file gói →
   - **Cảnh CÓ minh họa (02/12 — STORYBOARD duyệt CÙNG bản cắt):** lần đầu in lời giao **minh họa GĐ1 SỚM** (gói chưa khóa) →
     `ytbg-minh-hoa` MỚI → `CHỜ KHÓA GÓI` (+ `news` nếu cần) → CHẠY NỀN `python $S/dieu_phoi.py storyboard "<O>"` (dời mốc nếu
     bản cắt đổi → verify → nháp 1080p 1 tiến trình → trang `3_ban_cat\NN_storyboard.html`: video bản cắt + mỗi đoạn 3 ảnh nháp,
     lời, ý tưởng, ô CHỮ TRÊN HÌNH sửa được, ô góp ý) → in khối GỬI CHỦ KÊNH (bản cắt + storyboard). Lỗi verify / nháp → lời
     giao sửa cho agent minh họa → lại `storyboard`.
     Chủ kênh dán khối góp ý từ trang ([CẮT] [STORYBOARD] [CHỮ]) → GHI NGUYÊN VĂN vào `<O>\_work\gop_y_trang.txt` (Write) →
     `python $S/dieu_phoi.py gop_y_chung "<O>" --file "<O>\_work\gop_y_trang.txt"` → CHỮ ghi `chu.json` ngay (không agent) ·
     CẮT → agent edit · STORYBOARD → agent minh họa GĐ1 (SendMessage; không còn → MỚI) — gọi 2 agent SONG SONG; edit trả →
     `sau_edit`; minh họa trả `CHỜ KHÓA GÓI`; cả hai xong → `storyboard` (tự từ chối khi còn agent chưa xong). Góp ý viết tay:
     `gop_y` (cắt) / `gop_y_sb --noi-dung "b05: …"` (hình) / `sua_chu --noi-dung "b03.khoa = chữ"` (chữ).
     "duyệt" → `duyet` (4K + khóa) → thẳng CHẶNG C (GĐ1 đã xong).
   - **Cảnh KHÔNG minh họa:** in khối **GỬI CHỦ KÊNH** (bản xem thử ở `3_ban_cat\NN_xem_thu.mp4` + .srt) → gửi NGUYÊN khối
   cho chủ kênh, CHỜ trả lời:
   - **góp ý** → `python $S/dieu_phoi.py gop_y "<O>" --noi-dung "<nguyên văn>"` → SendMessage lời giao đó cho ĐÚNG agent edit của
     video (không còn → `ytbg-edit` MỚI) → trả CHỜ CHỦ KÊNH DUYỆT → lại bước 3.
   - **"duyệt"** → CHẠY NỀN `python $S/dieu_phoi.py duyet "<O>"`: render 4K 1 lần (`chot4k.py`) + `khoa.py tao` →
     không minh họa: final + `khoa final` → bước 6 · `--cho-kich-ban`: chờ `kich_ban` (dưới) · còn lại: in LỜI GIAO **minh họa GĐ1**.
     Loại B/C: duyệt → bước 6.
4. **Minh họa GĐ1**: `ytbg-minh-hoa` MỚI → trả `CHỜ KHÓA GÓI` (kèm `NEWS cần nguồn: n` → `python $S/dieu_phoi.py news "<O>"` →
   `ytbg-news` MỚI, chờ xong).
   **CHẶNG C** — CHẠY NỀN `python $S/dieu_phoi.py chang_c "<O>"` → nháp 1080p → lời giao `ytbg-sua-canh` MỚI (XEM NHÁP) →
   `NHÁP OK` → CHẠY NỀN `python $S/dieu_phoi.py chang_c "<O>" --4k` (4K → kiem_trong → ghép → phủ sub → khoa final). `!!` cảnh
   TRỐNG → SendMessage `ytbg-sua-canh` (SỬA 4K) → `chang_c "<O>" --4k --canh b06`. Lỗi ghép / khoa final → DỪNG, báo chủ kênh.
5. `python $S/dieu_phoi.py sau_mh2 "<O>"` → `ytbg-soat` MỚI, cổng 2 (tối đa 2 lần).
6. `python $S/dieu_phoi.py ket_thuc "<O>"`: cổng 2 lỗi lần 1 → lời sửa (`ytbg-sua-canh` → `chang_c --4k --canh …`) → bước 5.
   Xong → thành phẩm vào `4_thanh_pham\`, dọn tạm cảnh, `_work\bao_cao_chi_phi.md`. LỆNH CUỐI: `python $S/dieu_phoi.py chi_phi "<O>"`.
   Chủ kênh chốt video (đã xem thành phẩm) → HỎI rồi mới `python $S/dieu_phoi.py don_canh "<O>"`.
7. **Giao + báo cáo** chủ kênh (≤ 3 dòng + đường dẫn): video + voice + .srt, cổng 2 mấy lần, chỗ giữ có chủ đích, dòng TỔNG chi phí.

**Video KHÔNG kịch bản, chủ kênh chỉ định ký hiệu sau khi duyệt** (`--cho-kich-ban`): duyệt → khóa gói → `dieu_phoi.py
kich_ban "<O>" --toan-bo 2D` (hoặc `--file <.docx|.txt>`) → in lời giao GĐ1 → bước 4. `--toan-bo FACE` / chỉ THẺ → final không minh họa.
**Gói ĐÃ KHÓA mà chủ kênh muốn sửa cắt / thêm minh họa**: `dieu_phoi.py mo_goi "<O>" --ly-do "…" [--minh-hoa] [--giu-cat]`
→ `gop_y` → agent edit → `sau_edit` → duyệt → … (chỉ thêm minh họa, giữ bản cắt: `--minh-hoa --giu-cat` → `sau_edit` → duyệt → `kich_ban`).
**Ô mặt riêng** (trước duyệt): `dieu_phoi.py o_mat "<O>" --goc duoi_phai --ti-le 0.85` → `sau_edit` gửi lại chủ kênh.
Mọi `dieu_phoi.py` từ chối (mã 2) → đọc dòng `!! TỪ CHỐI`, làm đúng mốc. Gửi lời giao NGUYÊN VĂN.
**Chữ trên hình sau khi đã có final** (chủ kênh muốn đổi 1 nhãn): `sua_chu "<O>" --noi-dung "b03.tieu_de = …"` → lệnh in
`chang_c "<O>" --4k --canh b03` (render lại đúng cảnh + ghép + cập nhật `4_thanh_pham`) — không agent, không cổng 2 lại.

## BẢN CẮT CAPCUT của chủ kênh (02/12)
Chủ kênh tự cắt trên CapCut (từ bản xem thử 1080p, có thể ghép khúc của cảnh khác) và lưu `3_ban_cat\#NN cut.mp4` (hoặc `#NN.mp4`,
`NN_capcut.mp4`) → bản đó là CHUẨN, máy dựng lại 4K TỪ NGUỒN theo đúng các khúc (không dùng hình CapCut — dính ô mặt / nén lại):
1. `python $S/nhan_capcut.py "<thư mục tuần>" NN --thu` → xem bảng khúc ↔ nguồn (khớp tiếng); ổn → chạy lại không `--thu`
   (khúc cụt chữ cuối: `--noi <mốc>:<giây>`; hình lệch tiếng một quãng: `--lech a-b:<giây>`).
2. `python $S/chang_b.py "<O>\_work" --tu enhance` (chuẩn âm, sub, ô mặt, xem thử, voice trên bản 4K đó).
3. `python $S/dieu_phoi.py sau_edit "<O>"` → như thường (cảnh có minh họa: GĐ1 sớm → storyboard → GỬI CHỦ KÊNH). `duyet` thấy
   `capcut.json` → KHÔNG chot4k (đã là 4K), khóa gói luôn.
Cảnh chưa từng `bat_dau` → chạy `bat_dau --tuan … --canh NN` trước (cần `dieu_phoi.json` + nhận giọng nguồn), KHÔNG gọi agent edit.

## CẢ TUẦN — mỗi cảnh 1 phiên riêng (02/12)
Trạng thái mỗi cảnh nằm trong FILE (`_may\NN\_work\dieu_phoi.json`, `log_phien.jsonl`) → phiên nào cũng làm tiếp được.
- `python $S/dieu_phoi.py trang_thai --tuan "<thư mục tuần>"` = bảng mọi cảnh: mốc · ai giữ việc · việc kế tiếp. Mở phiên MỚI
  (sau `/clear`, phiên riêng 1 cảnh, thread của Project) → chạy lệnh này TRƯỚC, rồi làm đúng việc kế tiếp; `trang_thai "<O>"` cho 1 cảnh.
- Chủ kênh nói "làm cả tuần": phiên điều phối tuần chạy `tuan.py tu_kich_ban` (nếu chưa) → mỗi cảnh đủ nguyên liệu 1 PHIÊN
  RIÊNG, brief: `/ytb-16x9-gon làm cảnh NN của tuần "<thư mục tuần>"` (công cụ mở phiên của app nếu có — đang chạy trong Project
  thì để Project tạo thread; không có công cụ → in sẵn các dòng đó cho chủ kênh tự mở). Chạy đêm: xin giữ máy không ngủ.
- Bước NẶNG (nhận giọng, chặng B, chot4k, storyboard, chặng C) tự xếp HÀNG ĐỢI chung máy (`hang_doi.py`, khóa
  `E:\YTB\_he_thong\khoa_nang.json`) → nhiều phiên song song không tranh GPU / RAM; bước nhẹ (agent đọc, viết cảnh) vẫn song song.
  Kẹt: `python $S/hang_doi.py xem` (khóa của tiến trình đã chết tự gỡ).

## PHONG CÁCH minh họa (02/12)
Thư viện `remotion/phong_cach/<tên>/` (phong_cach.json = 8 màu theo vai trò + font; README.md = chuyển động, nên / không nên):
**MẶC ĐỊNH = BỘ 3 phong cách XEN KẼ theo cụm ý** (chủ kênh chốt 02/12, lấy từ 3 video tham khảo motionvideo.xyz):
`so-tay-ho-phach` (dạy — đầu bộ, cũng là nền của SCREEN / NEWS) · `mau-khoi-nhip` (nhấn, nền khối màu theo `nen_mau`) · `dem-cam`
(trình diễn). Agent minh họa ghi `phong_cach` từng beat; verify `!! PC` giữ xen kẽ thật. 1 phong cách cố định cho cả video:
`bat_dau … --phong-cach claude-toi` (hoặc `toi-trung-tinh`); bộ khác: `--phong-cach a,b,c`. Xem / so sánh (có ảnh mẫu):
`python $S/phong_cach.py ds | bang`. Phong cách MỚI từ video tham khảo (phiên BẢO TRÌ): `phong_cach.py trich <video> --ten <tên>`
(hoặc chụp khung trong trình duyệt) → đọc như designer → `tao <tên> --tu <gần nhất>` → sửa json + README → `kiem <tên>` →
`node remotion/khuon/scripts/phong_cach_mau.mjs` (ảnh mẫu bằng đúng code cảnh). Chỉ lấy phong cách, không chép logo / nhân vật.

## 1. Mặc định cố định — KHÔNG hỏi lại
- Chỉ 16:9. Không zoom. Giữ 100% màu gốc (colorkeep). Âm −14 LUFS (chuẩn 1 LẦN trong chang_b). Không khử ồn.
- Sub (chủ kênh chốt 29/11): mặc định KHÔNG in vào hình — giao file phụ đề `<tên>_sub.srt` (từ `words_final.json`, `subs.py
  srt`; chủ kênh tải lên YouTube). Vẫn soát chính tả / tên riêng (TC-14) như cũ; TC-13 (sub đè / che) không áp dụng. Muốn in
  sub như trước → `bat_dau … --sub-in`: CHỈ karaoke bình thường (2–3 chữ, chữ đang nói đổi vàng), `sm_overlay` KHÔNG tạo
  tiêu đề/hook, chữ nhấn, minh họa, SFX (`sm_overlay check` báo "Chưa có tiêu đề" → bỏ qua, cố ý).
- Loại A (chỉ quay mặt): CÓ minh họa 2D/3D + NEWS (Remotion, `remotion/README.md`). Mặt toàn khung CHỈ ở HOOK đầu video,
  ≤ 12% thời lượng; còn lại toàn minh họa, mặt ở ô nhỏ GÓC DƯỚI PHẢI 250×256 (26/11; `slot.json`; chủ kênh muốn ô khác cho 1 video →
  `dieu_phoi.py o_mat <O> --goc duoi_phai --ti-le 0.85 --bo-goc 28` TRƯỚC duyệt). CÓ KỊCH BẢN KÝ HIỆU → kịch bản quyết
  đoạn nào mặt toàn khung / 2D / SCREEN / 3D / NEWS (luật hook ≤ 12% bỏ). Loại B/C: không minh họa, chủ kênh duyệt luôn file giao.
- KHÔNG lật gương (chủ kênh tự lật trước khi gửi — cut.json `"mirror": false` luôn). Độ phân giải: loại A (iPhone, sẵn 4K) giữ
  nguyên gốc; loại B/C (quay màn hình) nâng lên 4K bằng `up4k.py` ngay sau bước dựng, trước khi làm sub.
- Kết quả: theo mục THƯ MỤC TUẦN — `4_thanh_pham\<tên cảnh>.mp4` + `_voice.wav` (tiếng đã cắt, chưa chuẩn âm, khớp timeline)
  + `.srt`; file làm việc ở `_may\<NN>\`. File tạm: `E:\YTB\_he_thong\tam\` (KHÔNG ghi vào ổ C:).
- Voice cải thiện: chủ kênh thả `<tên>_voice-enhanced-v2.wav` vào `D:\Cloud Storage YTB\GG Drive\` → §4.

## 2. Hỏi khi nhận việc (gộp một câu hỏi, chỉ những gì chưa biết)
- KHÔNG hỏi tên cảnh quay: agent edit tự chốt sau khi nghe (tiếng Việt, đọc là hiểu, ≤ 10 từ) rồi `thu_muc.py doi`.
- Voice thu riêng? Có → loại B/C. Tên riêng nghe không rõ.
- Loại nguồn tự xác định bằng 1 khung hình. Không chắc mới hỏi.

## 3. Loại nguồn
- **A — nói trước camera, tiếng trong máy**: `references/quy-trinh.md` §4.
- **B — quay màn hình + webcam + voice riêng**: `references/ghep-lien-mach.md` + `references/quy-trinh.md` §5.
- **C — quay màn hình không webcam + voice riêng**: `references/quy-trinh.md` §5.
- **V — CHỈ CÓ VOICE, không quay mặt**: `dieu_phoi.py bat_dau --loai V --video "<voice>"` tự chạy `voice_nen.py` →
  `_work\nguon_voice.mkv` (nền đen 4K + tiếng gốc FLAC) + `chi_voice.txt` → luồng loại A với `nguon_voice.mkv` làm video gốc:
  `"mirror": false`, `analyze --no-face`; `o_mat.py` không dò mặt, `slot.json` `an: true` → KHÔNG ô mặt, minh họa toàn khung;
  không kiểm khẩu hình / ô mặt; kịch bản: đoạn không bọc → dựng 2D (báo chủ kênh).

## 4. Voice cải thiện (phiên chính tự làm, không cần agent)
```
python $S/voice.py mux "<thư mục kết quả>/<tên>_16x9_final.mp4" "D:/Cloud Storage YTB/GG Drive/<tên>_voice-enhanced-v2.wav"
```
`mux` tự đo lệch, kiểm số khung rồi thay thẳng bản giao (KHÔNG giữ backup video cũ — chủ kênh 25/11). Báo lệch → DỪNG, hỏi chủ kênh. Sửa cắt sau đó → phải xuất lại voice.

## 5. Vòng TỰ HỌC (ở phiên BẢO TRÌ / THIẾT KẾ) — sau mỗi góp ý của chủ kênh và sau mỗi luồng soát
Phiên chạy chỉ ghi góp ý của chủ kênh (nguyên văn + mốc) vào `_work\gop_y.md` và việc phải sửa skill bằng `dieu_phoi.py hoc`
(→ `kinh-nghiem/viec_hoc.md`); phiên bảo trì đọc `viec_hoc.md` và làm các bước dưới cho từng mục.
1. Theo "Quy tắc ghi — KHÔNG trùng lặp" ở đầu `kinh-nghiem/nhat-ky.md`. Grep trước khi ghi. Lỗi khớp TC đã có → tăng
   "Bị bắt" + tên video, không thêm dòng.
2. Cách phòng ngừa mạnh nhất: **script tự bắt** > **sửa cột "Cách kiểm"** > **dòng luật mới**. Lỗi chính tả →
   `references/sua-chinh-ta.json`. Mục ĐỀ XUẤT của agent (`tu_kiem_*.md`) → đưa vào script của skill (agent không tự viết script).
3. Công cụ / từ điển: sửa ngay. Tiêu chí mới, luật mới → `kinh-nghiem/luat-cho-duyet.md`, chủ kênh duyệt rồi mới chép.
4. Mỗi dòng luật phải qua câu hỏi: "Bỏ dòng này thì Claude có làm sai không?" Không → không thêm. Lý do / lịch sử → `kinh-nghiem/ly-do-thiet-ke.md`, không vào SKILL.md.
5. Sửa `agents/*.md` → `python $S/cai_agent.py`. Cuối cùng `git commit -m "học: <video> — <TC>"` trong thư mục skill.
6. Sửa script cổng / `kiem_trong.py` / `verify.ts` / `khoa.py` / `pauses.py` / `cut_qa` / `seg_qa` / `dieu_phoi.py` → BẮT BUỘC
   chạy `python $S/bai_thu.py` — "BẮT ĐỦ" mới dùng. Lỗi mới chủ kênh bắt mà script không bắt → thêm vào bài thử rồi sửa script.
7. KHO KHỐI HÌNH: sau cổng 2 đạt, chọn khối NHỎ tự tạo mới dùng lại được (người que, đồ vật, giao diện — KHÔNG cả cảnh) trong
   `_work\anim\src\scenes` → chép vào `remotion/khuon/src/kho/khoi.tsx` (bỏ phụ thuộc riêng của video, ghi nguồn video) → thêm
   1 mẫu vào `src/kho/mau.tsx` → `node remotion/khuon/scripts/kho_mau.mjs` (ảnh `E:\YTB\_he_thong\kho_khoi\` + viết lại
   `src/kho/DANH_MUC.md` — agent minh họa đọc danh mục này thay mã nguồn).
8. KHO GIAO DIỆN (cảnh SCREEN — dùng lại KHÔNG GIỚI HẠN): sau cổng 2 đạt, chép màn hình mới trong
   `_work\anim\src\kho_giao_dien\` (file .tsx + dòng DANH_MUC.md + mục mới của du_lieu_mo_phong.json) về
   `remotion/khuon/src/kho_giao_dien/`; ảnh mẫu chép sang `E:\YTB\_he_thong\kho_giao_dien\anh_mau\` (không để ảnh trong skill ở ổ C:);
   `git commit -m "kho giao diện: <màn hình> — <video>"`.

## 6. Log thời gian + chi phí
- `dieu_phoi.py` tự ghi `_work\log_phien.jsonl` ở mỗi mốc: giờ, kết quả, `han_muc` (% khung 5 giờ · % tuần · quy đổi khoảng
  vừa qua — cộng MỌI phiên trên máy, `scripts/han_muc.py`). KHÔNG dùng "token" trong thông báo hoàn tất của agent làm chi phí
  (đó chỉ là ngữ cảnh lượt cuối).
- Agent: `_work\log_buoc.jsonl` — ghi bằng `scripts/log_buoc.py bat_dau|xong` (giờ thật, có múi; agent không tự tính giây) — mỗi bước con `{"agent", "buoc", "bat_dau", "ket_thuc", "giay", "so_lan_goi_tool", "ghi_chu"}`;
  ghi_chu nêu bước đọc file lớn / nhiều lượt suy nghĩ / chạy lại vì sao. Agent minh họa ghi thêm `"canh_loi_nhap": n` và
  `"canh_loi_4k": n`.
- Cuối luồng (`ket_thuc`): `_work\bao_cao_chi_phi.md` = bảng `Ai | Lượt | Quy đổi | % khung 5 giờ | % tuần | Ngữ cảnh lượt đầu |
  Lượt làm lại | Đọc mã nguồn` (`python $S/han_muc.py --bang "<giờ bắt đầu>"` cho khoảng bất kỳ — dùng cho báo cáo A/B).
  Bảng tính từ LƯỢT ĐẦU của phiên chạy (`han_muc.dau_phien`, ghi ở `bat_dau`), không phải từ lúc gọi `bat_dau`; `chi_phi`
  tính lại tới lệnh cuối. Trích số đo nào cũng ghi kèm mã băm bản cắt hoặc giờ ghi file (`_work\` bị ghi đè mỗi vòng).
