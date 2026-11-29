// Khối 2D đời thường: người dùng trước laptop, khung chat, bong bóng, ô nhập tin nhắn, chữ gõ dần theo lời.
import React from "react";
import { interpolate } from "remotion";
import { ArrowUp, Sparkles } from "lucide-react";
import { normWord, SpanWord } from "../lib/timing";
import { C, F } from "../lib/tokens";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Người dùng (nhìn chính diện) ngồi sau laptop. `confused` 0→1: lông mày lệch, miệng méo. */
export const Person: React.FC<{ x: number; y: number; scale?: number; confused?: number; glow?: number }> = ({ x, y, scale = 1, confused = 0, glow = 0 }) => {
  const skin = "#B9BCC4", body = "#5E616A", line = "#2A2B30";
  return (
    <svg width={360 * scale} height={420 * scale} viewBox="0 0 360 420" style={{ position: "absolute", left: x - 180 * scale, top: y - 200 * scale, overflow: "visible" }}>
      {/* thân + vai */}
      <path d="M40 420 C40 300 100 260 180 260 C260 260 320 300 320 420 Z" fill={body} />
      {/* cổ */}
      <rect x={160} y={220} width={40} height={50} rx={12} fill={skin} />
      {/* đầu */}
      <circle cx={180} cy={160} r={82} fill={skin} />
      <path d="M100 150 C100 80 150 70 180 70 C230 70 262 95 262 150 C240 120 200 110 160 118 C130 124 112 135 100 150 Z" fill="#3A3C42" />
      {/* mắt */}
      <circle cx={150} cy={170} r={8} fill={line} />
      <circle cx={210} cy={170} r={8} fill={line} />
      {/* lông mày: lệch khi bối rối */}
      <path d={`M134 ${150 - 4 * confused} Q 150 ${146 - 22 * confused} 166 ${150 - 10 * confused}`} fill="none" stroke={line} strokeWidth={6} strokeLinecap="round" />
      <path d={`M194 ${150 + 2 * confused} L226 ${150 + 4 * confused}`} stroke={line} strokeWidth={6} strokeLinecap="round" />
      {/* miệng: cười nhẹ → méo */}
      <path d={`M156 ${206} Q ${170} ${214 - 16 * confused} ${180} ${208 - 2 * confused} Q ${192} ${202 + 10 * confused} ${204} ${206 - 4 * confused}`}
        stroke={line} strokeWidth={5} fill="none" strokeLinecap="round" />
      {/* laptop (mặt sau nắp) */}
      <path d="M60 300 L300 300 L288 420 L72 420 Z" fill="#2B2D33" stroke={`rgba(255,255,255,${0.18 + 0.4 * glow})`} strokeWidth={2} />
      <circle cx={180} cy={360} r={10} fill={`rgba(255,255,255,${0.25 + 0.5 * glow})`} />
    </svg>
  );
};

/** Dấu "?" nổi lên (bối rối). */
export const QMarks: React.FC<{ x: number; y: number; p: number }> = ({ x, y, p }) => (
  <>
    {[{ dx: -70, dy: 10, s: 64, d: 0 }, { dx: 10, dy: -30, s: 92, d: 0.2 }, { dx: 90, dy: 12, s: 58, d: 0.4 }].map((q, i) => {
      const k = interpolate(p, [q.d, q.d + 0.6], [0, 1], clamp);
      return (
        <div key={i} style={{ position: "absolute", left: x + q.dx - q.s / 3, top: y + q.dy + (1 - k) * 30, fontFamily: F.serif,
          fontSize: q.s, fontWeight: 500, color: C.text, opacity: k }}>?</div>
      );
    })}
  </>
);

