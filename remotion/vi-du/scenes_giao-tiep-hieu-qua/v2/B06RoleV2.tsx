// b06 V2 (góp ý user 11/11): 2D sinh động bằng minh hoạ, bớt badge/chữ.
// "Đầu tiên sẽ là vai trò. Bạn dĩ nhiên không thể cho một kế toán, thiết kế banner cho chương trình quảng cáo được. Vì vậy, xác định cho
// Claude vai trò mà có đúng chuyên môn để giải quyết công việc của bạn là cực kỳ quan trọng."
// Hình: người kế toán (icon người đơn giản + máy tính bỏ túi) đứng trước khung banner; vẽ ra nét nguệch ngoạc, lúng túng (lắc đầu, dấu hỏi
// nhỏ), banner hỏng; tới "đúng chuyên môn": người thiết kế (bút vẽ, viền Clay) thay vào, banner hiện bố cục gọn gàng + ✓.
import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { Heading, Mark, p01, Scene } from "../../components/kit";
import { at } from "../../lib/timing";
import { C } from "../../lib/tokens";

const ID = "b06";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Người: đầu tròn + thân vai bo, nét mảnh. `prop` = đồ cầm tay (máy tính / bút). */
const Person: React.FC<{ x: number; y: number; color: string; o: number; tilt?: number; prop: "calc" | "pen"; arm?: number }> = ({ x, y, color, o, tilt = 0, prop, arm = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${tilt} 0 120)`} opacity={o} fill="none" stroke={color} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round">
    <circle cx={0} cy={0} r={46} fill="#1C1C1A" />
    <path d="M -95 210 C -95 120 -60 80 0 80 C 60 80 95 120 95 210" fill="#1C1C1A" />
    {/* tay phải cầm đồ, giơ lên theo `arm` */}
    <g transform={`rotate(${-arm} 60 120)`}>
      <path d="M 60 120 L 120 150" />
      {prop === "calc" ? (
        <g transform="translate(118 128)">
          <rect x={0} y={0} width={44} height={60} rx={6} fill="#1C1C1A" />
          <path d="M 8 10 H 36" />
          {[0, 1, 2].map((r) => [0, 1].map((c) => <circle key={`${r}${c}`} cx={14 + c * 16} cy={26 + r * 12} r={2.5} fill={color} stroke="none" />))}
        </g>
      ) : (
        <path d="M 118 150 L 172 96" strokeWidth={6} />
      )}
    </g>
  </g>
);

export const B06RoleV2: React.FC = () => {
  const f = useCurrentFrame();
  const T = { role: at(ID, "vai trò"), acc: at(ID, "kế toán"), banner: at(ID, "banner"), right: at(ID, "đúng chuyên môn") };
  const pRole = p01(f, T.role), pAcc = p01(f, T.acc, 16), pBan = p01(f, T.banner, 14), pRight = p01(f, T.right, 18);
  // kế toán lùi sang trái TRƯỚC (10 frame), người thiết kế vào SAU → 2 người / 2 nhãn không chồng nhau lúc đổi
  const pOut = p01(f, T.right - 4, 10), pIn = p01(f, T.right + 8, 16);
  // nét nguệch ngoạc vẽ dần từ "banner" tới trước "đúng chuyên môn"
  const scribble = interpolate(f, [T.banner + 6, T.right - 20], [0, 1], clamp);
  const confused = interpolate(f, [T.banner + 20, T.banner + 40], [0, 1], clamp) * (1 - pRight);
  const shake = Math.sin(f / 4) * 4 * confused;
  const qa = (k: number) => interpolate(f, [T.banner + 30 + k * 18, T.banner + 44 + k * 18], [0, 1], clamp) * (1 - pRight);
  // banner: khung x 760–1500, y 300–720 (toạ độ màn hình)
  const BX = 760, BY = 300, BW = 740, BH = 420;
  const accX = interpolate(pOut, [0, 1], [470, 250]);
  return (
    <Scene id={ID} mode="2d" still>
      <Heading eyebrow="Dữ kiện 01" title="Vai trò" p={pRole} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {/* khung banner */}
        <g opacity={pBan}>
          <rect x={BX} y={BY} width={BW} height={BH} rx={22} fill="#1A1A18" stroke={pRight > 0.5 ? "rgba(217,119,87,0.8)" : "rgba(250,249,245,0.25)"} strokeWidth={2} />
          {/* nét nguệch ngoạc của kế toán */}
          <g opacity={1 - pRight} stroke="rgba(250,249,245,0.55)" strokeWidth={5} fill="none" strokeLinecap="round" strokeLinejoin="round">
            <path pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - scribble}
              d={`M ${BX + 80} ${BY + 120} L ${BX + 210} ${BY + 70} L ${BX + 150} ${BY + 200} L ${BX + 330} ${BY + 110} L ${BX + 260} ${BY + 260}
                  C ${BX + 380} ${BY + 180} ${BX + 420} ${BY + 330} ${BX + 520} ${BY + 220} L ${BX + 470} ${BY + 330} L ${BX + 640} ${BY + 160}
                  M ${BX + 120} ${BY + 330} Q ${BX + 200} ${BY + 260} ${BX + 260} ${BY + 360} T ${BX + 420} ${BY + 360}`} />
            <circle cx={BX + 600} cy={BY + 320} r={34} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - interpolate(scribble, [0.6, 1], [0, 0.7], clamp)} />
          </g>
          {/* banner gọn gàng của người đúng chuyên môn */}
          <g opacity={pRight}>
            <rect x={BX + 50} y={BY + 60} width={360} height={36} rx={10} fill={C.text} />
            <rect x={BX + 50} y={BY + 116} width={260} height={18} rx={9} fill="rgba(250,249,245,0.4)" />
            <rect x={BX + 50} y={BY + 148} width={300} height={18} rx={9} fill="rgba(250,249,245,0.4)" />
            <rect x={BX + 50} y={BY + 300} width={180} height={60} rx={30} fill={C.clay} />
            <rect x={BX + 450} y={BY + 60} width={240} height={300} rx={18} fill="rgba(217,119,87,0.18)" stroke="rgba(217,119,87,0.6)" strokeWidth={2} />
            <circle cx={BX + 570} cy={BY + 170} r={48} fill="rgba(217,119,87,0.45)" />
            <path d={`M ${BX + 470} ${BY + 340} L ${BX + 540} ${BY + 260} L ${BX + 600} ${BY + 310} L ${BX + 640} ${BY + 280} L ${BX + 680} ${BY + 340} Z`} fill="rgba(217,119,87,0.5)" />
          </g>
        </g>
        {/* kế toán: lúng túng (lắc), giơ tay vẽ */}
        <Person x={accX} y={420} color={`rgba(250,249,245,${0.85 - 0.45 * pRight})`} o={pAcc * (1 - 0.5 * pRight)} tilt={shake} prop="calc" arm={18 * pBan * (1 - pRight)} />
        {[0, 1].map((k) => (
          <text key={k} x={accX + 40 + k * 46} y={340 - k * 34} fill={C.textDim} fontSize={40 + k * 8} fontWeight={600} opacity={qa(k)}
            fontFamily="inherit">?</text>
        ))}
        {/* người thiết kế: đúng chuyên môn */}
        <Person x={540} y={440} color={C.clay} o={pIn} prop="pen" arm={-10 + 8 * Math.sin(f / 9) * pIn} />
      </svg>
      {/* nhãn ngắn dưới mỗi người */}
      <div style={{ position: "absolute", left: accX - 110, width: 220, top: 650, textAlign: "center", fontSize: 32, fontWeight: 500,
        color: `rgba(250,249,245,${0.8 - 0.4 * pRight})`, opacity: pAcc }}>Kế toán</div>
      <div style={{ position: "absolute", left: 400, width: 280, top: 670, display: "flex", alignItems: "center", justifyContent: "center", gap: 12, opacity: pIn }}>
        <Mark ok p={pRight} size={40} />
        <div style={{ fontSize: 30, fontWeight: 600, color: C.text, whiteSpace: "nowrap" }}>Đúng chuyên môn</div>
      </div>
      <div style={{ position: "absolute", left: BX + BW - 64, top: BY - 24, opacity: pBan * (1 - pRight) * confused }}><Mark ok={false} p={1} size={52} /></div>
    </Scene>
  );
};
