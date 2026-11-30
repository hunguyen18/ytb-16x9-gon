# KHO GIAO DIỆN — danh mục màn hình mô phỏng (cảnh SCREEN, `[[ ]]` trong kịch bản)

Chủ kênh chốt 17/11:
- **Dùng lại không giới hạn.** Không tính vào luật kho khối ≤ 50 %.
- **Đọc danh mục này TRƯỚC khi dựng.** Màn hình có rồi thì ghép lại, thiếu mới dựng, dựng xong cất vào đây và thêm một dòng.

## Cách dựng một màn hình mới
1. **Mẫu:** ảnh chụp và / hoặc video quay màn hình của chủ kênh trong `anh_man_hinh\` cạnh video (`01_chat.png`,
   `02_menu_cong.png`, `03_upload_skill.mp4`…). Video → `khung_mau.py` → `W\khung_mau\` (1 khung / trạng thái + lưới + thứ tự bấm).
   - Chép ảnh mẫu sang `E:\YTB\_he_thong\kho_giao_dien\anh_mau\<tên màn hình>.png` (KHÔNG để ảnh trong skill ở ổ C:).
2. **Dựng lại bằng code** (div / SVG / icon `lucide-react`) theo đúng bố cục, màu, cỡ chữ của ảnh mẫu, ở khung 1920×1080. Vẽ bằng code nên zoom sâu vẫn nét ở 4K.
   - KHÔNG dùng ảnh chụp phóng to làm nền, vì ảnh chỉ khoảng 1920 px, phóng lên 4K sẽ mềm: trái luật không giảm độ nét.
3. **Dữ liệu:** lấy từ `du_lieu_mo_phong.json`, KHÔNG chép tên phiên chat, email, thư mục thật của chủ kênh.
4. **Props cho phần thay đổi theo video:** chữ trong ô chat, menu đang mở, mục được chọn…
5. **So với ảnh mẫu trên lưới nháp** trước khi cất kho.
6. **Cất kho:**
   - `src/kho_giao_dien/<ten>.tsx`;
   - export ở `index.ts`;
   - thêm dòng vào bảng dưới;
   - phiên chính chép về `remotion/khuon/src/kho_giao_dien/` của skill rồi git commit.

## Điều khiển có sẵn (`dieu_khien.tsx`)
| Tên | Dùng để |
|---|---|
| `Camera` | Zoom vào / ra, lia tới vùng đang nói. Mặc định cả màn hình; zoom 1,6–2,4× vào nút hoặc ô đang thao tác. |
| `ConTro` | Con trỏ di chuyển + bấm (vòng lan) đúng chữ chủ kênh nói. |
| `GoChu` | Gõ chữ vào ô nhập. |
| `VongNhan` | Viền nhấn màu Clay quanh vùng đang nói. |
| `TheNoi` | Thẻ nổi giải thích (tiêu đề + 1 dòng). |

## Danh mục màn hình đã dựng
| Tên (file) | Mô tả | Ảnh mẫu | Ngày dựng | Video đã dùng |
|---|---|---|---|---|
| *(chưa có — dựng ở video SCREEN đầu tiên)* | | | | |

## Lưu ý bố cục
- **Ô mặt theo `slot.json`** (mặc định góc dưới trái; video có thể có ô riêng — vùng `FACE_ZONE` trong tokens.ts tự tính theo slot). Khi zoom, đặt vùng thao tác ngoài góc đó.
- **Dải sub karaoke ở đáy** (y > 860). Nút hoặc chữ đang nói tới không nằm dưới dải sub.
- **Hook:** 1–2 câu đầu video nằm trong `[[ ]]` thì được dựng 2D thay vì màn hình (`kieu: "2D"`).
- **Giao diện Claude thay đổi theo thời gian.** Ảnh mẫu mới khác bản trong kho thì cập nhật màn hình đó, ghi ngày.
- **KHÔNG đè chồng (chủ kênh 19/11)** — `render_all --kiem-de` đo DOM mọi khung (`kiem_de.tsx`), `!!` chặn nháp:
  lớp nổi (menu, danh sách gợi ý, hộp thoại, `TheNoi`) đặt SAU CÙNG trong màn hình (trên ô nhập) + `data-de="noi"`;
  tin nhắn xếp theo chiều cao thật, không chồng; `VongNhan` lề ≥ 12 px, không cắt chữ; tệp đang kéo `data-de="tro"`.
  Sub nổi đè chữ giao diện là bình thường; chỉ nội dung chính đang thoại (trong `VongNhan` / chỗ con trỏ chỉ) không được
  nằm dưới dải sub / ô mặt.
