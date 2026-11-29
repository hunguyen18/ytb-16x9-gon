// b03 — "Nó sẽ dựa vào các manh mối mà bạn cho. Cụ thể ở đây là trời mưa và dự đoán từng chữ tiếp theo. Ví dụ trời mưa thì tôi sẽ cần
// mang ô, áo mưa, ô tô hay là bút chì để đưa ra được câu trả lời phù hợp. Claude nó sẽ suy luận dựa trên thuật toán …"
// Hình: tin nhắn cũ, cụm "trời mưa" sáng lên = manh mối; Claude viết tiếp "Trời mưa thì tôi sẽ cần mang …" → 4 chữ ứng viên hiện
// đúng lúc nói; tới "suy luận": ô / áo mưa ✓ (phù hợp), ô tô / bút chì ✗ mờ đi.
import React from "react";
import { useCurrentFrame } from "remotion";
import { ClaudeAvatar, Mark, Mode, p01, Panel, Scene, Typed, Z } from "../components/kit";
import { at, span } from "../lib/timing";
import { C } from "../lib/tokens";

const ID = "b03";
const CANDS = [{ k: "ô", ok: true, a: "ô" }, { k: "áo mưa", ok: true, a: "áo mưa" }, { k: "ô tô", ok: false, a: "ô tô" }, { k: "bút chì", ok: false, a: "bút chì" }];
export const B03Predict: React.FC<{ mode?: Mode }> = ({ mode = "2d" }) => {
  const f = useCurrentFrame();
  const T = { clue: at(ID, "manh mối"), rain: at(ID, "trời mưa"), predict: at(ID, "dự đoán"), infer: at(ID, "suy luận") };
  const typed = span(ID, "trời mưa", "mang", 2).map((w, i) => (i === 0 ? { ...w, w: "Trời" } : w));
  const pClue = p01(f, T.clue), pRain = p01(f, T.rain, 10), pPred = p01(f, T.predict), pInfer = p01(f, T.infer, 16);
  const tCand = CANDS.map((c) => at(ID, c.a, c.a === "ô" ? 1 : 1));
  return (
    <Scene id={ID} mode={mode} orbit={[12, -4]} floor={880}>
      <Panel x={160} y={110} w={1340} h={720}>
        <div style={{ position: "absolute", left: 40, top: 34, fontSize: 24, letterSpacing: "0.2em", color: C.textDim }}>CHAT</div>
        <div style={{ position: "absolute", left: 0, right: 0, top: 86, height: 1, background: C.line }} />
        <div style={{ position: "absolute", right: 40, top: 120, padding: "22px 30px", borderRadius: 28, borderBottomRightRadius: 8,
          background: "rgba(250,249,245,0.08)", border: `1px solid ${C.line}`, fontSize: 38, color: C.textDim, whiteSpace: "nowrap" }}>
          Hôm nay <span style={{ color: `rgba(250,249,245,${0.6 + 0.4 * pRain})`, borderBottom: `3px solid rgba(217,119,87,${pRain})`, paddingBottom: 2 }}>trời mưa</span> thì tôi cần phải mang gì?
        </div>
        {/* Claude viết tiếp — gõ đúng lời */}
        <div style={{ position: "absolute", left: 40, top: 270, display: "flex", alignItems: "center", gap: 22, opacity: pPred }}>
          <ClaudeAvatar size={60} />
          <div style={{ fontSize: 38, color: C.text }}><Typed words={typed} f={f} caret={false} /> <span style={{ color: C.clay }}>…</span></div>
        </div>
      </Panel>
      {/* "manh mối" — nhãn chỉ vào cụm trời mưa */}
      <Z z={90} style={{ left: 760, top: 40 }}>
        <div style={{ opacity: pClue, display: "flex", alignItems: "center", gap: 12, fontSize: 26, letterSpacing: "0.18em", color: C.clay,
          transform: `translateY(${(1 - pClue) * 10}px)` }}>MANH MỐI ↓</div>
      </Z>
      {/* chữ ứng viên tiếp theo */}
      {CANDS.map((c, i) => {
        const p = p01(f, tCand[i], 10);
        const dim = c.ok ? 1 : 1 - 0.6 * pInfer;
        return (
          <Z key={c.k} z={70 + i * 25} style={{ left: 240 + i * 300, top: 470 }}>
            <div style={{ width: 260, height: 150, borderRadius: 22, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 14,
              background: "rgba(28,28,26,0.95)", border: `1px solid ${c.ok ? `rgba(217,119,87,${0.25 + 0.6 * pInfer})` : "rgba(250,249,245,0.2)"}`,
              boxShadow: "0 30px 80px rgba(0,0,0,0.5)", opacity: p * dim, transform: `translateY(${(1 - p) * 18}px)` }}>
              <div style={{ fontSize: 46, fontWeight: 600, color: C.text }}>{c.k}</div>
              <div style={{ height: 48 }}><Mark ok={c.ok} p={pInfer} size={44} /></div>
            </div>
          </Z>
        );
      })}
      <Z z={60} style={{ left: 240, top: 660 }}>
        <div style={{ fontSize: 30, color: C.textDim, opacity: pInfer }}>Claude suy luận → câu trả lời phù hợp nhất</div>
      </Z>
    </Scene>
  );
};
export const B03Predict3D: React.FC = () => <B03Predict mode="3d" />;
