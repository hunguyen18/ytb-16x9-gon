// CHUYỂN CẢNH trong đoạn (02/12) — bọc một nhóm hình: VÀO ở `vao.t0`, RA ở `ra.t0` (frame từ đầu đoạn). Kiểu lấy từ 3 video mẫu:
//   "vet"       (dem-cam)        nhóm hình ép dẹt thành VỆT SÁNG ngang màu nhấn rồi tắt / ngược lại khi vào
//   "loe"       (dem-cam)        lóe sáng xám rồi hiện, phóng nhẹ 0.92 → 1
//   "nghieng"   (dem-cam)        thẻ nghiêng phối cảnh (rotateY / rotateX) rồi phẳng lại
//   "quet-nhoe" (mau-khoi-nhip)  trượt ngang nhanh có nhòe chuyển động (whip pan)
//   "roi"       (mau-khoi-nhip)  rơi xuống bằng lò xo, xoay nhẹ, như đập xuống bàn (slam)
//   "mong-mat"  (mau-khoi-nhip)  mở / đóng qua lỗ tròn (iris) quanh (x, y)
//   "hoa-tan"   (so-tay-ho-phach) mờ dần + phóng 0.97 → 1, chậm và êm
//   "day-len"   (so-tay-ho-phach) trượt lên 30 px + hiện
// Nền toàn khung đổi giữa đoạn (lan tròn / quét) KHÔNG làm ở đây: ghi `nen_doi` trong beats.json (Stage vẽ toàn khung).
import React from "react";
import { interpolate } from "remotion";
import { kep, loXo, lx, muot } from "./chung";

export type KieuCC = "vet" | "loe" | "nghieng" | "quet-nhoe" | "roi" | "mong-mat" | "hoa-tan" | "day-len";
type Moc = { kieu: KieuCC; t0: number; dai?: number; x?: number; y?: number; mau?: string };

const DAI: Record<KieuCC, number> = { vet: 12, loe: 10, nghieng: 22, "quet-nhoe": 9, roi: 24, "mong-mat": 16, "hoa-tan": 18, "day-len": 16 };

/** style cho 1 phía: p = 0 → ẩn hẳn, p = 1 → hiện bình thường. vao = true khi đang vào. */
const kieuStyle = (m: Moc, p: number, vao: boolean, f: number): React.CSSProperties => {
  const q = 1 - p;
  switch (m.kieu) {
    case "vet": {
      // dẹt về 1 vệt (scaleY → 0.02, scaleX → 1.15), vệt phát sáng màu nhấn
      const sy = interpolate(p, [0, 0.55, 1], [0.015, 0.06, 1], kep), sx = interpolate(p, [0, 0.55, 1], [1.2, 1.12, 1], kep);
      return { transform: `scale(${sx}, ${sy})`, filter: p < 0.98 ? `drop-shadow(0 0 ${24 * q}px ${m.mau ?? "#FF6A1A"}) brightness(${1 + q})` : undefined,
        opacity: interpolate(p, [0, 0.08], [0, 1], kep) };
    }
    case "loe":
      return { opacity: p, transform: `scale(${0.92 + 0.08 * p})`, filter: q > 0.02 ? `brightness(${1 + 1.6 * q})` : undefined };
    case "nghieng":
      return { opacity: interpolate(p, [0, 0.35], [0, 1], kep),
        transform: `perspective(1600px) rotateX(${18 * q}deg) rotateY(${(vao ? -24 : 24) * q}deg) translateY(${80 * q}px) scale(${0.9 + 0.1 * p})` };
    case "quet-nhoe": {
      const dx = (vao ? 1 : -1) * 1400 * q;
      return { transform: `translateX(${dx}px) skewX(${(vao ? -8 : 8) * q}deg)`, filter: q > 0.02 ? `blur(${18 * q}px)` : undefined };
    }
    case "roi":
      return { transform: `translateY(${-260 * q}px) rotate(${-7 * q}deg) scale(${1 + 0.35 * q})`, opacity: interpolate(p, [0, 0.15], [0, 1], kep) };
    case "mong-mat": {
      const r = 1500 * p;
      return { clipPath: `circle(${r}px at ${m.x ?? 960}px ${m.y ?? 540}px)` };
    }
    case "hoa-tan":
      return { opacity: p, transform: `scale(${0.97 + 0.03 * p})` };
    case "day-len":
      return { opacity: p, transform: `translateY(${30 * q}px)` };
  }
};

export const VaoRa: React.FC<{ f: number; vao?: Moc; ra?: Moc; style?: React.CSSProperties; children: React.ReactNode }> = ({
  f, vao, ra, style, children,
}) => {
  let s: React.CSSProperties = {};
  if (vao && f < vao.t0) return null;
  if (ra && f >= ra.t0 + (ra.dai ?? DAI[ra.kieu])) return null;
  if (vao && f < vao.t0 + (vao.dai ?? DAI[vao.kieu])) {
    const p = vao.kieu === "roi" ? Math.min(1.08, loXo(f, vao.t0, "nay")) : lx(f, vao.t0, vao.dai ?? DAI[vao.kieu], muot);
    s = kieuStyle(vao, p, true, f);
  } else if (ra && f >= ra.t0) {
    s = kieuStyle(ra, 1 - lx(f, ra.t0, ra.dai ?? DAI[ra.kieu], muot), false, f);
  }
  return <div style={{ position: "absolute", inset: 0, transformOrigin: "50% 50%", ...s, ...style }}>{children}</div>;
};
