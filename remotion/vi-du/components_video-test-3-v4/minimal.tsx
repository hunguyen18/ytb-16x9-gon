// v4 (02/11): bộ khối giao diện tối giản kiểu motion graphics giới thiệu sản phẩm — phẳng, nét mảnh, nhiều khoảng trống.
// Chiều sâu chỉ kín đáo: nghiêng phối cảnh vài độ + trôi chậm (Tilt), bóng mềm. Không nhân vật, không mặt hoạt hình.
import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { ArrowUp, Sparkles, User } from "lucide-react";
import { C, F } from "../lib/tokens";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Mặt phẳng nghiêng rất nhẹ, trôi chậm suốt đoạn (sin) — người xem không thấy "3D", chỉ thấy khung có chiều sâu. */
export const Tilt: React.FC<{ dur: number; children: React.ReactNode; rx?: number; ry?: number; origin?: string; zoom?: [number, number] }> = ({
  dur, children, rx = 3, ry = -5, origin = "50% 50%", zoom = [1, 1.03],
}) => {
  const f = useCurrentFrame();
  const t = f / Math.max(1, dur);
  const yaw = ry * (1 - 0.45 * t);                       // xoay dần về chính diện
  const pitch = rx + 0.6 * Math.sin(t * Math.PI);
  const s = interpolate(t, [0, 1], zoom);
  return (
    <div style={{ position: "absolute", inset: 0, perspective: 2400, perspectiveOrigin: origin }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: origin, transformStyle: "preserve-3d",
        transform: `rotateX(${pitch}deg) rotateY(${yaw}deg) scale(${s})` }}>
        {children}
      </div>
    </div>
  );
};

/** Cửa sổ ứng dụng phẳng: nền hơi sáng hơn nền, viền 1px, bóng mềm rộng. `live` làm viền sáng lên. */
export const Surface: React.FC<{ style?: React.CSSProperties; live?: number; radius?: number; children?: React.ReactNode }> = ({
  style, live = 0, radius = 24, children,
}) => (
  <div style={{
    position: "absolute", borderRadius: radius, background: "linear-gradient(180deg, #17171C 0%, #121216 100%)",
    border: `1px solid rgba(255,255,255,${0.09 + 0.28 * live})`,
    boxShadow: `0 40px 120px rgba(0,0,0,0.55), 0 0 0 1px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.05)`,
    ...style,
  }}>
    {children}
  </div>
);

/** Avatar tròn nét mảnh: người dùng (icon User) hoặc Claude (Sparkles). */
export const Avatar: React.FC<{ kind: "user" | "ai"; size?: number; live?: number }> = ({ kind, size = 44, live = 0 }) => {
  const Icon = kind === "ai" ? Sparkles : User;
  return (
    <div style={{ width: size, height: size, borderRadius: size / 2, flexShrink: 0, display: "flex", alignItems: "center", justifyContent: "center",
      background: kind === "ai" ? "rgba(255,255,255,0.07)" : "transparent", border: `1px solid rgba(255,255,255,${0.22 + 0.4 * live})` }}>
      <Icon size={size * 0.48} color={C.text} strokeWidth={1.4} />
    </div>
  );
};

/** Các dòng xám đều nhau thay cho chữ (câu trả lời chung chung — không bịa nội dung). Hiện dần từ trái sang. */
export const Lines: React.FC<{ widths: number[]; p: number; h?: number; gap?: number; alpha?: number }> = ({ widths, p, h = 12, gap = 18, alpha = 0.16 }) => (
  <div style={{ display: "flex", flexDirection: "column", gap }}>
    {widths.map((w, i) => {
      const k = interpolate(p * widths.length - i, [0, 1], [0, 1], clamp);
      return <div key={i} style={{ width: w * k, height: h, borderRadius: h / 2, background: `rgba(255,255,255,${alpha})` }} />;
    })}
  </div>
);

/** Nhãn nhỏ dạng viên thuốc, viền mảnh. */
export const Tag: React.FC<{ children: React.ReactNode; style?: React.CSSProperties; live?: number }> = ({ children, style, live = 1 }) => (
  <div style={{ display: "inline-flex", alignItems: "center", gap: 10, height: 44, padding: "0 20px", borderRadius: 22,
    border: `1px solid rgba(255,255,255,${0.18 + 0.3 * live})`, color: C.textDim, fontSize: 24, fontWeight: 500, letterSpacing: "0.02em",
    background: "rgba(10,10,12,0.6)", whiteSpace: "nowrap", ...style }}>
    {children}
  </div>
);

/** Nút gửi tròn nét mảnh; `live` làm đặc trắng. */
export const Send: React.FC<{ live?: number; size?: number }> = ({ live = 0, size = 56 }) => (
  <div style={{ width: size, height: size, borderRadius: size / 2, display: "flex", alignItems: "center", justifyContent: "center",
    background: `rgba(242,243,245,${0.08 + 0.92 * live})`, border: `1px solid rgba(255,255,255,${0.2 * (1 - live)})` }}>
    <ArrowUp size={size * 0.46} color={live > 0.5 ? C.bg : C.textDim} strokeWidth={1.8} />
  </div>
);

/** Tiêu đề góc trên trái: eyebrow nhỏ + serif; `swap` 0→1 đổi sang dòng thứ hai (mờ chéo). */
export const Heading: React.FC<{ eyebrow: string; a: string; b?: string; swap?: number; opacity?: number }> = ({ eyebrow, a, b, swap = 0, opacity = 1 }) => (
  <div style={{ position: "absolute", left: 110, top: 86, opacity }}>
    <div style={{ fontSize: 24, fontWeight: 500, letterSpacing: "0.22em", textTransform: "uppercase", color: C.textDim }}>{eyebrow}</div>
    <div style={{ position: "relative", height: 80, marginTop: 14, fontFamily: F.serif, fontSize: 58, color: C.text }}>
      <div style={{ position: "absolute", whiteSpace: "nowrap", opacity: 1 - swap, transform: `translateY(${-10 * swap}px)` }}>{a}</div>
      {b && <div style={{ position: "absolute", whiteSpace: "nowrap", opacity: swap, transform: `translateY(${10 * (1 - swap)}px)` }}>{b}</div>}
    </div>
  </div>
);
