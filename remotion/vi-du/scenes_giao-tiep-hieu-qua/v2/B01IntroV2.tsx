// b01 (V2 — trước là FACE; user 11/11: đầu video cũng làm animation)
// "Tiếp theo chúng ta sẽ cùng tìm hiểu về cách giao tiếp hiệu quả với Claude nhé. Để hiểu được cách giao tiếp hiệu quả với Claude thì trước
// tiên chúng ta phải hiểu được cách thức suy luận và trả lời Claude hoặc bất cứ mô hình AI nào khác."
// Hình: "TIẾP THEO" + "Giao tiếp hiệu quả với" + logo Claude chính thức (đúng màu); 2 khối 3D Suy luận → Trả lời; "… và các mô hình AI khác".
import React from "react";
import { useCurrentFrame } from "remotion";
import { ArrowRight, Brain, MessageSquareText } from "lucide-react";
import { Logo } from "../../components/brand";
import { p01, Pop3D, Scene } from "../../components/kit";
import { at } from "../../lib/timing";
import { C, F } from "../../lib/tokens";

const ID = "b01";
const CX = 820; // tâm vùng nội dung (chừa cột ô mặt)
export const B01IntroV2: React.FC = () => {
  const f = useCurrentFrame();
  const T = { next: at(ID, "Tiếp theo"), comm: at(ID, "giao tiếp"), claude: at(ID, "Claude"), infer: at(ID, "suy luận"), reply: at(ID, "trả lời"), other: at(ID, "mô hình AI") };
  const pNext = p01(f, T.next, 12), pComm = p01(f, T.comm, 16), pLogo = p01(f, T.claude, 18), pInf = p01(f, T.infer, 18), pRep = p01(f, T.reply, 18), pOther = p01(f, T.other);
  const LW = 620;
  return (
    <Scene id={ID} mode="2d" still>
      <div style={{ position: "absolute", left: CX - 600, width: 1200, top: 110, textAlign: "center" }}>
        <div style={{ fontSize: 26, letterSpacing: "0.24em", color: C.clay, opacity: pNext }}>TIẾP THEO</div>
        <div style={{ marginTop: 18, fontFamily: F.serif, fontSize: 62, color: C.text, opacity: pComm, transform: `translateY(${(1 - pComm) * 10}px)` }}>Giao tiếp hiệu quả với</div>
      </div>
      <div style={{ position: "absolute", left: CX - LW / 2, top: 290, opacity: pLogo, transform: `scale(${0.94 + 0.06 * pLogo})` }}>
        <Logo kind="claude" w={LW} />
      </div>
      <Pop3D p={pInf} w={380} h={140} seed={0} style={{ left: CX - 470, top: 520 }}>
        <Brain size={40} color={C.text} strokeWidth={1.5} /><span style={{ fontSize: 38, fontWeight: 600 }}>Suy luận</span>
      </Pop3D>
      <div style={{ position: "absolute", left: CX - 32, top: 560, opacity: pRep }}><ArrowRight size={64} color={C.textDim} strokeWidth={1.4} /></div>
      <Pop3D p={pRep} w={380} h={140} seed={2} accent style={{ left: CX + 90, top: 520 }}>
        <MessageSquareText size={40} color={C.clay} strokeWidth={1.5} /><span style={{ fontSize: 38, fontWeight: 600 }}>Trả lời</span>
      </Pop3D>
      <div style={{ position: "absolute", left: CX - 400, width: 800, top: 730, textAlign: "center", fontSize: 32, color: C.textDim, opacity: pOther }}>
        … và bất cứ mô hình AI nào khác
      </div>
    </Scene>
  );
};
