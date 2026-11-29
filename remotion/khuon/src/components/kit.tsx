// Bộ khối dùng chung cho 2 bản: mỗi cảnh viết MỘT lần, chạy 2 chế độ (user duyệt 1 trong 2):
//   "2d" — giao diện phẳng tối giản (style_youtube.md): Tilt nghiêng kín đáo, khung Surface.
//   "3d" — CSS 3D thật: camera xoay quanh (Rig), khung có độ dày (Slab), các lớp tách theo chiều sâu (Z), logo đùn khối.
// Lưu ý 3D: opacity/filter/overflow trên phần tử CHA làm dẹt preserve-3d → chỉ đặt opacity ở lá (khối phẳng), không ở nhóm Z.
import React, { createContext, useContext } from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { Check, User, X } from "lucide-react";
import { Logo, LogoKind } from "./brand";
import { D, Extrude, Floor, Rig, Slab } from "./depth";
import { Stage } from "./Stage";
import { durationFrames } from "../lib/timing";
import { C, CONTENT, F } from "../lib/tokens";

export type Mode = "2d" | "3d";
const ModeCtx = createContext<Mode>("2d");
/** V2 (user 11/11): khung đứng yên — không nghiêng/xoay/trôi, khung chỉ hiện bằng mờ dần. */
const StillCtx = createContext(false);
export const useMode = () => useContext(ModeCtx);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.inOut(Easing.cubic);
/** Hệ số tách lớp theo chiều sâu ở bản 3D. */
const ZK = 1.7;

/** 0 → 1 mượt từ frame `start` trong `dur` frame. */
export const p01 = (f: number, start: number, dur = 14) => interpolate(f, [start, start + dur], [0, 1], { ...clamp, easing: ease });

/** Nghiêng phẳng kín đáo cho bản 2D (giống minimal.tsx của video-test-3-v4). */
const Tilt: React.FC<{ dur: number; children: React.ReactNode }> = ({ dur, children }) => {
  const f = useCurrentFrame();
  const t = f / Math.max(1, dur);
  return (
    <div style={{ position: "absolute", inset: 0, perspective: 2400, perspectiveOrigin: `${CONTENT.cx}px 470px` }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: `${CONTENT.cx}px 470px`,
        transform: `rotateX(${2 + 0.5 * Math.sin(t * Math.PI)}deg) rotateY(${-3 * (1 - 0.45 * t)}deg) scale(${1 + 0.025 * t})` }}>
        {children}
      </div>
    </div>
  );
};

/** Khung cảnh: Stage (nền + mặt trong ô + chuyển cảnh) + Tilt (2D) hoặc Rig camera xoay (3D). `orbit` = góc camera đầu → cuối (3D). */
export const Scene: React.FC<{ id: string; mode: Mode; orbit?: [number, number]; floor?: number; still?: boolean; children: React.ReactNode }> = ({
  id, mode, orbit = [-14, 4], floor = 900, still = false, children,
}) => {
  const dur = durationFrames(id);
  return (
    <ModeCtx.Provider value={mode}>
      <StillCtx.Provider value={still}>
      <Stage id={id}>
        {still ? <div style={{ position: "absolute", inset: 0 }}>{children}</div> : mode === "2d" ? <Tilt dur={dur}>{children}</Tilt> : (
          <Rig dur={dur} from={orbit[0] * 1.45} to={orbit[1] * 1.3} tilt={[13, 6]} dolly={[-300, -20]} origin={[CONTENT.cx, 470]}>
            <Floor y={floor} />
            {children}
          </Rig>
        )}
      </Stage>
      </StillCtx.Provider>
    </ModeCtx.Provider>
  );
};

/** Lớp đặt ở độ sâu z (chỉ có tác dụng ở 3D). Con nên là khối phẳng (opacity đặt ở con). */
export const Z: React.FC<{ z?: number; style?: React.CSSProperties; children?: React.ReactNode }> = ({ z = 0, style, children }) => {
  const mode = useMode();
  if (mode === "2d") return <div style={{ position: "absolute", ...style }}>{children}</div>;
  return <D style={{ ...style, transform: `translateZ(${z * ZK}px) ${style?.transform ?? ""}` }}>{children}</D>;
};

