// BỘ COMPONENT phong cách MAU-KHOI-NHIP (02/12) — dựng lại hình khối / chuyển động của video mẫu "Self-filling résumé motion
// reel" (motionvideo.xyz). KHÔNG chép linh vật pixel của bản gốc (LuoiChamGon nhận hình riêng của chủ đề). Chữ truyền bằng prop.
// Luật gốc: một màu nhấn mang mọi chuyển cảnh; LÒ XO, không tuyến tính; mọi đổi trạng thái rơi đúng một nhịp (anchor lời nói).
// Trình tự gốc (gợi ý cho đoạn "nhấn"): GiayHoSo (đập xuống, dòng tự gõ) → nen_doi "lu" từ chấm cam (phóng vào chấm, phủ khung)
// → ThanhKyNang → VaoRa "quet-nhoe" → ChuDoiNet / ChuLatKieu → VaoRa "mong-mat" → LuoiChamGon (gợn → thành hình) → DuongHam +
// ChuNoiKhoi (nen_mau "nhan_3") → CotDem + DuongLoXo (nen "nhan_2") → MotChuMotNhip (nen_doi "cat" đen / cam xen kẽ).
import React from "react";
import { interpolate, random } from "remotion";
import { chuPC, mau } from "../lib/phong_cach";
import { kep, lech, loXo, lx, SoLan } from "./chung";

type Co = { f: number; id: string };

