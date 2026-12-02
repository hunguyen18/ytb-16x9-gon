# Phong cách: dem-cam (đêm ra mắt, nhấn cam)

Tham khảo: video "Dub promo video" (15 s, giới thiệu sản phẩm SaaS), chỉ lấy phong cách. KHÔNG dùng logo, tên miền, ảnh người
thật của video gốc — thay bằng thứ của chủ đề đang nói (Claude, công cụ, kết quả).

## Nhìn
- Nền đen sâu, lưới mờ (Stage vẽ). Vùng sáng tỏa nhẹ sau vật chính.
- Nhãn nhỏ mono viết hoa giãn chữ, 2 phần: `TÊN · TRẠNG THÁI` — phần sau màu nhấn (VD `ĐANG CHẠY · TRỰC TIẾP`).
- **Viên thuốc (pill)** đen viền mờ chứa icon + chữ, phần quan trọng màu cam (VD `claude.ai/` + `projects`).
- **Số đếm lăn** (odometer): mỗi chữ số là cột 0–9 trượt dọc, số cuối còn đang lăn (nhòe nhẹ) — dùng cho số trong lời nói.
- **Quả cầu chấm**: nửa quả cầu ở đáy khung, các chấm sáng dần theo vĩ độ, viền cam tỏa; cung sáng (arc) bay từ điểm này sang
  điểm khác trên quả cầu. Dùng cho "khắp nơi / nhiều người dùng / lan rộng".
- **Bảng số liệu tối**: thẻ bo góc 20 px, 3 ô số liệu (nhãn nhỏ + số to), ô đang nói gạch chân màu; biểu đồ vùng tím `C.nhan2`
  mọc từ trái sang phải với chấm đầu đường.
- **Mạng lưới nút**: một nút trung tâm (biểu tượng chủ đề), các nút tròn quanh xếp vòng, đường mảnh nối về tâm, thẻ nhỏ
  `+ 12` màu xanh `C.nhan3` bật ra ở vài nút.
- Câu khẳng định lớn: sans 700, 110–150 px, một phần câu màu khác (gradient cam → tím chỉ cho 1 từ).
- Đoạn kết có thể chuyển sang nền sáng (`nen_mau: "giay"`) với vầng màu mờ ở đáy — tương phản mạnh với phần trước.

## Chuyển động
- Nhanh, tự tin: vào bằng `spring` damping 14–18 (không vọt nhiều), 8–14 khung. Gõ URL / lệnh từng ký tự có con trỏ cam.
- Camera: phóng chậm liên tục 1.00 → 1.06 trong cả đoạn (cảm giác sống), tối và lóe sáng nhẹ ở lúc đổi ý.
- Số đếm lăn chạy suốt lúc lời đang nói về con số, khóa đúng giá trị ở anchor.
- Các nút mạng lưới bật ra lần lượt từ tâm ra ngoài (lệch 1–2 khung), đường nối vẽ dần (`strokeDashoffset`).

## 2D / 3D
- 2D: bảng số liệu, pill, mạng lưới phẳng.
- 3D (`(( ))`): quả cầu chấm (tính vị trí chấm bằng tọa độ cầu, xoay theo frame), thẻ bảng số liệu nghiêng phối cảnh
  (`perspective 1600px`, rotateX 18° → 0°) khi xuất hiện.

## Không
- Không logo / thương hiệu của người khác, không ảnh mặt người lấy trên mạng. Không số liệu giả — mọi số lấy từ lời nói.

## Bộ component (BẮT BUỘC dùng — verify `!! PC` nếu cảnh không import)
`import { … } from "../phong_cach/dem_cam";` — LuoiDanDuong · NhanHaiPhan · ThanhGo · VienThuoc · VongGon · QuaCauCham · BangSoLieu · TheThongBao · MangLuoiNut · CauLon · NenMesh · ChuMontage.
Chuyển cảnh trong đoạn: `VaoRa` (`../phong_cach/chuyen_canh`) kiểu vet · loe · nghieng; nền: nen_doi cat (montage) / lu sang giay (đoạn kết). Số lăn / gõ chữ / lò xo: `../phong_cach/chung`.
Mọi chữ truyền bằng prop qua `chu(ID, …)`; mọi mốc = `at(ID, "cụm lời")`. Đầu file `dem_cam.tsx` ghi TRÌNH TỰ GỐC của video mẫu.
Ví dụ đủ một đoạn: `src/kho/xem_reel.tsx` · video `E:\YTB\_he_thong\phong_cach\dem-cam\reel.mp4` (+ reel_luoi.jpg).
Ý đang kể không có component hợp → dựng MỚI cùng ngôn ngữ (màu, nét, nhịp, kiểu chuyển cảnh ở trên), không quay về kiểu chung.
