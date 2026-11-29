# Cut — cắt lỗi nói (ngập ngừng, vấp, lặp) trước khi dựng

Bước đầu tiên của mọi video. Đầu vào: video gốc user gửi. Đầu ra: `_cut/face_cut.mp4` đã cắt sạch, âm chuẩn −14 LUFS, cùng `words_final.json` (mốc từng chữ đã dời theo bản cắt — dùng nội bộ để chia đoạn, neo animation; không xuất phụ đề). Sau khi duyệt beat sheet, `frames.py` tạo `face.mp4` (README bước 2b).

Công cụ: `tools/cut/` — copy từ giai đoạn A của skill vtool-01, **bỏ zoom xen kẽ, bỏ căn khung theo mặt, bỏ bản dọc 9:16**. Cơ chế dò lặng, chia câu, mối nối, review, QA âm thanh giữ nguyên. Không sửa skill vtool-01; cải tiến ở đây không chảy ngược về skill và ngược lại.

## Quy tắc cắt

| # | Quy tắc |
|---|---|
| C1 | **Bỏ**: đoạn dư thừa, nói vấp, lặp lại, vô nghĩa, và mọi **chỗ ngừng > 0.6s** — kể cả chỗ ngừng bị tiếng ồn xe/quạt/hơi thở "lấp" (engine đo khoảng cách giữa 2 chữ có tiếng RÕ). Không bỏ nội dung có ý. Tiếng ồn sau câu cuối → cắt ngay sau câu cuối. |
| C2 | **Mối nối**: tổng khoảng lặng còn lại ở mỗi mối cắt = **0.2s** (0.1s + 0.1s). Mối cắt giữa câu bám điểm âm thấp nhất ±0.15s, không lẹm chữ. |
| C3 | **Nội dung trùng** (nói lại một ý/một câu): lần TRƯỚC là lỗi → **giữ lần SAU**. |
| C4 | **Mỗi đoạn giữ lại ≥ 2s.** Câu ngắn hơn → không cắt khoảng lặng quanh nó, gộp với đoạn kề (engine tự gộp; `plan` cảnh báo nếu không gộp được). **Không gộp** qua chỗ ngừng phải rút (hết câu > 1,0s — C12; giữa cụm > 0,3s — C11); dấu phẩy vẫn gộp giữ nhịp. Engine tự làm (`joint_ok`). |
| C5 | **Không zoom, không crop**: mọi đoạn giữ nguyên khung hình và độ phân giải gốc. Chỉ nhận video ngang 16:9. |
| C6 | Không đổi thứ tự nội dung, không chèn cảnh khác. |
| C7 | **Đuôi video**: sau chữ cuối giữ thêm 0.5s; chỉ cắt sớm hơn khi có tiếng mới lẹm vào hoặc đổi cảnh (engine tự làm, `plan` in `⏹ đuôi …s`). Muốn khác → `"end_tail": 0.8` trong `cut.json`. |
| C8 | **Không có khoảng lặng thì KHÔNG cắt giữa tiếng**: vấp dính liền ("video video", "họ sẽ họ sẽ") → giữ nguyên (cụt tiếng tệ hơn vấp nhẹ), ghi `_notes` và báo user. |
| C9 | Không khử ồn, không làm đẹp hình. Chỉ chuẩn âm lượng. |
| C11 | **Ngừng GIỮA CỤM 0.35–0.6s** (máy chỉ báo từ 0,35s: `pause_words` luôn để lại 0,2s nên rút 0,30s chỉ được 0,1s, không nghe ra) (dưới ngưỡng tự cắt, user bắt 02/11: "bật …. hoặc", "Tính năng …. đầu tiên", "sửa …. hoặc") → rút còn ~0.15s, kể cả đuôi chữ kéo dài đã tắt dần (cắt từ chỗ ≤ ~−45 dB, giữ thân chữ). Ngừng ở dấu phẩy / hết câu ("thời gian, từ đó", "mới. Ví dụ") giữ nguyên — đó là nhịp tự nhiên. Trước khi giao, quét mọi khoảng lặng ≥ 0.25s còn trong đoạn giữ và xử lý loại giữa cụm. |
| C12 | **Ngừng sau dấu chấm (hết câu) giữ tự nhiên** (user chốt 02/11; engine `sentence_gaps` trong `cut_edit.py`; ngừng đo giữa 2 lõi chữ RÕ như `review` — tiếng hơi giữa 2 câu tính là ngừng): ngừng thật ≤ 1,0s → giữ nguyên; dài hơn, hoặc nối qua phần bị cắt → còn ≈ 0,5s (chỉ đệm bằng lặng thật). `review` không báo NGỪNG cho các chỗ này. |
| C10 | Video gốc của user chỉ ĐỌC: không di chuyển, không sửa, không ghi file cạnh nó. Mọi file trung gian vào `_cut/`. |

