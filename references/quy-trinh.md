# QUY TRÌNH CỦA AGENT — ytb-16x9 (agent edit §4.1, 4.2, 4.4, 5 · agent minh họa §4.3)

Tách khỏi SKILL.md (17/11) để phiên chính chỉ nạp phần điều phối. Mặc định cố định / loại nguồn: SKILL.md §1, §3.
Lý do + lịch sử từng luật: `kinh-nghiem/ly-do-thiet-ke.md`. `S` = `<skill>/scripts`.

## 4.1 Agent edit (đến CỔNG 1)
```
S=<skill>/scripts; V=<video gốc>; O=<thư mục kết quả>; W=$O/_work;  export TMP=…; export TEMP="$TMP"
# src_words.json thường ĐÃ CÓ (dieu_phoi.py bat_dau nhận giọng nguồn ngoài agent) → bỏ dòng transcribe
python $S/sm_overlay.py transcribe "$V" -o "$W/src_words.json" --model large-v3
python $S/cut_edit.py  analyze "$V" "$W/src_words.json" -o "$W"      # → đặt tên, thu_muc.py doi
python $S/cut_edit.py  retext  "$W"
#   cut.json tối thiểu {"words": "src_words.json", "mirror": <true|false — đúng dòng LẬT GƯƠNG của lời giao (chau_cay.py, 26/11)>}
python $S/cut_qa.py    medwords "$V" "$W"  ;  python $S/env_chunks.py "$W"
#   đọc chunks.txt + med_words → keep_words →
python $S/cut_qa.py    wordsnap "$W"  &&  python $S/ranges.py apply "$W"
python $S/ranges.py    cut "$W" A B [--tight] --note "…"
python $S/cut_edit.py  plan "$W/cut.json"  ;  python $S/cut_edit.py review "$W/cut.json"
# VÒNG SỬA CẮT — chỉ tiếng (vài giây/lần, KHÔNG render hình):
python $S/cut_edit.py  render "$V" "$W/cut.json" -o "$W" --preview --audio-only
python $S/cut_qa.py    lost "$W"; python $S/cut_qa.py listen "$W"; python $S/cut_qa.py edges "$W"
python $S/cut_qa.py    repeats "$W"                                  # lặp chữ bị nhận giọng gộp mất
python $S/subs.py      nghe "$W"                                     # large-v3 trên cut_audio.wav → cut_words_lv3.json + mã cắt
#   (in !! CHỮ ẢO trên quãng lặng / !! MẤT DẤU CÂU nếu có — build tự bỏ chữ ảo; mất dấu câu → nghe lại / thêm theo giọng)
# BỘ ĐO CHUNG VỚI CỔNG 1: pauses (ngưỡng chặt hơn cổng 1) · lặp qua mối (isolate từng đoạn) · chữ vắt qua quãng
# lặng · ý lặp / mất theo kịch bản. Vòng giữa: chỉ quanh mối vừa sửa; vòng CUỐI: cả bài, phải 0 dòng !!.
python $S/kiem_tieng.py "$W" --quanh 63.2,109.1 --isolate --video "$V"   # vòng giữa (±3 s quanh mốc bản cắt vừa sửa)
python $S/kiem_tieng.py "$W" --isolate --video "$V"                      # vòng cuối, đủ cả bài
#   (9b) mỗi "? GIỮA CÂU" → 1 mục trong _work\xu_ly_cho_ngat.json (khóa mốc NGUỒN, giữ quyết định qua các vòng): điền
#   "quyet": "sua" (lệnh `lenh` dựng sẵn: ranges.py cut … --tight) | "giu" + "ly_do" riêng + "nghe" (file của `nghe_lenh`).
#   dieu_phoi sau_edit từ chối: còn mục trống · lệch mã cắt · giu thiếu mẩu nghe riêng · ≥ 2 giu cùng lý do / chung file nghe.
#   Dấu câu của pauses (cả edit lẫn --soat): dau_cau.py — kịch bản → âm học → large-v3 (+ chữ HOA đầu câu sau, trừ tên riêng).
python $S/cut_qa.py    try "<file>" t1,t2 --dao                          # nghe TỪNG ĐẢO năng lượng bằng large-v3 (mẩu ngắn,
#                                                                          lần nói lại liền nhau) — thay vì tự viết script whisper
#   còn lỗi → sửa cắt → quay lại vòng chỉ-tiếng (subs.py nghe lại). Sạch hẳn mới chạy CHẶNG B (KHÔNG 4K):
python $S/chang_b.py   "$W" [--tu render|enhance|subs|o_mat|phu_sub|voice|kiem]   # 1 LỆNH (18/11, ~1–2' với video 1'):
#   ram cho → cut_edit render --xem-thu (1080p) → enhance 1 lần (−14 LUFS) → subs build (dùng lại bản nghe kỹ; dấu câu tự chép
#   từ medium nguồn + kịch bản + chữ hoa đầu câu) → o_mat → sm_overlay render xem_thu_cong1.mp4 --preview → voice export →
#   TỰ KIỂM SỐ (khung × fps = mẫu tiếng / sr ±25 ms trên enh / xem_thu_cong1 / face / voice · LUFS · dấu câu · face_crop / slot)
#   → _work\chang_b.json + báo cáo ≤ 3 KB; mã 1 khi có !!. Chạy khô AB3: 61 s, 1723 khung = 57,433 s tiếng, LUFS −14,2.
python $S/sm_overlay.py snap "$W/cut_16x9_enh.mp4" "$W/plan.json" --at 0,<giữa>,<cuối> -o "$W/snap"   # (tự kiểm) sub trên mặt toàn khung
python $S/dieu_phoi.py ghi_tu_kiem "$O" --ai edit --loi n --da-sua n    # ghi tự kiểm (cần tu_kiem_edit_<k>.md + chang_b OK)
```
`cut.json`: `references/cut-schema.md`. Sửa cắt sau khi đã render bản xem thử (tự kiểm) → vòng chỉ-tiếng
(+ `subs.py nghe` + `kiem_tieng --quanh`) → `chang_b.py`. Sau số đo `!!` / cổng 1 lỗi: agent `ytbg-sua-cat` MỚI làm (đúng dòng
được chỉ, ±0,3 s, không đổi lần nói; phải đổi lần nói → trả CẦN EDIT → `dieu_phoi.py can_edit` → agent edit MỚI) — không
gọi tiếp agent edit cũ.
**Sửa sub (19/11, lần E)**: chữ nghe sai / bị nuốt, dấu câu sai, tên riêng → `python $S/subs.py sua "$W" --thay <mốc bản cắt>
"<chữ cũ>" "<chữ mới>" --ly-do "<bằng chứng>"` (hoặc `--chen`; `--xem` / `--bo <id>`) → `chang_b.py "$W" --tu phu_sub`. Lưu ở
`_work\sua_sub.json` theo MỐC NGUỒN; `subs.py build` áp lại sau MỖI lần dựng sub (kể cả khi đổi mã cắt, nghe lại) → không mất.
CẤM sửa tay `words_final.json` (words_final.sha — `chang_b` kiểm và `sau_edit` từ chối). Lỗi lặp mọi video → `sua-chinh-ta.json`.
4K bản cắt: CHỈ phiên chính — `dieu_phoi.py may_4k` render "ăn may" song song cổng 1 (vào `_4k_may\`), `sau_cong1` (→
`chot4k.py`) dùng luôn khi cổng 1 đạt. Loại B/C (không minh họa): render thường = độ phân giải nguồn vì cổng 1 soát luôn file giao.
**Đo cổng 1** (18/11): agent edit KHÔNG chạy `cong1.py`; tự kiểm bằng `kiem_tieng.py` (bộ đo chung). Trả CHỜ CỔNG 1 → script
(`dieu_phoi.py do_xong`) đo 1 lần trên mã băm → có `!!` thì giao SỐ ĐO cho `ytbg-sua-cat` MỚI, sạch thì giao cổng.
**Gợi ý lần nói (18/11, CHỈ ĐỀ XUẤT)**: `python $S/chang_a.py de_xuat "$W"` (sau analyze; chữ large-v3 nguồn) → `de_xuat_cat.md`
(≤ 3 KB): các lần nói lại script tự thấy (giữ lần TRỌN cuối; thêm 18/11: cụm bỏ dở "...", nói lại giữa cụm, lặp trong cụm,
khớp mờ chặt) + chỗ "?". Dấu câu theo nguồn (`dau_cau.py`): kịch bản → âm học (cao độ hạ / năng lượng tắt / kéo dài; thêm
`--video "<V>"` để đo cao độ) → large-v3; kịch bản ↔ âm học ngược → "?". Bài thử v3: 0 mất ý, phủ 97,6 %, còn GIỮ NHẦM 13
lần nói lại (trước 18) → vẫn CHỈ là danh sách gợi ý, VẪN nghe đủ như cũ, không chép thẳng vào cut.json.
**Đệm nhận giọng**: mọi lần nhận giọng (`sm_overlay transcribe`, `seg_qa`, `cut_qa`) đi qua `dem_whisper.py` — nghe lại cùng đoạn
tiếng bằng cùng model + tham số thì trả ngay, không nạp model.
**In gọn**: listen, isolate, pauses, edges, lost, repeats, subs, render_all in 1 dòng tổng kết + MỌI dòng !! / ? / lỗi
+ đường dẫn file đầy đủ; dòng bình thường chỉ ghi file (đọc file khi cần: joints.txt, seg_isolated.txt, words_final.txt).
`--day-du` để in hết. Mép do `ranges.py cut --tight` tạo được `edges` bỏ qua (cố ý sát tiếng).
**Việc chạy lâu** (isolate cả bài, large-v3, render xem thử): chạy nền + `python $S/cho.py <log> --xong-khi XONG_MA=` (mỗi lần
≤ 230 s, gọi lại tới khi XONG) — không tự viết vòng chờ, không chờ một lệnh > 4'.

## 4.2 Cách cắt (tiêu chí ở nhat-ky; đây chỉ CÁCH LÀM)
- Nói lại: LUÔN giữ lần CUỐI CÙNG (chủ kênh chốt 29/11: lần cuối luôn là lần chủ kênh ưng nhất) — không so lần nào hay hơn,
  không có ngoại lệ "lần sau vấp hơn → giữ lần trước". Ưu tiên trọn câu từ lần cuối; lần cuối còn vấp nhỏ thì cắt vấp trong lần đó.
- Vấp / nói hụt / lặp chữ: `ranges.py cut`, mép tìm bằng bao năng lượng, không bằng mốc whisper.
- Ngắt giữa câu: `ranges.py cut … --tight` (còn ~0,12–0,18 s; mép sau tự lùi 0,07 s trước tiếng để giữ phụ âm vô thanh đầu
  chữ; mép trùng ranh giới câu tự dời vào trong 0,01 s). Giữa 2 câu: giữ nhịp.
- Mép ở khoảng lặng thật (≤ −45 dB). Không có → giữ vấp nhẹ, ghi `_notes`.
- Từ đệm đầu câu ("Ok,", "và", "thì"): CHỈ lược khi ≥ 3 câu liền nhau cùng từ đệm; giữ cặp "khi… thì".
- Chữ ảo của whisper trên mẩu lặng ("Hãy subscribe…", "Cảm ơn…"): `subs.py` tự bỏ cụm ảo trên quãng lặng; còn nghi thì
  nghe `cut_qa.py try … --dao` rồi mới quyết.
- MỌI dòng `??` của `cut_qa repeats` phải xử lý (cắt, hoặc ghi `_notes` lý do giữ).

## 4.3 Agent minh họa (giai đoạn 1 SONG SONG cổng 1 → giai đoạn 2 sau khóa gói → CỔNG 2)
```
# giai đoạn 1 (gói CHƯA khóa): chỉ đọc luật, kịch bản, code cảnh, verify, chụp NEWS — KHÔNG render, KHÔNG nhận giọng
python $S/anim.py prep "$W" --som ;  python $S/anim.py duong "$W"   # in đủ chuỗi lệnh
#   … beats.json, src/scenes, frames.py, npm run sync && npm run verify, chup_bai.py → trả CHỜ KHÓA GÓI
#   NEWS từ link kịch bản: dieu_phoi sau_edit đã chụp sẵn anim/assets/news/kb_news_<k>.png/.json (câu tự chọn — PHẢI so lại
#   với lời; mã 3 → tự chọn câu nguyên văn từ <k>_ung_vien.json rồi `chup_bai.py <url> "<câu>" <anim> <beat>`)
#   → ghi _work\ban_giao_gd1.md (≤ 3 KB: beat | mốc | loại | file .tsx | ý tưởng · NEWS · verify · chỗ chưa chắc)
# giai đoạn 2 — CHẶNG C (18/11, mặc định): phiên chính chạy `dieu_phoi.py chang_c` → scripts/chang_c.py làm hết phần máy:
python $S/chang_c.py nhap "$W" [--canh b06]   # khoa → retime → frames → sync → verify → kich_ban soat → nháp 1080p (lưới)
#   ytbg-sua-canh xem lưới, sửa đúng cảnh → chang_c.py nhap --canh <cảnh> → ghi _work\sua_nhap.json {"trang_thai": "NHÁP OK", …}
python $S/chang_c.py 4k "$W" [--canh b06]     # 4K 1 lần → kiem_trong --luoi → assemble → sm_overlay render → khoa final
#   → _work\chang_c.json (từng bước, giây, lỗi) · _work\qa_final\luoi_final.jpg (khung final, không phủ lại)
# giai đoạn 2 — ĐƯỜNG CŨ (`sau_cong1 --gd2-agent`): agent minh họa MỚI, đọc ban_giao_gd1.md → beats_bang.md → beats.json:
python $S/anim.py khoa "$W"                                          # câu thêm/bỏ/đổi lời → xem lại cảnh đó; retime.py; frames.py
node render_all.mjs --nhap   (trong anim)                            # NHÁP ĐIỂM 1080p mọi cảnh → lưới → sửa lỗi chung
node render_all.mjs          (trong anim)                            # 4K 1 LẦN → kiem_trong.py --luoi → assemble.py build
python $S/sm_overlay.py render "$W/anim/out/final.mp4" "$W/plan.json" -o "$O/<tên>_16x9_final.mp4"   # tiếng chép nguyên
python $S/khoa.py final "$W" "$O/<tên>_16x9_final.mp4"               # chuẩn còn nguyên (tiếng, khung, ô mặt)
```
Render (nháp / 4K) chạy nền: `node render_all.mjs … > ../render_all.log 2>&1; echo XONG_MA=$? >> ../render_all.log` rồi
`python $S/cho.py ../render_all.log --xong-khi XONG_MA=` (gọi lại tới khi XONG).
Đọc `remotion/luat-gon.md` (~10 KB, đủ MỌI luật cứng, mỗi luật ghi nguồn) TRƯỚC khi chia đoạn; luật gốc (`README.md`,
`luat/`) chỉ mở khi cần tra. Kho khối hình `remotion/khuon/src/kho/`: nghĩ cách kể trước rồi mới xem kho; khối kho ≤ 50 %
(`npm run verify` đếm). KHÔNG chạy lại `enhance.py`, KHÔNG sửa file trong gói đã khóa, KHÔNG `npx remotion still`.
**Kịch bản ký hiệu**: `anim.py prep` tự chạy `kich_ban.py gioi` → `_work\doan_kich_ban.json` (đoạn liền + loại +
mốc bản cắt + link NEWS; mép đoạn ở GIỮA quãng ngừng trước câu) → beat theo đúng loại (`label`, `kind: "news"`,
`kieu: "2D"|"SCREEN"|"3D"`); `kich_ban.py soat` phải 0 `!!`. **Cảnh SCREEN**: kho giao diện `remotion/khuon/src/kho_giao_dien/`
(DANH_MUC.md · `Camera` zoom/lia · `ConTro` bấm · `GoChu` · `VongNhan` · `TheNoi` · `du_lieu_mo_phong.json`) — dựng lại giao
diện Claude bằng code theo ảnh mẫu (`<thư mục video gốc>\anh_man_hinh\`), KHÔNG phóng to ảnh chụp làm nền (ảnh ~1920 px →
mềm ở 4K), KHÔNG dữ liệu thật. Gói GĐ1 là bản xem thử 1080p; `anim.py khoa` nối lại gói 4K đã khóa trước khi render.
**NEWS không có link** (agent minh họa không có công cụ web): ghi vào lời trả về `NEWS cần nguồn: <mốc> · <chủ đề> · <từ khóa>`
→ phiên chính tìm / hỏi chủ kênh, gửi link lại.

## 4.4 Bẫy của engine
- `analyze` tách câu theo CHỮ → bỏ sót tiếng → luôn chạy `env_chunks.py`.
- `wordsnap` GHI ĐÈ `keep_ranges` → sau nó luôn `ranges.py apply`.
- Mép `keep_words` "sau chữ X" có thể nhảy sang khoảng lặng xa, kéo theo lần nói lại → `plan` báo đoạn dài bất thường thì
  đặt mép bằng số giây.
- `listen` nghe cả bài có ngữ cảnh nên GIẤU lặp → luôn `seg_qa isolate` + `cut_qa repeats`.
- MOV đã cắt trên iPhone có edit list (gói hình pts < 0): `cut_edit.src_vpts` tự bỏ (17/11) — `src_vpts.npy` cũ (trước
  17/11) của video đó phải xóa để tính lại.
- Remotion: mỗi lần gọi chép face.mp4 2,7 GB vào TEMP → chỉ `render_all.mjs` (chốt TEMP=TMP, không ổ C:, không dấu).
- ffmpeg mới: `-vsync` không còn → dùng `-fps_mode`. cv2 không ghi được đường dẫn có dấu → file ảnh tạm để trong `_tmp` tuần.
- Không tự viết `rm -rf` (bị chốt an toàn chặn khi chạy nền) → `don_tam.py`.
- Máy i7-14650HX 24 luồng, RTX 4060 8 GB, RAM 15,7 GB: `python $S/ram.py cho` trước bước nặng (render 4K, large-v3,
  render_all — RAM trống < 3 GB → chờ). Không chạy 2 lần nhận giọng cùng lúc (GPU 8 GB). Song song được: 1 việc GPU + việc CPU.

## 5. Loại B/C (voice thu riêng)
Theo `references/ghep-lien-mach.md` (seamless.py, seg_qa sync/mouth/zoomscan). Cách làm thêm:
- Đo lệch theo cửa sổ trên cả bài, các cửa sổ phải đồng thuận. Rồi xem ảnh miệng phóng to ở đầu từng đoạn.
- Không dùng `mute` khi miệng còn mấp máy → cắt quãng đó.
- Loại C: dựng VOICE trước với nhịp tự nhiên (~0.75s giữa các bước, ~0.5s giữa các ý liệt kê), rồi khớp hình theo.
- Không lật gương. Dựng xong → `python $S/up4k.py <bản dựng> "$W/dung_4k.mp4"` → làm sub, chuẩn âm trên `dung_4k.mp4`.
- Sub nằm ở dải tối dưới taskbar: `sub_zones` y 0.952.
