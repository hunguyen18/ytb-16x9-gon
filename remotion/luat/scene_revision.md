# Scene Revision — Versioning khi sửa scene

## Quy tắc lõi

**Không bao giờ ghi đè. Luôn tạo version mới.**

Khi user yêu cầu sửa/thêm/thử hướng khác cho một scene đã có ("sửa scene steps", "làm particle nhanh hơn", "thử màu khác"...):

1. Giữ nguyên bản hiện tại, không edit in place, không xoá.
2. Tạo version mới **dựa trên version mới nhất** (không quay về bản gốc).
3. Chỉ áp thay đổi vào version mới.

## Quy ước trong Remotion

- Code: `scenes/B02Steps/v2/index.tsx`, `v3/...` — bản gốc nằm ở `scenes/B02Steps/index.tsx`.
- Composition ID: `B02Steps` → `B02StepsV2` → `B02StepsV3`. **Đăng ký tất cả** trong `Root.tsx` để so sánh cạnh nhau trong Remotion Studio.
- Tên gốc giữ nguyên, chỉ tăng số version. Không đổi tên scene khi revise.
- Phần không đổi giữa các version: import lại từ bản trước hoặc từ `components/` — không copy-paste cả file nếu chỉ sửa một phần.

## Ví dụ

- User: "Sửa B02Steps, đổi màu nhấn" → tạo `B02StepsV2` với thay đổi đó.
- User tiếp: "Thêm số đếm" → build từ V2 → tạo `B02StepsV3`.

## Dọn dẹp

Khi user chốt một version ("lấy V3 làm bản chính"), hỏi user có muốn dọn các version cũ không — chỉ xoá khi được đồng ý.

## Mục đích

Giữ lịch sử ý tưởng, so sánh A/B các hướng trực tiếp trong Studio, không bao giờ mất bản đang tốt vì một lần thử.