/** Khung ứng dụng / thẻ: 2D = mặt phẳng viền mảnh; 3D = tấm có độ dày. `p` = mức hiện (0→1), `live` = viền sáng. */
export const Panel: React.FC<{ x: number; y: number; w: number; h: number; p?: number; live?: number; radius?: number; z?: number; children?: React.ReactNode }> = ({
  x, y, w, h, p = 1, live = 0, radius = 24, z = 0, children,
}) => {
  const mode = useMode();
  const still = useContext(StillCtx);
  if (mode === "2d") {
    return (
      <div style={{ position: "absolute", left: x, top: y, width: w, height: h, borderRadius: radius, opacity: p,
        transform: still ? undefined : `translateY(${(1 - p) * 24}px)`, background: "linear-gradient(180deg, #1E1E1C 0%, #181817 100%)",
        border: `1px solid rgba(250,249,245,${0.09 + 0.28 * live})`,
        boxShadow: "0 40px 120px rgba(0,0,0,0.55), 0 0 0 1px rgba(0,0,0,0.4), inset 0 1px 0 rgba(250,249,245,0.05)" }}>
        {children}
      </div>
    );
  }
  return (
    <D style={{ left: x, top: y, width: w, height: h, transform: `translateZ(${z * ZK - 360 * (1 - p)}px) translateY(${(1 - p) * 30}px)` }}>
      <Slab w={w} h={h} radius={radius} depth={34} o={Math.min(1, p * 1.6)} live={live}>
        {/* đang hiện dần (p < 1): gói phẳng để mờ cùng khung; hiện đủ: giữ 3D cho con */}
        {p < 1
          ? <div style={{ position: "absolute", inset: 0, transform: "translateZ(2px)", opacity: Math.max(0, p * 1.4 - 0.4) }}>{children}</div>
          : <D style={{ left: 0, top: 0, width: w, height: h, transform: "translateZ(2px)" }}>{children}</D>}
      </Slab>
    </D>
  );
};

/** Logo chính thức: 2D = phẳng; 3D = đùn khối. Opacity theo `o`. */
export const BrandLogo: React.FC<{ kind: LogoKind; w: number; o?: number; depth?: number }> = ({ kind, w, o = 1, depth = 18 }) => {
  const mode = useMode();
  if (mode === "2d") return <div style={{ opacity: o }}><Logo kind={kind} w={w} /></div>;
  return <Extrude kind={kind} w={w} depth={depth} layers={10} o={o} />;
};

/** Nhãn viên thuốc có icon (lucide). `live` sáng lên khi đang được nhắc. */
export const Chip: React.FC<{ icon?: React.ReactNode; label: string; p: number; live?: number; size?: number; accent?: boolean; style?: React.CSSProperties }> = ({
  icon, label, p, live = 1, size = 30, accent, style,
}) => (
  <div style={{ display: "inline-flex", alignItems: "center", gap: 14, height: size * 2.1, padding: `0 ${size * 0.95}px`, borderRadius: size * 1.05,
    border: `1px solid ${accent ? `rgba(217,119,87,${0.35 + 0.5 * live})` : `rgba(250,249,245,${0.16 + 0.34 * live})`}`,
    background: accent ? "rgba(217,119,87,0.10)" : "rgba(28,28,26,0.92)", color: `rgba(250,249,245,${0.55 + 0.45 * live})`,
    fontSize: size, fontWeight: 500, whiteSpace: "nowrap", opacity: p, transform: `translateY(${(1 - p) * 16}px)`, ...style }}>
    {icon}{label}
  </div>
);

/** Tiêu đề góc trên trái: nhãn nhỏ in hoa + dòng serif. */
export const Heading: React.FC<{ eyebrow?: string; title: string; p: number; x?: number; y?: number }> = ({ eyebrow, title, p, x = 110, y = 80 }) => (
  <div style={{ position: "absolute", left: x, top: y, opacity: p, transform: `translateY(${(1 - p) * 10}px)` }}>
    {eyebrow && <div style={{ fontSize: 24, fontWeight: 500, letterSpacing: "0.22em", textTransform: "uppercase", color: C.clay, whiteSpace: "nowrap" }}>{eyebrow}</div>}
    <div style={{ marginTop: eyebrow ? 12 : 0, fontFamily: F.serif, fontSize: 56, color: C.text, whiteSpace: "nowrap" }}>{title}</div>
  </div>
);

/** Dấu ✓ / ✗ tròn. */
export const Mark: React.FC<{ ok: boolean; p: number; size?: number }> = ({ ok, p, size = 48 }) => (
  <div style={{ width: size, height: size, borderRadius: size / 2, flexShrink: 0, display: "flex", alignItems: "center", justifyContent: "center",
    background: ok ? "rgba(217,119,87,0.16)" : "rgba(250,249,245,0.06)", border: `1px solid ${ok ? "rgba(217,119,87,0.7)" : "rgba(250,249,245,0.3)"}`,
    opacity: p, transform: `scale(${0.6 + 0.4 * p})` }}>
    {ok ? <Check size={size * 0.55} color={C.clay} strokeWidth={2} /> : <X size={size * 0.55} color={C.textDim} strokeWidth={2} />}
  </div>
);

/** Avatar Claude = spark chính thức (màu Clay) trong vòng tròn mảnh; người dùng = vòng tròn icon. */
export const ClaudeAvatar: React.FC<{ size?: number }> = ({ size = 52 }) => (
  <div style={{ width: size, height: size, borderRadius: size / 2, flexShrink: 0, display: "flex", alignItems: "center", justifyContent: "center",
    background: "rgba(250,249,245,0.05)", border: "1px solid rgba(250,249,245,0.18)" }}>
    <Logo kind="spark" w={size * 0.6} />
  </div>
);