/** TỜ HỒ SƠ: tờ giấy ngà đập xuống (lò xo + xoay), tiêu đề rơi TỪNG CHỮ CÁI, các dòng tự gõ; ô vuông đầu dòng hóa cam khi `tick`. */
export const GiayHoSo: React.FC<Co & {
  t0: number; tieuDe: string; dong: { chu: string; t: number; tick?: number }[]; x?: number; y?: number; w?: number; h?: number; oAnh?: React.ReactNode;
}> = ({ f, id, t0, tieuDe, dong, x = 960, y = 540, w = 640, h = 860, oAnh }) => {
  const C = mau(id, f), T = chuPC(id);
  const s = loXo(f, t0, "nay");
  const giay = "#1B1B19";
  return (
    <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, borderRadius: 18, background: C.giay,
      transform: `translateY(${-300 * (1 - s)}px) rotate(${-6 * (1 - s)}deg) scale(${1 + 0.4 * (1 - s)})`, opacity: Math.min(1, s * 3),
      boxShadow: "0 40px 90px rgba(0,0,0,0.55)", fontFamily: T.sans, color: giay }}>
      <div style={{ position: "absolute", left: 56, top: 60, fontWeight: 900, fontSize: 78, letterSpacing: "-0.02em", display: "flex" }}>
        {tieuDe.split("").map((c, i) => {
          const p = loXo(f, lech(t0 + 8, i, 2), "nay");
          return <span key={i} style={{ display: "inline-block", whiteSpace: "pre", transform: `translateY(${-120 * (1 - p)}px) rotate(${(random(`r${i}`) - 0.5) * 50 * (1 - p)}deg)`,
            opacity: Math.min(1, p * 2) }}>{c}</span>;
        })}
      </div>
      <div style={{ position: "absolute", right: 56, top: 56, width: 130, height: 130, borderRadius: 10, border: `3px dashed ${oAnh ? "transparent" : "rgba(27,27,25,0.35)"}`,
        overflow: "hidden" }}>{oAnh}</div>
      <div style={{ position: "absolute", left: 56, top: 170, width: 300, height: 14, borderRadius: 7, background: "rgba(27,27,25,0.16)" }} />
      <div style={{ position: "absolute", left: 56, top: 196, width: 200, height: 10, borderRadius: 5, background: "rgba(27,27,25,0.1)" }} />
      {dong.map((d, i) => {
        const n = Math.max(0, Math.min(d.chu.length, Math.floor((f - d.t) * 1.4)));
        const tick = d.tick !== undefined && f >= d.tick;
        const pt = d.tick !== undefined ? loXo(f, d.tick, "nay") : 0;
        return (
          <div key={i} style={{ position: "absolute", left: 56, right: 56, top: 290 + i * 92, display: "flex", alignItems: "center", gap: 22,
            opacity: f >= d.t ? 1 : 0 }}>
            <div style={{ width: 26, height: 26, background: tick ? C.clay : giay, transform: `scale(${1 + 0.35 * Math.sin(Math.PI * Math.min(1, pt))})` }} />
            <div style={{ fontFamily: T.mono, fontSize: 30, fontWeight: 700, letterSpacing: "0.04em", minWidth: 200 }}>{d.chu.slice(0, n)}</div>
            <div style={{ flex: 1, height: 10, borderRadius: 5, background: "rgba(27,27,25,0.12)" }}>
              <div style={{ width: `${100 * lx(f, d.t + 6, 18)}%`, height: "100%", borderRadius: 5, background: "rgba(27,27,25,0.35)" }} />
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** THANH KỸ NĂNG: tiêu đề rất đậm + phụ đề serif nghiêng; mỗi hàng nhãn mono + mô tả mờ + thanh dày chạy tới % theo ĐƯỜNG CONG RIÊNG. */
export const ThanhKyNang: React.FC<Co & {
  tieuDe: string; phu?: string; t0: number; ds: { ten: string; phu?: string; pt: number; t: number }[];
}> = ({ f, id, tieuDe, phu, t0, ds }) => {
  const C = mau(id, f), T = chuPC(id);
  const cong = [(z: number) => z, (z: number) => 1 - Math.pow(1 - z, 3), (z: number) => z * z * (3 - 2 * z), (z: number) => Math.floor(z * 6) / 6, (z: number) => Math.sin((z * Math.PI) / 2)];
  return (
    <div style={{ position: "absolute", left: 110, right: 110, top: 70, fontFamily: T.sans, color: C.text }}>
      <div style={{ fontWeight: T.dam, fontSize: 130, letterSpacing: "-0.03em", lineHeight: 1, transform: `translateY(${30 * (1 - loXo(f, t0, "chac"))}px)` }}>{tieuDe}</div>
      {phu && <div style={{ fontFamily: T.nghieng, fontStyle: "italic", fontSize: 44, marginTop: 10, color: C.textDim }}>{phu}</div>}
      <div style={{ marginTop: 80 }}>
        {ds.map((d, i) => {
          const raw = i === 0 ? Math.min(1.06, loXo(f, d.t, "nay")) : cong[i % cong.length](lx(f, d.t, 28, (z) => z));
          const p = Math.max(0, raw) * d.pt;
          return (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 40, marginBottom: 58 }}>
              <div style={{ width: 300 }}>
                <div style={{ fontFamily: T.mono, fontWeight: 700, fontSize: 40 }}>{d.ten}</div>
                {d.phu && <div style={{ fontFamily: T.mono, fontSize: 22, color: C.textFaint }}>{d.phu}</div>}
              </div>
              <div style={{ flex: 1, height: 28, borderRadius: 14, background: C.line }}>
                <div style={{ width: `${p * 100}%`, height: "100%", borderRadius: 14, background: C.text }} />
              </div>
              <div style={{ width: 120, textAlign: "right", fontFamily: T.mono, fontSize: 36 }}>{Math.round(p * 100)}%</div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

/** CHỮ ĐỔI NÉT: một từ rất to đổi độ đậm mảnh → đen theo nhịp (`moc`), ô vuông cam như dấu chấm; phụ đề nghiêng màu nhấn. */
export const ChuDoiNet: React.FC<Co & { chu: string; moc: number[]; phu?: string; co?: number }> = ({ f, id, chu, moc, phu, co = 280 }) => {
  const C = mau(id, f), T = chuPC(id);
  const NET = [400, 900, 500, 800, 900];
  let k = -1;
  moc.forEach((m, i) => { if (f >= m) k = i; });
  const s = k >= 0 ? loXo(f, moc[k], "nay") : 0;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 540 - co * 0.7, textAlign: "center", color: C.text }}>
      <span style={{ fontFamily: T.sans, fontWeight: NET[Math.max(0, k) % NET.length], fontSize: co, letterSpacing: "-0.03em", display: "inline-block",
        transform: `scale(${1 + 0.06 * Math.sin(Math.PI * Math.min(1, s))})` }}>{chu}</span>
      <span style={{ display: "inline-block", width: co * 0.14, height: co * 0.14, background: C.clay, marginLeft: co * 0.04,
        transform: `scale(${k >= 0 ? Math.min(1.2, s) : 0})` }} />
      {phu && <div style={{ fontFamily: T.nghieng, fontStyle: "italic", fontSize: co * 0.17, color: C.clay, marginTop: co * 0.12 }}>{phu}</div>}
    </div>
  );
};

/** CHỮ LẬT KIỂU: mỗi chữ cái lật qua các kiểu chữ khác nhau (sans đen / serif nghiêng / mono / serif đậm) ở mỗi mốc `moc`. */
export const ChuLatKieu: React.FC<Co & { chu: string; moc: number[]; co?: number }> = ({ f, id, chu, moc, co = 280 }) => {
  const C = mau(id, f), T = chuPC(id);
  const KIEU: React.CSSProperties[] = [
    { fontFamily: T.sans, fontWeight: 900 }, { fontFamily: T.nghieng, fontStyle: "italic", fontWeight: 500 },
    { fontFamily: T.mono, fontWeight: 700 }, { fontFamily: T.serif, fontWeight: 900 }, { fontFamily: T.sans, fontWeight: 400 },
  ];
  let k = 0;
  moc.forEach((m) => { if (f >= m) k++; });
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 540 - co * 0.7, textAlign: "center", fontSize: co, color: C.text, letterSpacing: "-0.02em" }}>
      {chu.split("").map((c, i) => <span key={i} style={{ display: "inline-block", whiteSpace: "pre", ...KIEU[(k + i * (k > 0 ? 1 : 0)) % KIEU.length] }}>{c}</span>)}
    </div>
  );
};

/** LƯỚI CHẤM GỢN: lưới chấm trắng, vòng sóng lan từ tâm làm chấm phồng lên; ở `tHinh` các chấm thuộc `hinh` (mảng dòng '#'/'.')
 *  hóa ô vuông màu nhấn, chấm khác co lại → hiện hình (icon của chủ đề, KHÔNG phải linh vật của video mẫu). */
export const LuoiChamGon: React.FC<Co & { t0: number; hinh?: string[]; tHinh?: number; cot?: number; hang?: number }> = ({
  f, id, t0, hinh, tHinh, cot = 48, hang = 26,
}) => {
  const C = mau(id, f);
  const o = 1920 / cot, cx = 960, cy = 540;
  const rSong = (f - t0) * 34;
  const ph = tHinh !== undefined ? lx(f, tHinh, 18) : 0;
  const hc = hinh ? hinh[0].length : 0, hr = hinh ? hinh.length : 0;
  const c0 = Math.floor((cot - hc) / 2), r0 = Math.floor((hang - hr) / 2);
  const ds = [];
  for (let r = 0; r < hang; r++) for (let c = 0; c < cot; c++) {
    const x = (c + 0.5) * o, y = (r + 0.5) * (1080 / hang);
    const d = Math.hypot(x - cx, y - cy);
    const song = Math.exp(-Math.pow((d - rSong) / 120, 2));
    const vao = interpolate(rSong - d, [-40, 0], [0, 1], kep);
    const trong = hinh && hinh[r - r0]?.[c - c0] === "#";
    let size = (3 + 9 * song) * vao;
    if (ph > 0) size = trong ? interpolate(ph, [0, 1], [size, o * 0.86], kep) : size * (1 - ph);
    if (size < 0.4) continue;
    ds.push(trong && ph > 0.3
      ? <rect key={`${r}-${c}`} x={x - size / 2} y={y - size / 2} width={size} height={size} fill={C.clay} />
      : <circle key={`${r}-${c}`} cx={x} cy={y} r={size / 2} fill={C.text} />);
  }
  return <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>{ds}</svg>;
};

/** ĐƯỜNG HẦM VUÔNG: các khung vuông bo góc lồng nhau, mỗi khung xoay thêm, bay về phía máy quay (lặp). */
export const DuongHam: React.FC<Co & { t0: number; so?: number; toc?: number }> = ({ f, id, t0, so = 18, toc = 0.012 }) => {
  const C = mau(id, f);
  const p = lx(f, t0, 20);
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: p }}>
      {Array.from({ length: so }, (_, i) => {
        const z = (i / so + (f - t0) * toc) % 1;
        const s = Math.pow(z, 2.2) * 2.6;
        const w = 1500 * s, h = 1000 * s;
        return <rect key={i} x={960 - w / 2} y={540 - h / 2} width={w} height={h} rx={60 * s} fill="none"
          stroke={i % 4 === 0 ? C.clay : C.text} strokeOpacity={0.15 + 0.6 * z} strokeWidth={1 + 2 * z}
          transform={`rotate(${i * 9 + (f - t0) * 0.6} 960 540)`} />;
      })}
    </svg>
  );
};

