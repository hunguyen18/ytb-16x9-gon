// b04b (V2 — trước là FACE): "Vậy thì dữ kiện ở đây cụ thể là gì? Thực ra có vô vàn. Khái niệm về dữ kiện hoặc là manh mối mà chúng ta cần
// phải cung cấp cho Claude trong một phiên làm việc với nó."
// Hình: câu hỏi serif "Dữ kiện ở đây cụ thể là gì?"; "vô vàn" → nhiều thẻ nhỏ (dòng xám, không bịa chữ) trôi lơ lửng; "manh mối" → nhãn
// "dữ kiện · manh mối", vài thẻ viền Clay; "cung cấp cho Claude" → các thẻ bay vào ô chat "Phiên làm việc với Claude".
import React from "react";
import { interpolate, random, useCurrentFrame } from "remotion";
import { ClaudeAvatar, p01, Scene } from "../../components/kit";
import { at } from "../../lib/timing";
import { C, F } from "../../lib/tokens";

const ID = "b04b";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const CARDS = Array.from({ length: 16 }, (_, i) => ({
  x: 170 + (i % 6) * 230 + random(`x${i}`) * 80, y: 300 + Math.floor(i / 6) * 135 + random(`y${i}`) * 50,
  w: 150 + random(`w${i}`) * 50, d: random(`d${i}`) * 20, ph: random(`p${i}`) * 6, hot: random(`h${i}`) < 0.35,
}));
export const B04bQuestion: React.FC = () => {
  const f = useCurrentFrame();
  const T = { q: at(ID, "Vậy thì"), many: at(ID, "vô vàn"), clue: at(ID, "manh mối"), give: at(ID, "cung cấp") };
  const pQ = p01(f, T.q, 14), pClue = p01(f, T.clue), pBox = p01(f, T.give - 6, 12);
  const BX = 560, BY = 730, BW = 760, BH = 110;
  return (
    <Scene id={ID} mode="2d" still>
      <div style={{ position: "absolute", left: 0, width: 1640, top: 110, textAlign: "center", opacity: pQ, transform: `translateY(${(1 - pQ) * 10}px)` }}>
        <div style={{ fontFamily: F.serif, fontSize: 64, color: C.text }}>Dữ kiện ở đây cụ thể là gì?</div>
        <div style={{ marginTop: 16, fontSize: 24, letterSpacing: "0.22em", color: C.clay, opacity: pClue }}>DỮ KIỆN · MANH MỐI</div>
      </div>
      {CARDS.map((c, i) => {
        const p = p01(f, T.many + c.d, 12);
        const fly = p01(f, T.give + i * 2, 22);
        const bob = Math.sin(f / 20 + c.ph) * 6;
        const tx = BX + 40 + (i % 8) * 80, ty = BY + 30;
        const x = interpolate(fly, [0, 1], [c.x, tx]), y = interpolate(fly, [0, 1], [c.y + bob, ty]);
        const s = interpolate(fly, [0, 1], [1, 0.3]);
        return (
          <div key={i} style={{ position: "absolute", left: x, top: y, width: c.w, height: 84, borderRadius: 16, transformOrigin: "0 0",
            transform: `scale(${s * (0.7 + 0.3 * p)})`, opacity: p * (1 - 0.9 * interpolate(fly, [0.7, 1], [0, 1], clamp)),
            background: "#1E1E1C", border: `1px solid ${c.hot ? `rgba(217,119,87,${0.25 + 0.6 * pClue})` : "rgba(250,249,245,0.18)"}`,
            boxShadow: "0 20px 50px rgba(0,0,0,0.5)", padding: "20px 18px", display: "flex", flexDirection: "column", gap: 12 }}>
            <div style={{ width: "80%", height: 10, borderRadius: 5, background: "rgba(250,249,245,0.28)" }} />
            <div style={{ width: "55%", height: 10, borderRadius: 5, background: "rgba(250,249,245,0.16)" }} />
          </div>
        );
      })}
      {/* phiên làm việc với Claude */}
      <div style={{ position: "absolute", left: BX, top: BY, width: BW, height: BH, borderRadius: 26, opacity: pBox,
        border: `1px solid rgba(250,249,245,${0.2 + 0.25 * pBox})`, background: "linear-gradient(180deg, #1E1E1C 0%, #181817 100%)",
        boxShadow: "0 30px 90px rgba(0,0,0,0.55)", display: "flex", alignItems: "center", gap: 18, padding: "0 28px" }}>
        <ClaudeAvatar size={56} />
        <div style={{ fontSize: 30, color: C.textDim }}>Phiên làm việc với Claude</div>
      </div>
    </Scene>
  );
};
