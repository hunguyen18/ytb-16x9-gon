// b04 V2 (bản 2 của cảnh; user 11/11: thêm chữ "trời mưa" trong ô manh mối để nối với ví dụ trước). Bản 1: B04Limit.tsx
// b04 (V2 — trước là FACE; user 11/11: đoạn 0:40–1:05 làm animation, 2D là được)
// "Thì ở đây ta có thể thấy là thông tin và kiến thức Claude hoàn toàn không phải là giới hạn. Mà thứ giới hạn của nó chính là manh mối
// mà bạn đưa ra. Dữ kiện bạn cho Claude càng cụ thể thì Claude càng dễ thu hẹp bối cảnh và dự đoán câu trả lời sẽ càng chất lượng hơn
// và chuẩn xác hơn."
// Hình: trái — spark Claude giữa vòng chấm kiến thức, "Không phải giới hạn"; phải — ô "Manh mối bạn đưa ra" (= giới hạn), thêm dữ kiện
// → đám chấm câu trả lời có thể thu hẹp dần → còn 1 điểm sáng: "Chất lượng hơn · Chuẩn xác hơn" (gộp 1 nhịp, nói sát cuối đoạn).
import React from "react";
import { interpolate, random, useCurrentFrame } from "remotion";
import { Plus } from "lucide-react";
import { Logo } from "../../components/brand";
import { Mark, p01, Scene } from "../../components/kit";
import { at } from "../../lib/timing";
import { C } from "../../lib/tokens";

const ID = "b04";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const RING = Array.from({ length: 44 }, (_, i) => ({ a: (i / 44) * Math.PI * 2, r: 170 + random(`r${i}`) * 70, s: 3 + random(`s${i}`) * 4 }));
const CLOUD = Array.from({ length: 90 }, (_, i) => {
  const a = random(`ca${i}`) * Math.PI * 2, d = Math.sqrt(random(`cd${i}`));
  return { x: Math.cos(a) * d, y: Math.sin(a) * d, s: 3 + random(`cs${i}`) * 3 };
});
export const B04LimitV2: React.FC = () => {
  const f = useCurrentFrame();
  const T = { know: at(ID, "kiến thức"), notlim: at(ID, "không phải là giới hạn"), clue: at(ID, "manh mối"), data: at(ID, "Dữ kiện bạn cho"),
    narrow: at(ID, "thu hẹp"), best: at(ID, "chất lượng") };
  const pKnow = p01(f, T.know, 18), pNot = p01(f, T.notlim), pClue = p01(f, T.clue), pBest = p01(f, T.best, 16);
  const chips = [0, 1].map((k) => p01(f, T.data + k * 16, 12));
  // bán kính vùng câu trả lời có thể: rộng → hẹp theo dữ kiện, rồi "thu hẹp bối cảnh"
  const R = interpolate(f, [T.data, T.data + 48, T.narrow, T.narrow + 30], [250, 200, 200, 60], clamp);
  const CX = 1180, CY = 600;
  return (
    <Scene id={ID} mode="2d" still>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {/* kiến thức của Claude: vòng chấm quay chậm */}
        {RING.map((d, i) => {
          const a = d.a + f / 240;
          return <circle key={i} cx={420 + Math.cos(a) * d.r} cy={400 + Math.sin(a) * d.r} r={d.s} fill="rgba(250,249,245,0.5)"
            opacity={interpolate(pKnow * RING.length - i, [0, 1], [0, 1], clamp)} />;
        })}
        {/* đám câu trả lời có thể (bên phải) */}
        <circle cx={CX} cy={CY} r={R + 20} fill="none" stroke="rgba(250,249,245,0.18)" strokeDasharray="6 10" opacity={pClue} />
        {CLOUD.map((d, i) => {
          const inside = Math.hypot(d.x * 250, d.y * 250) <= R + 4;
          const glow = i === 0 ? pBest : 0;
          return <circle key={i} cx={i === 0 ? CX : CX + d.x * 250} cy={i === 0 ? CY : CY + d.y * 250} r={i === 0 ? 8 + 10 * glow : d.s}
            fill={i === 0 ? C.clay : "rgba(250,249,245,0.55)"} opacity={pClue * (i === 0 ? 1 : inside ? 1 - 0.7 * pBest : 0.1)} />;
        })}
        <circle cx={CX} cy={CY} r={30 + 20 * pBest} fill="none" stroke={C.clay} strokeWidth={2} opacity={pBest} />
      </svg>
      {/* Claude */}
      <div style={{ position: "absolute", left: 420 - 70, top: 400 - 70, opacity: pKnow }}><Logo kind="spark" w={140} /></div>
      <div style={{ position: "absolute", left: 120, width: 600, top: 680, textAlign: "center", opacity: pKnow }}>
        <div style={{ fontSize: 34, fontWeight: 600, color: C.text }}>Kiến thức của Claude</div>
        <div style={{ marginTop: 14, display: "flex", justifyContent: "center", alignItems: "center", gap: 12, opacity: pNot }}>
          <Mark ok p={pNot} size={40} /><div style={{ fontSize: 30, color: C.textDim }}>không phải giới hạn</div>
        </div>
      </div>
      {/* manh mối bạn đưa ra = giới hạn; dữ kiện thêm vào */}
      <div style={{ position: "absolute", left: 840, top: 150, width: 760, height: 110, borderRadius: 24, border: `1px solid rgba(217,119,87,${0.3 + 0.5 * pClue})`,
        background: "linear-gradient(180deg, #1E1E1C 0%, #181817 100%)", boxShadow: "0 30px 90px rgba(0,0,0,0.5)", opacity: pClue,
        display: "flex", alignItems: "center", gap: 16, padding: "0 28px" }}>
        <div style={{ fontSize: 30, color: C.text, whiteSpace: "nowrap", marginRight: 8 }}>Manh mối bạn đưa ra</div>
        {/* manh mối của ví dụ trước: "Hôm nay trời mưa thì tôi cần phải mang gì?" */}
        <div style={{ height: 50, padding: "0 18px", borderRadius: 14, border: "1px solid rgba(250,249,245,0.5)", background: "rgba(250,249,245,0.10)",
          display: "flex", alignItems: "center", fontSize: 28, fontWeight: 600, color: C.text, whiteSpace: "nowrap", opacity: pClue }}>trời mưa</div>
        {chips.map((p, k) => (
          <div key={k} style={{ width: 70, height: 50, borderRadius: 14, border: "1px solid rgba(217,119,87,0.7)", background: "rgba(217,119,87,0.12)",
            display: "flex", alignItems: "center", justifyContent: "center", opacity: p, transform: `scale(${0.6 + 0.4 * p})` }}>
            <Plus size={26} color={C.clay} strokeWidth={1.8} />
          </div>
        ))}
      </div>
      <div style={{ position: "absolute", left: 840, top: 100, fontSize: 24, letterSpacing: "0.2em", color: C.clay, opacity: pClue }}>GIỚI HẠN NẰM Ở ĐÂY</div>
      <div style={{ position: "absolute", left: 840, top: 282, fontSize: 26, color: C.textDim, opacity: chips[0] }}>Dữ kiện càng cụ thể → bối cảnh càng hẹp</div>
      <div style={{ position: "absolute", left: CX - 300, width: 600, top: 820, textAlign: "center", fontSize: 32, fontWeight: 600, color: C.text, opacity: pBest }}>
        Chất lượng hơn · Chuẩn xác hơn
      </div>
    </Scene>
  );
};
