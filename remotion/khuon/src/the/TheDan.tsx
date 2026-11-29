import React from "react";
import { AbsoluteFill, continueRender, delayRender, Easing, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Bell, MessageCircle, Share2, ThumbsUp } from "lucide-react";

/**
 * THẺ PHỦ (26/11, chủ kênh): thẻ sticker 2D nằm BÊN PHẢI người, ngang đỉnh đầu, trên nền TRONG SUỐT — mặt vẫn toàn khung
 * (the_phu.py phủ clip này lên bản cắt 4K đã khóa, ngoài vùng thẻ điểm ảnh giữ nguyên). Kiểu mẫu chủ kênh gửi: giấy kem viền
 * đậm, bóng chấm bi, băng dính xanh ở góc, nhãn băng cam + dấu tích tròn, hàng ô biểu tượng.
 * Ô biểu tượng hiện đúng lúc nói chữ khóa (f = frame tính từ đầu đoạn, the_phu.py đã trừ LEAD); trước đó là ô nét đứt mờ.
 */
export type TileKind = "like" | "sub" | "share" | "bell" | "comment";
export type TheProps = {
  dur: number;           // số frame của đoạn THẺ
  x: number; y: number;  // góc trên trái của thẻ (hệ 1920×1080)
  s: number;             // tỉ lệ thẻ (1 = rộng 470 px)
  title: string;
  tiles: { k: TileKind; label: string; f: number }[];
};

const PW = 470;
const KEM = "#FBF6EC", MUC = "#2B2A27", CAM = "#D97757", XANH_BANG = "rgba(88,120,168,0.85)";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

if (typeof document !== "undefined" && typeof FontFace !== "undefined") {
  const h = delayRender("font thẻ", { timeoutInMilliseconds: 120000 });
  Promise.all([["BeVietnamPro-Bold.ttf", "700"], ["BeVietnamPro-SemiBold.ttf", "600"]].map(([file, weight]) =>
    new FontFace("Be Vietnam Pro", `url(${staticFile(`fonts/${file}`)}) format("truetype")`, { weight }).load()
      .then((ff) => document.fonts.add(ff))))
    .then(() => continueRender(h))
    .catch((e) => { console.error("!! không nạp được font (the_phu.py truyền --public-dir=assets?)", e); continueRender(h); });
}

/** Bóng chấm bi lệch xuống phải (như mẫu). */
const ChamBi: React.FC<{ r: number }> = ({ r }) => (
  <div style={{ position: "absolute", inset: 0, transform: "translate(9px, 10px)", borderRadius: r,
    backgroundImage: `radial-gradient(${MUC} 1.4px, transparent 1.6px)`, backgroundSize: "6px 6px", opacity: 0.55 }} />
);

const Icon: React.FC<{ k: TileKind; on: boolean }> = ({ k, on }) => {
  const c = on ? "#fff" : MUC;
  const sw = 2.6;
  if (k === "sub") {
    return (
      <div style={{ display: "flex", alignItems: "center", gap: 6, background: on ? "#E5332A" : "transparent",
        border: on ? "none" : `2.5px solid ${MUC}`, borderRadius: 10, padding: "6px 10px" }}>
        <svg width={18} height={18} viewBox="0 0 18 18"><path d="M5 3 L15 9 L5 15 Z" fill={on ? "#fff" : MUC} /></svg>
        <span style={{ fontWeight: 700, fontSize: 17, color: on ? "#fff" : MUC, whiteSpace: "nowrap" }}>Đăng ký</span>
      </div>
    );
  }
  const P = { like: ThumbsUp, share: Share2, bell: Bell, comment: MessageCircle }[k];
  return <P size={40} color={c} strokeWidth={sw} fill={on && k === "like" ? "rgba(255,255,255,0.25)" : "none"} />;
};

