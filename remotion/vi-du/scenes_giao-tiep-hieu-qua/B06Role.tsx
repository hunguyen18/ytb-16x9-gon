// b06 — "Đầu tiên sẽ là vai trò. Bạn dĩ nhiên không thể cho một kế toán, thiết kế banner cho chương trình quảng cáo được. Vì vậy, xác định
// cho Claude vai trò mà có đúng chuyên môn để giải quyết công việc của bạn là cực kỳ quan trọng."
// Hình: tiêu đề "Dữ kiện 01 · Vai trò"; thẻ Kế toán → việc "Thiết kế banner quảng cáo" ✗; rồi "Vai trò đúng chuyên môn" ✓.
import React from "react";
import { useCurrentFrame } from "remotion";
import { ArrowRight, Calculator, Image } from "lucide-react";
import { Chip, Heading, Mark, Mode, p01, Panel, Scene, Z } from "../components/kit";
import { at } from "../lib/timing";
import { C } from "../lib/tokens";

const ID = "b06";
export const B06Role: React.FC<{ mode?: Mode }> = ({ mode = "2d" }) => {
  const f = useCurrentFrame();
  const T = { role: at(ID, "vai trò"), acc: at(ID, "kế toán"), banner: at(ID, "banner"), right: at(ID, "đúng chuyên môn") };
  const pRole = p01(f, T.role), pAcc = p01(f, T.acc), pBan = p01(f, T.banner), pRight = p01(f, T.right);
  const dimWrong = 1 - 0.45 * pRight;
  return (
    <Scene id={ID} mode={mode} orbit={[13, -3]} floor={880}>
      <Z z={40} style={{ left: 0, top: 0 }}><Heading eyebrow="Dữ kiện 01" title="Vai trò" p={pRole} /></Z>
      <Panel x={120} y={290} w={440} h={220} p={pAcc * dimWrong}>
        <div style={{ position: "absolute", left: 40, top: 46 }}><Calculator size={48} color={C.text} strokeWidth={1.4} /></div>
        <div style={{ position: "absolute", left: 40, top: 124, fontSize: 40, fontWeight: 600, color: C.text }}>Kế toán</div>
      </Panel>
      <Z z={10} style={{ left: 600, top: 370 }}><div style={{ opacity: pBan * dimWrong }}><ArrowRight size={52} color={C.textDim} strokeWidth={1.4} /></div></Z>
      <Panel x={700} y={290} w={720} h={220} p={pBan * dimWrong} z={30}>
        <div style={{ position: "absolute", left: 40, top: 46 }}><Image size={48} color={C.text} strokeWidth={1.4} /></div>
        <div style={{ position: "absolute", left: 40, top: 124, fontSize: 40, fontWeight: 600, color: C.text }}>Thiết kế banner quảng cáo</div>
      </Panel>
      <Z z={90} style={{ left: 1380, top: 262 }}><Mark ok={false} p={pBan} size={64} /></Z>
      <Z z={110} style={{ left: 120, top: 600 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
          <Mark ok p={pRight} size={64} />
          <Chip label="Vai trò có đúng chuyên môn" p={pRight} accent size={36} />
        </div>
      </Z>
    </Scene>
  );
};
export const B06Role3D: React.FC = () => <B06Role mode="3d" />;