/** Avatar Claude (vòng tròn + Sparkles). */
export const AiAvatar: React.FC<{ size?: number }> = ({ size = 52 }) => (
  <div style={{ width: size, height: size, borderRadius: size / 2, background: "rgba(255,255,255,0.12)", border: "1.5px solid rgba(255,255,255,0.3)",
    display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
    <Sparkles size={size * 0.52} color={C.text} strokeWidth={1.8} />
  </div>
);

/** Thanh xám thay cho dòng chữ (câu trả lời chung chung — không bịa nội dung). */
export const Bars: React.FC<{ widths: number[]; p: number; h?: number; gap?: number; color?: string }> = ({ widths, p, h = 16, gap = 16, color = "rgba(255,255,255,0.28)" }) => (
  <div style={{ display: "flex", flexDirection: "column", gap }}>
    {widths.map((w, i) => {
      const k = interpolate(p * widths.length - i, [0, 1], [0, 1], clamp);
      return <div key={i} style={{ width: w * k, height: h, borderRadius: h / 2, background: color }} />;
    })}
  </div>
);

/** Nút gửi tròn có mũi tên; `live` làm sáng. */
export const SendButton: React.FC<{ live?: number; size?: number }> = ({ live = 0, size = 64 }) => (
  <div style={{ width: size, height: size, borderRadius: size / 2, background: `rgba(255,255,255,${0.14 + 0.82 * live})`,
    display: "flex", alignItems: "center", justifyContent: "center", boxShadow: `0 0 ${36 * live}px rgba(255,255,255,${0.35 * live})` }}>
    <ArrowUp size={size * 0.5} color={live > 0.5 ? C.bg : C.text} strokeWidth={2.4} />
  </div>
);

/** Chữ gõ dần theo mốc từng chữ trong lời (span()). `hl`: cụm được khuyên → sáng trắng + nền nhấn khi vừa gõ tới. */
export const TypedText: React.FC<{
  words: SpanWord[]; frame: number; hl?: string[]; cursor?: boolean; capFirst?: boolean;
  color?: string; style?: React.CSSProperties; subtle?: boolean;
}> = ({ words, frame, hl = [], cursor = true, capFirst = false, color = "#A9ACB5", style, subtle = false }) => {
  // đánh dấu chữ thuộc cụm nhấn + mốc bắt đầu cụm
  const hlStart: (number | null)[] = words.map(() => null);
  for (const ph of hl) {
    const t = ph.split(/\s+/).map(normWord);
    for (let i = 0; i + t.length <= words.length; i++) {
      if (t.every((x, k) => normWord(words[i + k].w) === x)) {
        for (let k = 0; k < t.length; k++) hlStart[i + k] = words[i].s;
        break;
      }
    }
  }
  const counts = words.map((w, i) => {
    const end = Math.max(w.s + 3, Math.min(w.e, words[i + 1]?.s ?? w.e) - 1);
    return Math.round(w.w.length * interpolate(frame, [w.s, end], [0, 1], clamp));
  });
  let last = -1;
  counts.forEach((c, i) => { if (c > 0) last = i; });
  const typing = last >= 0 && counts[last] < words[last].w.length;
  const blinkOn = typing || Math.floor(frame / 15) % 2 === 0;
  const Cursor = () => (
    <span style={{ position: "relative", display: "inline-block", width: 0, height: "1em" }}>
      <span style={{ position: "absolute", left: 2, top: "-0.02em", width: 3, height: "1.12em", background: C.text, opacity: cursor && blinkOn ? 1 : 0 }} />
    </span>
  );
  // gom các chữ liền nhau cùng một cụm nhấn thành một khối (nền nhấn liền mạch)
  const groups: number[][] = [];
  words.forEach((_, i) => {
    const g = groups[groups.length - 1];
    if (g && hlStart[i] !== null && hlStart[g[0]] === hlStart[i]) g.push(i); else groups.push([i]);
  });
  const Word = (i: number) => {
    const w = words[i];
    const txt = capFirst && i === 0 ? w.w.charAt(0).toUpperCase() + w.w.slice(1) : w.w;
    const n = counts[i];
    return (
      <React.Fragment key={i}>
        {txt.slice(0, n)}
        {i === last && <Cursor />}
        <span style={{ color: "transparent" }}>{txt.slice(n)}</span>
      </React.Fragment>
    );
  };
  return (
    <div style={{ color, ...style }}>
      {last < 0 && <Cursor />}
      {groups.map((g, gi) => {
        const i0 = g[0];
        const sp = g[g.length - 1] < words.length - 1 ? " " : "";
        const inner = g.map((i, k) => <React.Fragment key={i}>{Word(i)}{k < g.length - 1 ? " " : ""}</React.Fragment>);
        if (hlStart[i0] === null) return <React.Fragment key={gi}>{inner}{sp}</React.Fragment>;
        // nền nhấn bật khi cả cụm vừa gõ xong (tránh khối nền rỗng đi trước con trỏ); chữ đã sáng trắng ngay khi gõ
        const iz = g[g.length - 1];
        const tDone = Math.max(words[iz].s + 3, Math.min(words[iz].e, words[iz + 1]?.s ?? words[iz].e) - 1);
        const on = interpolate(frame, [tDone, tDone + 6], [0, 1], clamp);
        if (subtle) return (
          // v4: nhấn tinh tế — chữ trắng đậm vừa + gạch chân mảnh kéo từ trái sang, không khối nền
          <React.Fragment key={gi}>
            <span style={{ color: C.text, fontWeight: 500, backgroundImage: "linear-gradient(rgba(255,255,255,0.85), rgba(255,255,255,0.85))",
              backgroundRepeat: "no-repeat", backgroundPosition: "0 100%", backgroundSize: `${on * 100}% 2px`, paddingBottom: 2,
              boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone" }}>{inner}</span>
            {sp}
          </React.Fragment>
        );
        return (
          <React.Fragment key={gi}>
            <span style={{ color: C.text, fontWeight: 600, background: `rgba(255,255,255,${0.15 * on})`, borderRadius: 8,
              padding: "0 4px", margin: "0 -4px", boxShadow: `inset 0 -3px 0 rgba(255,255,255,${0.75 * on})`,
              boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone" }}>{inner}</span>
            {sp}
          </React.Fragment>
        );
      })}
    </div>
  );
};
