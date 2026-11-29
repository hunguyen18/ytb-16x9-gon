// KHO KHỐI HÌNH dùng chung (chủ kênh chốt 16/11) — chỉ KHỐI NHỎ, không có cảnh dựng sẵn.
// Nguồn: video "Mỗi tin nhắn gửi Claude…" v1 (scenes A/B/C) + v2 (components/mh.tsx, scenes S2/S4), đã qua cổng 2.
// LUẬT: số khối lấy từ kho ≤ 50% tổng số khối hình trong video; ≥ 50% còn lại TỰ SÁNG TẠO MỚI (npm run verify đếm).
// Nghĩ cách kể trước, rồi mới xem kho. Mỗi khối export ở đây = 1 "khối kho" khi đếm.
import React from "react";
import { Check, ChevronDown, LoaderCircle, Lock, MousePointer2 } from "lucide-react";
import { Logo } from "../components/brand";
import { C } from "../lib/tokens";
import { INK, Lines, PAPER } from "./tienich";

type Icon = React.FC<{ size?: number; color?: string; strokeWidth?: number }>;

/** HỒ SƠ — tờ giấy ngà có tab nhãn (icon + chữ) phía trên; không có children thì vẽ dòng kẻ văn bản. */
export const Paper: React.FC<{
  x: number; y: number; w: number; h: number; o?: number; rot?: number; tab?: string; TabIcon?: Icon; lines?: number;
  accent?: boolean; dim?: number; scale?: number; children?: React.ReactNode; tabO?: number;
}> = ({ x, y, w, h, o = 1, rot = 0, tab, TabIcon, lines = 6, accent, dim = 0, scale = 1, children, tabO = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, opacity: o, transform: `rotate(${rot}deg) scale(${scale})`, transformOrigin: "50% 50%" }}>
    {tab && (
      <div style={{ position: "absolute", left: 22, top: -46, height: 50, padding: "0 18px", borderRadius: "12px 12px 0 0",
        background: accent ? C.clay : "#D9D5C9", color: accent ? "#fff" : INK, display: "flex", alignItems: "center", gap: 10,
        fontSize: 24, fontWeight: 600, whiteSpace: "nowrap", opacity: tabO }}>
        {TabIcon && <TabIcon size={24} strokeWidth={2} />}{tab}
      </div>
    )}
    <div style={{ position: "absolute", inset: 0, borderRadius: 14, background: PAPER, overflow: "hidden",
      boxShadow: "0 30px 70px rgba(0,0,0,0.55), 0 2px 0 rgba(255,255,255,0.4) inset" }}>
      {children ?? (
        <div style={{ position: "absolute", left: 34, right: 34, top: 40 }}>
          {Array.from({ length: lines }, (_, i) => (
            <div key={i} style={{ height: 12, borderRadius: 6, marginBottom: 22, background: "rgba(43,42,38,0.16)", width: `${[92, 78, 86, 64, 90, 72, 84, 60][i % 8]}%` }} />
          ))}
        </div>
      )}
      <div style={{ position: "absolute", inset: 0, background: `rgba(20,20,19,${0.72 * dim})` }} />
    </div>
  </div>
);

/** Claude: vòng tròn tối có spark chính thức (+ chữ "Claude"). (x, y) = tâm. */
export const ClaudeNode: React.FC<{ x: number; y: number; size?: number; o?: number; label?: boolean; glow?: number }> = ({ x, y, size = 150, o = 1, label = true, glow = 0 }) => (
  <div style={{ position: "absolute", left: x - size / 2, top: y - size / 2, width: size, opacity: o }}>
    <div style={{ width: size, height: size, borderRadius: size / 2, background: "#1E1D1B", border: `2px solid rgba(217,119,87,${0.45 + 0.5 * glow})`,
      boxShadow: `0 0 ${30 + 60 * glow}px rgba(217,119,87,${0.15 + 0.35 * glow})`, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <Logo kind="spark" w={size * 0.56} />
    </div>
    {label && <div style={{ marginTop: 14, textAlign: "center", fontSize: 30, fontWeight: 600, color: C.text }}>Claude</div>}
  </div>
);

/** Ô CHAT — bong bóng tin nhắn. `me` = tin của bạn (sáng hơn, góc nhọn bên phải). `hl` 0→1 = viền cam đang nhắc. */
export const Bubble: React.FC<{ x: number; y: number; w?: number; o?: number; me?: boolean; size?: number; children: React.ReactNode; hl?: number; style?: React.CSSProperties }> = ({
  x, y, w, o = 1, me, size = 32, children, hl = 0, style,
}) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, opacity: o, padding: "18px 26px", borderRadius: 24,
    borderTopRightRadius: me ? 6 : 24, borderTopLeftRadius: me ? 24 : 6,
    background: me ? "rgba(250,249,245,0.16)" : "rgba(250,249,245,0.05)",
    border: `1px solid rgba(250,249,245,${me ? 0.3 : 0.14})`, boxShadow: hl ? `0 0 0 ${3 * hl}px rgba(217,119,87,${0.8 * hl})` : undefined,
    fontSize: size, lineHeight: 1.35, color: C.text, transform: `translateY(${(1 - o) * 18}px)`, ...style }}>
    {children}
  </div>
);

