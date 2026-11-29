// KHO GIAO DIỆN — phần ĐIỀU KHIỂN dùng chung cho cảnh SCREEN ([[ ]] trong kịch bản, chủ kênh chốt 17/11).
// Dùng lại KHÔNG GIỚI HẠN (không tính vào luật kho khối ≤ 50 % của verify.ts). Mọi toạ độ theo khung 1920×1080.
//   Camera   : zoom vào / ra, lia theo nội dung đang nói (kiểu kênh Nhật Anh AI) — vẽ ở độ phân giải render nên luôn nét
//   ConTro   : con trỏ chuột đi theo đường, BẤM (vòng lan) đúng frame
//   GoChu    : gõ chữ từng ký tự + con trỏ nhập nháy
//   VongNhan : viền nhấn bo góc quanh vùng đang nói (màu Clay, sáng dần rồi giữ)
//   TheNoi   : thẻ nổi giải thích (tiêu đề + 1 dòng), bật lên rồi giữ
// Mốc frame lấy từ at(ID, "cụm") — không gõ số tay (luat-gon §7).
import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { KHUNG_AN_TOAN } from "../lib/khung_an_toan";

const ease = Easing.inOut(Easing.cubic);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const CLAY = "#D97757";

export type KhungCam = { f: number; x: number; y: number; zoom: number };   // (x, y) = điểm nằm giữa khung hình

/** Zoom / lia: nội dung con vẽ trong khung 1920×1080; camera đưa điểm (x, y) về giữa với độ phóng `zoom`. */
export const Camera: React.FC<{ keys: KhungCam[]; children: React.ReactNode }> = ({ keys, children }) => {
  const f = useCurrentFrame();
  const ks = [...keys].sort((a, b) => a.f - b.f);
  const fr = ks.map((k) => k.f);
  const pick = (g: (k: KhungCam) => number) => (ks.length === 1 ? g(ks[0]) : interpolate(f, fr, ks.map(g), { ...clamp, easing: ease }));
  const z = pick((k) => k.zoom), x = pick((k) => k.x), y = pick((k) => k.y);
  return (
    // 26/11: Stage co màn hình vào KHUNG_AN_TOAN (phía kia ô mặt) → bo góc + viền mảnh cho ra một cửa sổ, không phải hình bị cắt
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", ...(KHUNG_AN_TOAN.s < 1
      ? { borderRadius: 22, boxShadow: "0 0 0 2px rgba(250,249,245,0.10)" } : {}) }}>
      <div data-man-hinh="" style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transformOrigin: "0 0",
        transform: `translate(${960 - x * z}px, ${540 - y * z}px) scale(${z})` }}>{children}</div>
    </div>
  );
};

export type DiemTro = { f: number; x: number; y: number; bam?: boolean };

/** Con trỏ chuột: đi mượt giữa các điểm; điểm có `bam` → vòng lan + nhấn nhẹ tại frame đó. */
export const ConTro: React.FC<{ path: DiemTro[]; scale?: number }> = ({ path, scale = 1 }) => {
  const f = useCurrentFrame();
  const ps = [...path].sort((a, b) => a.f - b.f);
  if (!ps.length || f < ps[0].f - 8) return null;
  const fr = ps.map((p) => p.f);
  const x = ps.length === 1 ? ps[0].x : interpolate(f, fr, ps.map((p) => p.x), { ...clamp, easing: ease });
  const y = ps.length === 1 ? ps[0].y : interpolate(f, fr, ps.map((p) => p.y), { ...clamp, easing: ease });
  const op = interpolate(f, [ps[0].f - 8, ps[0].f], [0, 1], clamp);
  const bam = ps.filter((p) => p.bam).map((p) => f - p.f).find((d) => d >= 0 && d < 18);
  const nhan = bam !== undefined ? interpolate(bam, [0, 4, 10], [1, 0.82, 1], clamp) : 1;
  return (
    <>
      {bam !== undefined && (
        <div data-de="tro" style={{ position: "absolute", left: x - 28, top: y - 28, width: 56, height: 56, borderRadius: 28,
          border: `4px solid ${CLAY}`, opacity: interpolate(bam, [0, 18], [0.9, 0], clamp),
          transform: `scale(${interpolate(bam, [0, 18], [0.3, 1.4], clamp)})` }} />
      )}
      <svg data-de="tro" width={34 * scale} height={34 * scale} viewBox="0 0 24 24" style={{ position: "absolute", left: x - 3, top: y - 2,
        opacity: op, transform: `scale(${nhan})`, transformOrigin: "3px 2px", filter: "drop-shadow(0 2px 3px rgba(0,0,0,.35))" }}>
        <path d="M3 2 L3 19 L8 14.5 L11.5 22 L14.5 20.6 L11 13.4 L17.5 13.4 Z" fill="#111" stroke="#fff" strokeWidth={1.4} />
      </svg>
    </>
  );
};

