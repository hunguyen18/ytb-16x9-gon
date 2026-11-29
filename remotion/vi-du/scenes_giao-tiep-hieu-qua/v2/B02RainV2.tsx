// b02 V2 (góp ý user 11/11 cho bản 3D): khung chat 2D ĐỨNG YÊN; các khối bên trong là 3D (lật dựng, có độ dày, lắc nhẹ, bóng đổ nhẹ)
// và nằm GỌN trong khung chat (V1 3D: khối "Tìm kiếm trên website khi cần" tràn ra mép trái khung).
// Nội dung + nhịp như B02Rain: tin nhắn gõ đúng lời; "Claude được huấn luyện để nắm" + Quy luật ngôn ngữ, Kiến thức, Tìm kiếm website.
import React from "react";
import { useCurrentFrame } from "remotion";
import { BookOpen, Globe, Languages } from "lucide-react";
import { ClaudeAvatar, UserMsg, p01, Panel, Pop3D, Scene, Typed } from "../../components/kit";
import { at, span } from "../../lib/timing";
import { C } from "../../lib/tokens";

const ID = "b02";
const cap = (ws: { w: string; s: number }[]) => ws.map((w, i) => (i === 0 ? { ...w, w: w.w[0].toUpperCase() + w.w.slice(1) } : w));
// khung chat: x 160–1500, y 130–820. Khối đặt trong khung, chừa lề ≥ 50px.
export const B02RainV2: React.FC = () => {
  const f = useCurrentFrame();
  const T = { ask: at(ID, "Ví dụ bạn hỏi"), q: at(ID, "hôm nay"), train: at(ID, "huấn luyện"), rule: at(ID, "quy luật"), know: at(ID, "kiến thức"), web: at(ID, "tìm kiếm") };
  const Q = cap(span(ID, "hôm nay", "gì?"));
  const pPanel = p01(f, T.ask, 14), pBub = p01(f, T.q - 2, 10);
  const pTrain = p01(f, T.train), pRule = p01(f, T.rule, 18), pKnow = p01(f, T.know, 18), pWeb = p01(f, T.web, 18);
  const ic = (I: typeof Globe, c: string = C.text) => <I size={34} color={c} strokeWidth={1.5} />;
  const label = (s: string, dim = 1) => <span style={{ fontSize: 34, fontWeight: 600, opacity: dim, whiteSpace: "nowrap" }}>{s}</span>;
  return (
    <Scene id={ID} mode="2d" still>
      <Panel x={160} y={130} w={1340} h={690} p={pPanel}>
        <div style={{ position: "absolute", left: 40, top: 34, fontSize: 24, letterSpacing: "0.2em", color: C.textDim }}>CHAT</div>
        <div style={{ position: "absolute", left: 0, right: 0, top: 86, height: 1, background: C.line }} />
        <UserMsg top={104} o={pBub}><Typed words={Q} f={f} caret={f < Q[Q.length - 1].s + 10} /></UserMsg>
        <div style={{ position: "absolute", left: 50, top: 250, display: "flex", alignItems: "center", gap: 20, opacity: pTrain }}>
          <ClaudeAvatar size={60} />
          <div style={{ fontSize: 34, color: C.textDim }}>Claude được huấn luyện để nắm</div>
        </div>
        {/* khối 3D bên trong khung (toạ độ trong khung) */}
        <Pop3D p={pRule} w={440} h={120} seed={0} style={{ left: 60, top: 360 }}>{ic(Languages)}{label("Quy luật ngôn ngữ", 1 - 0.35 * pKnow)}</Pop3D>
        <Pop3D p={pKnow} w={320} h={120} seed={2} style={{ left: 560, top: 360 }}>{ic(BookOpen)}{label("Kiến thức", 1 - 0.35 * pWeb)}</Pop3D>
        <Pop3D p={pWeb} w={640} h={120} seed={4} accent style={{ left: 60, top: 520 }}>{ic(Globe, C.clay)}{label("Tìm kiếm trên website khi cần")}</Pop3D>
      </Panel>
    </Scene>
  );
};
