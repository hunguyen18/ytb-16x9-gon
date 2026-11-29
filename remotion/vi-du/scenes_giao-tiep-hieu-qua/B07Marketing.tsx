// b07 — "Ví dụ, bạn là một chuyên viên marketing trong một công ty thương mại điện tử. Thì bạn có thể giao cho Claude đóng vai trò như một
// chuyên gia marketing với hơn 15 năm kinh nghiệm, làm việc trong mảng thời trang chẳng hạn."
// Hình: thẻ "Bạn" (Chuyên viên marketing · Công ty thương mại điện tử) → ô nhập gửi Claude, gõ dần đúng lời vai trò; các cụm then chốt gạch chân.
import React from "react";
import { useCurrentFrame } from "remotion";
import { ArrowUp, User } from "lucide-react";
import { ClaudeAvatar, Mode, p01, Panel, Scene, Z } from "../components/kit";
import { at, normWord, span } from "../lib/timing";
import { C } from "../lib/tokens";

const ID = "b07";
// cụm được nhấn (gạch chân Clay) khi nói tới
const KEYS = [["chuyên", "gia", "marketing"], ["15", "năm", "kinh", "nghiệm,"], ["mảng", "thời", "trang"]];
export const B07Marketing: React.FC<{ mode?: Mode }> = ({ mode = "2d" }) => {
  const f = useCurrentFrame();
  const T = { you: at(ID, "chuyên viên marketing"), shop: at(ID, "thương mại điện tử"), role: at(ID, "đóng vai trò"), y15: at(ID, "15 năm"), fashion: at(ID, "thời trang") };
  const pYou = p01(f, T.you), pShop = p01(f, T.shop), pRole = p01(f, T.role);
  const words = span(ID, "đóng vai trò", "trang").map((w, i) => (i === 0 ? { ...w, w: "Đóng" } : w));
  const keyIdx = new Set<number>();
  KEYS.forEach((k) => { for (let i = 0; i + k.length <= words.length; i++) if (k.every((x, j) => normWord(words[i + j].w) === normWord(x))) k.forEach((_, j) => keyIdx.add(i + j)); });
  const typingDone = f >= words[words.length - 1].s + 6;
  return (
    <Scene id={ID} mode={mode} orbit={[-12, 4]} floor={880}>
      <Panel x={120} y={110} w={760} h={250} p={pYou}>
        <div style={{ position: "absolute", left: 40, top: 40, display: "flex", gap: 24, alignItems: "center" }}>
          <div style={{ width: 72, height: 72, borderRadius: 36, border: "1px solid rgba(250,249,245,0.3)", display: "flex", alignItems: "center", justifyContent: "center" }}>
            <User size={36} color={C.text} strokeWidth={1.4} />
          </div>
          <div>
            <div style={{ fontSize: 24, letterSpacing: "0.2em", color: C.textDim }}>BẠN</div>
            <div style={{ fontSize: 40, fontWeight: 600, color: C.text, marginTop: 6 }}>Chuyên viên marketing</div>
          </div>
        </div>
        <div style={{ position: "absolute", left: 136, top: 162, fontSize: 30, color: C.textDim, opacity: pShop }}>Công ty thương mại điện tử</div>
      </Panel>
      {/* ô nhập gửi Claude */}
      <Panel x={120} y={430} w={1420} h={330} p={pRole} z={60} live={typingDone ? 0.3 : 0.6}>
        <div style={{ position: "absolute", left: 40, top: 34, display: "flex", alignItems: "center", gap: 18 }}>
          <ClaudeAvatar size={52} />
          <div style={{ fontSize: 24, letterSpacing: "0.2em", color: C.textDim }}>GIAO VAI TRÒ CHO CLAUDE</div>
        </div>
        <div style={{ position: "absolute", left: 40, right: 130, top: 120, fontSize: 42, lineHeight: 1.45, color: C.text }}>
          {words.filter((w) => f >= w.s).map((w, i) => (
            <span key={i} style={keyIdx.has(i) ? { borderBottom: `3px solid ${C.clay}`, paddingBottom: 1 } : undefined}>{w.w}{" "}</span>
          ))}
          <span style={{ opacity: !typingDone && Math.floor(f / 8) % 2 === 0 ? 0.9 : 0, color: C.textDim }}>|</span>
        </div>
        <div style={{ position: "absolute", right: 36, bottom: 36, width: 64, height: 64, borderRadius: 32, display: "flex", alignItems: "center", justifyContent: "center",
          background: typingDone ? C.text : "rgba(250,249,245,0.1)" }}>
          <ArrowUp size={30} color={typingDone ? C.bg : C.textDim} strokeWidth={1.8} />
        </div>
      </Panel>
      <Z z={0} style={{ left: 490, top: 362 }}><div style={{ width: 2, height: 68 * pRole, background: "rgba(250,249,245,0.3)" }} /></Z>
    </Scene>
  );
};
export const B07Marketing3D: React.FC = () => <B07Marketing mode="3d" />;
