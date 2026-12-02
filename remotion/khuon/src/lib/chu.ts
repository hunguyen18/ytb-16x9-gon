// CHỮ TRÊN HÌNH SỬA ĐƯỢC (02/12, học từ "variables" của Motion Studio): mọi chữ hiện trên màn hình trong cảnh đi qua
// chu(ID, "khoa", "mặc định") — chủ kênh đổi chữ mà KHÔNG cần agent:
//   • trang storyboard (ô "Chữ trên hình") → dieu_phoi.py sua_chu → ghi chu.json → render lại đúng cảnh đó;
//   • hoặc mở `npm run dev` (Remotion Studio) trong thư mục anim, sửa chu.json → hình đổi ngay.
// chu.json (gốc thư mục anim) = { "<beat>": { "<khoa>": "<chữ mới>" } } — chỉ ghi chỗ đã đổi; còn lại lấy mặc định trong code.
// scripts/kiem_chu.mjs (npm run verify gọi) gom mọi lời gọi → chu_mac_dinh.json và báo chữ viết thẳng trong cảnh.
// LUẬT VIẾT: 3 đối số là chuỗi "…" viết thẳng (hoặc hằng ID của file) — không ghép chuỗi, không biến.
import CHU from "../../chu.json";

const BANG = CHU as Record<string, Record<string, string>>;

export const chu = (beat: string, khoa: string, macDinh: string): string => BANG[beat]?.[khoa] ?? macDinh;
