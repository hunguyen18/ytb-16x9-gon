// KHÔNG import "remotion" ở đây — verify.ts (node) import file này để kiểm hình học trước render.
import slot from "../data/slot.json";

const W = 1920, H = 1080;
const oTrai = slot.x + slot.w / 2 < W / 2;
// ── 26/11 LUẬT CỨNG (chủ kênh, video "Giới thiệu tính năng Memory": khung NEWS x 416–1917 + hộp SCREEN bị mặt đè):
//    "Mặt đè lên khung minh họa => không bao giờ được tái diễn nữa".
// Cảnh vẽ trong KHUNG ẢO 1920×1080 như cũ (CONTENT, toạ độ VongNhan / Camera… giữ nguyên). Stage CO cả lớp nội dung (giữ tỉ lệ)
// vào KHUNG AN TOÀN = phần khung hình ở PHÍA KIA ô mặt, cách ô ≥ LE_MAT px, rồi CẮT mép (overflow hidden) → không phần tử nội
// dung nào chạm được ô mặt, bất kể cảnh viết gì. Ô mặt bên PHẢI → nội dung co + dồn sang TRÁI; ô bên trái → dồn sang phải.
// slot.json `an: true` (chỉ có voice) → không co. render_all --kiem-de đo DOM MỌI cảnh: phần tử nội dung giao ô mặt + lề → !! MAT.
export const LE_MAT = 32;                 // khe tối thiểu giữa nội dung và ô mặt (phép đo dùng lề 24 → luôn còn dư)
const LE_NGOAI = 24;                      // lề mép khung phía đối diện / trên / dưới
const anMat = !!(slot as { an?: boolean }).an;
const KX0 = anMat ? 0 : oTrai ? slot.x + slot.w + LE_MAT : LE_NGOAI;
const KX1 = anMat ? W : oTrai ? W - LE_NGOAI : slot.x - LE_MAT;
const KS = anMat ? 1 : Math.min(1, (KX1 - KX0) / W, (H - 2 * LE_NGOAI) / H);
export const KHUNG_AN_TOAN = {
  s: KS, w: W * KS, h: H * KS,
  x: anMat ? 0 : oTrai ? KX1 - W * KS : KX0,    // sát phía KIA ô mặt (xa mặt nhất), không chỉ "vừa khít"
  y: (H - H * KS) / 2,
};
/** Toạ độ khung ảo (cảnh) → toạ độ khung hình thật (sau khi Stage co vào KHUNG_AN_TOAN). */
export const raKhung = (x: number, y: number): [number, number] =>
  [KHUNG_AN_TOAN.x + x * KHUNG_AN_TOAN.s, KHUNG_AN_TOAN.y + y * KHUNG_AN_TOAN.s];
