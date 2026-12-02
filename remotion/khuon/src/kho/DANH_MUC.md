# DANH MỤC KHO KHỐI (máy viết — `node remotion/khuon/scripts/kho_mau.mjs`, đừng sửa tay)

Đọc file NÀY thay cho mã nguồn `khoi.tsx`. Nghĩ cách kể TRƯỚC rồi mới xem kho. Khối kho ≤ 50 % tổng số khối (verify đếm).
Ảnh mẫu: E:\YTB\_he_thong\kho_khoi (tấm tổng: tam_ghep.jpg). Import: `import { Tên } from "../kho";`

| Khối | Việc | Props chính | Ảnh |
|---|---|---|---|
| `Paper` | tờ hồ sơ giấy ngà, có tab nhãn; không children thì vẽ dòng kẻ | x y w h · tab TabIcon · accent · lines · dim · rot | E:\YTB\_he_thong\kho_khoi\Paper.jpg |
| `ClaudeNode` | Claude dạng vòng tròn có spark (+ chữ Claude); (x, y) = tâm | x y · size · label · glow 0→1 | E:\YTB\_he_thong\kho_khoi\ClaudeNode.jpg |
| `Bubble` | bong bóng chat; me = tin của bạn; hl = viền cam đang nhắc | x y w · me · size · hl · children | E:\YTB\_he_thong\kho_khoi\Bubble.jpg |
| `ClaudeRow` | dòng trả lời của Claude: avatar spark + nội dung | x y · children | E:\YTB\_he_thong\kho_khoi\ClaudeRow.jpg |
| `Win` | cửa sổ ứng dụng tối (3 chấm + tiêu đề), chứa nội dung bên trong | x y w h · title · live · dim · children | E:\YTB\_he_thong\kho_khoi\Win.jpg |
| `Cursor` | con trỏ chuột; press 0→1 = đang bấm | x y · press | E:\YTB\_he_thong\kho_khoi\Cursor.jpg |
| `Stick` | người que nét mảnh (SVG, đặt trong <svg>); girl, giơ tay, nghiêng, quay mặt | x y (chân) · s · girl · armR armL · face · lean · flip | E:\YTB\_he_thong\kho_khoi\Stick.jpg |
| `Tray` | khay viền đứt (accent = liền, cam) có tiêu đề — gom các mục vào nhóm | x y w h · title · icon · accent · live | E:\YTB\_he_thong\kho_khoi\Tray.jpg |
| `Spin` | vòng xoay "đang làm" | f · size · color | E:\YTB\_he_thong\kho_khoi\Spin.jpg |
| `FileCard` | thẻ tệp đang tạo: icon + tên + thanh tiến độ (prog 1 = xong, tích cam) | x y · Icon · name · prog · f | E:\YTB\_he_thong\kho_khoi\FileCard.jpg |
| `ModelMenu` | menu chọn model kiểu Claude, thả xuống (open), mục pick có tích | x y w · open 0→1 · models · pick | E:\YTB\_he_thong\kho_khoi\ModelMenu.jpg |
| `LockBadge` | ổ khóa trên huy hiệu tròn (shut 1 = khóa, cam); (x, y) = tâm | x y · size · shut 0→1 | E:\YTB\_he_thong\kho_khoi\LockBadge.jpg |

Tiện ích (không tính khối kho): `Lines`, `Eyebrow`, `Title`, `PAPER`, `INK`, `pulse`, `lerp` — `src/kho/tienich.tsx`.