## Quy trình

Thư mục làm việc: `<project>/_cut/` (mọi file trung gian). `T="<repo>/tools/cut"`, gọi script bằng đường dẫn tuyệt đối.

0. **Kiểm video gốc** (`ffprobe`): quay HDR (iPhone thường là `color_transfer=arib-std-b67`, HLG 10-bit) → chuyển SDR trước, nếu không màu sẽ lệch khi cắt. Mọi bước sau dùng `_cut/src_sdr.mp4` thay cho file gốc:
   `ffmpeg -i <gốc> -map 0:v:0 -map 0:a:0 -vf "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" -c:v h264_nvenc -preset p5 -rc vbr -cq 16 -b:v 0 -c:a copy _cut/src_sdr.mp4`
   Video SDR thì dùng thẳng file gốc. Video dọc → báo user, không làm tiếp (C5).
1. `transcribe` video GỐC → `_cut/src_words.json` + `.txt`. **Sửa chính tả** (chỉ sửa `w`; xóa từ thừa thì gộp thời gian vào từ trước). Tên riêng nghe không rõ (công ty, sản phẩm, họ tên) → hỏi user, **một câu một lần**.
2. `cut_edit.py analyze` → `chunks.txt` (câu tách theo khoảng lặng > 0.6s đo từ âm thanh thật) + `envelope.npy`. **Tự nhận giọng lại** câu bị bản phiên âm nuốt lời (tiếng rõ không có chữ, hoặc chữ kéo dài > 1,2s — thường là lần nói lại bị gộp; video-test-3: mất nguyên lần nói thứ 3): in `!! câu #k … nhận lại: <lời>` → **soát chính tả lại các câu này** trong `src_words.json` (bản cũ: `src_words_before_retext.json`). Tắt: `--no-retext`. Video quay đi quay lại nhiều lần (mốc từ lệch, chữ dồn vào câu sai) → thêm `cut_edit.py retext` (large-v3 qua đệm; tự sao lưu `src_words_truoc_retext.json` 1 lần + bỏ cụm chữ ảo trên quãng lặng). Câu chỉ có tiếng ồn hay chữ ảo kiểu "Hãy subscribe cho kênh…" → bỏ câu, xóa chữ ảo.
3. Đọc `chunks.txt` + `src_words.txt`, viết **`cut.json`** (schema bên dưới). Áp C1–C3, ghi lý do vào `_notes`.
4. `cut_edit.py plan` → không đoạn nào < 2s, không sót chữ lẻ ở mép (VD "nhưng" còn sót → dời mốc).
5. **Duyệt lần 2 — bắt buộc trước render**: `cut_edit.py review` → `review.txt` liệt kê NGỪNG, TRÙNG CỤM, VẤP/LẶP TỪ, TỪ ĐỆM, CHỮ VẮT MÉP, MẨU THỪA.
   - Bỏ một lần nói vấp: đặt ĐẦU phần giữ vào khoảng lặng NGAY TRƯỚC chữ đầu của lần nói lại (không đặt ở mốc máy nhận giọng — hay dính đuôi chữ kéo dài).
   - Đọc toàn bộ lời các đoạn giữ lại như người xem: ý nào nói 2 lần → bỏ lần TRƯỚC.
   - Sửa từng mục: NGỪNG do mẩu < 2s bị gộp → thay bằng lần nói trôi chảy khác, hoặc bỏ mẩu ngắn nếu câu vẫn liền; TRÙNG/VẤP → bỏ lần trước; TỪ ĐỆM → `drop_ranges`; CHỮ VẮT MÉP → dời mốc.
   - **Lặp `review` → sửa tới khi sạch.** Mục giữ lại có chủ đích → ghi `_notes`, báo user.
   - Chạy lại `analyze` làm đổi số thứ tự câu → dùng `keep_ranges` (mốc thời gian) thay `drop_chunks`.
