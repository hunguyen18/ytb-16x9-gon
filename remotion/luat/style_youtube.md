# Style YouTube — tối giản, gần gũi, bám lời

User chốt 03/11 trên `021126_video-test-3-v4` sau 4 bản thử (khối 3D trừu tượng → 2D giao diện → 3D figurine + laptop → tối giản).
Hai bản 3D bị chê: khối lập phương "khó hiểu, không bám lời"; figurine + laptop to "3D bị lạm dụng, như phim hoạt hình cho trẻ con".
Project mẫu cho hình: `021126_video-test-3-v4/` (`src/components/minimal.tsx`, `chat.tsx`).

## Thứ tự ưu tiên (user: "vô cùng quan trọng")

1. **Dễ hiểu trước, đẹp sau.** Hình là thứ **ai cũng biết, gặp hằng ngày**: cửa sổ chat, ô nhập tin nhắn, bong bóng hội thoại,
   email, icon quen thuộc, dấu ✓/✗. **Không dùng khối/hộp trừu tượng làm ẩn dụ cho khái niệm** (khối = thông tin, phiến = câu hỏi).
2. **Hình minh họa ĐÚNG sự việc trong câu đang nói**, không phải ẩn dụ xa. Ví dụ user đưa:
   - "câu trả lời của Claude chung chung / khó hiểu" → AI trả lời, người dùng không hiểu (bong bóng "?" nhỏ đáp lại).
   - lời khuyên nên nhắn với AI thế nào → **ô nhập tin nhắn**, gõ dần đúng lời, **làm nổi đúng các phần được khuyên**.
   - "thêm Đối tượng, Vai trò, Ràng buộc" → **3 icon** đại diện kèm nhãn, trượt vào ô nhập.
3. **Tối giản, tinh tế, chuyên nghiệp** — kiểu motion graphics giới thiệu sản phẩm công nghệ: giao diện phẳng sạch, nhiều khoảng
   trống, ít vật trên màn hình, chữ rõ, chuyển động nhẹ và có mục đích. Không nhân vật kiểu đồ chơi, không vẽ mặt hoạt hình,
   không dấu "?" to kiểu truyện tranh, không đồ vật 3D tròn bóng, không laptop/bàn ghế. Người dùng (nếu cần): avatar tròn icon
   nét mảnh, hoặc chỉ con trỏ đang gõ.
4. **Tự kiểm mỗi đoạn ANIM** (ghi vào `idea` của beat trước khi code; xem lại trên khung tĩnh):
   - "Tắt tiếng chỉ nhìn hình, người xem có đoán được đại ý không?"
   - "Thứ trên màn hình có phải chính là thứ đang được nhắc trong lời không?"
   - "Có chi tiết nào trẻ con / hào nhoáng không? Bớt thêm một vật mà ý vẫn rõ được không?"

## Look

- Nền tối gần đen do Remotion vẽ (gradient rất nhẹ, không hạt: `Stage plain`). Không video nền.
- Màu: trắng/xám; nhấn bằng độ sáng (cụm đang nói chuyển trắng + gạch chân mảnh). **Màu nhấn do user chọn một lần cho mỗi video**;
  chưa chọn thì chỉ trắng/xám.
- Khung giao diện: viền 1px, bóng mềm rộng, bo góc; icon `lucide-react` nét mảnh (~1.4).
- Chữ ít: tiêu đề serif + nhãn phụ nhỏ in hoa, chip nhãn 1–4 từ. Chữ trong ô chat/email là **lời user nói** (đã soát) — được dùng
  vì đó chính là thứ đang minh họa.
- **Chiều sâu chỉ kín đáo**: nghiêng phối cảnh 3–6°, zoom/trôi 2–3% suốt đoạn, bóng mềm. Người xem không nên để ý "đây là 3D".
  3D thật (`@remotion/three`) không bắt buộc; chỉ dùng khi làm hình đời thường rõ hơn, không dùng để "đẹp".
- Một hình xuyên suốt cho chủ đề chính, lặp qua nhiều đoạn để nối mạch (video-test-3: cùng một khung chat / ô nhập tin nhắn).

## 3D — kỹ thuật (khi cần)

- `@remotion/three` 4.0.489 + `three` 0.170.0 + `@react-three/fiber` 9.1.2 (cài `--save-exact`). Render/still thêm `--gl=angle`.
- Khối dùng chung `src/components/three.tsx`: `Scene3D` (nền trong suốt, mép mờ dần), `CameraOrbit`, `arc()`.
- Mọi chuyển động tính từ frame (`p01`, `spring`, `ramp`) — không `useFrame`.

## Font

- Sans: Be Vietnam Pro. Serif tiêu đề: **Playfair Display** (Instrument Serif giống Nick nhất nhưng không có dấu tiếng Việt). Nạp qua
  `@remotion/google-fonts` ở module level, subset `vietnamese`.
- Test render với "ệ ắ ữ ơ" trước khi giao. Đổi chữ là phải render lại nhìn.

## Chuyển động

- Easing mượt: `Easing.inOut(Easing.cubic)`; UI dựng vào bằng fade + dịch nhẹ; chữ trong ô nhập gõ dần theo mốc từng chữ của lời.
- Hiện theo nhịp lời nói (neo vào cụm từ, hình đi trước chữ 4 frame); nhịp dày → đơn giản hóa (`beat_sheet.md`).
- Mỗi chuyển động phải mang nghĩa (xuất hiện = ý mới, sáng = đang nói tới), không trang trí.

## Không làm

- Không header hook cố định, không số tập, không loop.
- Không hơn một màu nhấn; không chữ dày đặc; không emoji. Icon: chỉ `lucide-react`.
- Không tự thêm số liệu hay kết luận ngoài lời user nói.
- Âm thanh: không SFX. Tiếng duy nhất là giọng trong `face.mp4`.
