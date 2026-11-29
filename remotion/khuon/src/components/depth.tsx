// Khối 3D cho bản "3D" (option thứ 2): CSS 3D thật (preserve-3d) — camera xoay quanh, logo đùn khối, khung có độ dày.
// Lưu ý kỹ thuật: opacity < 1 / filter / overflow trên phần tử CHA làm dẹt preserve-3d → mờ dần truyền xuống từng lớp qua prop `o`.
import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { Logo, LogoKind } from "./brand";

const ease = Easing.inOut(Easing.cubic);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Nhóm giữ không gian 3D cho con. */
export const D: React.FC<{ style?: React.CSSProperties; children?: React.ReactNode }> = ({ style, children }) => (
  <div style={{ position: "absolute", transformStyle: "preserve-3d", ...style }}>{children}</div>
);

/**
 * Camera: cả cảnh xoay quanh tâm khung từ góc `from` → `to` (độ, trục Y) + nghiêng X + tiến gần (dolly) suốt đoạn.
 * Không đổi theo nhịp lời — chỉ trôi chậm, có ease.
 */
export const Rig: React.FC<{ dur: number; from: number; to: number; tilt?: [number, number]; dolly?: [number, number]; origin?: [number, number]; children: React.ReactNode }> = ({
  dur, from, to, tilt = [10, 4], dolly = [-260, 0], origin = [960, 540], children,
}) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [0, dur], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const ry = from + (to - from) * t;
  const rx = tilt[0] + (tilt[1] - tilt[0]) * t;
  const z = dolly[0] + (dolly[1] - dolly[0]) * t;
  return (
    <div style={{ position: "absolute", inset: 0, perspective: 1500, perspectiveOrigin: `${origin[0]}px ${origin[1] - 40}px` }}>
      <div style={{ position: "absolute", inset: 0, transformStyle: "preserve-3d", transformOrigin: `${origin[0]}px ${origin[1]}px`,
        transform: `translateZ(${z}px) rotateX(${rx}deg) rotateY(${ry}deg)` }}>
        {children}
      </div>
    </div>
  );
};

/** Logo đùn khối: `layers` bản sao lùi dần theo Z, lớp sau tối đi (cạnh khối); lớp trước = file gốc, đúng màu. */
export const Extrude: React.FC<{ kind: LogoKind; w: number; depth?: number; layers?: number; o?: number; side?: number; style?: React.CSSProperties }> = ({
  kind, w, depth = 40, layers = 16, o = 1, side = 0.42, style,
}) => (
  <D style={style}>
    {Array.from({ length: layers + 1 }, (_, k) => layers - k).map((i) => (
      <div key={i} style={{ position: "absolute", left: 0, top: 0, transform: `translateZ(${-(i * depth) / layers}px)`, opacity: o }}>
        <Logo kind={kind} w={w} style={i === 0 ? undefined : { filter: `brightness(${side + (1 - side) * 0.35 * (1 - i / layers)})` }} />
      </div>
    ))}
  </D>
);

/** Tấm có độ dày (khung cửa sổ / thẻ / điện thoại): mặt trước + các lớp cạnh tối. */
export const Slab: React.FC<{ w: number; h: number; radius?: number; depth?: number; o?: number; live?: number; style?: React.CSSProperties; children?: React.ReactNode }> = ({
  w, h, radius = 24, depth = 26, o = 1, live = 0, style, children,
}) => {
  const n = 10;
  return (
    <D style={{ width: w, height: h, ...style }}>
      {Array.from({ length: n }, (_, k) => n - k).map((i) => (
        <div key={i} style={{ position: "absolute", inset: 0, borderRadius: radius, transform: `translateZ(${-(i * depth) / n}px)`,
          background: i === n ? "rgba(0,0,0,0.5)" : "#2A2A27", opacity: o, boxShadow: i === n ? "0 60px 140px rgba(0,0,0,0.6)" : undefined }} />
      ))}
      <div style={{ position: "absolute", inset: 0, borderRadius: radius, opacity: o, overflow: "hidden",
        background: "linear-gradient(160deg, #222220 0%, #191918 60%, #171716 100%)",
        border: `1px solid rgba(250,249,245,${0.12 + 0.3 * live})`, boxShadow: "inset 0 1px 0 rgba(250,249,245,0.08)" }} />
      <D style={{ inset: 0 }}>{children}</D>
    </D>
  );
};

/** Sàn mờ dưới vật (mặt phẳng nằm ngang, quầng sáng tròn + lưới rất nhạt) → camera xoay thì thấy chiều sâu. */
export const Floor: React.FC<{ y?: number }> = ({ y = 900 }) => (
  <div style={{ position: "absolute", left: 960 - 1600, top: y - 1600, width: 3200, height: 3200, transform: "rotateX(90deg)",
    background: "radial-gradient(circle at center, rgba(250,249,245,0.07) 0%, rgba(250,249,245,0.02) 30%, rgba(0,0,0,0) 55%), " +
      "repeating-linear-gradient(0deg, rgba(250,249,245,0.035) 0 1px, transparent 1px 160px), repeating-linear-gradient(90deg, rgba(250,249,245,0.035) 0 1px, transparent 1px 160px)",
    WebkitMaskImage: "radial-gradient(circle at center, #000 0%, transparent 50%)", maskImage: "radial-gradient(circle at center, #000 0%, transparent 50%)" }} />
);

/** 0 → 1 với ease, dùng chung. */
export const p01 = (f: number, start: number, dur = 16) => interpolate(f, [start, start + dur], [0, 1], { ...clamp, easing: ease });