6. **QA bằng âm thanh thật — bắt buộc trước render bản cuối** (`cut_qa.py`). `review` chỉ đọc mốc chữ, không bắt được dính âm thừa, cụt chữ ở mối nối, mất số ("336" thành "36"):
   - **Mép cắt theo CHỮ**: `medwords` (mốc chữ model medium) → ghi `keep_words` / `drop_words` / `pause_words` trong `cut.json` → `wordsnap` đặt mép vào khoảng lặng thật sát chữ. `!!` = mép không có lặng → bắt buộc nghe thử.
   - `render --preview` → `lost` (tiếng nói thật bị bỏ sót) → có `MẤT TIẾNG` thì `lost --fix` → render preview lại → `lost` phải sạch.
   - **Cách rút ngừng giữa cụm (C11)**: tách `keep_words` bằng mốc số, VD `[[…, 37.72, 37.72], [37.98, 37.98, …]]` (mốc số dùng thẳng, không bị snap). Bẫy: mẩu mới < 2s mà mép kia là mép câu tự nhiên → engine GỘP ngược với câu trước, kéo theo cả khoảng lặng/tiếng hơi đã bỏ. Cách chặn: nới `trim` đầu câu chứa mẩu đó sớm hơn mép `keep` một chút (mép thành "cắt cứng", không gộp). Thêm vùng bỏ vào `drop_ranges` để `lost` không nhập lại.
   - **`lost --fix` hay nhập nhầm TIẾNG HƠI ở cuối câu** (nó coi là lời bị sót) → mối nối dài thêm 0.3–0.5s, nghe như ngừng (user bắt 02/11). Sau `--fix`, xem `trim` mới: câu nào bị nới qua chữ cuối mà chỉ có tiếng hơi → đặt lại `trim` sát chữ cuối và thêm vùng hơi đó vào `drop_ranges` (để `lost` không nhập lại).
   - `listen` → `joints.txt`: lời quanh MỖI mối nối + dòng SỐ LIỆU nghe được. Đọc từng mối như người xem: dư chữ lẻ, mất chữ, câu cụt. **Số nghe lệch lời gốc = MẤT TIẾNG**, không coi là máy nghe nhầm.
   - Mép nghi ngờ → `try <video> t1,t2,…` nghe thử từ nhiều điểm → ghi thẳng số giây sạch vào `keep_words`.
   - `edges`: mọi mép đang nằm giữa dòng tiếng phải đã được xác nhận bằng `listen`/`try`.
   - **Lặp tới khi `lost` sạch và mọi mối nối trong `joints.txt` đúng chữ.**
7. `cut_edit.py render` (bản cuối, độ phân giải gốc) → `_cut/cut.mp4` + `words.json` + `segments.json`.
   - Mỗi lần `render` GHI ĐÈ `words.json` → sửa sub sau khi cắt thì lưu `words_final.json`.
   - `words.json` của engine BỎ MẤT chữ có mốc lọt vào khoảng lặng vừa cắt ("doanh nghiệp" → "nghiệp") → **luôn chạy `cut_qa.py subs`** → `words_final.json`.
