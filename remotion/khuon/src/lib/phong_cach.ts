// PHONG CÁCH THEO TỪNG ĐOẠN (02/12) — video có BỘ phong cách (bat_dau --phong-cach a,b,c → anim/phong_cach_bo.json);
// mỗi beat chọn 1 phong cách (`phong_cach` trong beats.json, trống = đầu bộ) + tùy chọn:
//   `nen_mau`  vai màu làm NỀN TOÀN KHUNG cả đoạn (VD "nhan", "nhan_2", "giay");
//   `nen_doi`  NỀN ĐỔI GIỮA ĐOẠN: [{ "f": 90, "nen": "nhan", "kieu": "lu" | "quet" | "cat", "x": 960, "y": 540, "dai": 14 }]
//              f = frame tính từ đầu đoạn; "lu" = màu mới lan tròn từ (x, y) (phóng vào chấm màu), "quet" = quét ngang có mép
//              nhòe (whip), "cat" = cắt thẳng; nen "" = về nền gốc của phong cách. Stage vẽ — toàn khung, sau ô mặt.
// TRONG CẢNH dùng:   const f = useCurrentFrame(); const C = mau(ID, f); const T = chuPC(ID);
//   C.bg C.bgLift C.line C.lineLive C.text C.textDim C.textFaint C.clay(= nhấn chính) C.nhan2 C.nhan3 C.giay
//   T.sans T.serif T.mono T.nghieng (italic serif) · T.dam (độ đậm tiêu đề)
// Component của từng phong cách: src/phong_cach/<so_tay | mau_khoi | dem_cam>.tsx (+ chuyen_canh.tsx dùng chung).
// Lõi khuôn (chang_c chép lại mỗi lần). Project cũ không có bộ → mọi hàm trả đúng tokens.ts (không đổi gì).
import BO from "../../phong_cach_bo.json";
import { BEATS } from "./timing";
import { C as C0, F as F0 } from "./tokens";

type PC = {
  ten?: string;
  mau?: Record<string, string>;
  tren?: Record<string, string>;            // màu chữ khi nền là vai màu đó (VD tren.nhan = chữ đen trên nền cam)
  nhan_tren?: Record<string, string>;       // màu NHẤN khi nền là vai màu đó (đủ tương phản)
  font?: Record<string, string>;
  nen_kieu?: "phang" | "luoi" | "cham" | "toa";
  dam?: number;
};
export type NenDoi = { f: number; nen: string; kieu?: "lu" | "quet" | "cat"; x?: number; y?: number; dai?: number };
const bo = BO as Record<string, PC>;
const DS = Object.keys(bo);
const bt = (id: string) => BEATS.find((x) => x.id === id) as { phong_cach?: string; nen_mau?: string; nen_doi?: NenDoi[] } | undefined;

export const tenPC = (id: string): string => {
  const b = bt(id);
  return (b?.phong_cach && bo[b.phong_cach] ? b.phong_cach : DS[0]) ?? "";
};

/** các mốc nền của đoạn (đã sắp) — mốc 0 = nen_mau (hoặc nền gốc ""). */
export const mocNen = (id: string): NenDoi[] =>
  [{ f: -1, nen: bt(id)?.nen_mau ?? "", kieu: "cat" as const }, ...[...(bt(id)?.nen_doi ?? [])].sort((a, b) => a.f - b.f)];

/** vai nền đang hiện ở frame f (đổi vai ở GIỮA chuyển nền để chữ đổi màu cùng lúc nền phủ quá nửa). */
const vaiNen = (id: string, f?: number): string => {
  const ds = mocNen(id);
  if (f === undefined) return ds[0].nen;
  let v = ds[0].nen;
  for (const m of ds.slice(1)) if (f >= m.f + (m.kieu === "cat" ? 0 : (m.dai ?? 14) / 2)) v = m.nen;
  return v;
};

const khac = (x: string, nen: string | undefined, chu: string | undefined) =>
  nen && x.toLowerCase() === nen.toLowerCase() ? chu ?? x : x;

/** bảng màu của phong cách khi nền là vai `nm` ("" = nền gốc). */
export const bangMau = (ten: string, nm: string) => {
  const p = bo[ten];
  const m = p?.mau;
  if (!m) return { ...C0, nhan2: C0.clay, nhan3: C0.clay, giay: "#EFECE3" };
  const nen = nm && m[nm] ? m[nm] : m.nen;
  const tren = !!(nm && p.tren?.[nm]);
  const chu = tren ? p.tren![nm] : m.chu;
  return {
    bg: nen ?? C0.bg,
    bgLift: tren ? nen : m.nen_noi ?? C0.bgLift,
    line: tren ? `color-mix(in srgb, ${chu} 14%, transparent)` : m.vien ?? C0.line,
    lineLive: tren ? `color-mix(in srgb, ${chu} 45%, transparent)` : m.vien_sang ?? C0.lineLive,
    text: chu ?? C0.text,
    textDim: tren ? `color-mix(in srgb, ${chu} 70%, transparent)` : m.chu_phu ?? C0.textDim,
    textFaint: tren ? `color-mix(in srgb, ${chu} 45%, transparent)` : m.chu_mo ?? C0.textFaint,
    // nền là 1 vai màu: nhấn chính lấy nhan_tren[vai] (phong cách tự chọn cho đủ tương phản); màu phụ trùng nền → đổi sang màu chữ
    clay: tren ? (p.nhan_tren?.[nm] ?? chu) : m.nhan ?? C0.clay,
    nhan2: khac(m.nhan_2 ?? m.nhan ?? C0.clay, nen, chu),
    nhan3: khac(m.nhan_3 ?? m.nhan_2 ?? m.nhan ?? C0.clay, nen, chu),
    giay: m.giay ?? "#EFECE3",
  };
};
export type BangMau = ReturnType<typeof bangMau>;

