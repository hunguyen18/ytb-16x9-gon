// BỘ COMPONENT phong cách DEM-CAM (02/12) — dựng lại hình khối / chuyển động của video mẫu "Dub promo video" (motionvideo.xyz),
// KHÔNG logo / tên miền / ảnh người của bản gốc. Mọi chữ truyền vào bằng prop (cảnh gọi chu(ID, …)). f = frame từ đầu đoạn.
// Trình tự gốc (gợi ý cho đoạn "trình diễn"): LuoiDanDuong + NhanHaiPhan + ThanhGo (gõ địa chỉ) → VaoRa "vet" (ép thành vệt cam)
// → VienThuoc (viên thuốc + quầng cam) → VongGon + QuaCauCham + SoLan → BangSoLieu (VaoRa "nghieng") + TheThongBao → MangLuoiNut
// + CauLon → ChuMontage (nen_doi "cat" mỗi chữ) → nền sáng NenMesh + CauLon.
import React from "react";
import { interpolate, random } from "remotion";
import { mau, chuPC } from "../lib/phong_cach";
import { GoChu, kep, lech, loXo, lx, SoLan } from "./chung";

type Co = { f: number; id: string };

/** LƯỚI DẪN ĐƯỜNG: 2 đường dọc + 2 đường ngang mảnh kéo dài từ tâm ra mép (khung nền đầu video). */
export const LuoiDanDuong: React.FC<Co & { t0?: number; x?: number[]; y?: number[] }> = ({ f, id, t0 = 0, x = [420, 1500], y = [300, 780] }) => {
  const C = mau(id, f);
  const p = lx(f, t0, 30);
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      {x.map((v, i) => <line key={`x${i}`} x1={v} x2={v} y1={540 - 540 * p} y2={540 + 540 * p} stroke={C.line} strokeWidth={1.5} />)}
      {y.map((v, i) => <line key={`y${i}`} y1={v} y2={v} x1={960 - 960 * p} x2={960 + 960 * p} stroke={C.line} strokeWidth={1.5} />)}
    </svg>
  );
};

/** NHÃN HAI PHẦN mono viết hoa: "A · B" — B màu nhấn. */
export const NhanHaiPhan: React.FC<Co & { a: string; b?: string; t0?: number; x?: number; y?: number; co?: number }> = ({
  f, id, a, b, t0 = 0, x = 960, y = 330, co = 22,
}) => {
  const C = mau(id, f), T = chuPC(id);
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: "translateX(-50%)", fontFamily: T.mono, fontSize: co,
      letterSpacing: "0.28em", textTransform: "uppercase", whiteSpace: "nowrap", opacity: lx(f, t0, 12), color: C.textDim }}>
      {a}{b && <> <span style={{ opacity: 0.5 }}>·</span> <span style={{ color: C.clay }}>{b}</span></>}
    </div>
  );
};

/** THANH GÕ: chuỗi mono gõ từng ký tự có con trỏ cam; dài quá khung thì trượt sang trái để con trỏ luôn trong khung. */
export const ThanhGo: React.FC<Co & { t0: number; chu: string; sang?: string; co?: number; rong?: number; x?: number; y?: number; nhip?: number }> = ({
  f, id, t0, chu, sang, co = 42, rong = 1240, x = 960, y = 470, nhip = 1.6,
}) => {
  const C = mau(id, f), T = chuPC(id);
  const n = Math.max(0, Math.min(chu.length, Math.floor((f - t0) * nhip)));
  const w = n * co * 0.6;
  const dx = Math.max(0, w - rong * 0.86);
  const i = sang ? chu.indexOf(sang) : -1;
  return (
    <div style={{ position: "absolute", left: x - rong / 2, top: y, width: rong, height: co * 1.4, overflow: "hidden",
      maskImage: "linear-gradient(90deg, transparent, #000 8%, #000 92%, transparent)" }}>
      <div style={{ position: "absolute", left: 0, top: 0, transform: `translateX(${-dx}px)`, fontFamily: T.mono, fontSize: co, color: C.textDim, whiteSpace: "pre" }}>
        {i < 0 ? <GoChu f={f} t0={t0} chu={chu} nhip={nhip} troMau={C.clay} /> : (
          <>
            {chu.slice(0, Math.min(n, i))}
            <span style={{ color: C.text }}>{n > i ? chu.slice(i, Math.min(n, i + sang!.length)) : ""}</span>
            {n > i + sang!.length ? chu.slice(i + sang!.length, n) : ""}
            <span style={{ display: "inline-block", width: "0.08em", height: "1em", marginLeft: "0.04em", verticalAlign: "-0.12em",
              background: C.clay, opacity: n < chu.length || Math.floor(f / 15) % 2 === 0 ? 1 : 0 }} />
          </>
        )}
      </div>
    </div>
  );
};

