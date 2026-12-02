// BỘ COMPONENT phong cách SO-TAY-HO-PHACH (02/12) — dựng lại hình khối / chuyển động của video mẫu "Handbook explainer"
// (motionvideo.xyz). Chữ truyền bằng prop. Cốt lõi: MỘT VẬT CHÍNH (HopBoNho) giữ suốt nhiều đoạn — dời chỗ, thu nhỏ, nhân bản,
// nối dây — mỗi ý mới đắp lên nó. Nhịp bình tĩnh: in-out cubic, hòa tan (VaoRa "hoa-tan" / "day-len"), không nảy.
// Khung cố định mỗi đoạn: NhanChuong (góc trên trái) + ThanhTienDo (đáy).
import React from "react";
import { interpolate, random } from "remotion";
import { chuPC, mau } from "../lib/phong_cach";
import { kep, lech, loXo, lx, SoLan } from "./chung";

type Co = { f: number; id: string };

/** NHÃN CHƯƠNG góc trên trái: chấm hổ phách phát sáng + "01 · TÊN CHƯƠNG" mono viết hoa. */
export const NhanChuong: React.FC<Co & { so: string; ten: string }> = ({ f, id, so, ten }) => {
  const C = mau(id, f), T = chuPC(id);
  return (
    <div style={{ position: "absolute", left: 70, top: 56, display: "flex", alignItems: "center", gap: 14, fontFamily: T.mono, fontSize: 22,
      letterSpacing: "0.22em", textTransform: "uppercase", color: C.textDim, opacity: lx(f, 0, 14) }}>
      <span style={{ width: 10, height: 10, borderRadius: 5, background: C.clay, boxShadow: `0 0 12px ${C.clay}` }} />{so} · {ten}
    </div>
  );
};

/** THANH TIẾN ĐỘ mảnh ở đáy: `tu` → `den` (0..1, vị trí của đoạn trong video) chạy hết đoạn. */
export const ThanhTienDo: React.FC<Co & { tu: number; den: number; dai: number }> = ({ f, id, tu, den, dai }) => {
  const C = mau(id, f);
  const p = tu + (den - tu) * interpolate(f, [0, dai], [0, 1], kep);
  return (
    <div style={{ position: "absolute", left: 70, right: 70, bottom: 40, height: 3, background: C.line }}>
      <div style={{ width: `${p * 100}%`, height: "100%", background: C.clay, boxShadow: `0 0 10px ${C.clay}` }} />
    </div>
  );
};

/** HỘP BỘ NHỚ (vật chính): khung bo góc viền hổ phách, hàng nhãn mono trên, LƯỚI Ô lấp đầy lần lượt (quét trái → phải, phát sáng),
 *  dải lấp lánh ở đáy. `day` = số ô đầy (đếm từ trái, theo cột) tại cuối `tDay`; `chon` = chỉ số ô tô màu phụ (xanh lơ). */