/** màu của đoạn — truyền f (useCurrentFrame) khi đoạn có nen_doi để chữ đổi màu theo nền. */
export const mau = (id: string, f?: number): BangMau => bangMau(tenPC(id), vaiNen(id, f));

const MONO = "Consolas, 'Courier New', monospace";   // dự phòng (project cũ chưa có JetBrains Mono trong assets/fonts)
export const chuPC = (id: string) => {
  const f = bo[tenPC(id)]?.font ?? {};
  const q = (x: string | undefined, d: string) => (x ? `'${x}', ${d}` : d);
  return {
    sans: q(f.chu, F0.sans),
    serif: q(f.tieu_de_serif, F0.serif),
    mono: f.mono ? `'${f.mono}', ${MONO}` : MONO,
    nghieng: q(f.nghieng ?? f.tieu_de_serif, F0.serif),     // dùng kèm fontStyle: "italic"
    dam: bo[tenPC(id)]?.dam ?? 700,
  };
};
export type ChuPC = ReturnType<typeof chuPC>;

/** nền CSS của 1 vai ("" = nền gốc có lưới / chấm / tỏa sáng của phong cách). */
export const nenVai = (ten: string, nm: string, macDinh: string): string => {
  const p = bo[ten];
  if (!p?.mau) return macDinh;
  const C = bangMau(ten, nm);
  const k = nm ? "phang" : p.nen_kieu ?? "toa";
  const toa = `radial-gradient(ellipse at 50% 42%, ${C.bgLift} 0%, ${C.bg} 72%)`;
  if (k === "phang") return C.bg;
  if (k === "luoi") return `linear-gradient(${C.line} 1px, transparent 1px) 0 0 / 96px 96px, linear-gradient(90deg, ${C.line} 1px, transparent 1px) 0 0 / 96px 96px, ${toa}`;
  if (k === "cham") return `radial-gradient(${C.line} 1.4px, transparent 1.6px) 0 0 / 32px 32px, ${toa}`;
  return toa;
};

/** nền đầu đoạn (Stage gọi). */
export const nenPC = (id: string, macDinh: string): string => nenVai(tenPC(id), mocNen(id)[0].nen, macDinh);

/** style lớp nền MỚI đang phủ lên (nen_doi): "lu" lan tròn từ (x, y) · "quet" quét từ phải · "cat" hiện ngay. (Stage dùng) */
export const nenChuyen = (n: { tren: string; kieu: string; t: number; x: number; y: number }): { background: string; clipPath?: string } => {
  const z = Math.min(1, Math.max(0, n.t));
  const t = z < 0.5 ? 4 * z * z * z : 1 - Math.pow(-2 * z + 2, 3) / 2;        // in-out cubic (không import remotion ở đây)
  if (n.kieu === "lu") {
    const r = Math.hypot(Math.max(n.x, 1920 - n.x), Math.max(n.y, 1080 - n.y)) * t;
    return { background: n.tren, clipPath: `circle(${r}px at ${n.x}px ${n.y}px)` };
  }
  if (n.kieu === "quet") return { background: n.tren, clipPath: `inset(0 0 0 ${1920 * (1 - t)}px)` };
  return { background: n.tren };
};

/** lớp nền ở frame f: nền dưới + (nếu đang chuyển) lớp nền mới với mặt nạ — Stage vẽ toàn khung. */
export const lopNen = (id: string, f: number, macDinh: string) => {
  const ten = tenPC(id);
  const ds = mocNen(id);
  let duoi = nenVai(ten, ds[0].nen, macDinh);
  for (const m of ds.slice(1)) {
    const dai = m.kieu === "cat" ? 0 : m.dai ?? 14;
    if (f >= m.f + dai) { duoi = nenVai(ten, m.nen, macDinh); continue; }
    if (f >= m.f) return { duoi, tren: nenVai(ten, m.nen, macDinh), kieu: m.kieu ?? "lu", t: dai ? (f - m.f) / dai : 1, x: m.x ?? 960, y: m.y ?? 540 };
    break;
  }
  return { duoi };
};