/** Dòng trả lời của Claude: avatar spark + nội dung bên phải. */
export const ClaudeRow: React.FC<{ x: number; y: number; o?: number; children?: React.ReactNode }> = ({ x, y, o = 1, children }) => (
  <div style={{ position: "absolute", left: x, top: y, opacity: o, display: "flex", alignItems: "center", gap: 18 }}>
    <div style={{ width: 52, height: 52, borderRadius: 26, border: "1px solid rgba(250,249,245,0.2)", display: "flex", alignItems: "center", justifyContent: "center" }}>
      <Logo kind="spark" w={30} />
    </div>
    {children}
  </div>
);

/** Cửa sổ ứng dụng tối (khung chat Claude) — 3 chấm + tiêu đề. */
export const Win: React.FC<{ x: number; y: number; w: number; h: number; o?: number; title?: string; live?: number; children?: React.ReactNode; dim?: number }> = ({
  x, y, w, h, o = 1, title, live = 0, children, dim = 0,
}) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, opacity: o, borderRadius: 22, overflow: "hidden",
    background: "linear-gradient(180deg,#1F1E1C,#191817)", border: `1px solid rgba(250,249,245,${0.12 + 0.4 * live})`,
    boxShadow: "0 40px 110px rgba(0,0,0,0.55)", transform: `translateY(${(1 - o) * 20}px)` }}>
    <div style={{ height: 52, display: "flex", alignItems: "center", padding: "0 22px", gap: 9, borderBottom: "1px solid rgba(250,249,245,0.08)" }}>
      {[0, 1, 2].map((i) => <div key={i} style={{ width: 12, height: 12, borderRadius: 6, background: "rgba(250,249,245,0.2)" }} />)}
      {title && <div style={{ marginLeft: 18, fontSize: 22, color: C.textDim, whiteSpace: "nowrap" }}>{title}</div>}
    </div>
    <div style={{ position: "absolute", left: 0, right: 0, top: 52, bottom: 0 }}>{children}</div>
    <div style={{ position: "absolute", inset: 0, background: `rgba(20,20,19,${0.7 * dim})`, pointerEvents: "none" }} />
  </div>
);

/** Con trỏ chuột. `press` 0→1 = đang bấm. */
export const Cursor: React.FC<{ x: number; y: number; o?: number; press?: number }> = ({ x, y, o = 1, press = 0 }) => (
  <div style={{ position: "absolute", left: x, top: y, opacity: o, transform: `scale(${1 - 0.15 * press})`, transformOrigin: "0 0",
    filter: "drop-shadow(0 4px 8px rgba(0,0,0,0.6))" }}>
    <MousePointer2 size={54} color="#141413" fill="#FAF9F5" strokeWidth={1.6} />
  </div>
);

/**
 * NGƯỜI QUE nét mảnh (SVG — đặt trong <svg>; (x, y) = chân). `girl` = tóc dài + váy; `armR`/`armL` = góc giơ tay (độ);
 * `face`: "smile" | "flat" | "none" (chỉ một nét miệng, không vẽ mặt hoạt hình); `lean` nghiêng người; `flip` quay mặt.
 */
