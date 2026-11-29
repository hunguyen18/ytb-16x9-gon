// Tiện ích nhỏ dùng chung (KHÔNG tính là khối hình khi đếm luật kho ≤ 50%): hằng số, hàm nội suy, chữ nhãn / tiêu đề, vạch chữ giả.
import React from "react";
import { interpolate } from "remotion";
import { C, F } from "../lib/tokens";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
/** Giá trị nhấp nháy nhẹ (đang được nhắc): 0 → 1 → 0,35. */
export const pulse = (f: number, start: number, len = 40) => interpolate(f, [start, start + 8, start + len], [0, 1, 0.35], clamp);
export const PAPER = "#EFECE3";
export const INK = "#2B2A26";

/** Vạch chữ giả (thay cho đoạn văn) trong bong bóng / giấy. */
export const Lines: React.FC<{ n: number; color?: string; widths?: number[]; h?: number; gap?: number }> = ({ n, color = "rgba(250,249,245,0.28)", widths = [100, 86, 64], h = 12, gap = 14 }) => (
  <div>{Array.from({ length: n }, (_, i) => <div key={i} style={{ height: h, borderRadius: h / 2, background: color, width: `${widths[i % widths.length]}%`, marginTop: i ? gap : 0 }} />)}</div>
);

/** Nhãn nhỏ in hoa. */
export const Eyebrow: React.FC<{ x: number; y: number; o?: number; children: React.ReactNode; color?: string; size?: number }> = ({ x, y, o = 1, children, color = C.clay, size = 24 }) => (
  <div style={{ position: "absolute", left: x, top: y, opacity: o, fontSize: size, fontWeight: 600, letterSpacing: "0.2em", textTransform: "uppercase", color, whiteSpace: "nowrap" }}>{children}</div>
);

/** Tiêu đề serif. */
export const Title: React.FC<{ x: number; y: number; o?: number; size?: number; children: React.ReactNode; center?: boolean; w?: number }> = ({ x, y, o = 1, size = 56, children, center, w }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, opacity: o, fontFamily: F.serif, fontSize: size, color: C.text, whiteSpace: "nowrap",
    textAlign: center ? "center" : undefined, transform: `translateY(${(1 - o) * 12}px)` }}>{children}</div>
);