8. `enhance.py _cut/cut.mp4 -o _cut/face_cut.mp4` (−14 LUFS, LRA 7, đỉnh −1.5 dBTP; hình copy nguyên). `enhance.py` dùng loudnorm 2 lượt; giọng nhiều đỉnh nhọn có thể chỉ đạt ~−15 LUFS vì giới hạn đỉnh −1.5 dBTP (video test 02/11: −15.0) — chấp nhận, YouTube chỉ hạ tiếng video to chứ không nâng.

**Lối tắt (mặc định) — mục tiêu 2–3 lượt** (user duyệt 02/11 + 03/11; video-test-2 mất 7 lượt / 10,6 phút vì lỗi lộ dần; video-test-3 làm lại từ đầu bằng agent mới sau khi sửa công cụ: 4 lượt, bước cắt ~3 phút, tổng 11 phút):
1. Viết `cut.json` (bước 3) rồi `cut_run.py qa "$W" --quick` (~20s): medwords → wordsnap → review → **NGỪNG CẦN RÚT** (giữa cụm ≥ 0,35s → C11, hết câu > 1,0s → C12) → **MẨU < 2s** → **MỐI GHÉP 2 LẦN NÓI**. Không render xem trước.
   - **Mép `keep_ranges` tự bám lặng thật** (`snap_keep`): mép rơi giữa đuôi chữ → tự nới tới lặng gần nhất (≤ 0,4s); mẩu tiếng ≤ 0,12s sát mép rồi lặng → tự bỏ. Đặt mép bằng mốc giây gần đúng là đủ.
   - **MẨU < 2s ĐỨNG RIÊNG** (cách cả 2 đoạn kề > 1s trong nguồn) → **ghép phần đó từ lần nói khác** nếu có; chỉ bỏ mẩu khi nó không mang ý — không bỏ một vế có ý chỉ để hết báo (video-test-3: từng mất "… và cách giải quyết chúng"). Mẩu "cắt giữa câu (cố ý)" (do rút ngừng / bỏ chữ đệm) → chỉ cần nghe mối nối.
   - **MỐI GHÉP 2 LẦN NÓI** (`cut_qa.py splices`: nghe 4s mỗi phía từ nguồn, lưu theo chữ ký) → đọc ngay: nói nhầm chữ, lặp ý, câu không liền → chọn lần nói khác luôn. Lần nói trọn duy nhất bị nhầm chữ → cân nhắc ghép nửa đúng của lần khác (thêm 1 mối nối nhưng tiếng đúng chữ).
   - **Mục giữ có chủ đích** → ghi `_notes` khóa là mốc nguồn (`"41.16"`) hoặc khoảng (`"13.12-23.32"`) → `review` / NGỪNG / mẩu < 2s ở mốc đó không báo lại.
2. Sửa **tất cả** mục trong báo cáo vào `cut.json` một lần (rút ngừng giữa cụm: `pause_words`; chữ vấp/đệm: `drop_words`), chạy lại `--quick` nếu cần.
3. **Lượt cuối bắt buộc đầy đủ**: `cut_run.py qa "$W" --fix` (render xem trước → lost → listen → edges). Dòng đầu `MÁY KIỂM: SẠCH` (hoặc mục còn lại đã ghi `_notes` có chủ đích), rồi **đọc mọi mối nối như người xem**.
4. `cut_run.py final "$W" -o "$W/face_cut.mp4"` làm bước 7–8 — **tự từ chối** nếu `cut.json` đổi sau lượt đầy đủ (`qa_full.sig`).