/** VIÊN THUỐC: khung bo tròn tối viền mờ, icon + chữ 2 màu (phần `nhan` màu cam), quầng cam tỏa sau lưng khi `hao`. */
export const VienThuoc: React.FC<Co & { t0: number; chu: string; nhan?: string; icon?: React.ReactNode; co?: number; x?: number; y?: number; hao?: number }> = ({
  f, id, t0, chu, nhan, icon, co = 64, x = 960, y = 540, hao,
}) => {
  const C = mau(id, f), T = chuPC(id);
  const s = loXo(f, t0, "chac");
  const h = hao === undefined ? lx(f, t0 + 6, 20) : hao;
  return (
    <>
      <div style={{ position: "absolute", left: x - 900, top: y - 600, width: 1800, height: 1200, opacity: h * 0.9,
        background: `radial-gradient(ellipse at 50% 50%, color-mix(in srgb, ${C.clay} 55%, transparent) 0%, transparent 55%)` }} />
      <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%, -50%) scale(${0.6 + 0.4 * s})`, opacity: Math.min(1, s * 2),
        display: "flex", alignItems: "center", gap: co * 0.3, padding: `${co * 0.32}px ${co * 0.5}px`, borderRadius: co,
        background: "rgba(12,12,12,0.92)", border: `2px solid ${C.lineLive}`, boxShadow: `0 0 ${60 * h}px color-mix(in srgb, ${C.clay} 40%, transparent)`,
        fontFamily: T.sans, fontWeight: T.dam, fontSize: co, color: C.text, whiteSpace: "nowrap" }}>
        {icon}{chu}{nhan && <span style={{ color: C.clay }}>{nhan}</span>}
      </div>
    </>
  );
};

/** VÒNG GỢN: các vòng tròn đồng tâm lan ra và mờ dần từ (x, y). */
export const VongGon: React.FC<Co & { t0: number; x?: number; y?: number; so?: number; dai?: number }> = ({ f, id, t0, x = 960, y = 540, so = 4, dai = 40 }) => {
  const C = mau(id, f);
  if (f < t0) return null;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      {Array.from({ length: so }, (_, i) => {
        const p = interpolate(f - t0 - i * 7, [0, dai], [0, 1], kep);
        if (p <= 0 || p >= 1) return null;
        return <circle key={i} cx={x} cy={y} r={60 + 700 * p} fill="none" stroke={i % 2 ? C.text : C.clay} strokeOpacity={0.55 * (1 - p)} strokeWidth={2} />;
      })}
    </svg>
  );
};

/** QUẢ CẦU CHẤM: nửa quả cầu chấm sáng nhô lên từ đáy khung, viền cam tỏa; cung sáng bay giữa các điểm (vĩ, kinh độ). */
export const QuaCauCham: React.FC<Co & { t0: number; cx?: number; cy?: number; r?: number; cung?: [number, number, number, number][]; quay?: number }> = ({
  f, id, t0, cx = 960, cy = 1320, r = 860, cung = [[20, -30, 35, 40], [10, 60, 40, -10]], quay = 0.25,
}) => {
  const C = mau(id, f);
  const len = lx(f, t0, 30);
  const y0 = cy + 500 * (1 - len);
  const goc = (f * quay * Math.PI) / 180;
  const chieu = (lat: number, lon: number) => {
    const a = (lat * Math.PI) / 180, b = (lon * Math.PI) / 180 + goc;
    const x = Math.cos(a) * Math.sin(b), y = -Math.sin(a), z = Math.cos(a) * Math.cos(b);
    return { x: cx + r * x, y: y0 + r * y * 0.98, z };
  };
  const N = 900, cham = [];
  for (let i = 0; i < N; i++) {
    const lat = Math.asin(1 - (2 * (i + 0.5)) / N) * (180 / Math.PI);
    const lon = (i * 137.508) % 360;
    const p = chieu(lat, lon);
    if (p.z <= 0.02 || p.y > 1100) continue;
    const sang = random(`g${i}`) > 0.82;
    cham.push(<circle key={i} cx={p.x} cy={p.y} r={sang ? 3.2 : 2} fill={sang ? C.clay : C.text} opacity={(sang ? 0.9 : 0.35) * p.z} />);
  }
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: len }}>
      <defs>
        <radialGradient id={`vien-${id}`} cx="50%" cy="50%" r="50%">
          <stop offset="88%" stopColor={C.clay} stopOpacity={0} /><stop offset="99%" stopColor={C.clay} stopOpacity={0.75} />
          <stop offset="100%" stopColor={C.clay} stopOpacity={0} />
        </radialGradient>
      </defs>
      <circle cx={cx} cy={y0} r={r * 1.04} fill={`url(#vien-${id})`} />
      <circle cx={cx} cy={y0} r={r} fill="rgba(0,0,0,0.55)" />
      {cham}
      {cung.map(([la1, lo1, la2, lo2], i) => {
        const a = chieu(la1, lo1), b = chieu(la2, lo2);
        const mx = (a.x + b.x) / 2, my = Math.min(a.y, b.y) - 220;
        const p = lx(f, t0 + 20 + i * 12, 30);
        const d = `M ${a.x} ${a.y} Q ${mx} ${my} ${b.x} ${b.y}`;
        const tx = (1 - p) ** 2 * a.x + 2 * (1 - p) * p * mx + p ** 2 * b.x, ty = (1 - p) ** 2 * a.y + 2 * (1 - p) * p * my + p ** 2 * b.y;
        return (
          <g key={`c${i}`}>
            <path d={d} fill="none" stroke={C.clay} strokeWidth={2.5} strokeDasharray="2000" strokeDashoffset={2000 * (1 - p)} opacity={0.9} />
            {p > 0 && p < 1 && <circle cx={tx} cy={ty} r={8} fill={C.clay} style={{ filter: `drop-shadow(0 0 12px ${C.clay})` }} />}
            <circle cx={a.x} cy={a.y} r={7} fill={C.clay} /><circle cx={b.x} cy={b.y} r={7 * p} fill={C.clay} />
          </g>
        );
      })}
    </svg>
  );
};

