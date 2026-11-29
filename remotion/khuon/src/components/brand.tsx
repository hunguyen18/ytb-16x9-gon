// Logo CHÍNH THỨC từ press kit Anthropic (anthropic.com/press-kit) — dùng nguyên file SVG, không vẽ lại, không đổi màu.
import React from "react";
import { Img, staticFile } from "remotion";

const LOGO = {
  claude: { src: "brand/claude-logo-ivory.svg", ratio: 9156 / 2000 },     // spark Clay #D97757 + chữ Ivory #FAF9F5
  // 2 path của CHÍNH file Claude logo - Ivory tách ra (cùng viewBox, không sửa hình) → chồng khít = logo gốc; dùng cho bản 3D (spark đùn khối)
  claudeWordmark: { src: "brand/claude-logo-ivory_wordmark-only.svg", ratio: 9156 / 2000 },
  claudeSparkOnly: { src: "brand/claude-logo-ivory_spark-only.svg", ratio: 9156 / 2000 },
  anthropic: { src: "brand/anthropic-logo-ivory.svg", ratio: 590 / 68 },  // chữ Ivory #FAF9F5
  spark: { src: "brand/claude-spark-clay.svg", ratio: 1 },                // Clay #D97757
  icon: { src: "brand/claude-icon-rounded.svg", ratio: 1 },               // icon ứng dụng Claude
};
export type LogoKind = keyof typeof LOGO;

/** Logo theo chiều rộng `w` (giữ đúng tỉ lệ file gốc). */
export const Logo: React.FC<{ kind: LogoKind; w: number; style?: React.CSSProperties }> = ({ kind, w, style }) => (
  <Img src={staticFile(LOGO[kind].src)} style={{ width: w, height: w / LOGO[kind].ratio, display: "block", ...style }} />
);