/** Chữ gõ dần theo mốc từng từ (span() của timing.ts) — chữ chưa nói thì chưa hiện. */
export const Typed: React.FC<{ words: { w: string; s: number }[]; f: number; caret?: boolean }> = ({ words, f, caret = true }) => {
  const shown = words.filter((w) => f >= w.s);
  const blink = caret && Math.floor(f / 8) % 2 === 0;
  return <>{shown.map((w) => w.w).join(" ")}<span style={{ opacity: blink ? 0.9 : 0, color: C.textDim }}>|</span></>;
};

/**
 * V2 (user 11/11): khối 3D NẰM TRONG khung phẳng đứng yên — mỗi khối có phối cảnh riêng: lật dựng lên khi hiện, có độ dày
 * (các lớp cạnh lùi theo Z), lắc nhẹ quanh trục để thấy khối, bóng đổ mềm phía dưới. Kích thước cố định (w × h) → không tràn khung.
 */
export const Pop3D: React.FC<{ p: number; w: number; h: number; radius?: number; seed?: number; accent?: boolean; style?: React.CSSProperties; children?: React.ReactNode }> = ({
  p, w, h, radius = 20, seed = 0, accent, style, children,
}) => {
  const f = useCurrentFrame();
  const n = 7, depth = 14;
  const rx = -65 * (1 - p) + 8 + 3 * Math.sin(f / 23 + seed);
  const ry = -9 + 6 * Math.sin(f / 31 + seed * 1.7);
  const o = Math.min(1, p * 1.8);
  const edge = accent ? "#5A3426" : "#2C2C29";
  return (
    <div style={{ position: "absolute", width: w, height: h, perspective: 900, ...style }}>
      {/* bóng đổ mềm */}
      <div style={{ position: "absolute", left: w * 0.08, right: w * 0.08, top: h * 0.62, height: h * 0.5, borderRadius: "50%",
        background: "rgba(0,0,0,0.55)", filter: "blur(18px)", opacity: o * 0.9 }} />
      <div style={{ position: "absolute", inset: 0, transformStyle: "preserve-3d", transformOrigin: "50% 100%",
        transform: `rotateX(${rx}deg) rotateY(${ry}deg)` }}>
        {Array.from({ length: n }, (_, k) => n - k).map((i) => (
          <div key={i} style={{ position: "absolute", inset: 0, borderRadius: radius, background: edge, opacity: o, transform: `translateZ(${-(i * depth) / n}px)` }} />
        ))}
        <div style={{ position: "absolute", inset: 0, borderRadius: radius, opacity: o,
          background: accent ? "linear-gradient(160deg, #3A2620 0%, #2A1D18 100%)" : "linear-gradient(160deg, #2B2B28 0%, #21211F 100%)",
          border: `1px solid ${accent ? "rgba(217,119,87,0.75)" : "rgba(250,249,245,0.22)"}`, boxShadow: "inset 0 1px 0 rgba(250,249,245,0.10)",
          display: "flex", alignItems: "center", justifyContent: "center", gap: 14, color: C.text }}>
          {children}
        </div>
      </div>
    </div>
  );
};

/** Avatar người dùng: vòng tròn sáng + icon người. */
export const UserAvatar: React.FC<{ size?: number }> = ({ size = 52 }) => (
  <div style={{ width: size, height: size, borderRadius: size / 2, flexShrink: 0, display: "flex", alignItems: "center", justifyContent: "center",
    background: "rgba(250,249,245,0.92)" }}>
    <User size={size * 0.55} color="#141413" strokeWidth={1.8} />
  </div>
);

/**
 * Tin nhắn người dùng (V2): bên phải, có avatar + nhãn "BẠN", bong bóng sáng hơn hẳn tin của Claude → nhìn là biết ai nói.
 * Toạ độ: `right`/`top` trong khung chat.
 */
export const UserMsg: React.FC<{ right?: number; top: number; o?: number; maxWidth?: number; children: React.ReactNode; extra?: React.ReactNode }> = ({
  right = 40, top, o = 1, maxWidth = 860, children, extra,
}) => (
  <div style={{ position: "absolute", right, top, display: "flex", alignItems: "flex-start", gap: 16, opacity: o }}>
    <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-end", gap: 8 }}>
      <div style={{ fontSize: 20, letterSpacing: "0.2em", color: C.textDim }}>BẠN</div>
      <div style={{ maxWidth, padding: "20px 28px", borderRadius: 26, borderTopRightRadius: 8, background: "rgba(250,249,245,0.16)",
        border: "1px solid rgba(250,249,245,0.28)", fontSize: 36, color: C.text }}>{children}</div>
      {extra}
    </div>
    <div style={{ marginTop: 30 }}><UserAvatar size={56} /></div>
  </div>
);

/** Nhãn "CLAUDE" + avatar spark (bên trái) cho tin của Claude. */
export const ClaudeTag: React.FC<{ size?: number }> = ({ size = 56 }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
    <ClaudeAvatar size={size} />
    <div style={{ fontSize: 20, letterSpacing: "0.2em", color: C.textDim }}>CLAUDE</div>
  </div>
);