/** CHỮ NỔI KHỐI 3D: chữ rất đậm có khối đùn (chồng bóng lệch) đập xuống bằng lò xo. */
export const ChuNoiKhoi: React.FC<Co & { t0: number; chu: string; co?: number; sau?: number; mauKhoi?: string }> = ({ f, id, t0, chu, co = 320, sau = 22, mauKhoi }) => {
  const C = mau(id, f), T = chuPC(id);
  const s = loXo(f, t0, "nay");
  const k = mauKhoi ?? "rgba(0,0,0,0.55)";
  const bong = Array.from({ length: sau }, (_, i) => `${i + 1}px ${i + 1}px 0 ${k}`).join(", ");
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 540 - co * 0.62, textAlign: "center", fontFamily: T.sans, fontWeight: 900,
      fontSize: co, letterSpacing: "-0.03em", color: C.clay, textShadow: bong,
      transform: `perspective(1400px) translateZ(${-600 * (1 - s)}px) rotateX(${20 * (1 - s)}deg) rotate(${-4 * (1 - s)}deg)`, opacity: Math.min(1, s * 2) }}>{chu}</div>
  );
};

/** CỘT ĐẾM: số to mono góc trên trái (đếm lên) + mô tả mono; cột đen mọc bằng lò xo theo từng mốc trên đường đáy. */
export const CotDem: React.FC<Co & { t0: number; so: number; nhan: string; cot: number[]; t: number[] }> = ({ f, id, t0, so, nhan, cot, t }) => {
  const C = mau(id, f), T = chuPC(id);
  return (
    <>
      <div style={{ position: "absolute", left: 110, top: 80, color: C.text }}>
        <SoLan f={f} t0={t0} dai={60} den={so} co={140} font={T.sans} dam={900} />
        <div style={{ fontFamily: T.mono, fontSize: 26, color: C.textDim, marginTop: 8 }}>{nhan}</div>
      </div>
      <div style={{ position: "absolute", left: 200, right: 200, top: 900, height: 3, background: C.text }} />
      {cot.map((h, i) => {
        const p = Math.max(0, loXo(f, t[i] ?? t0, "nay"));
        return <div key={i} style={{ position: "absolute", left: 260 + i * 170, top: 900 - 420 * h * p, width: 90, height: 420 * h * p, background: C.text }} />;
      })}
    </>
  );
};