/** BẢNG SỐ LIỆU tối: tiêu đề nhỏ, 3 ô số (nhãn + số lăn), ô `chon` gạch chân màu; biểu đồ vùng mọc trái → phải, chấm đầu đường.
 *  Bọc VaoRa kieu "nghieng" để vào kiểu thẻ nghiêng phối cảnh. */
export const BangSoLieu: React.FC<Co & {
  t0: number; tieuDe?: string; o: { nhan: string; so: number; truoc?: string }[]; chon?: number; duLieu: number[]; tVe?: number;
  x?: number; y?: number; w?: number; h?: number; mauDuong?: string;
}> = ({ f, id, t0, tieuDe, o, chon = 0, duLieu, tVe, x = 960, y = 560, w = 1300, h = 720, mauDuong }) => {
  const C = mau(id, f), T = chuPC(id);
  const md = mauDuong ?? C.nhan2;
  const cw = w - 120, ch = h * 0.42, max = Math.max(...duLieu) * 1.1;
  const pts = duLieu.map((v, i) => [60 + (cw * i) / (duLieu.length - 1), h - 50 - (ch * v) / max] as const);
  const pv = lx(f, tVe ?? t0 + 10, 50, (z) => z);
  const xc = 60 + cw * pv;
  const duong = "M " + pts.map((p) => p.join(" ")).join(" L ");
  const vung = `${duong} L ${pts[pts.length - 1][0]} ${h - 50} L 60 ${h - 50} Z`;
  let dau = pts[0];
  for (let i = 1; i < pts.length; i++) if (pts[i][0] <= xc) dau = pts[i];
  return (
    <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, borderRadius: 22, overflow: "hidden",
      background: "linear-gradient(180deg, #161616, #0B0B0B)", border: `1.5px solid ${C.line}`, boxShadow: "0 50px 120px rgba(0,0,0,0.7)",
      fontFamily: T.sans, color: C.text }}>
      {tieuDe && <div style={{ position: "absolute", left: 40, top: 30, fontFamily: T.mono, fontSize: 20, color: C.textDim, letterSpacing: "0.1em" }}>{tieuDe}</div>}
      <div style={{ position: "absolute", left: 40, right: 40, top: 80, display: "flex", gap: 24 }}>
        {o.map((c, i) => (
          <div key={i} style={{ flex: 1, padding: "16px 20px 22px", borderRadius: 14, background: i === chon ? "rgba(255,255,255,0.05)" : undefined,
            borderBottom: `3px solid ${i === chon ? md : "transparent"}`, opacity: i === chon ? 1 : 0.55 }}>
            <div style={{ fontSize: 22, color: C.textDim, marginBottom: 10 }}>{c.nhan}</div>
            <SoLan f={f} t0={lech(t0 + 6, i, 4)} den={c.so} co={64} dam={T.dam} font={T.sans} truoc={c.truoc} />
          </div>
        ))}
      </div>
      <svg width={w} height={h} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id={`vung-${id}`} x1="0" x2="0" y1="0" y2="1">
            <stop offset="0%" stopColor={md} stopOpacity={0.55} /><stop offset="100%" stopColor={md} stopOpacity={0} />
          </linearGradient>
          <clipPath id={`cat-${id}`}><rect x={0} y={0} width={xc} height={h} /></clipPath>
        </defs>
        <g clipPath={`url(#cat-${id})`}>
          <path d={vung} fill={`url(#vung-${id})`} />
          <path d={duong} fill="none" stroke={md} strokeWidth={4} strokeLinejoin="round" />
        </g>
        {pv > 0 && <circle cx={dau[0]} cy={dau[1]} r={9} fill="#fff" style={{ filter: `drop-shadow(0 0 10px ${md})` }} />}
      </svg>
    </div>
  );
};

