# Lý do + lịch sử các luật của skill ytb-16x9

Tách khỏi SKILL.md (17/11): SKILL.md chỉ giữ phần điều phối ngắn; ở đây ghi VÌ SAO có từng luật. Bản SKILL.md đầy đủ trước
khi tách: git `f6772c5`. Tiêu chí chất lượng: `nhat-ky.md` (nguồn duy nhất). Kế hoạch tối ưu 17/11:
`E:\Claude YTB\16.11 - 22.11\KE_HOACH_CHOT_TOI_UU_17_11.md` (+ các file PHAN_HOI_* cùng thư mục).

## Luồng 3 agent + 2 cổng
- **15/11 — nguyên tắc cổng**: phần nào qua cổng là xong. Kết quả agent edit sau cổng 1 là CHUẨN, bị khóa (`khoa.py`); agent
  minh họa làm khớp chuẩn đó; cổng 2 chỉ soát việc minh họa. Lý do: trước đó minh họa / soát sửa lại phần cắt → vòng lặp.
- **15/11 — log thời gian + token từng bước** (chủ kênh yêu cầu).
- **16/11 — cổng 1 ‖ minh họa GĐ1 song song**: minh họa đọc luật + code cảnh trong lúc cổng 1 soát (không render, không
  nhận giọng) → rút thời gian chờ.
- **16/11 — `cong1.py` / `cong2.py` đo hết + in 1 báo cáo gọn**; bộ BÀI THỬ LỖI (`bai_thu.py`, video v1 có lỗi biết trước).
- **16/11 — in gọn** các script QA: chỉ dòng tổng kết + !! / ? → đỡ token ngữ cảnh.
- **15–17/11 — soát trước, render sau**: v3 render 4K bản cắt 3 lần vì render trước cổng 1 → vòng sửa + cổng 1 làm trên bản
  xem thử 1080p (cùng cut.json → cùng khung, cùng tiếng); `chot4k.py` render 4K ĐÚNG 1 lần sau cổng 1.
- **17/11 — bộ đo chung edit ↔ cổng 1** (`kiem_tieng.py`): v3 lọt "ở ‖ ở", "nó ‖ nó" vì bộ dò lặp qua mối chỉ có ở cổng 1.
- **17/11 — kịch bản có ký hiệu** (FACE / 2D / SCREEN / 3D / NEWS); có kịch bản thì luật hook ≤ 12 % bỏ.
- **17/11 — ô mặt góc dưới trái** (trước: cột phải x 1640–1920).
- **17/11 — chế độ chỉ có voice** (loại V, `voice_nen.py`).

## Tối ưu chi phí (17/11, sau 4 vòng review độc lập)
Số đo lần IMG_0166 (video 57 s): ~47 % khung 5 giờ, ~5 % tuần. Phiên chính ~46 % (chạy trong phiên thiết kế 500k+),
edit ~23 %, minh họa ~20 %, cổng 1 ~7 %, cổng 2 ~4 %.
- **Agent loại riêng** (`subagent_type: ytb-*`, `tools:` giới hạn): khung `general-purpose` = 54k ngữ cảnh mỗi lượt đầu, loại
  riêng ~10k. `maxTurns` rộng tay (edit/minh họa 60, soát 30) làm hàng rào: agent edit v3 chạy 130 lượt.
- **Phiên CHẠY mới mỗi video**: phiên chính dùng đệm 1 giờ — nghỉ > 1 giờ thì tin đầu ghi lại TOÀN BỘ ngữ cảnh (504k → ~7 %;
  mở lại phiên cũ 665k → ~11 % cho MỘT tin). Phiên chính bị đánh thức 13 lần (7 do chủ kênh hỏi) → trả lời ≤ 3 dòng, câu hỏi
  nhanh hỏi ở phiên chạy, `dieu_phoi.py` in sẵn % hạn mức.
- **`dieu_phoi.py`**: mỗi lần agent hoàn tất phiên chính tốn 3–6 lượt (đọc báo cáo, ghi log, chạy script, ghép lời giao) → gói
  thành 1 lệnh; kiểm điều kiện mốc để không nhảy bước khi ngữ cảnh mỏng; lời giao mẫu không có trường nhận định (giữ cổng độc lập).