/** ĐƯỜNG LÒ XO: đồ thị dao động tắt dần vẽ dần, chấm tròn trên đường + vạch dọc xuống đường đáy; nhãn nghiêng màu nhấn. */
export const DuongLoXo: React.FC<Co & { t0: number; dai?: number; nhan?: string }> = ({ f, id, t0, dai = 50, nhan }) => {
  const C = mau(id, f), T = chuPC(id);
  const N = 120, x0 = 260, x1 = 1660, yb = 900, yd = 520;
  const y = (u: number) => yd + (yb - yd) * Math.exp(-4.2 * u) * Math.cos(11 * u);
  const p = lx(f, t0, dai, (z) => z);
  const pts = Array.from({ length: N + 1 }, (_, i) => [x0 + ((x1 - x0) * i) / N, y(i / N)] as const).filter((_, i) => i / N <= p);
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <line x1={x0} x2={x1} y1={yb} y2={yb} stroke={C.text} strokeWidth={3} />
      {pts.length > 1 && <path d={"M " + pts.map((q) => q.join(" ")).join(" L ")} fill="none" stroke={C.text} strokeWidth={4} />}
      {pts.filter((_, i) => i % 12 === 0).map(([a, b], i) => (
        <g key={i}><line x1={a} x2={a} y1={b} y2={yb} stroke={C.text} strokeWidth={2} /><circle cx={a} cy={b} r={9} fill={C.text} /></g>
      ))}
      {nhan && <text x={x1 - 300} y={yd - 40} fontFamily={T.nghieng} fontStyle="italic" fontSize={44} fill={C.clay} opacity={p}>{nhan}</text>}
    </svg>
  );
};

/** MỘT CHỮ MỖI NHỊP: câu chốt hiện từng chữ ở giữa khung, chữ mới thay chữ cũ (nhòe ngang + lò xo) — `t` = mốc lời của chữ. */
export const MotChuMotNhip: React.FC<Co & { ds: { chu: string; t: number }[]; co?: number }> = ({ f, id, ds, co = 260 }) => {
  const C = mau(id, f), T = chuPC(id);
  let k = -1;
  ds.forEach((d, i) => { if (f >= d.t) k = i; });
  if (k < 0) return null;
  const s = loXo(f, ds[k].t, "nay"), b = lx(f, ds[k].t, 6);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 540 - co * 0.62, textAlign: "center", fontFamily: T.sans, fontWeight: 900, fontSize: co,
      letterSpacing: "-0.03em", color: C.text, transform: `scale(${0.85 + 0.15 * s})`, filter: b < 1 ? `blur(${10 * (1 - b)}px)` : undefined }}>{ds[k].chu}</div>
  );
};