export const HopBoNho: React.FC<Co & {
  x?: number; y?: number; w?: number; h?: number; cot?: number; hang?: number; day: number; tDay: number; daiDay?: number;
  nhanTrai?: string; nhanPhai?: string; nhanDuoi?: string; phuDuoi?: string; chon?: number[]; t0?: number; lapLanh?: boolean;
}> = ({ f, id, x = 960, y = 540, w = 640, h = 430, cot = 14, hang = 8, day, tDay, daiDay = 40, nhanTrai, nhanPhai, nhanDuoi, phuDuoi, chon = [], t0 = 0, lapLanh = true }) => {
  const C = mau(id, f), T = chuPC(id);
  const vao = lx(f, t0, 18);
  const pad = 26, top = 54, dayH = lapLanh ? h * 0.15 : 0;
  const gw = w - pad * 2, gh = h - top - pad - dayH - 10;
  const o = Math.min(gw / cot, gh / hang);
  const nDay = Math.round(day * lx(f, tDay, daiDay, (z) => z));
  return (
    <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, opacity: vao, transform: `translateY(${20 * (1 - vao)}px)` }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: 22, background: `linear-gradient(180deg, ${C.bgLift}, ${C.bg})`,
        border: `2px solid color-mix(in srgb, ${C.clay} 70%, transparent)`, boxShadow: `0 0 40px color-mix(in srgb, ${C.clay} 18%, transparent), inset 0 0 30px rgba(0,0,0,0.6)` }} />
      <div style={{ position: "absolute", left: pad, right: pad, top: 18, display: "flex", justifyContent: "space-between", fontFamily: T.mono, fontSize: 16,
        letterSpacing: "0.18em", textTransform: "uppercase", color: C.clay }}><span>{nhanTrai}</span><span>{nhanPhai}</span></div>
      <svg width={w} height={h} style={{ position: "absolute", inset: 0 }}>
        {Array.from({ length: cot * hang }, (_, i) => {
          const c = Math.floor(i / hang), r = i % hang;
          const daY = i < nDay, laChon = chon.includes(i);
          return <rect key={i} x={pad + c * o + 2} y={top + r * o + 2} width={o - 4} height={o - 4} rx={3}
            fill={laChon ? C.nhan2 : daY ? C.clay : "transparent"} fillOpacity={laChon || daY ? 0.55 + 0.45 * random(`o${i}`) : 0}
            stroke={laChon ? C.nhan2 : daY ? C.clay : C.lineLive} strokeOpacity={daY || laChon ? 0.9 : 0.35} strokeWidth={1.2}
            style={daY ? { filter: `drop-shadow(0 0 4px ${C.clay})` } : undefined} />;
        })}
        {lapLanh && Array.from({ length: 220 }, (_, i) => {
          const sx = pad + random(`lx${i}`) * gw, sy = h - pad - random(`ly${i}`) * dayH;
          const a = 0.25 + 0.75 * Math.abs(Math.sin(f / (6 + random(`lt${i}`) * 10) + i));
          return <circle key={`l${i}`} cx={sx} cy={sy} r={0.8 + random(`lr${i}`) * 1.6} fill={C.clay} opacity={a} />;
        })}
      </svg>
      {nhanDuoi && <div style={{ position: "absolute", left: 0, right: 0, top: h + 22, textAlign: "center", fontFamily: T.sans, fontWeight: T.dam, fontSize: 34, color: C.text }}>{nhanDuoi}</div>}
      {phuDuoi && <div style={{ position: "absolute", left: 0, right: 0, top: h + 68, textAlign: "center", fontFamily: T.mono, fontSize: 18, letterSpacing: "0.12em", color: C.textDim }}>{phuDuoi}</div>}
    </div>
  );
};

/** CÂU HỎI GÕ: "> câu hỏi?" mono gõ dần, rồi câu trả lời serif hổ phách hiện TỪNG TỪ (đúng nhịp lời). */
export const CauHoiGo: React.FC<Co & { t0: number; hoi: string; dap?: string; tDap?: number; x?: number; y?: number }> = ({ f, id, t0, hoi, dap, tDap, x = 760, y = 220 }) => {
  const C = mau(id, f), T = chuPC(id);
  const n = Math.max(0, Math.min(hoi.length, Math.floor((f - t0) * 1.3)));
  const tu = dap ? dap.split(" ") : [];
  const td = tDap ?? t0 + hoi.length / 1.3 + 8;
  return (
    <div style={{ position: "absolute", left: x, top: y }}>
      <div style={{ fontFamily: T.mono, fontSize: 32, color: C.text }}>
        <span style={{ color: C.clay }}>›</span> {hoi.slice(0, n)}
        {n < hoi.length && <span style={{ display: "inline-block", width: 14, height: 30, background: C.clay, marginLeft: 4, verticalAlign: -4 }} />}
      </div>
      <div style={{ marginTop: 22, fontFamily: T.serif, fontSize: 46, color: C.clay }}>
        {tu.map((w, i) => <span key={i} style={{ opacity: lx(f, td + i * 5, 8), marginRight: "0.28em", display: "inline-block" }}>{w}</span>)}
      </div>
    </div>
  );
};