Engine tự xử lý (không sửa tay): gộp qua ngừng phải rút (C4), 2 đoạn kề chồng nhau → chia đôi (trước đây lặp 1 mẩu tiếng), `pause_words` bỏ cả khe lặng giữa 2 chữ; mốc đầu chữ của bản phiên âm dời qua khoảng lặng dính ở đầu chữ (không coi nhầm ngừng hết câu là giữa cụm); `wordsnap` lấy khe lặng ĐẦU TIÊN sau chữ cho mép ra, coi "2" = "hai"; `lost` / `edges` bỏ qua phần lặng / tiếng hơi giữa 2 câu engine vừa rút, `edges` chỉ báo khi phía bị bỏ > ngưỡng + 6 dB và không báo mép giáp tiếng hơi. Các lệnh lẻ bên dưới dùng khi cần soi một bước.

```
T="<repo>/tools/cut"; W="<project>/_cut"
python "$T/cut_run.py"    qa      "$W" --quick              # lượt sửa nhanh (quét + review, không nghe)
python "$T/cut_run.py"    qa      "$W" --fix                # lượt cuối ĐẦY ĐỦ → cut_qa.txt
python "$T/cut_run.py"    final   "$W" -o "$W/face_cut.mp4"      # render cuối → subs → enhance
python "$T/transcribe.py" "<gốc.mp4>" -o "$W/src_words.json"
python "$T/cut_edit.py"   analyze "<gốc.mp4>" "$W/src_words.json" -o "$W"
python "$T/cut_edit.py"   retext  "$W"                      # tùy chọn: quay đi quay lại nhiều lần
python "$T/cut_edit.py"   plan    "$W/cut.json"
python "$T/cut_edit.py"   review  "$W/cut.json"             # lặp tới khi sạch
python "$T/cut_qa.py"     medwords "<gốc.mp4>" "$W"
python "$T/cut_qa.py"     wordsnap "$W"
python "$T/cut_edit.py"   render  "<gốc.mp4>" "$W/cut.json" --preview
python "$T/cut_qa.py"     lost    "$W" --fix                # rồi render --preview lại, lost phải sạch
python "$T/cut_qa.py"     listen  "$W"                      # → joints.txt
python "$T/cut_qa.py"     try     "<gốc.mp4>" 478.48,478.56
python "$T/cut_qa.py"     edges   "$W"
python "$T/cut_edit.py"   render  "<gốc.mp4>" "$W/cut.json" # bản cuối → cut.mp4
python "$T/cut_qa.py"     subs    "$W"                      # → words_final.json
python "$T/enhance.py"    "$W/cut.mp4" -o "$W/face_cut.mp4"
```

Môi trường đã có trên máy (kiểm 2026-11-02): faster-whisper 1.2.1, opencv 4.14, numpy 2.5, ffmpeg 9, GPU RTX 4060 (NVENC). Model whisper `small`/`medium` tải lần đầu khi chạy.

## `cut.json`

```jsonc
{
  "words": "src_words.json",          // sub của video GỐC (đã sửa chính tả), tương đối so với cut.json
  "drop_chunks": [5],                  // bỏ cả câu (số # trong chunks.txt)
  "drop_ranges": [[14.94, 16.64]],     // bỏ khúc giữa câu (giây nguồn): ĐẦU từ bị bỏ → ĐẦU từ được giữ tiếp theo
  "trim": {"7": [170.18, 206.55]},     // bó câu #7 còn [s, e]
  "keep_ranges": [[36.2, 126.75]],     // tùy chọn: CHỈ giữ các vùng này (bền khi analyze đổi số thứ tự câu)
  "keep_words":  [["cái", 193.4, "thu", 235.8], [478.58, 478.58, "hơn", 491.2]],  // mép theo CHỮ (wordsnap)
  "drop_words":  [["và", 282.38, "20", 284.52]],     // bỏ từ trước "và" đến trước "20"
  "pause_words": [["80.000", 371.4, "90.000", 372.8]], // bỏ chỗ ngừng giữa 2 chữ
  "end_tail": 0.5,                     // tùy chọn (C7)
  "_notes": {"14.94-16.64": "nói vấp → giữ lần sau"}
}
```