/** THẺ THÔNG BÁO trượt từ phải vào, xếp chồng (danh sách sự kiện / kết quả). */
export const TheThongBao: React.FC<Co & { t0: number; ds: { chu: string; phu?: string; so?: string }[]; x?: number; y?: number; w?: number }> = ({
  f, id, t0, ds, x = 1180, y = 420, w = 560,
}) => {
  const C = mau(id, f), T = chuPC(id);
  return (
    <>
      {ds.map((d, i) => {
        const p = loXo(f, lech(t0, i, 6), "chac");
        return (
          <div key={i} style={{ position: "absolute", left: x + 400 * (1 - p), top: y + i * 108, width: w, opacity: Math.min(1, p * 1.5),
            display: "flex", alignItems: "center", gap: 18, padding: "18px 22px", borderRadius: 16, background: "#151515",
            border: `1.5px solid ${C.line}`, boxShadow: "0 20px 50px rgba(0,0,0,0.5)", fontFamily: T.sans }}>
            <div style={{ width: 46, height: 46, borderRadius: 12, background: `color-mix(in srgb, ${C.nhan3} 25%, transparent)`,
              border: `1.5px solid ${C.nhan3}` }} />
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: 24, fontWeight: 600, color: C.text }}>{d.chu}</div>
              {d.phu && <div style={{ fontSize: 18, color: C.textDim, fontFamily: T.mono }}>{d.phu}</div>}
            </div>
            {d.so && <div style={{ fontSize: 26, fontWeight: 700, color: C.nhan3 }}>{d.so}</div>}
          </div>
        );
      })}
    </>
  );
};

