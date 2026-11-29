// b02 — "Ví dụ bạn hỏi hôm nay trời mưa thì tôi cần phải mang gì? Về cơ bản thì Claude được huấn luyện để nắm quy luật của ngôn ngữ
// và kiến thức. Ngoài kiến thức … thì nó có thể tìm kiếm trên mọi website khi cần hoặc không chắc chắn."
// Hình: cửa sổ chat, tin nhắn gõ dần đúng lời; dưới là "Claude được huấn luyện để nắm" + 3 nhãn: Quy luật ngôn ngữ, Kiến thức, Tìm kiếm website.
import React from "react";
import { useCurrentFrame } from "remotion";
import { BookOpen, Globe, Languages } from "lucide-react";
import { Chip, ClaudeAvatar, Mode, p01, Panel, Scene, Typed, Z } from "../components/kit";
import { at, span } from "../lib/timing";
import { C } from "../lib/tokens";

const ID = "b02";
const cap = (ws: { w: string; s: number }[]) => ws.map((w, i) => (i === 0 ? { ...w, w: w.w[0].toUpperCase() + w.w.slice(1) } : w));
export const B02Rain: React.FC<{ mode?: Mode }> = ({ mode = "2d" }) => {
  const f = useCurrentFrame();
  const T = { ask: at(ID, "Ví dụ bạn hỏi"), q: at(ID, "hôm nay"), train: at(ID, "huấn luyện"), rule: at(ID, "quy luật"), know: at(ID, "kiến thức"), web: at(ID, "tìm kiếm") };
  const Q = cap(span(ID, "hôm nay", "gì?"));
  const pPanel = p01(f, T.ask, 16);
  const pBub = p01(f, T.q - 2, 10);
  const pTrain = p01(f, T.train), pRule = p01(f, T.rule), pKnow = p01(f, T.know), pWeb = p01(f, T.web);
  const ic = (I: typeof Globe) => <I size={30} color={C.text} strokeWidth={1.5} />;
  return (
    <Scene id={ID} mode={mode} orbit={[-14, 3]} floor={880}>
      <Panel x={160} y={130} w={1340} h={690} p={pPanel}>
        <div style={{ position: "absolute", left: 40, top: 34, fontSize: 24, letterSpacing: "0.2em", color: C.textDim }}>CHAT</div>
        <div style={{ position: "absolute", left: 0, right: 0, top: 86, height: 1, background: C.line }} />
        {/* tin nhắn người dùng — gõ đúng lời đang nói */}
        <div style={{ position: "absolute", right: 40, top: 120, maxWidth: 900, padding: "22px 30px", borderRadius: 28, borderBottomRightRadius: 8,
          background: "rgba(250,249,245,0.08)", border: `1px solid ${C.line}`, fontSize: 38, color: C.text, opacity: pBub }}>
          <Typed words={Q} f={f} caret={f < Q[Q.length - 1].s + 10} />
        </div>
      </Panel>
      {/* Claude được huấn luyện để nắm … */}
      <Z z={60} style={{ left: 220, top: 370 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 20, opacity: pTrain, transform: `translateY(${(1 - pTrain) * 14}px)` }}>
          <ClaudeAvatar size={60} />
          <div style={{ fontSize: 34, color: C.textDim }}>Claude được huấn luyện để nắm</div>
        </div>
      </Z>
      <Z z={110} style={{ left: 220, top: 480 }}><Chip icon={ic(Languages)} label="Quy luật ngôn ngữ" p={pRule} live={1 - 0.5 * pKnow} /></Z>
      <Z z={110} style={{ left: 700, top: 480 }}><Chip icon={ic(BookOpen)} label="Kiến thức" p={pKnow} live={1 - 0.5 * pWeb} /></Z>
      <Z z={150} style={{ left: 220, top: 640 }}><Chip icon={ic(Globe)} label="Tìm kiếm trên website khi cần" p={pWeb} accent /></Z>
    </Scene>
  );
};
export const B02Rain3D: React.FC = () => <B02Rain mode="3d" />;
