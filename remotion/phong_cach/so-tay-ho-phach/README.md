# Phong cách: so-tay-ho-phach (sổ tay giải thích, nhấn hổ phách)

Tham khảo: video "Handbook explainer" (2:30), chỉ lấy phong cách. Đây là kiểu "dạy": một VẬT CHÍNH xuyên suốt, mỗi ý mới
đắp lên vật đó (thêm nhãn, chia ô, nhân bản, nối dây), không thay cảnh liên tục.

## Nhìn
- Nền gần đen ấm `C.bg`, lưới mảnh 96 px (Stage tự vẽ). Không gradient màu mè.
- **Vật chính**: một khung bo góc 18–24 px, viền hổ phách mảnh, bên trong có LƯỚI Ô (cell grid). Ô "đầy" tô hổ phách phát sáng
  (`boxShadow: 0 0 18px` màu nhấn ~40 %), ô "trống" chỉ có viền mờ. Ví dụ: bộ nhớ, ngữ cảnh, hạn mức, danh sách file.
- **Nhãn chương** góc trên trái: chấm hổ phách + `01 · TÊN CHƯƠNG` (mono 18–20 px, viết hoa, giãn chữ 0.2em, `C.textDim`).
  **Thanh tiến độ** mảnh 2 px ở đáy vùng nội dung, phần đã qua màu nhấn. (Đây là nhãn THẬT của chương, không phải số liệu giả.)
- Tiêu đề: sans đậm 700, 64–96 px, căn giữa. Ngay dưới: chú thích serif NGHIÊNG (`T.nghieng`, italic) màu nhấn, 30–36 px.
- Số liệu lớn: sans 700, 96–140 px; số quan trọng nhất màu nhấn, số phụ màu chữ. Dòng mô tả mono nhỏ dưới số.
- Thanh so sánh ngang: nền `C.bgLift`, phần đầy màu nhấn; nhãn "2,9× nhanh hơn" màu nhấn bên phải thanh.
- Màu phụ: `C.nhan2` (xanh lơ) CHỈ cho dây nối / luồng dữ liệu; `C.nhan3` (đỏ cam) CHỈ cho cảnh báo / vượt ngưỡng.
- Hộp lệnh kiểu terminal: `> câu hỏi?` mono, con trỏ nhấp nháy, chữ trả lời hiện từng từ bằng serif.

## Chuyển động
- Bình tĩnh, chính xác: `Easing.inOut(Easing.cubic)`, 12–20 khung. Ô trong lưới lấp đầy LẦN LƯỢT (quét trái → phải, lệch 1 khung mỗi ô).
- Vật chính KHÔNG biến mất giữa các ý: nó dời chỗ, thu nhỏ sang trái, nhân bản thành 2 / 4 cái, rồi nối dây sáng chạy dọc.
- Dây nối: đường cong, chấm sáng chạy dọc dây (vị trí theo frame), cho thấy dữ liệu đang đi.
- Số đếm lên nhanh rồi chậm dần (`Easing.out(Easing.cubic)`), dừng đúng con số trong lời nói.
- Thẻ lựa chọn (pill) `1 · ý A  2 · ý B  3 · ý C`: pill đang nói viền + chữ màu nhấn, pill khác mờ.

## 2D / 3D
- 2D: mặc định của phong cách này.
- 3D (`(( ))`): vật chính nghiêng isometric nhẹ (rotateX 50°, rotateZ −35°), các lớp tách nhau theo trục Z khi giải thích "bên
  trong có gì", bóng đổ mềm màu nhấn bên dưới.

## Không
- Không đổi vật chính mỗi đoạn. Không quá 1 màu nhấn chính trên một khung. Không số liệu trang trí không có trong lời.

## Bộ component (BẮT BUỘC dùng — verify `!! PC` nếu cảnh không import)
`import { … } from "../phong_cach/so_tay";` — NhanChuong · ThanhTienDo · HopBoNho (vật chính: lưới ô lấp dần + dải lấp lánh) · CauHoiGo · SoLonNhan · ThanhSoSanh · DayNoi · DongHo · NhomPill · TieuDeNghieng.
Chuyển cảnh trong đoạn: `VaoRa` (`../phong_cach/chuyen_canh`) kiểu hoa-tan · day-len. Số lăn / gõ chữ / lò xo: `../phong_cach/chung`.
Mọi chữ truyền bằng prop qua `chu(ID, …)`; mọi mốc = `at(ID, "cụm lời")`. Đầu file `so_tay.tsx` ghi TRÌNH TỰ GỐC của video mẫu.
Ví dụ đủ một đoạn: `src/kho/xem_reel.tsx` · video `E:\YTB\_he_thong\phong_cach\so-tay-ho-phach\reel.mp4` (+ reel_luoi.jpg).
Ý đang kể không có component hợp → dựng MỚI cùng ngôn ngữ (màu, nét, nhịp, kiểu chuyển cảnh ở trên), không quay về kiểu chung.