/** MẠNG LƯỚI NÚT: nút tâm phát sáng (truyền `tam`), các nút tròn bật ra lần lượt trên 2 vòng, dây vẽ dần về tâm, nhãn xanh "+x"
 *  bật ở vài nút. `nutNoi` = nội dung mỗi nút (icon / chữ cái) — mặc định chấm. */
export const MangLuoiNut: React.FC<Co & {
  t0: number; tam?: React.ReactNode; n?: number; cx?: number; cy?: number; banKinh?: [number, number]; nhan?: { i: number; chu: string; t: number }[];
  nutNoi?: (i: number) => React.ReactNode;
}> = ({ f, id, t0, tam, n = 30, cx = 960, cy = 560, banKinh = [230, 400], nhan = [], nutNoi }) => {
  const C = mau(id, f);
  const sTam = loXo(f, t0, "nay");
  const nut = Array.from({ length: n }, (_, i) => {
    const vong = i % 3 === 0 ? 0 : 1;
    const a = (i / n) * Math.PI * 2 + random(`a${i}`) * 0.3;
    const rr = banKinh[vong] * (0.85 + random(`r${i}`) * 0.3);
    return { x: cx + Math.cos(a) * rr * 1.55, y: cy + Math.sin(a) * rr * 0.78, t: t0 + 8 + vong * 10 + random(`t${i}`) * 14, s: 30 + random(`s${i}`) * 22 };
  });
  return (
    <>
      <div style={{ position: "absolute", left: cx - 700, top: cy - 450, width: 1400, height: 900, opacity: 0.8 * sTam,
        background: `radial-gradient(ellipse at 50% 50%, color-mix(in srgb, ${C.nhan2} 35%, transparent) 0%, transparent 60%)` }} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {nut.map((d, i) => {
          const p = lx(f, d.t, 14);
          return <line key={i} x1={cx} y1={cy} x2={cx + (d.x - cx) * p} y2={cy + (d.y - cy) * p} stroke={C.line} strokeWidth={1.5} />;
        })}
      </svg>
      {nut.map((d, i) => {
        const s = loXo(f, d.t, "nay");
        return (
          <div key={i} style={{ position: "absolute", left: d.x - d.s / 2, top: d.y - d.s / 2, width: d.s, height: d.s, borderRadius: "50%",
            transform: `scale(${s})`, background: "#1C1C1C", border: `2px solid ${C.lineLive}`, display: "flex", alignItems: "center",
            justifyContent: "center", overflow: "hidden" }}>{nutNoi?.(i)}</div>
        );
      })}
      {nhan.map((b, k) => {
        const d = nut[b.i % n], s = loXo(f, b.t, "nay");
        return (
          <div key={`b${k}`} style={{ position: "absolute", left: d.x + 18, top: d.y - 44, transform: `scale(${s})`, transformOrigin: "0 100%",
            padding: "4px 12px", borderRadius: 10, background: `color-mix(in srgb, ${C.nhan3} 22%, #0b0b0b)`, border: `1.5px solid ${C.nhan3}`,
            color: C.nhan3, fontWeight: 700, fontSize: 22, whiteSpace: "nowrap" }}>{b.chu}</div>
        );
      })}
      <div style={{ position: "absolute", left: cx - 75, top: cy - 75, width: 150, height: 150, borderRadius: "50%", transform: `scale(${sTam})`,
        background: "#fff", boxShadow: `0 0 80px 20px color-mix(in srgb, #ffffff 35%, transparent)`, display: "flex", alignItems: "center",
        justifyContent: "center" }}>{tam}</div>
    </>
  );
};

