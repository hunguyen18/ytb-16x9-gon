# Beat sheet — chia đoạn ANIM / FACE / SCREEN

Claude đề xuất, user duyệt. Không code đoạn nào trước khi user duyệt bảng.

## Nhãn

| Nhãn | Dùng khi | Ví dụ |
|---|---|---|
| **ANIM** | Giải thích cơ chế/khái niệm, các bước hướng dẫn, so sánh, con số, danh sách ≥ 3 mục, framework, tin tức có dữ liệu | "6 bước làm việc", "A khác B ở đâu" |
| **FACE** | Mở đầu, kết, câu chuyện cá nhân, quan điểm, cảm xúc, chuyển ý, kêu gọi hành động — và chỉ khi đoạn FACE dài **≥ 7s** (xem luật chuyển cảnh) | "Hồi đó mình…", "Đăng ký kênh…" |
| **SCREEN** | Thao tác thật trên phần mềm cần quay màn hình | demo công cụ |

## Luật

- Chỉ ANIM khi hình ảnh **giúp hiểu thêm**. Nếu hình chỉ lặp lại lời thì để FACE.
- Không để quá ~60–90s ANIM liên tục mà không quay về mặt user. Tỷ lệ ANIM khoảng 40–60% là mức khởi điểm, user chỉnh theo cảm giác (đây là ước lượng, không phải số liệu).
- Một đoạn ANIM = một ý. Đoạn dài chia nhiều clip.
- Ranh giới đoạn rơi vào chỗ ngắt câu/ngắt hơi, không cắt giữa câu.
- **Hạn chế chuyển cảnh** (user chốt 02/11): chỉ chuyển ANIM → FACE khi đoạn FACE dài **≥ 7s**. FACE ngắn hơn (kẹp giữa 2 đoạn ANIM, hoặc ở cuối video) → đổi thành ANIM (dựng thêm hình cho câu đó), mặt ở yên trong ô. FACE mở đầu video (trước ANIM đầu tiên) giữ nguyên.
- Mép giữa 2 đoạn ANIM đặt ngay trước tiếng câu sau (~0,1s) để nội dung đoạn trước mờ đi trong chỗ ngừng.
- **Đuôi đoạn ANIM trước FACE**: cụm neo cuối nói sát hết đoạn thì hình vừa hiện đã bị mặt phóng to che. Dời mép sau lấn sang đoạn FACE ~0,5s (sửa `end_cut`/`start_cut` rồi chạy lại `frames.py`) để nội dung kịp hiện ≥ ~1s.
- **Không giảm tốc giọng** (user chốt 02/11: khó tự nhiên). Đoạn nói nhanh → **animation đơn giản, ít cầu kỳ**: ít nhịp; 2 nhịp cách nhau ≥ 15 frame (0,5s); nhịp cuối còn ≥ 24 frame để thấy trước khi nội dung mờ / mặt phóng to; 2 cụm nói liền nhau (vd "xem lại chỉnh sửa", "bật hoặc tắt") gộp thành 1 nhịp, không nháy qua lại. Câu ngắn nói nhanh → hình hiện ngay đầu đoạn, chỉ 1 nhịp đổi. `verify.ts` báo lỗi khi vi phạm.
- **[30/11] Chuyển cảnh FACE ↔ ANIM LUÔN là kiểu B** (mặt thu vào ô + minh họa phóng to từ ô, 0,8 s; khuôn tự làm) — KHÔNG ghi `trans_in` / `trans_out` / `trans_focus`; mục dưới chỉ còn để tra cứu.
- (cũ) **Kiểu chuyển cảnh FACE ↔ ANIM** (user duyệt 03/11; chỉ ở mối mặt toàn khung ↔ ANIM, không dùng giữa 2 đoạn ANIM): đoạn ANIM ghi `trans_in` (FACE → đoạn này) / `trans_out` (đoạn này → FACE) + `trans_reason`, **đan xen cho đa dạng**:
  - `sweep` khi mở phần / chương mới;
  - `zoom` khi lời đi sâu vào một chi tiết — ghi `trans_focus` [x, y] = chi tiết đó trên màn ANIM;
  - `slot` / `blur` làm mặc định;
  - `grid` tối đa 1–2 lần mỗi video;
  - 2 mối liền nhau không trùng kiểu.
- **Hình đi trước tiếng một chút**: mỗi nhịp bắt đầu hiện 4 frame (~0,13s) trước chữ neo (`LEAD` trong `timing.ts`) → nghe chữ thì hình đã đang hiện.

## Định dạng `beats.json`

```json
[{ "id": "b01", "start_cut": 0.0, "end_cut": 12.4, "label": "FACE", "text": "…", "reason": "mở đầu" },
 { "id": "b02", "start_cut": 12.4, "end_cut": 41.0, "label": "ANIM", "slot": true, "text": "…",
   "reason": "6 bước", "idea": "một câu mô tả hình", "anchors": ["cụm từ 1", "cụm từ 2"],
   "trans_in": "sweep", "trans_reason": "mở phần chính" }]
```

`start_cut`/`end_cut` = giây trên bản cắt (`face_cut.mp4`). `frames.py` thêm `f0`/`f1` (frame nguyên) + `start`/`end` theo `face.mp4` — Remotion và assemble chỉ dùng f0/f1.

Bảng trình user gồm: id, mốc phút:giây, nhãn, lý do, ý tưởng hình (chỉ với ANIM). Cuối bảng ghi tổng thời lượng ANIM và tỷ lệ.
