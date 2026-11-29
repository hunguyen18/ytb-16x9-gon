import React from "react";
import { C } from "../lib/tokens";

/** Nhãn nhỏ in hoa (eyebrow) — "TÍNH NĂNG 01", "VÍ DỤ". */
export const Eyebrow: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ fontSize: 26, fontWeight: 600, letterSpacing: "0.16em", textTransform: "uppercase", color: C.textDim, ...style }}>
    {children}
  </div>
);

/** Thẻ / cửa sổ bo góc nền tối gần đục, viền mảnh; `live` 0→1 làm viền sáng lên. */
export const Panel: React.FC<{ live?: number; style?: React.CSSProperties; children?: React.ReactNode }> = ({ live = 0, style, children }) => (
  <div style={{
    background: C.panel, borderRadius: 22,
    border: `1.5px solid rgba(255,255,255,${0.10 + 0.35 * live})`,
    boxShadow: `0 0 ${28 * live}px rgba(255,255,255,${0.10 * live}), 0 18px 50px rgba(0,0,0,0.45)`,
    ...style,
  }}>
    {children}
  </div>
);

/** Ô icon bo tròn. */
export const IconBox: React.FC<{ size?: number; live?: number; children: React.ReactNode }> = ({ size = 64, live = 0, children }) => (
  <div style={{
    width: size, height: size, borderRadius: size * 0.3, flexShrink: 0,
    background: `rgba(255,255,255,${0.06 + 0.10 * live})`, border: `1.5px solid rgba(255,255,255,${0.12 + 0.3 * live})`,
    display: "flex", alignItems: "center", justifyContent: "center", color: C.text,
  }}>
    {children}
  </div>
);
