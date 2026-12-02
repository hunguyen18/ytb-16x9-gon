# Phong cách: mau-khoi-nhip (khối màu theo nhịp)

Tham khảo: video "Self-filling résumé motion reel" (15 s), chỉ lấy phong cách. Đây là kiểu "nhấn": mạnh, vui, mỗi thay đổi rơi
đúng một nhịp. Không chép linh vật pixel hay bố cục tờ résumé của video gốc.

## Nhìn
- Nền đổi theo đoạn bằng `nen_mau` trong beats.json: không ghi = đen có chấm mờ; `"nhan"` = cam đất toàn khung (chữ đen);
  `"nhan_2"` = vàng mù tạt (chữ đen); `"nhan_3"` = xanh rêu (chữ vàng mù tạt); `"giay"` = giấy ngà (chữ đen). `mau(ID)` tự đổi
  màu chữ theo nền → luôn dùng `C.text`, `C.clay`, không gõ mã màu.
- Chữ chính RẤT TO: sans 900 (`T.dam`, Be Vietnam Pro Black), 160–260 px, viết hoa, giãn chữ âm (-0.02em). Chú thích serif nghiêng màu nhấn ngay dưới.
- Nhãn mono nhỏ dạng `ten_muc` + dòng mô tả mono mờ dưới (như thông số kỹ thuật).
- Thanh tiến độ dày (16–20 px, bo tròn) chạy tới % — mỗi thanh một đường cong khác nhau; số % mono bên phải.
- Tờ giấy ngà bo góc, đổ bóng mềm, đặt giữa nền tối — dùng cho "hồ sơ / danh sách tự điền".
- 1 ô vuông nhỏ màu nhấn cạnh chữ (dấu chấm câu đồ họa).

## Chuyển động
- **Lò xo, không bao giờ tuyến tính**: `spring({ frame, fps, config: { damping: 12, stiffness: 140 } })` cho vào cảnh, có vọt
  nhẹ rồi về. Mọi thay đổi trạng thái đặt ĐÚNG lúc một chữ trong lời được nói (anchors).
- **Một chữ mỗi nhịp**: câu chốt hiện TỪNG CHỮ, mỗi chữ thay chữ trước ở giữa khung (scale 1.15 → 1 bằng lò xo).
- **Chữ đổi độ đậm / đổi kiểu**: một từ đổi từ mảnh sang đậm theo nhịp, hoặc lật qua sans ↔ serif ↔ mono (tối đa 4 lần).
- **Quét ngang có nhòe** để đổi cảnh trong đoạn: khối màu mới trượt từ phải sang, mép có `filter: blur(8px)` dải dọc.
- **Đẩy máy quay vào chấm màu**: phóng to một chấm màu nhấn tới khi nó phủ kín khung → khung sau mang nền màu đó.
- Lưới chấm gợn sóng (kích thước chấm theo `sin(khoảng cách tâm − frame)`) rồi dồn lại thành hình đơn giản.

## 2D / 3D
- 2D: chữ to + thanh + khối màu.
- 3D (`(( ))`): **chữ nổi khối** = chồng 12–20 lớp `textShadow` lệch (1px,1px) màu tối hơn nền → khối chữ đùn ra, rơi xuống bằng
  lò xo; **đường hầm vuông** = 14–20 khung vuông bo góc lồng nhau, mỗi cái xoay thêm 6–10°, scale theo frame → bay về phía máy quay.

## Không
- Không HUD giả, không số góc màn hình trang trí. Không dùng quá 2 màu nền khối trong 1 đoạn. Không chuyển động tuyến tính.

## Bộ component (BẮT BUỘC dùng — verify `!! PC` nếu cảnh không import)
`import { … } from "../phong_cach/mau_khoi";` — GiayHoSo · ThanhKyNang · ChuDoiNet · ChuLatKieu · LuoiChamGon (hình riêng của chủ đề) · DuongHam · ChuNoiKhoi · CotDem · DuongLoXo · MotChuMotNhip.
Chuyển cảnh trong đoạn: `VaoRa` (`../phong_cach/chuyen_canh`) kiểu roi · quet-nhoe · mong-mat; nền: nen_doi lu (phóng vào chấm) / quet / cat. Số lăn / gõ chữ / lò xo: `../phong_cach/chung`.
Mọi chữ truyền bằng prop qua `chu(ID, …)`; mọi mốc = `at(ID, "cụm lời")`. Đầu file `mau_khoi.tsx` ghi TRÌNH TỰ GỐC của video mẫu.
Ví dụ đủ một đoạn: `src/kho/xem_reel.tsx` · video `E:\YTB\_he_thong\phong_cach\mau-khoi-nhip\reel.mp4` (+ reel_luoi.jpg).
Ý đang kể không có component hợp → dựng MỚI cùng ngôn ngữ (màu, nét, nhịp, kiểu chuyển cảnh ở trên), không quay về kiểu chung.
