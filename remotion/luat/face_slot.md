# Face slot — ô trống cho video mặt

> **20/11/2026:** video có thể có ô RIÊNG (`dieu_phoi.py o_mat <O> --goc duoi_phai --ti-le 0.85 --bo-goc 28` → `_work\slot_rieng.json`, `o_mat.py` ưu tiên; `FACE_ZONE` tính theo slot).
>
> **17/11/2026 — chủ kênh chốt: ô mặt GÓC DƯỚI TRÁI, bo góc** (theo video tham khảo kênh Nhật Anh AI, youtube `xOt-IeTRTsQ`
> ~2:12). `slot.json` mới: x 36, y 728, w 312, h 320, radius 24 (ước lượng từ ảnh chụp — chỉnh nếu nháp lệch). Vùng dành
> riêng: `FACE_ZONE` x 0–380, y ≥ 700 (`tokens.ts`); nội dung x 80–1840, y ≤ 860. Phần dưới đây là số đo CŨ (mép phải).

Khi chiếu ANIM, video mặt user thu nhỏ, cắt thành khung vuông, đặt sát mép phải (như video mẫu của Nick Saraev). Remotion tự đặt mặt vào ô trong clip ANIM (`Stage` + `face_crop.json`, chuyển cảnh kiểu B: mặt thu vào ô + minh họa phóng to từ ô, 0,8 s — `assemble.md`); nội dung chừa cột ô mặt, không bị hình hay chữ đè.

## Hình học — ĐO từ video mẫu

Đo bằng cách đọc pixel khung hình video mẫu (nguồn 854×480, 4 thời điểm: 300s, 610s, 900s, 1300s; vị trí ổn định giữa các thời điểm), rồi quy ra 1920×1080. Sai số khoảng ±5px.

| Thông số | Giá trị (1920×1080) |
|---|---|
| Ô mặt | **232×236 (gần vuông)**, góc trên-trái `x=1672, y=383` |
| Lề phải | 16px (mép phải ô tại x=1904) |
| Vị trí dọc | Cạnh trên cách đỉnh 383px (khoảng 35,5% chiều cao), hơi cao hơn giữa khung |
| Bo góc | có bo nhẹ, chưa đo bán kính |

Cột dành riêng để chừa: `x 1640–1920` suốt chiều cao. Vùng nội dung chính: `x 80–1600`.

Nếu user thu mặt khác (ví dụ ô to hơn), ghi vào `slot.json` của project, không sửa bảng này.

## Nền

Đoạn ANIM có nền tối do Remotion vẽ (xem `style_youtube.md`), như video mẫu. Phông phòng của user chỉ xuất hiện ở đoạn FACE. Mặt user trong ô là phần cắt vuông từ `face.mp4`, không tách người, không làm mờ nền.

## Luật

- `slot.json` (x, y, w, h, radius) là **nguồn duy nhất**; code đọc từ đó, không gõ tay số.
- Chữ, hình, mũi tên chính **không** chạm cột dành riêng. Hiệu ứng nền được phép trôi qua.
- Remotion Studio hiển thị viền nét đứt của ô mặt để canh; **tắt khi render**.
- Đoạn ANIM toàn khung (không mặt) là ngoại lệ, ghi `"slot": false` trong `beats.json` và cần user duyệt.
- Tên file xuất: `<id>_slot.mp4` (chừa ô) hoặc `<id>_full.mp4` (toàn khung).