/** Gõ chữ: hiện dần từ frame `f0`, `cps` ký tự / giây; con trỏ nhập nháy khi đang gõ / vừa gõ xong. */
export const GoChu: React.FC<{ text: string; f0: number; cps?: number; style?: React.CSSProperties; caret?: boolean }> =
  ({ text, f0, cps = 18, style, caret = true }) => {
    const f = useCurrentFrame();
    const n = Math.max(0, Math.min(text.length, Math.floor(((f - f0) * cps) / 30)));
    const done = n >= text.length;
    const show = caret && f >= f0 && (!done || Math.floor(f / 15) % 2 === 0);
    return (
      <span style={style}>
        {text.slice(0, n)}
        {show && <span style={{ display: "inline-block", width: 2, height: "1.1em", background: "currentColor",
          marginLeft: 2, verticalAlign: "text-bottom" }} />}
      </span>
    );
  };

/** Viền nhấn quanh vùng {x, y, w, h} từ f0 tới f1 (sáng dần, giữ, tắt dần). Viền vẽ NGOÀI vùng 6 px + nét 4 px → {x,y,w,h}
 *  phải ôm TRỌN khối đang nói kèm lề ≥ 12 px tới chữ kế bên (tiêu đề nhóm, dòng mô tả) — viền cắt ngang chữ = lỗi !! DE (19/11). */
export const VongNhan: React.FC<{ x: number; y: number; w: number; h: number; f0: number; f1?: number; r?: number }> =
  ({ x, y, w, h, f0, f1, r = 12 }) => {
    const f = useCurrentFrame();
    const op = interpolate(f, [f0, f0 + 8, ...(f1 ? [f1 - 8, f1] : [])], [0, 1, ...(f1 ? [1, 0] : [])], clamp);
    if (op <= 0) return null;
    return <div data-de="nhan" style={{ position: "absolute", left: x - 6, top: y - 6, width: w + 12, height: h + 12, borderRadius: r,
      border: `4px solid ${CLAY}`, boxShadow: `0 0 0 6px rgba(217,119,87,${0.18 * op})`, opacity: op }} />;
  };

/** Thẻ nổi: tiêu đề + 1 dòng, bật lên ở f0 tại (x, y). */
export const TheNoi: React.FC<{ x: number; y: number; f0: number; tieuDe: string; dong?: string; w?: number }> =
  ({ x, y, f0, tieuDe, dong, w = 520 }) => {
    const f = useCurrentFrame();
    const p = interpolate(f, [f0, f0 + 10], [0, 1], { ...clamp, easing: ease });
    if (p <= 0) return null;
    return (
      <div data-de="noi" style={{ position: "absolute", left: x, top: y, width: w, padding: "22px 28px", borderRadius: 18,
        background: "#FFFFFF", boxShadow: "0 18px 50px rgba(0,0,0,.28)", border: `2px solid ${CLAY}`,
        opacity: p, transform: `translateY(${(1 - p) * 18}px) scale(${0.96 + 0.04 * p})` }}>
        <div style={{ fontSize: 34, fontWeight: 700, color: "#1F1E1D" }}>{tieuDe}</div>
        {dong && <div style={{ fontSize: 26, marginTop: 8, color: "#5E5D59" }}>{dong}</div>}
      </div>
    );
  };
