# Assemble — ghép tự động ra video hoàn chỉnh

Mục tiêu: user chỉ review `out/final.mp4` rồi upload. Không bước thủ công nào ở giữa.

Công cụ: `tools/assemble/assemble.py` (`crop` + `build`). Đã chạy trên video test 40s ngày 2026-11-02; chưa thử video 20–30 phút.

## Kiến trúc

- **`face.mp4` là trục thời gian**: chạy liên tục làm nền, tiếng copy nguyên. Đoạn FACE = chính `face.mp4`.
- **Clip ANIM tự chứa mặt user**: Remotion đặt `face.mp4` (đúng frame của đoạn, `trimBefore = f0`) vào lớp mặt, cắt khung đầu + vai (`face_crop.json`) nằm trong ô slot (`face_slot.md`). Bước build chỉ đặt clip vào đúng frame.
- **Chuyển cảnh FACE ↔ ANIM mượt** (user góp ý 02/11: cắt thẳng quá đột ngột): dài `TRANS` = 24 frame (0,8s — chủ kênh chốt kiểu B 30/11) ở đầu đoạn ANIM (vào) / cuối đoạn ANIM trước FACE (ra). Frame đầu chuyển vào / frame cuối chuyển ra trùng hệt `face.mp4` → không có cú cắt.
- **[30/11 THAY THẾ dòng này] chỉ dùng KIỂU B = `slot`**: mặt thu vào ô + minh họa phóng to từ ô, cùng nhịp; 4 kiểu còn lại không dùng.
- (cũ) **5 kiểu, dùng đan xen** (user duyệt 03/11; `components/Transition.tsx` + `Stage.tsx`): `slot` mặt thu vào ô, nội dung mở ra từ ô mặt · `blur` mờ nhòe + phóng nhẹ · `zoom` zoom xuyên quanh `trans_focus` [x, y] của cảnh ANIM (chiều vào = cảnh lùi ra từ điểm đó, không zoom vào mặt) · `sweep` vệt sáng quét ngang · `grid` lưới ô vuông che rồi mở. Kiểu chọn ở beat sheet (`beat_sheet.md`); không ghi → `timing.transIn/transOut` xoay vòng. Xem thử: Composition `XfDemo` (`021126_video-test-3-v4`).
- ANIM → ANIM: **không dùng 5 kiểu trên** (user chốt 03/11) — mặt đứng yên trong ô, nội dung đoạn trước mờ dần 10 frame cuối.

## Frame là đơn vị duy nhất (bài học lỗi nháy 02/11)

Lỗi: 1 frame mặt toàn khung nháy giữa 2 đoạn ANIM — mép đoạn tính bằng giây làm tròn 4 chữ số (28.0667) lệch frame thật (28.06666…) → khe hở 1 frame. Luật để không lặp lại:

1. `beats.json` có `f0`/`f1` (frame nguyên, do `frames.py` ghi). **Đoạn sau bắt đầu ĐÚNG frame đoạn trước kết thúc** — `assemble.py` dừng nếu thấy khe hở/chồng.
2. Remotion: độ dài = `f1 − f0`; `assemble.py`: bật overlay theo số frame `n` (`between(n, f0, f1−1)`). Không so giây ở bất kỳ đâu.
3. Số frame clip phải **khớp đúng** `f1 − f0` (thiếu → lộ nền; thừa → clip render từ bảng chia đoạn cũ, vd render sẵn lúc user còn sửa bảng) → lệch là build dừng. Khi phát vẫn giữ frame cuối (`eof_action=repeat`).
4. **Build luôn soát từng frame** vùng ANIM (trừ đoạn chuyển cảnh): frame nào giống hệt `face.mp4` = nháy → mã thoát 1, không giao.

## Lệnh

```
python tools/assemble/assemble.py crop  <project>   # dò mặt (nhiều bộ Haar + mặt nghiêng 2 chiều) → face_crop.json
npm run sync && npm run verify                        # trong project: chép dữ liệu + face.mp4 vào public/
python tools/assemble/render.py <project>             # mọi đoạn ANIM, GPU NVIDIA, tự chạy lại khi lỗi
python tools/assemble/assemble.py build <project>   # → out/final.mp4 + out/qa/<id>.png + kiểm nháy
```

Dò mặt không ra → ghi tay `face_crop.json` (x, y, w, h trên khung 1920×1080), không bắt user chỉnh từng đoạn.

## Việc user vẫn làm

Quay video gốc, soát tên riêng nếu được hỏi, duyệt `beats.json`, xem `final.mp4`, upload.
