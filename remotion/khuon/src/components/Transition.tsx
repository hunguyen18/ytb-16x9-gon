// Chuyển cảnh FACE ↔ ANIM (TRANS frame ở đầu / cuối đoạn ANIM kề đoạn mặt toàn khung). Giữa 2 đoạn ANIM không dùng.
// 5 kiểu, dùng đan xen (beats.json `trans_in` / `trans_out`; không ghi → timing.transIn/transOut xoay vòng):
//   slot  mặt thu vào ô, nội dung mở từ ô mặt     blur  mờ nhòe + phóng nhẹ     zoom  zoom xuyên quanh `trans_focus` của cảnh ANIM
//   sweep vệt sáng quét ngang                      grid  lưới ô vuông che rồi mở
// Frame đầu chuyển cảnh vào / frame cuối chuyển cảnh ra = mặt toàn khung y hệt face.mp4 → không có cú cắt khi ghép.
import React, { createContext, useContext } from "react";
import { AbsoluteFill, Easing } from "remotion";
import { TransKind } from "../lib/timing";
import { C, H, W } from "../lib/tokens";

/** Ép kiểu chuyển cảnh (chỉ cho bản xem thử XfDemo); `out` = coi như đoạn sau là FACE. */
export const XfCtx = createContext<{ kindIn?: TransKind; kindOut?: TransKind; forceOut?: boolean }>({});
export const useXf = () => useContext(XfCtx);

const ease = Easing.inOut(Easing.cubic);
const cl = (x: number) => Math.max(0, Math.min(1, x));
export const BG = `radial-gradient(ellipse at 42% 45%, ${C.bgLift} 0%, ${C.bg} 70%)`;
const GX = 16, GY = 9;

/**
 * t: 0 → 1 theo thời gian chuyển cảnh. dir "in" = FACE → ANIM, "out" = ANIM → FACE.
 * face = mặt toàn khung, anim = nền + nội dung + mặt trong ô. Kiểu "slot" do Stage tự dựng (mặt nội suy khung) — không qua đây.
 */
export const XfMix: React.FC<{ kind: TransKind; t: number; dir: "in" | "out"; face: React.ReactNode; anim: React.ReactNode; focus?: [number, number] }> = ({
  kind, t, dir, face, anim, focus,
}) => {
  // zoom vào: không zoom vào mặt (lộ mũi) — chạy ngược kiểu ra: cảnh mới lùi ra từ điểm `focus` của chính nó, mặt nằm dưới
  if (kind === "zoom" && dir === "in") return <XfMix kind="zoom" t={1 - t} dir="out" face={face} anim={anim} focus={focus} />;
  const q = ease(cl(t));
  const [O, I] = dir === "in" ? [face, anim] : [anim, face];
  const fo = focus ?? [W * 0.42, H * 0.45];
  if (kind === "sweep") {
    const x = -0.02 * W + q * 1.04 * W;
    return (
      <AbsoluteFill>
        <AbsoluteFill>{O}</AbsoluteFill>
        <AbsoluteFill style={{ clipPath: `inset(0 ${Math.max(0, W - x)}px 0 0)` }}>{I}</AbsoluteFill>
        <div data-kiem-bo="" style={{ position: "absolute", top: 0, bottom: 0, left: x - 1.5, width: 3, background: "rgba(255,255,255,0.9)",
          boxShadow: "0 0 28px 8px rgba(255,255,255,0.28)", opacity: t > 0 && t < 1 ? 1 : 0 }} />
      </AbsoluteFill>
    );
  }
  if (kind === "grid") {
    const tiles = [];
    for (let j = 0; j < GY; j++) for (let i = 0; i < GX; i++) {
      const d = ((i + j) / (GX + GY - 2)) * 0.5;
      const u = cl((t - d) / 0.5), v = u < 0.5 ? ease(u * 2) : ease(2 - u * 2);
      if (v > 0) tiles.push(<div data-kiem-bo="" key={`${i}-${j}`} style={{ position: "absolute", left: (i * W) / GX, top: (j * H) / GY, width: W / GX, height: H / GY,
        transform: `scale(${v * 1.02})`, background: C.bgLift, boxShadow: `inset 0 0 0 1px rgba(255,255,255,${0.07 * v})` }} />);
    }
    return <AbsoluteFill><AbsoluteFill>{t < 0.5 ? O : I}</AbsoluteFill>{tiles}</AbsoluteFill>;
  }
  // blur / zoom: cảnh ra nằm trên, mờ dần để lộ cảnh vào bên dưới
  let outS: React.CSSProperties, inS: React.CSSProperties;
  if (kind === "zoom") {
    const z = Math.pow(q, 2.2), a = cl((q - 0.45) / 0.55);
    outS = { transformOrigin: `${fo[0]}px ${fo[1]}px`, transform: `scale(${1 + 8 * z})`, filter: `blur(${10 * z}px)`, opacity: 1 - cl((q - 0.5) / 0.35) };
    inS = { transform: `scale(${1.08 - 0.08 * ease(a)})` };
  } else {
    outS = { opacity: 1 - q, filter: `blur(${18 * q}px)`, transform: `scale(${1 - 0.05 * q})` };
    inS = { filter: `blur(${18 * (1 - q)}px)`, transform: `scale(${1.05 - 0.05 * q})` };
  }
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={inS}>{I}</AbsoluteFill>
      <AbsoluteFill style={outS}>{O}</AbsoluteFill>
    </AbsoluteFill>
  );
};
