// b03 V2: cùng khung chat với b02 → áp cùng góp ý (khung 2D đứng yên, khối 3D có bóng nằm trong khung) cho liền mạch.
// Nội dung + nhịp như B03Predict: "trời mưa" = manh mối; Claude viết tiếp; 4 chữ ứng viên; tới "suy luận": ô / áo mưa ✓, ô tô / bút chì ✗.
import React from "react";
import { useCurrentFrame } from "remotion";
import { ClaudeAvatar, UserMsg, Mark, p01, Panel, Pop3D, Scene, Typed } from "../../components/kit";
import { at, span } from "../../lib/timing";
import { C } from "../../lib/tokens";

const ID = "b03";
const CANDS = [{ k: "ô", ok: true }, { k: "áo mưa", ok: true }, { k: "ô tô", ok: false }, { k: "bút chì", ok: false }];
export const B03PredictV2: React.FC = () => {
  const f = useCurrentFrame();
  const T = { clue: at(ID, "manh mối"), rain: at(ID, "trời mưa"), predict: at(ID, "dự đoán"), infer: at(ID, "suy luận") };
  const typed = span(ID, "trời mưa", "mang", 2).map((w, i) => (i === 0 ? { ...w, w: "Trời" } : w));
  const pClue = p01(f, T.clue), pRain = p01(f, T.rain, 10), pPred = p01(f, T.predict), pInfer = p01(f, T.infer, 16);
  const tCand = CANDS.map((c) => at(ID, c.k));
  return (
    <Scene id={ID} mode="2d" still>
      <div style={{ position: "absolute", left: 870, top: 62, opacity: pClue, fontSize: 26, letterSpacing: "0.18em", color: C.clay }}>MANH MỐI ↓</div>
      <Panel x={160} y={110} w={1340} h={720}>
        <div style={{ position: "absolute", left: 40, top: 34, fontSize: 24, letterSpacing: "0.2em", color: C.textDim }}>CHAT</div>
        <div style={{ position: "absolute", left: 0, right: 0, top: 86, height: 1, background: C.line }} />
        <UserMsg top={104}>
          <span style={{ whiteSpace: "nowrap", color: C.textDim }}>Hôm nay <span style={{ color: `rgba(250,249,245,${0.6 + 0.4 * pRain})`, borderBottom: `3px solid rgba(217,119,87,${pRain})`, paddingBottom: 2 }}>trời mưa</span> thì tôi cần phải mang gì?</span>
        </UserMsg>
        <div style={{ position: "absolute", left: 50, top: 260, display: "flex", alignItems: "center", gap: 22, opacity: pPred }}>
          <ClaudeAvatar size={60} />
          <div style={{ fontSize: 38, color: C.text }}><Typed words={typed} f={f} caret={false} /> <span style={{ color: C.clay }}>…</span></div>
        </div>
        {CANDS.map((c, i) => {
          const p = p01(f, tCand[i], 16);
          const dim = c.ok ? 1 : 1 - 0.55 * pInfer;
          return (
            <Pop3D key={c.k} p={p} w={270} h={170} seed={i * 1.3} accent={c.ok && pInfer > 0.5} style={{ left: 70 + i * 305, top: 380 }}>
              <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 14, opacity: dim }}>
                <div style={{ fontSize: 48, fontWeight: 600 }}>{c.k}</div>
                <div style={{ height: 48 }}><Mark ok={c.ok} p={pInfer} size={44} /></div>
              </div>
            </Pop3D>
          );
        })}
        <div style={{ position: "absolute", left: 70, top: 620, fontSize: 30, color: C.textDim, opacity: pInfer }}>Claude suy luận → câu trả lời phù hợp nhất</div>
      </Panel>
    </Scene>
  );
};