export const TheDan: React.FC<TheProps> = ({ dur, x, y, s, title, tiles }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const vao = spring({ frame: f, fps, config: { damping: 13, stiffness: 140, mass: 0.8 } });
  const ra = interpolate(f, [dur - 10, dur - 1], [1, 0], clamp);
  const n = Math.max(1, tiles.length);
  const tw = Math.min(124, (PW - 36 - (n - 1) * 12) / n);
  const coTile = tiles.length > 0;
  const H = coTile ? 214 : 104;

  return (
    <AbsoluteFill style={{ background: "transparent", fontFamily: "'Be Vietnam Pro', sans-serif" }}>
      <div style={{
        position: "absolute", left: x, top: y, width: PW, height: H, transformOrigin: "100% 0%",
        transform: `scale(${s * (0.82 + 0.18 * vao) * (0.96 + 0.04 * ra)}) rotate(${-1.6 + 1.6 * (1 - vao)}deg) translateY(${-24 * (1 - vao)}px)`,
        opacity: Math.min(1, vao * 1.4) * ra,
      }}>
        <ChamBi r={16} />
        <div style={{ position: "absolute", inset: 0, background: KEM, border: `3px solid ${MUC}`, borderRadius: 16 }} />
        {/* băng dính xanh góc trên phải */}
        <div style={{ position: "absolute", right: 34, top: -16, width: 92, height: 26, background: XANH_BANG,
          transform: "rotate(6deg)", borderRadius: 2, boxShadow: "0 1px 0 rgba(0,0,0,0.15)" }} />
        {/* hàng tiêu đề: dấu tích tròn + nhãn băng cam */}
        <div style={{ position: "absolute", left: 18, top: 20, right: 18, height: 56, display: "flex", alignItems: "center", gap: 12 }}>
          <div style={{ width: 48, height: 48, flex: "0 0 48px", borderRadius: 24, border: `3px solid ${MUC}`, background: "#fff",
            display: "flex", alignItems: "center", justifyContent: "center" }}>
            <svg width={26} height={26} viewBox="0 0 26 26">
              <path d="M5 13.5 L10.5 19 L21 7.5" fill="none" stroke={MUC} strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round"
                strokeDasharray={30} strokeDashoffset={30 * (1 - interpolate(f, [8, 22], [0, 1], clamp))} />
            </svg>
          </div>
          <div style={{ background: CAM, padding: "7px 14px", transform: "rotate(-1deg)", boxShadow: `3px 3px 0 ${MUC}`,
            fontWeight: 700, fontSize: 27, color: MUC, letterSpacing: 0.5, whiteSpace: "nowrap", overflow: "hidden",
            textOverflow: "ellipsis", maxWidth: PW - 36 - 60,
            clipPath: `inset(0 ${100 * (1 - interpolate(f, [4, 18], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) }))}% 0 0)` }}>
            {title}
          </div>
        </div>
        {/* hàng ô biểu tượng */}
        {coTile && (
          <div style={{ position: "absolute", left: 18, right: 18, top: 94, height: 100, display: "flex", gap: 12, justifyContent: "center" }}>
            {tiles.map((t, i) => {
              const p = spring({ frame: f - t.f, fps, config: { damping: 9, stiffness: 170, mass: 0.7 } });
              const on = f >= t.f;
              const no = interpolate(f - t.f, [0, 12], [0, 1], clamp);
              return (
                <div key={i} style={{ position: "relative", width: tw, height: 100 }}>
                  {/* ô chờ (nét đứt mờ) */}
                  <div style={{ position: "absolute", inset: 0, borderRadius: 12, border: `2.5px dashed rgba(43,42,39,0.35)`,
                    opacity: 1 - p }} />
                  {on && <>
                    <div style={{ position: "absolute", inset: 0, transform: `scale(${p}) rotate(${(1 - p) * -10}deg)` }}>
                      <ChamBi r={12} />
                      <div style={{ position: "absolute", inset: 0, borderRadius: 12, border: `3px solid ${MUC}`,
                        background: t.k === "sub" ? "#fff" : CAM, display: "flex", flexDirection: "column",
                        alignItems: "center", justifyContent: "center", gap: 6 }}>
                        <Icon k={t.k} on={t.k !== "sub"} />
                        {t.k !== "sub" && <span style={{ fontWeight: 700, fontSize: 16, color: "#fff" }}>{t.label}</span>}
                      </div>
                    </div>
                    {/* tia bung khi ô hiện */}
                    <svg width={tw + 60} height={160} style={{ position: "absolute", left: -30, top: -30, opacity: 1 - no }}>
                      {Array.from({ length: 8 }, (_, j) => {
                        const a = (j / 8) * Math.PI * 2, r0 = 46 + 18 * no, r1 = 56 + 30 * no;
                        const cx = tw / 2 + 30, cy = 80;
                        return <line key={j} x1={cx + Math.cos(a) * r0} y1={cy + Math.sin(a) * r0} x2={cx + Math.cos(a) * r1}
                          y2={cy + Math.sin(a) * r1} stroke={j % 2 ? CAM : MUC} strokeWidth={3} strokeLinecap="round" />;
                      })}
                    </svg>
                  </>}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};