/** CÂU LỚN: câu khẳng định to, một từ (`nhan`) tô dải màu cam → tím; các từ bật lên lần lượt. */
export const CauLon: React.FC<Co & { t0: number; truoc: string; nhan?: string; sau?: string; co?: number; y?: number; gachDuoi?: boolean }> = ({
  f, id, t0, truoc, nhan, sau, co = 120, y = 160, gachDuoi,
}) => {
  const C = mau(id, f), T = chuPC(id);
  const tu = [...truoc.split(" ").map((w) => ({ w, n: false })), ...(nhan ? [{ w: nhan, n: true }] : []), ...(sau ? sau.split(" ").map((w) => ({ w, n: false })) : [])];
  return (
    <div style={{ position: "absolute", left: 80, right: 80, top: y, textAlign: "center", fontFamily: T.sans, fontWeight: T.dam, fontSize: co,
      letterSpacing: "-0.03em", lineHeight: 1.08, color: C.text }}>
      {tu.map((x, i) => {
        const p = loXo(f, lech(t0, i, 3), "chac");
        return (
          <span key={i} style={{ display: "inline-block", marginRight: "0.25em", transform: `translateY(${40 * (1 - p)}px)`, opacity: Math.min(1, p * 1.4),
            ...(x.n ? (gachDuoi ? { color: C.clay, textDecoration: `underline ${C.clay}`, textDecorationThickness: co * 0.06, textUnderlineOffset: co * 0.14 }
              : { background: `linear-gradient(90deg, ${C.clay}, ${C.nhan2})`, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }) : {}) }}>
            {x.w}
          </span>
        );
      })}
    </div>
  );
};

/** NỀN MESH SÁNG (đoạn kết, nen_mau "giay"): các vầng màu mờ trôi ở đáy + lưới rất mảnh. */
export const NenMesh: React.FC<Co> = ({ f, id }) => {
  const C = mau(id, f);
  const vang = [[0.3, C.clay], [0.55, C.nhan2], [0.75, C.nhan3]] as const;
  return (
    <>
      <div style={{ position: "absolute", inset: 0, background: `linear-gradient(${C.line} 1px, transparent 1px) 0 0 / 80px 80px, linear-gradient(90deg, ${C.line} 1px, transparent 1px) 0 0 / 80px 80px`, opacity: 0.6 }} />
      {vang.map(([x, m], i) => (
        <div key={i} style={{ position: "absolute", left: 1920 * x - 420 + 40 * Math.sin(f / 40 + i), top: 760 + 30 * Math.cos(f / 50 + i * 2),
          width: 840, height: 600, borderRadius: "50%", background: m, opacity: 0.35, filter: "blur(120px)" }} />
      ))}
    </>
  );
};

/** CHỮ MONTAGE: mỗi chữ chiếm cả khung một nhịp ngắn, vào bằng quét nhòe — đổi nền từng nhịp bằng `nen_doi` kiểu "cat"/"quet". */
export const ChuMontage: React.FC<Co & { ds: { chu: string; t: number }[]; co?: number }> = ({ f, id, ds, co = 170 }) => {
  const C = mau(id, f), T = chuPC(id);
  let k = -1;
  ds.forEach((d, i) => { if (f >= d.t) k = i; });
  if (k < 0) return null;
  const p = lx(f, ds[k].t, 8);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 540 - co * 0.62, textAlign: "center", fontFamily: T.sans, fontWeight: T.dam,
      fontSize: co, letterSpacing: "-0.04em", color: C.text, transform: `translateX(${260 * (1 - p)}px)`, filter: p < 1 ? `blur(${14 * (1 - p)}px)` : undefined }}>
      {ds[k].chu}
    </div>
  );
};
