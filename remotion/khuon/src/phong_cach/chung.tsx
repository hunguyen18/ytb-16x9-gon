// CÔNG CỤ CHUNG cho component các phong cách (02/12). Mọi thời điểm là FRAME TÍNH TỪ ĐẦU ĐOẠN — lấy bằng at(ID, "cụm lời")
// để mọi thay đổi rơi đúng lúc chữ đó được nói (luật "mỗi thay đổi trạng thái đặt trên một nhịp").
import React from "react";
import { Easing, interpolate, spring } from "remotion";

export const FPS = 30;
export const kep = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const muot = Easing.inOut(Easing.cubic);
export const ra = Easing.out(Easing.cubic);

/** 0 → 1 trong [t0, t0 + dai] (mặc định in-out cubic). */
export const lx = (f: number, t0: number, dai = 16, e: (x: number) => number = muot) =>
  e(interpolate(f, [t0, t0 + Math.max(1, dai)], [0, 1], kep));

/** lò xo bắt đầu ở t0 (có vọt). cung: "nay" vọt rõ · "chac" ít vọt · "mem" chậm êm. */
export const LO_XO = {
  nay: { damping: 11, stiffness: 150, mass: 0.9 },
  chac: { damping: 18, stiffness: 170, mass: 1 },
  mem: { damping: 22, stiffness: 90, mass: 1 },
} as const;
export const loXo = (f: number, t0: number, cung: keyof typeof LO_XO = "nay") =>
  f < t0 ? 0 : spring({ frame: f - t0, fps: FPS, config: LO_XO[cung] });

/** GÕ CHỮ: hiện dần `chu` từ t0, `nhip` ký tự / frame, con trỏ nhấp nháy màu `troMau`. */
export const GoChu: React.FC<{
  f: number; t0: number; chu: string; nhip?: number; troMau?: string; tro?: boolean; style?: React.CSSProperties;
}> = ({ f, t0, chu, nhip = 1.2, troMau, tro = true, style }) => {
  const n = Math.max(0, Math.min(chu.length, Math.floor((f - t0) * nhip)));
  const xong = n >= chu.length;
  const hien = tro && (!xong || Math.floor(f / 15) % 2 === 0);
  return (
    <span style={{ whiteSpace: "pre", ...style }}>
      {chu.slice(0, n)}
      {hien && <span style={{ display: "inline-block", width: "0.08em", height: "1em", marginLeft: "0.04em", verticalAlign: "-0.12em",
        background: troMau ?? "currentColor" }} />}
    </span>
  );
};

/** SỐ LĂN (odometer): mỗi chữ số là cột 0–9 trượt dọc; đếm từ `tu` tới `den` trong [t0, t0 + dai]; chữ số hàng cuối còn
 *  lăn nhòe khi đang đếm. Dấu phân cách hàng nghìn kiểu Việt ".". */
export const SoLan: React.FC<{
  f: number; t0: number; dai?: number; tu?: number; den: number; co?: number; mau?: string; font?: string; dam?: number;
  phanCach?: string; sau?: string; truoc?: string;
}> = ({ f, t0, dai = 45, tu = 0, den, co = 120, mau, font, dam = 700, phanCach = ".", sau = "", truoc = "" }) => {
  const p = lx(f, t0, dai, Easing.out(Easing.quad));
  const v = tu + (den - tu) * p;
  const s = Math.floor(v).toLocaleString("en-US").replace(/,/g, phanCach);
  const dangDem = p > 0 && p < 1;
  let soTuPhai = 0;
  const kyTu = s.split("").reverse().map((c) => (/\d/.test(c) ? { c, k: soTuPhai++ } : { c, k: -1 })).reverse();
  return (
    <span style={{ display: "inline-flex", fontFamily: font, fontWeight: dam, fontSize: co, color: mau, lineHeight: 1,
      fontVariantNumeric: "tabular-nums", letterSpacing: "-0.02em" }}>
      {truoc}
      {kyTu.map(({ c, k }, i) => {
        if (k < 0) return <span key={i}>{c}</span>;
        // 2 hàng cuối lăn liên tục khi đang đếm (giá trị lẻ của v theo hàng)
        const lech = dangDem && k < 2 ? ((v / Math.pow(10, k)) % 1) : 0;
        const d = Number(c) + lech;
        return (
          <span key={i} style={{ display: "inline-block", height: "1em", overflow: "hidden", position: "relative", width: "0.62em" }}>
            <span style={{ position: "absolute", left: 0, top: 0, transform: `translateY(${-d}em)`,
              filter: dangDem && k < 2 ? `blur(${1.5 - k * 0.7}px)` : undefined }}>
              {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0].map((x, j) => <span key={j} style={{ display: "block", height: "1em" }}>{x}</span>)}
            </span>
          </span>
        );
      })}
      {sau}
    </span>
  );
};

/** lệch theo hàng (stagger): mục thứ i bắt đầu ở t0 + i * cach. */
export const lech = (t0: number, i: number, cach = 3) => t0 + i * cach;