- Mốc giây trong `*_words` chỉ để tìm đúng lần xuất hiện của chữ; mép thật do năng lượng âm quyết định. Số thay cho chữ = mốc đã nghe thử bằng `try`, dùng thẳng.
- `wordsnap` ghi đè `keep_ranges` / `drop_ranges` từ `*_words`.

## Chọn đoạn cắt

| Loại | Dấu hiệu trong transcript | Làm gì |
|---|---|---|
| Nói vấp | "có những kiến thức, học tập có học tập được những kiến thức" | bỏ khúc đầu, giữ lần nói trọn |
| Lặp ý / nói lại câu | 2 câu cùng mở đầu "lúc đầu tôi chỉ nhận ra một điều…" | bỏ lần TRƯỚC |
| Cụm vô nghĩa / không nghe ra | "và đều có ráng thị trắng" | bỏ |
| Ý nhắc lại xa nhau | cùng kết luận ở 47s và 83s | bỏ lần trước nếu câu vẫn nối mạch |
| Ồn, im lặng cuối | năng lượng cao sau câu chào cuối | `trim` câu cuối |

Không cắt từ đệm nhỏ ("thì", "tôi mình") nếu mối cắt tạo đoạn < 2s hoặc làm câu giật — ưu tiên mạch nói tự nhiên. Sau `plan`: kiểm chữ ĐẦU và CUỐI mỗi đoạn trong `words.json`; thấy từ lẻ → dời mốc.

## Checklist trước khi giao `face_cut.mp4`

- [ ] `plan`: không đoạn nào < 2s; chữ đầu/cuối mỗi đoạn không có từ lẻ sót (VD "nhưng").
- [ ] Đuôi video: `plan` in `⏹ đuôi 0.50s` — ngắn hơn chỉ khi có lý do. Nghe 2s cuối: không dừng cụt, không dính tiếng câu sau.
- [ ] `lost`: sạch — không quãng tiếng nào trong vùng giữ bị bỏ (cụm ngắn giữa 2 chỗ ngừng như "ba trăm").
- [ ] `joints.txt`: MỌI mối nối (kể cả ĐẦU và CUỐI) vào đúng chữ, không chữ lẻ thừa ("là", "thì", "mình"), không mất chữ, câu trọn nghĩa.
- [ ] Dòng "SỐ LIỆU nghe được" khớp từng con số trong lời gốc. Số lệch = mất tiếng → sửa, không bỏ qua.
- [ ] `edges`: mép nào nằm giữa dòng tiếng đều đã nghe xác nhận (`listen`/`try`). Mép ra của đoạn trước TRÙNG mép vào của đoạn sau (`segments.json`: `src_e` = `src_s` kế) là nối liền, không mất âm → báo nhầm, bỏ qua.
- [ ] Không lệnh cắt nào giữa 2 chữ dính liền (vấp giữ nguyên, ghi `_notes`, báo user).
- [ ] Sub dùng `words_final.json` từ `cut_qa.py subs`.
- [ ] Báo user ngắn gọn: thời lượng trước/sau cắt, số chỗ đã cắt, các mục giữ lại có chủ đích.

## Video dài 20–30 phút

Đã chạy thử toàn chuỗi (transcribe → analyze → `cut_run qa --fix` → `cut_run final`) trên video thử 36s ngày 2026-11-02: khung 1920×1080 giữ nguyên (so khung với nguồn: khớp, không crop), các bước QA báo đúng lỗi cài sẵn. Với video thật 20–30 phút **chưa test**. Khi chạy lần đầu: đo thời gian từng bước, `review` có thể ra rất nhiều mục — xử lý theo từng khúc 5 phút, nhưng `cut.json` vẫn là một file cho cả video.