export const Stick: React.FC<{ x: number; y: number; s?: number; color?: string; girl?: boolean; armR?: number; armL?: number; o?: number; lean?: number; face?: "smile" | "flat" | "none"; flip?: boolean }> = ({
  x, y, s = 1, color = C.text, girl, armR = 0, armL = 0, o = 1, lean = 0, face = "none", flip,
}) => {
  const arm = (side: 1 | -1, ang: number) => {
    const a = ((20 + ang) * Math.PI) / 180;
    return `M 0 -150 L ${side * Math.sin(a) * 78} ${-150 + Math.cos(a) * 78}`;
  };
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s}) rotate(${lean} 0 0)`} opacity={o} fill="none" stroke={color} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round">
      <circle cx={0} cy={-205} r={34} fill="#141413" />
      {girl && <path d="M -30 -222 C -44 -190 -44 -160 -36 -140 M 30 -222 C 44 -190 44 -160 36 -140" />}
      {face === "smile" && <path d="M -12 -196 Q 0 -186 12 -196" strokeWidth={4} />}
      {face === "flat" && <path d="M -11 -192 L 11 -192" strokeWidth={4} />}
      <path d="M 0 -171 L 0 -70" />
      {girl && <path d="M 0 -95 L -34 -40 L 34 -40 Z" fill="#141413" />}
      <path d={arm(1, armR)} />
      <path d={arm(-1, armL)} />
      <path d="M 0 -70 L -30 0 M 0 -70 L 30 0" />
    </g>
  );
};

/** KHAY — khung viền đứt (hoặc liền, cam khi `accent`) có tiêu đề, để gom các mục vào nhóm. */
export const Tray: React.FC<{ x: number; y: number; w: number; h: number; o?: number; icon?: React.ReactNode; title: string; live?: number; accent?: boolean; children?: React.ReactNode }> = ({ x, y, w, h, o = 1, icon, title, live = 0, accent, children }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, opacity: o, borderRadius: 26, background: "rgba(250,249,245,0.03)",
    border: `2px ${accent ? "solid" : "dashed"} rgba(${accent ? "217,119,87" : "250,249,245"},${0.25 + 0.5 * live})` }}>
    <div style={{ position: "absolute", left: 30, top: 22, display: "flex", alignItems: "center", gap: 14, fontSize: 32, fontWeight: 700, color: C.text, whiteSpace: "nowrap" }}>{icon}{title}</div>
    {children}
  </div>
);

/** Vòng xoay "đang làm". */
export const Spin: React.FC<{ f: number; size?: number; color?: string }> = ({ f, size = 34, color = C.textDim }) => (
  <div style={{ transform: `rotate(${f * 12}deg)`, display: "flex" }}><LoaderCircle size={size} color={color} strokeWidth={2} /></div>
);

/** THẺ TỆP đang tạo: trang giấy có icon + tên + thanh tiến độ (`prog` 1 = xong, dấu tích cam). */
export const FileCard: React.FC<{ x: number; y: number; o?: number; Icon: Icon; name: string; prog: number; color?: string; f: number }> = ({ x, y, o = 1, Icon, name, prog, color = C.clay, f }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 460, height: 400, opacity: o, transform: `translateY(${(1 - o) * 30}px)`,
    borderRadius: 24, background: "linear-gradient(180deg,#22211F,#1A1A18)", border: "1px solid rgba(250,249,245,0.16)", boxShadow: "0 30px 80px rgba(0,0,0,0.5)" }}>
    <div style={{ position: "absolute", left: 40, top: 40, width: 150, height: 190, borderRadius: 14, background: PAPER, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <Icon size={84} color={color} strokeWidth={1.4} />
    </div>
    <div style={{ position: "absolute", left: 220, top: 70, width: 200 }}><Lines n={4} color="rgba(250,249,245,0.18)" widths={[100, 80, 90, 56]} /></div>
    <div style={{ position: "absolute", left: 40, top: 268, fontSize: 30, fontWeight: 600, color: C.text }}>{name}</div>
    <div style={{ position: "absolute", left: 40, right: 40, top: 330, height: 10, borderRadius: 5, background: "rgba(250,249,245,0.1)" }}>
      <div style={{ width: `${prog * 100}%`, height: "100%", borderRadius: 5, background: prog >= 1 ? C.clay : "rgba(250,249,245,0.6)" }} />
    </div>
    <div style={{ position: "absolute", right: 36, top: 262 }}>
      {prog >= 1 ? <Check size={40} color={C.clay} strokeWidth={2.4} /> : <Spin f={f} size={36} />}
    </div>
  </div>
);

/** MENU MODEL kiểu Claude: nút chọn + danh sách thả xuống (`open` 0→1), mục `pick` đang chọn có dấu tích. */
export const ModelMenu: React.FC<{ x: number; y: number; w?: number; o?: number; open?: number; models?: string[]; pick?: number }> = ({
  x, y, w = 600, o = 1, open = 0, models = ["Opus", "Sonnet", "Haiku"], pick = 0,
}) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, opacity: o }}>
    <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "22px 30px", borderRadius: 18,
      background: "#22211F", border: "1px solid rgba(250,249,245,0.25)", fontSize: 36, fontWeight: 600, color: C.text }}>
      <span style={{ display: "flex", alignItems: "center", gap: 16 }}><Logo kind="spark" w={34} /> Claude {models[pick]}</span>
      <ChevronDown size={36} color={C.textDim} />
    </div>
    <div style={{ marginTop: 12, borderRadius: 18, background: "#1E1D1B", border: "1px solid rgba(250,249,245,0.16)", overflow: "hidden",
      height: 100 * models.length * open, opacity: open }}>
      {models.map((m, i) => (
        <div key={m} style={{ display: "flex", alignItems: "center", justifyContent: "space-between", height: 100, padding: "0 30px", fontSize: 34,
          color: i === pick ? C.text : C.textDim, background: i === pick ? "rgba(217,119,87,0.12)" : undefined }}>
          {m}{i === pick && <Check size={36} color={C.clay} strokeWidth={2.2} />}
        </div>
      ))}
    </div>
  </div>
);

/** Ổ KHÓA trên huy hiệu tròn (`shut` 0 = mở, 1 = khóa — cam). Dùng cho "không chỉnh được / bị khóa". (x, y) = tâm. */
export const LockBadge: React.FC<{ x: number; y: number; size?: number; o?: number; shut?: number }> = ({ x, y, size = 120, o = 1, shut = 1 }) => (
  <div style={{ position: "absolute", left: x - size / 2, top: y - size / 2, width: size, height: size, borderRadius: size / 2, opacity: o,
    background: "#1E1D1B", border: `2px solid rgba(217,119,87,${0.25 + 0.6 * shut})`, display: "flex", alignItems: "center", justifyContent: "center",
    transform: `scale(${0.9 + 0.1 * shut})` }}>
    <Lock size={size * 0.5} color={shut > 0.5 ? C.clay : C.textDim} strokeWidth={1.8} />
  </div>
);