- **`cho.py` ≤ 230 s**: agent con dùng đệm 5 phút — chờ một lệnh > 5' phải ghi lại cả ngữ cảnh (agent 150k chờ 10' ≈ 187k quy
  đổi). Việc dài biết trước (nhận giọng nguồn, chot4k) chạy ngoài agent.
- **Không tự viết script whisper**: agent edit IMG_0166 tự viết script nghe → tốn lượt, không qua bài thử → thêm chế độ vào
  script của skill (`cut_qa.py try --dao`), đề xuất ghi mục ĐỀ XUẤT.
- **Thước đo**: "token trong thông báo hoàn tất" chỉ là ngữ cảnh lượt cuối, không phải chi phí. Quy đổi = mới ×1 + ghi đệm 5'
  ×1,25 + ghi đệm 1 giờ ×2 + đọc đệm ×0,1 + output ×5; 1 % khung 5 giờ ≈ 105–150k (`scripts/han_muc.py`). Script đo gốc của
  phiên review: `E:\Claude YTB\_han_muc\review_17_11\`.

## Sửa lỗi công cụ 17/11 (lần IMG_0166)
1. `cut_edit.src_vpts`: MOV đã cắt trên iPhone có edit list → 5 gói hình pts < 0; trừ pts[0] làm cả bài lệch ~100 ms (TC-00).
   Nay bỏ gói pts < 0 → 3360 khung, trùng bản agent sửa tay.
2. Chữ ảo large-v3 trên 0,5 s lặng cuối ("Cảm ơn các bạn đã theo dõi và hẹn gặp lại", mọi chữ dài 0 s) → `kiem_tieng.chu_ao`
   dùng chung `subs.py` + `cong1.py`. Lượt large-v3 mất dấu câu (2 câu / 257 chữ) → `thieu_dau_cau` báo !!.
3. `assemble.py` dùng `-frames:v` cắt luôn tiếng chép nguyên (mất 4 gói AAC cuối) → chặn khung bằng `trim` trong bộ lọc.
   `khoa.py final` / `cong1.py` TC-15 so voice với số khung / 30, không so độ dài vỏ AAC (57,700 vs 57,633).
4. `cut_qa.py try` medium 2,2 s ra chữ ảo trên mẩu 0,3–0,5 s → `--dao` large-v3 từng đảo năng lượng.
5. `kich_ban.py gioi` đặt mép giữa "Vậy thì lúc | này" (13,06 s; đúng 12,40 s) → cụm nói thêm chứa đầu câu thuộc câu sau; mép
   đoạn ở giữa quãng ngừng.
6. `luat-gon.md` §2 còn 2 câu cũ (ô mặt bên phải, hook ≤ 12 %) mâu thuẫn §6 / §6b; gỡ `@remotion/google-fonts` (font cục bộ).
7. `ranges.py cut --tight` bám ngưỡng −62 dB cắt mất phụ âm vô thanh đầu chữ ("ạo thêm") → mép sau lùi thêm 0,07 s.

## Bước 4 — rút thời gian (18/11, sau A/B IMG_0166: 54,6', ~24 % khung)
1. **Mỗi phép đo chạy 1 lần, do script.** A/B: `cong1.py` chạy 2 lần (edit tự kiểm 191 s + cổng 1 lại từ đầu), cùng đoạn tiếng
   nhận giọng 4–5 lần. Nay `dieu_phoi.py do_xong` đo 1 lần / mã băm (bản cắt + sub + ô mặt + voice); edit thấy SỐ ĐO khi có
   `!!` (sửa trước khi giao, không tính lần cổng, tối đa 2 vòng mỗi lần cổng); cổng nhận SỐ ĐO THÔ + toàn văn + lưới + tiếng
   các mốc `?` (`nghe_dao.txt`) — KHÔNG nhận kết luận của edit: kiểm duyệt độc lập nằm ở chỗ PHÁN XÉT, không ở chỗ đo.
2. **Đệm large-v3 theo mã băm tiếng** (`dem_whisper.py`): khóa = sha256(PCM 16 kHz + model + tham số). Không đổi kết quả nhận
   giọng (cùng đầu vào → cùng đầu ra), chỉ bỏ lần chạy lặp; lần trúng đệm không nạp model (tiết kiệm ~10–20 s nạp + GPU).
3. **GĐ2 = agent minh họa MỚI.** Gọi tiếp agent GĐ1 (~160k ngữ cảnh) thì mỗi lượt GĐ2 đọc lại 160k; file bàn giao
   `ban_giao_gd1.md` + `beats_bang.md` + `beats.json` đủ để làm tiếp (kịch bản minh họa đã chốt ở GĐ1).
4. **4K "ăn may"** song song cổng 1 (`may_4k` → `chot4k.py --may`, vào `_4k_may\`): chỉ chạy SAU phép đo (GPU 8 GB đã rảnh
   phần nhận giọng); cổng đạt → `chot4k` dùng luôn nếu cùng cut.json + tiếng đã duyệt (vẫn đủ mọi phép kiểm 4K), cổng đòi sửa
   → bỏ. Không vi phạm "soát trước, render sau": bản ăn may không vào gói khi cổng chưa đạt. A/B: chot4k 159 s nằm trên đường găng.

## Bước 6 (phần an toàn, 18/11) — bộ thử PHÁN XÉT
`scripts/bo_thu_phan_xet.py tao | cham`: 5 mẫu tiếng có đáp án (v3 "ở ‖ ở" 1:49, "nó ‖ nó" 2:00, câu lặp ẩn nguồn 87–89 s;
chữ ảo đuôi IMG_0166; ngắt tự nhiên ở dấu phẩy 0,41 s @0:58.8 v3) ở `E:\Claude YTB\_bai_thu\phan_xet\`. Dùng để so model /
effort ở chỗ phán xét trước khi chủ kênh quyết đổi — KHÔNG đổi model / effort agent nào. Cách dùng ghi đầu script.

## Chốt lần 2 (18/11, sau review độc lập lần 2 — `E:\Claude YTB\16.11 - 22.11\KE_HOACH_CHOT_LAN_2_18_11.md`)
AB3 (IMG_0166): chất lượng đạt, chi phí chưa: làm lại 17,6' = ~8' lỗi công cụ (đã sửa f298ca2) + ~9,6' / ~6 điểm do cấu trúc
(cổng 1 bắt 2 chỗ ngắt TC-02; gọi tiếp agent edit sau 336 s → ghi lại đệm 148k + mang ~150k ngữ cảnh).
- **9a — dấu câu từ nguồn cho `pauses`** (edit + `--soat`): 15 "? GIỮA CÂU" trước cổng có 6 báo nhầm (large-v3 mất dấu),
  7 ngắt tự nhiên, 2 lỗi thật. `dau_cau.ap(…, am_chua_het=False)`: kịch bản (thêm dấu PHẨY của kịch bản) → âm học (chỉ ý kiến
  "hết câu"; ý kiến "chưa hết" đo trên mốc whisper < 0,12 s là sai chỗ khi pauses đã thấy lặng thật) → large-v3 + chữ HOA
  đầu câu sau ("thức ‖ Thì", trừ tên riêng: viết hoa ≥ 2 lần không lần nào thường / hoa giữa câu trong kịch bản / AI, ChatGPT).
  Chạy khô bản trước cổng a88fd5f08684: 15 → 9, vẫn còn 0:20.92 + 0:46.85. Kịch bản là của chủ kênh → dùng ở cổng không phá
  độc lập. `subs.py build` thêm dấu theo kịch bản + chữ hoa (AB3: edit thêm tay ~10 dấu × 3 lần).
- **9b — `xu_ly_cho_ngat.json`**: chống "nhờn cảnh báo" (edit đã thấy cả 15 dòng ở bản đo 5e70596e74c5 nhưng gạt bằng 1 câu).
  Khóa theo mốc NGUỒN vì timeline bản cắt trôi giữa các vòng; "sua" mà ngắt vẫn còn → xóa quyết định (sửa chưa ăn).
  File KHÔNG vào lời giao cổng (cổng chỉ nhận số đo thô).
- **Agent sửa cắt nhỏ `ytb-sua-cat`** thay SendMessage agent edit (đệm 5' hết sau ~5' → mỗi lượt gọi tiếp ghi lại cả ngữ
  cảnh). Đổi lần nói → `can_edit` → agent edit MỚI (đọc `_notes` + chỉ định). Căn cứ: `ytb-sua-canh` 13 lượt = 80k.
- **`chang_b.py`**: chuỗi render xem thử → enhance → subs → ô mặt → phủ sub → voice → tự kiểm số thành 1 lệnh (agent không
  mux tay / thêm dấu tay / quên bước). Chạy khô AB3: 61 s, 1723 khung = 57,4333 s tiếng (lệch 0 ms), LUFS −14,2, sub giống chữ
  100 % (11 câu / 10 phẩy, AB3 thêm tay 10 / 10), ô mặt lệch ≤ 7 px so với bản 4K.
- **Script giữ trạng thái**: `ghi_cong` / `ghi_tu_kiem` (AB3: cổng ghi nhầm khóa `soat` → luồng dừng); `gd1_kiem` — verify GĐ1
  phải sạch, "chỉ còn N frame" là LỖI (AB3: b02 thiếu 1 khung bị để lại → tốn 1 agent sửa cảnh).
- **`han_muc`**: logic `tatca.py` đã đúng ở `--bang`; chỗ hụt là KHOẢNG — bảng tính từ `bat_dau` tới `ket_thuc` nên mất lượt
  chuẩn bị + lượt sau cùng của phiên chạy (41 lượt / 870k thay vì 55 / 1 215k). Nay tính từ lượt đầu phiên chạy
  (`dau_phien`: lùi tới khoảng nghỉ > 5') và `dieu_phoi.py chi_phi` tính lại ở lệnh cuối.
- **Luật thiết kế mới:**
  1. Mọi chặng / phép đo mới phải CHẠY KHÔ trên dữ liệu lần chạy trước rồi mới vào A/B — dữ liệu là bản TRƯỚC CỔNG (theo mã
     băm, vd `do_cong1\a88fd5f08684`), không phải bản cuối (bản cuối đã sạch lỗi → chạy khô "đạt" giả).
  2. Trích số đo phải ghi MÃ BĂM bản cắt hoặc GIỜ GHI FILE — `_work\` bị ghi đè mỗi vòng.
  3. Bài thử CHẤM CHÉO: chỉnh luật trên video nào thì không chấm trên chính video đó (9a chỉnh trên IMG_0166 → lần D phải
     đo "?" trên video khác / lần chạy mới, không lấy 15 → 9 làm bằng chứng đủ).
  4. Phiên chạy phải sửa skill → ghi trạng thái, DỪNG; không sửa rồi chạy lại trong cùng phiên.

## 29/11 — sub .srt, bước chủ kênh duyệt bản cắt, hoãn việc học (phân tích 12 video 16–27/11)
- **Sub ra `.srt`**: lỗi sub chiếm ~30 % số lỗi script / cổng bắt (TC-14 ×5, TC-13 ×2) nhưng gần như toàn lỗi rẻ; bỏ in sub bỏ
  được phủ sub (20–75 s / lần, lặp mỗi lần sửa), TC-13 và ràng buộc dải sub trong minh họa (AE: 2 cảnh dựng lại). Nhận giọng
  vẫn giữ — chữ còn dùng cho TC-01/02/03, neo minh họa, đối chiếu kịch bản.
- **Duyệt bản cắt sau cổng 1**: 5/7 lần chủ kênh bắt lỗi SAU khi giao là lỗi phần cắt (lật ×2, lẹm, vấp, bỏ câu ×2) → mỗi lần
  `mo_goi` ~1–1,5M token. Xem bản xem thử 5–8 phút trước khóa gói chặn được hết. Sửa theo duyệt: ý dạng mốc + chữ / khoảng thì
  script cắt (`sua_nhanh`, ranges.py) — không agent; số đo sạch → về chủ kênh, KHÔNG soát cổng 1 lại bằng agent (chủ kênh vừa
  nghe trọn + script đã đo lại). Không cắt bằng CapCut: mất `cut.json` → không khóa được TC-00, ô mặt, voice, mốc minh họa.
- **Hoãn việc học (`hoc` → `viec_hoc.md`)**: phiên chính chiếm 56 % token (3 video gần nhất 70–88 %), phần lớn do sửa công cụ
  ngay trong phiên dựng. Chủ kênh không muốn mở nhiều phiên → 1 phiên dựng + `/clear` tùy ý; sửa skill gom lại làm 1 lần.