/** SỐ LỚN CÓ NHÃN: nhãn mono hổ phách nhỏ ở trên, số rất to đếm lên, dòng mô tả mono mờ ở dưới. */
export const SoLonNhan: React.FC<Co & { t0: number; den: number; dv?: string; nhan?: string; mo?: string; x?: number; y?: number; co?: number; nhanMau?: boolean }> = ({
  f, id, t0, den, dv, nhan, mo, x = 1340, y = 380, co = 120, nhanMau,
}) => {
  const C = mau(id, f), T = chuPC(id);
  return (
    <div style={{ position: "absolute", left: x, top: y, opacity: lx(f, t0, 12) }}>
      {nhan && <div style={{ fontFamily: T.mono, fontSize: 18, letterSpacing: "0.2em", textTransform: "uppercase", color: C.clay, marginBottom: 10 }}>{nhan}</div>}
      <div style={{ color: nhanMau ? C.clay : C.text, display: "flex", alignItems: "baseline", gap: 18 }}>
        <SoLan f={f} t0={t0} den={den} co={co} font={T.sans} dam={T.dam} dai={40} />
        {dv && <span style={{ fontFamily: T.sans, fontWeight: T.dam, fontSize: co * 0.8 }}>{dv}</span>}
      </div>
      {mo && <div style={{ fontFamily: T.mono, fontSize: 18, letterSpacing: "0.12em", color: C.textFaint, marginTop: 10, textTransform: "uppercase" }}>{mo}</div>}
    </div>
  );
};

