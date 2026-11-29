// b05 — "Nhưng dựa theo kinh nghiệm cá nhân của mình, cũng như chính lời khuyên mà Anthropic, công ty đã tạo ra Claude, thì có những loại
// dữ kiện cơ bản sau mà bạn có thể đưa cho Claude. Tuy là cơ bản nhưng sẽ ảnh hưởng rất nhiều tới chất lượng đầu ra mà Claude sẽ trả lời."
// Hình: 2 nguồn (Kinh nghiệm cá nhân · logo Anthropic chính thức "Công ty tạo ra Claude") → "Dữ kiện cơ bản" → "Chất lượng đầu ra".
import React from "react";
import { useCurrentFrame } from "remotion";
import { Gauge, ListChecks, User } from "lucide-react";
import { BrandLogo, Mode, p01, Panel, Scene, Z } from "../components/kit";
import { at } from "../lib/timing";
import { C } from "../lib/tokens";

const ID = "b05";
const Line: React.FC<{ x: number; y: number; w: number; p: number }> = ({ x, y, w, p }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w * p, height: 2, background: "rgba(250,249,245,0.35)" }} />
);
export const B05Sources: React.FC<{ mode?: Mode }> = ({ mode = "2d" }) => {
  const f = useCurrentFrame();
  const T = { exp: at(ID, "kinh nghiệm"), anth: at(ID, "Anthropic"), made: at(ID, "tạo ra"), data: at(ID, "loại dữ kiện"), out: at(ID, "chất lượng") };
  const pExp = p01(f, T.exp), pAnth = p01(f, T.anth), pMade = p01(f, T.made), pData = p01(f, T.data), pOut = p01(f, T.out);
  const title = (s: string, o = 1) => <div style={{ fontSize: 36, fontWeight: 600, color: C.text, opacity: o }}>{s}</div>;
  const sub = (s: string, o = 1) => <div style={{ fontSize: 26, color: C.textDim, opacity: o, marginTop: 10 }}>{s}</div>;
  return (
    <Scene id={ID} mode={mode} orbit={[-13, 4]} floor={880}>
      {/* nguồn 1 */}
      <Panel x={110} y={170} w={460} h={210} p={pExp} z={-60}>
        <div style={{ position: "absolute", left: 36, top: 40, display: "flex", gap: 22, alignItems: "center" }}>
          <div style={{ width: 64, height: 64, borderRadius: 32, border: "1px solid rgba(250,249,245,0.3)", display: "flex", alignItems: "center", justifyContent: "center" }}>
            <User size={32} color={C.text} strokeWidth={1.4} />
          </div>
          <div>{title("Kinh nghiệm")}{sub("cá nhân")}</div>
        </div>
      </Panel>
      {/* nguồn 2: Anthropic (logo chính thức) */}
      <Panel x={110} y={450} w={460} h={210} p={pAnth} z={-60} live={0.4} />
      <Z z={-20} style={{ left: 150, top: 510 }}><BrandLogo kind="anthropic" w={380} o={pAnth} depth={16} /></Z>
      <Z z={-30} style={{ left: 150, top: 590 }}>{sub("Công ty tạo ra Claude", pMade)}</Z>
      {/* nối → dữ kiện cơ bản */}
      <Z z={-30} style={{ left: 0, top: 0 }}><Line x={570} y={275} w={130} p={pData} /><Line x={570} y={555} w={130} p={pData} />
        <div style={{ position: "absolute", left: 700, top: 275, width: 2, height: 280 * pData, background: "rgba(250,249,245,0.35)" }} />
        <Line x={700} y={415} w={60} p={pData} /></Z>
      <Panel x={760} y={300} w={380} h={230} p={pData} live={0.5}>
        <div style={{ position: "absolute", left: 36, top: 40 }}><ListChecks size={44} color={C.clay} strokeWidth={1.5} /></div>
        <div style={{ position: "absolute", left: 36, top: 110 }}>{title("Dữ kiện cơ bản")}</div>
      </Panel>
      <Z z={20} style={{ left: 0, top: 0 }}><Line x={1140} y={415} w={60} p={pOut} /></Z>
      <Panel x={1200} y={300} w={380} h={230} p={pOut} z={70} live={0.8}>
        <div style={{ position: "absolute", left: 36, top: 40 }}><Gauge size={44} color={C.clay} strokeWidth={1.5} /></div>
        <div style={{ position: "absolute", left: 36, top: 110 }}>{title("Chất lượng")}{sub("đầu ra của Claude")}</div>
      </Panel>
    </Scene>
  );
};
export const B05Sources3D: React.FC = () => <B05Sources mode="3d" />;