/** THANH SO SÁNH ngang: nhãn trên mỗi thanh, thanh mọc theo giá trị (thanh dẫn đầu màu nhấn), giá trị + ghi chú ("2,9× nhanh hơn"). */
export const ThanhSoSanh: React.FC<Co & { t0: number; ds: { nhan: string; gt: number; dv?: string; ghi?: string; nhan_mau?: boolean }[]; max?: number; x?: number; y?: number; w?: number }> = ({
  f, id, t0, ds, max, x = 1060, y = 380, w = 700,
}) => {
  const C = mau(id, f), T = chuPC(id);
  const m = max ?? Math.max(...ds.map((d) => d.gt));
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w }}>
      {ds.map((d, i) => {
        const p = lx(f, lech(t0, i, 10), 24);
        return (
          <div key={i} style={{ marginBottom: 34, opacity: Math.min(1, p * 2) }}>
            <div style={{ fontFamily: T.mono, fontSize: 20, color: C.textDim, marginBottom: 10 }}>{d.nhan}</div>
            <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
              <div style={{ width: (w * 0.72 * d.gt * p) / m, height: 22, borderRadius: 4, background: d.nhan_mau ? C.clay : C.textFaint,
                boxShadow: d.nhan_mau ? `0 0 16px color-mix(in srgb, ${C.clay} 60%, transparent)` : undefined }} />
              <span style={{ fontFamily: T.mono, fontSize: 22, color: C.text }}>{d.gt}{d.dv ?? ""}</span>
              {d.ghi && <span style={{ fontFamily: T.mono, fontSize: 22, color: C.clay }}>{d.ghi}</span>}
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** DÂY NỐI cong giữa 2 điểm, vẽ dần, các chấm sáng chạy dọc dây liên tục (dữ liệu đang đi) — màu phụ xanh lơ. */
export const DayNoi: React.FC<Co & { t0: number; tu: [number, number]; den: [number, number]; cong?: number; so?: number; mauDay?: string }> = ({
  f, id, t0, tu, den, cong = 0.18, so = 4, mauDay,
}) => {
  const C = mau(id, f);
  const md = mauDay ?? C.nhan2;
  const mx = (tu[0] + den[0]) / 2, my = (tu[1] + den[1]) / 2 - Math.hypot(den[0] - tu[0], den[1] - tu[1]) * cong;
  const p = lx(f, t0, 20);
  const pt = (u: number) => [(1 - u) ** 2 * tu[0] + 2 * (1 - u) * u * mx + u ** 2 * den[0], (1 - u) ** 2 * tu[1] + 2 * (1 - u) * u * my + u ** 2 * den[1]];
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <path d={`M ${tu[0]} ${tu[1]} Q ${mx} ${my} ${den[0]} ${den[1]}`} fill="none" stroke={md} strokeOpacity={0.5} strokeWidth={2.5}
        strokeDasharray="3000" strokeDashoffset={3000 * (1 - p)} />
      {p >= 1 && Array.from({ length: so }, (_, i) => {
        const [a, b] = pt(((f - t0) / 45 + i / so) % 1);
        return <circle key={i} cx={a} cy={b} r={5} fill={md} style={{ filter: `drop-shadow(0 0 8px ${md})` }} />;
      })}
    </svg>
  );
};

/** ĐỒNG HỒ ĐO: cung nền mờ, cung hổ phách tới giá trị `gt` (0..1), kim quay bằng lò xo êm, vạch chia; nhãn giữa đáy. */
export const DongHo: React.FC<Co & { t0: number; gt: number; x?: number; y?: number; r?: number; nhan?: string; so?: string }> = ({
  f, id, t0, gt, x = 560, y = 560, r = 230, nhan, so,
}) => {
  const C = mau(id, f), T = chuPC(id);
  const p = Math.min(1.02, loXo(f, t0, "mem")) * gt;
  const a0 = 135, a1 = 405, a = a0 + (a1 - a0) * p;
  const P = (deg: number, rr = r) => [x + rr * Math.cos((deg * Math.PI) / 180), y + rr * Math.sin((deg * Math.PI) / 180)];
  const cung = (d0: number, d1: number) => { const [sx, sy] = P(d0), [ex, ey] = P(d1); return `M ${sx} ${sy} A ${r} ${r} 0 ${d1 - d0 > 180 ? 1 : 0} 1 ${ex} ${ey}`; };
  const [kx, ky] = P(a, r * 0.78);
  return (
    <>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <path d={cung(a0, a1)} fill="none" stroke={C.line} strokeWidth={18} strokeLinecap="round" />
        {p > 0.001 && <path d={cung(a0, a)} fill="none" stroke={C.clay} strokeWidth={18} strokeLinecap="round" style={{ filter: `drop-shadow(0 0 12px ${C.clay})` }} />}
        {Array.from({ length: 11 }, (_, i) => { const d = a0 + ((a1 - a0) * i) / 10; const [x1, y1] = P(d, r - 34), [x2, y2] = P(d, r - 50);
          return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={C.textFaint} strokeWidth={2} />; })}
        <line x1={x} y1={y} x2={kx} y2={ky} stroke={C.text} strokeWidth={5} strokeLinecap="round" />
        <circle cx={x} cy={y} r={12} fill={C.text} />
      </svg>
      {so && <div style={{ position: "absolute", left: x - 200, width: 400, top: y + r * 0.35, textAlign: "center", fontFamily: T.sans, fontWeight: T.dam, fontSize: 54, color: C.text }}>{so}</div>}
      {nhan && <div style={{ position: "absolute", left: x - 200, width: 400, top: y + r * 0.35 + 66, textAlign: "center", fontFamily: T.mono, fontSize: 18, letterSpacing: "0.16em", textTransform: "uppercase", color: C.textDim }}>{nhan}</div>}
    </>
  );
};

/** NHÓM PILL có số: "1 · ý A   2 · ý B   3 · ý C" — pill `chon` viền + chữ màu nhấn, pill khác mờ. */
export const NhomPill: React.FC<Co & { ds: string[]; chon: number; y?: number; t0?: number }> = ({ f, id, ds, chon, y = 150, t0 = 0 }) => {
  const C = mau(id, f), T = chuPC(id);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", justifyContent: "center", gap: 18, opacity: lx(f, t0, 12) }}>
      {ds.map((d, i) => (
        <div key={i} style={{ padding: "10px 22px", borderRadius: 10, fontFamily: T.mono, fontSize: 22, whiteSpace: "nowrap",
          border: `1.5px solid ${i === chon ? C.clay : C.line}`, color: i === chon ? C.clay : C.textDim,
          background: i === chon ? `color-mix(in srgb, ${C.clay} 12%, transparent)` : "rgba(255,255,255,0.02)" }}>{i + 1} · {d}</div>
      ))}
    </div>
  );
};

/** TIÊU ĐỀ + CHÚ THÍCH NGHIÊNG: tiêu đề sans đậm căn giữa, dòng serif nghiêng hổ phách ngay dưới. */
export const TieuDeNghieng: React.FC<Co & { t0: number; chu: string; phu?: string; y?: number; co?: number }> = ({ f, id, t0, chu, phu, y = 150, co = 90 }) => {
  const C = mau(id, f), T = chuPC(id);
  const p = lx(f, t0, 18), q = lx(f, t0 + 10, 18);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: y, textAlign: "center" }}>
      <div style={{ fontFamily: T.sans, fontWeight: T.dam, fontSize: co, letterSpacing: "-0.02em", color: C.text, opacity: p, transform: `translateY(${20 * (1 - p)}px)` }}>{chu}</div>
      {phu && <div style={{ fontFamily: T.nghieng, fontStyle: "italic", fontSize: co * 0.42, color: C.clay, marginTop: 8, opacity: q }}>{phu}</div>}
    </div>
  );
};
