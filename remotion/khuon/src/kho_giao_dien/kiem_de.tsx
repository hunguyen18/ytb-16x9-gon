// KIỂM ĐÈ — cảnh SCREEN (chủ kênh 19/11, lần E IMG_0165): "nhiều phần component trong giao diện bị đè chồng chéo lên nhau"
// (thanh chat đè menu "+", viền cam khoanh đè chữ, bong bóng tin nhắn đè dòng trả lời; trước đó sub đè dòng Settings).
// Script tự bắt, không trông vào mắt: render_all.mjs --kiem-de (tự chạy trong --nhap) dựng MỌI khung (cách 2) của cảnh
// SCREEN trong trình duyệt, KHÔNG chụp ảnh, và đo DOM:
//   !! DE   chữ giao diện bị một phần tử khác (nền / viền / chữ / ảnh) phủ lên — thứ tự lớp sai, vị trí chồng, viền đè chữ
//   !! TRAN chữ thấy được nhưng nằm cắt ngang mép một khối KHÁC (dòng trả lời chạy đè lên bong bóng tin nhắn)
//   ?  NOI  chữ bị lớp nổi CÓ CHỦ Ý (menu bật, thẻ nổi — đánh dấu data-de="noi") phủ — soát xem có che phần đang nói không
//   !! SUB  NỘI DUNG CHÍNH đang thoại (trong VongNhan đang hiện / chỗ con trỏ chỉ) nằm trong dải sub (y ≈ 880–1000, x ≈ 520–1400)
//           — chủ kênh 19/11: sub nổi đè chữ giao diện khác là BÌNH THƯỜNG, không báo
//   !! MAT  NỘI DUNG CHÍNH đang thoại nằm dưới ô mặt (slot.json + 12 px)
// 26/11 (LUẬT CỨNG, video Memory — khung NEWS / hộp SCREEN bị mặt đè, không phép đo nào bắt): MỌI CẢNH (2D, 3D, NEWS, SCREEN),
//   !! MAT  BẤT KỲ phần tử nội dung nào có sơn (nền / viền / chữ / ảnh / nét SVG) trong lớp data-noi-dung của Stage, phần thấy được
//           (sau cắt mép) GIAO ô mặt + lề (cfg.mat). Không có "?" cho lỗi này. Stage co nội dung vào KHUNG_AN_TOAN nên bình thường
//           không bao giờ có; có = ai đó sửa Stage / tokens / slot.json hoặc vẽ ngoài lớp nội dung.
// Đánh dấu (chỉ đúng nghĩa, cổng 2 soát):
//   data-man-hinh  gốc màn hình (Camera tự gắn) — chỉ kiểm chữ bên trong
//   data-de="tro"  con trỏ / vòng bấm (ConTro tự gắn) + vật con trỏ đang KÉO (tệp kéo thả) — được phép đè
//   data-de="mat"  ô mặt trong cảnh (Stage tự gắn) — chỉ tính MAT
//   data-de="noi"  lớp nổi CÓ CHỦ Ý nằm TRÊN giao diện (menu "+", menu con, thẻ nổi TheNoi, hộp thoại)
//   data-de="nhan" viền nhấn VongNhan (tự gắn) = vùng đang nói
import React, { useLayoutEffect } from "react";
import { continueRender, delayRender, useCurrentFrame } from "remotion";

export type Vung = { x0: number; x1: number; y0: number; y1: number };
export type KiemDeCfg = { sub: Vung; mat?: Vung };   // mat thiếu = không có ô mặt (slot.json an: true)
type Part = { id: string; a: number; b: number };

const PE = "kiem-de-pe";
const opa = (e: Element | null): number => {
  let o = 1;
  for (let x = e; x && x !== document.body; x = x.parentElement) o *= Number(getComputedStyle(x).opacity || 1);
  return o;
};
const alpha = (c: string) => {
  const m = c.match(/rgba?\(([^)]+)\)/);
  if (!m) return c === "transparent" ? 0 : 1;
  const p = m[1].split(/[ ,/]+/).filter(Boolean);
  return p.length > 3 ? Number(p[3]) : 1;
};
const SHAPE = new Set(["path", "rect", "circle", "ellipse", "line", "polyline", "polygon", "text", "image", "use"]);
/** Phần tử e có SƠN lên điểm (x, y) không (nền / ảnh / viền / chữ riêng / nét SVG) — khối trong suốt thì bỏ qua. */
const sonTai = (e: Element, x: number, y: number): boolean => {
  if (opa(e) < 0.35) return false;
  const tag = e.tagName.toLowerCase();
  if (SHAPE.has(tag)) return true;
  if (tag === "svg") return false;
  if (tag === "img" || tag === "canvas" || tag === "video") return true;
  const cs = getComputedStyle(e);
  if (alpha(cs.backgroundColor) > 0.3 || (cs.backgroundImage && cs.backgroundImage !== "none")) return true;
  const r = e.getBoundingClientRect();
  const bw = (s: string) => parseFloat(s) || 0;
  const vien = (side: "Top" | "Right" | "Bottom" | "Left") =>
    (cs as unknown as Record<string, string>)[`border${side}Style`] !== "none" && alpha((cs as unknown as Record<string, string>)[`border${side}Color`]) > 0.3
      ? bw((cs as unknown as Record<string, string>)[`border${side}Width`]) * (r.width / ((e as HTMLElement).offsetWidth || r.width)) : 0;
  if ((y - r.top < vien("Top")) || (r.bottom - y < vien("Bottom")) || (x - r.left < vien("Left")) || (r.right - x < vien("Right"))) return true;
  for (const n of e.childNodes) {
    if (n.nodeType !== 3 || !n.textContent?.trim()) continue;
    const rg = document.createRange(); rg.selectNodeContents(n);
    for (const q of rg.getClientRects()) if (x >= q.left && x <= q.right && y >= q.top && y <= q.bottom) return true;
  }
  return false;
};
/** Vùng thấy được của phần tử: giao các tổ tiên có overflow ≠ visible (camera cắt, ô cuộn, dòng cắt chữ). */
const cat = (e: Element) => {
  let r = { l: -1e9, t: -1e9, r: 1e9, b: 1e9 };
  for (let x = e.parentElement; x && x !== document.body; x = x.parentElement) {
    const cs = getComputedStyle(x);
    if (cs.overflow === "visible" && cs.overflowX === "visible" && cs.overflowY === "visible") continue;
    const q = x.getBoundingClientRect();
    r = { l: Math.max(r.l, q.left), t: Math.max(r.t, q.top), r: Math.min(r.r, q.right), b: Math.min(r.b, q.bottom) };
  }
  return r;
};
const ten = (e: Element) => {
  const de = e.closest("[data-de]")?.getAttribute("data-de");
  const t = (e.textContent ?? "").replace(/\s+/g, " ").trim().slice(0, 28);
  const q = e.getBoundingClientRect();
  return `<${e.tagName.toLowerCase()}${de ? ` data-de=${de}` : ""}${t ? ` "${t}"` : ""} @${Math.round(q.left)},${Math.round(q.top)} ${Math.round(q.width)}×${Math.round(q.height)}>`;
};
const giao = (a: { l: number; t: number; r: number; b: number }, v: Vung) => a.l < v.x1 && a.r > v.x0 && a.t < v.y1 && a.b > v.y0;

export type LoiDe = { m: "!!" | "?"; loai: "DE" | "TRAN" | "NOI" | "SUB" | "MAT"; chu: string; boi?: string };

export const kiemDe = (cfg0: KiemDeCfg): LoiDe[] => {
  // 02/12: khung của beat `slot: false` (Stage gắn data-khong-mat) không có ô mặt → không đo MAT
  const cfg: KiemDeCfg = document.querySelector("[data-khong-mat]") ? { ...cfg0, mat: undefined } : cfg0;
  // 02/12: khung TOÀN KHUNG (data-day-khung) — ô mặt được đè nền: chỉ NỘI DUNG CHÍNH đang thoại dưới ô mặt = !!; phần tử
  // có sơn khác giao ô mặt = ? (agent xem nháp: không được che hình chuyển động người xem cần xem)
  const dayKhung = !!document.querySelector("[data-day-khung]");
  if (!document.getElementById(PE)) {
    const s = document.createElement("style"); s.id = PE; s.textContent = "*{pointer-events:auto !important}";
    document.head.appendChild(s);
  }
  const out = new Map<string, LoiDe>();
  for (const root of document.querySelectorAll("[data-man-hinh]")) {
    // khung hình 1920×1080 THẬT (26/11: Camera có thể bị Stage co vào KHUNG_AN_TOAN → không lấy div ngoài của Camera nữa)
    const khung = (root.closest("[data-khung-hinh]") ?? root.parentElement ?? root).getBoundingClientRect();
    const sx = 1920 / khung.width, sy = 1080 / khung.height;
    // vùng ĐANG NÓI: viền nhấn VongNhan đang hiện (data-de="nhan") + ô 60×60 quanh mũi con trỏ (svg data-de="tro")
    const dangNoi: { l: number; t: number; r: number; b: number }[] = [];
    for (const e of document.querySelectorAll('[data-de="nhan"]')) {
      if (opa(e) < 0.5) continue;
      const r = e.getBoundingClientRect(); dangNoi.push({ l: r.left, t: r.top, r: r.right, b: r.bottom });
    }
    for (const e of document.querySelectorAll('svg[data-de="tro"]')) {
      if (opa(e) < 0.5) continue;
      const r = e.getBoundingClientRect(); dangNoi.push({ l: r.left - 30, t: r.top - 30, r: r.left + 30, b: r.top + 30 });
    }
    const tw =document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let n = tw.nextNode(); n; n = tw.nextNode()) {
      const chu = (n.textContent ?? "").replace(/\s+/g, " ").trim();
      const el = n.parentElement;
      if (!chu || !el || el.closest('[data-de="tro"]') || opa(el) < 0.5) continue;
      const c = cat(el);
      const rg = document.createRange(); rg.selectNodeContents(n);
      for (const q of rg.getClientRects()) {
        const v = { l: Math.max(q.left, c.l, khung.left), t: Math.max(q.top, c.t, khung.top), r: Math.min(q.right, c.r, khung.right), b: Math.min(q.bottom, c.b, khung.bottom) };
        if (v.r - v.l < 4 || v.b - v.t < 4) continue;
        const k = { l: (v.l - khung.left) * sx, t: (v.t - khung.top) * sy, r: (v.r - khung.left) * sx, b: (v.b - khung.top) * sy };
        // Chủ kênh 19/11: sub là sub NỔI — đè chữ giao diện là bình thường; CHỈ lỗi khi đè NỘI DUNG CHÍNH đang thoại
        // = chữ trong viền nhấn VongNhan đang hiện, hoặc chỗ con trỏ đang chỉ / bấm. Còn lại: không báo.
        const nen = !!el.closest('[data-de="nen"]');
        const chinh = !nen && dangNoi.some((d) => q.left < d.r && q.right > d.l && q.top < d.b && q.bottom > d.t);
        if (chinh && giao(k, cfg.sub)) out.set(`SUB|${chu}`, { m: "!!", loai: "SUB", chu });
        if (chinh && cfg.mat && giao(k, cfg.mat)) out.set(`MAT|${chu}`, { m: "!!", loai: "MAT", chu });
        // lưới 5×3 điểm trên dòng chữ — bắt cả mép khối chỉ phủ 1/3 dưới của chữ (thanh chat đè "Research", 19/11)
        for (const fx of [0.06, 0.28, 0.5, 0.72, 0.94]) for (const fy of [0.25, 0.5, 0.75]) {
          const x = v.l + (v.r - v.l) * fx, y = v.t + (v.b - v.t) * fy;
          const ds = document.elementsFromPoint(x, y);
          const i = ds.findIndex((e) => e === el || el.contains(e));
          // (1) PHỦ: có khối sơn nằm TRÊN chữ (thứ tự lớp sai / vị trí chồng / viền cam cắt ngang chữ)
          for (const e of i < 0 ? ds : ds.slice(0, i)) {
            if (e.contains(el)) break;                                               // tới tổ tiên trước → thấy
            if (e.closest('[data-de="tro"]') || e.closest('[data-de="mat"]') || e.id === PE) continue;   // ô mặt: MAT lo
            if (!sonTai(e, x, y)) continue;                                          // khối trong suốt → nhìn xuyên
            const noi = e.closest('[data-de="noi"]');
            const loai = noi && el.closest('[data-de="noi"]') !== noi ? "NOI" : "DE";
            const boi = ten(e);
            out.set(`${loai}|${chu}|${boi.replace(/ @.*/, "")}`, { m: loai === "NOI" ? "?" : "!!", loai, chu, boi });
            break;
          }
          // (2) TRÀN: chữ thấy được nhưng nằm ĐÈ LÊN một khối KHÁC không chứa nó (bong bóng tin nhắn dưới dòng trả lời,
          //     19/11) — chỉ tính khi chữ cắt NGANG mép khối đó (nằm trọn trong một lớp nền riêng thì là thiết kế có chủ ý)
          if (i < 0) continue;
          for (const e of ds.slice(i + 1)) {
            if (e.contains(el)) { if (sonTai(e, x, y)) break; continue; }            // nền của chính nó → hết
            if (e.closest('[data-de="tro"]') || e.closest('[data-de="mat"]') || e.id === PE) continue;
            if (!sonTai(e, x, y)) continue;
            const r = e.getBoundingClientRect();
            if (q.left >= r.left - 1 && q.right <= r.right + 1 && q.top >= r.top - 1 && q.bottom <= r.bottom + 1) break;
            const boi = ten(e);
            out.set(`TRAN|${chu}|${boi.replace(/ @.*/, "")}`, { m: "!!", loai: "TRAN", chu, boi });
            break;
          }
        }
      }
    }
    // (3) LỚP NỔI phải nằm TRÊN CÙNG: menu "+" / thẻ nổi (data-de="noi") bị khối khác đè lên mép (thanh chat đè đáy menu,
    //     19/11) — lưới 7×5 điểm trên cả khung lớp nổi, kể cả phần không có chữ
    for (const noi of root.querySelectorAll('[data-de="noi"]')) {
      if (opa(noi) < 0.5 || noi.parentElement?.closest('[data-de="noi"]')) continue;
      const r = noi.getBoundingClientRect(), c = cat(noi);
      const v = { l: Math.max(r.left, c.l, khung.left) + 3, t: Math.max(r.top, c.t, khung.top) + 3, r: Math.min(r.right, c.r, khung.right) - 3, b: Math.min(r.bottom, c.b, khung.bottom) - 3 };
      if (v.r - v.l < 8 || v.b - v.t < 8) continue;
      const ten_noi = `lớp nổi "${(noi.textContent ?? "").replace(/\s+/g, " ").trim().slice(0, 28)}"`;
      for (let a = 0; a < 7; a++) for (let b = 0; b < 5; b++) {
        const x = v.l + ((v.r - v.l) * a) / 6, y = v.t + ((v.b - v.t) * b) / 4;
        for (const e of document.elementsFromPoint(x, y)) {
          if (noi.contains(e) || e.contains(noi)) break;
          if (e.closest('[data-de="tro"]') || e.id === PE) continue;
          if (!sonTai(e, x, y)) continue;
          const loai = e.closest('[data-de="mat"]') ? "MAT" : "DE";
          const boi = ten(e);
          out.set(`${loai}|${ten_noi}|${boi.replace(/ @.*/, "")}`, { m: "!!", loai, chu: ten_noi, boi });
          break;
        }
      }
    }
  }
  // (4) 26/11 MỌI CẢNH: phần tử nội dung giao ô mặt + lề → !! MAT (luật cứng "mặt không bao giờ đè khung minh họa")
  if (cfg.mat) for (const nd of document.querySelectorAll("[data-noi-dung]")) {
    if (opa(nd) < 0.05) continue;
    const fr = (nd.closest("[data-khung-hinh]") ?? document.body).getBoundingClientRect();
    const fx = 1920 / fr.width, fy = 1080 / fr.height;
    for (const e of nd.querySelectorAll("*")) {
      if (opa(e) < 0.05 || !coSon(e)) continue;
      const q = e.getBoundingClientRect(), c = cat(e);
      const v = { l: Math.max(q.left, c.l), t: Math.max(q.top, c.t), r: Math.min(q.right, c.r), b: Math.min(q.bottom, c.b) };
      if (v.r - v.l < 1 || v.b - v.t < 1) continue;
      const k = { l: (v.l - fr.left) * fx, t: (v.t - fr.top) * fy, r: (v.r - fr.left) * fx, b: (v.b - fr.top) * fy };
      if (!giao(k, cfg.mat)) continue;
      const boi = ten(e);
      out.set(`MAT|noi-dung|${boi.replace(/ @.*/, "")}`, { m: dayKhung ? "?" : "!!", loai: "MAT", chu: `phần tử nội dung @${Math.round(k.l)}–${Math.round(k.r)}×${Math.round(k.t)}–${Math.round(k.b)}`, boi });
    }
  }
  // (5) 26/11: phần tử có sơn NGOÀI lớp nội dung (cảnh vẽ cạnh <Stage>, portal…) giao ô mặt → !! MAT. Bỏ qua: ô mặt, khung
  //     sườn của Stage / chuyển cảnh (data-kiem-bo), lớp nền phủ ≥ 90 % khung.
  if (cfg.mat) {
    const fr = (document.querySelector("[data-khung-hinh]") ?? document.body).getBoundingClientRect();
    const fx = 1920 / fr.width, fy = 1080 / fr.height;
    for (const e of document.body.querySelectorAll("*")) {
      if (e.closest("[data-noi-dung]") || e.closest('[data-de="mat"]') || e.closest("[data-kiem-bo]") || e.id === PE) continue;
      if (["style", "script", "link", "meta", "head", "title"].includes(e.tagName.toLowerCase())) continue;
      if (opa(e) < 0.05 || !coSon(e)) continue;
      const q = e.getBoundingClientRect(), c = cat(e);
      const v = { l: Math.max(q.left, c.l), t: Math.max(q.top, c.t), r: Math.min(q.right, c.r), b: Math.min(q.bottom, c.b) };
      if (v.r - v.l < 1 || v.b - v.t < 1 || (v.r - v.l) * (v.b - v.t) >= 0.9 * fr.width * fr.height) continue;
      const k = { l: (v.l - fr.left) * fx, t: (v.t - fr.top) * fy, r: (v.r - fr.left) * fx, b: (v.b - fr.top) * fy };
      if (!giao(k, cfg.mat)) continue;
      const boi = ten(e);
      out.set(`MAT|ngoai|${boi.replace(/ @.*/, "")}`, { m: dayKhung ? "?" : "!!", loai: "MAT", chu: "phần tử vẽ NGOÀI lớp nội dung của Stage (không được co né ô mặt)", boi });
    }
  }
  return [...out.values()];
};

/** Phần tử có sơn gì lên khung không (bất kỳ điểm nào): nét SVG / ảnh / nền / viền / chữ riêng. Khối trong suốt bọc ngoài → không. */
const coSon = (e: Element): boolean => {
  const tag = e.tagName.toLowerCase();
  if (SHAPE.has(tag) || tag === "img" || tag === "canvas" || tag === "video") return true;
  if (tag === "svg") return false;
  const cs = getComputedStyle(e);
  if (alpha(cs.backgroundColor) > 0.05 || (cs.backgroundImage && cs.backgroundImage !== "none")) return true;
  for (const side of ["Top", "Right", "Bottom", "Left"]) {
    const r = cs as unknown as Record<string, string>;
    if (r[`border${side}Style`] !== "none" && (parseFloat(r[`border${side}Width`]) || 0) > 0 && alpha(r[`border${side}Color`]) > 0.05) return true;
  }
  for (const n of e.childNodes) if (n.nodeType === 3 && n.textContent?.trim()) return true;
  return false;
};

/** Gắn trong composition "Nhap" khi inputProps.kiemDe có: mỗi khung đo DOM rồi console.log "KIEMDE {…}" (render_all gom). */
export const KiemDe: React.FC<{ parts: Part[]; cfg: KiemDeCfg }> = ({ parts, cfg }) => {
  const f = useCurrentFrame();
  useLayoutEffect(() => {
    const h = delayRender(`kiểm đè ${f}`);
    const id = requestAnimationFrame(() => {
      let cur = 0, b = "", lf = 0;
      for (const p of parts) { if (f < cur + p.b - p.a) { b = p.id; lf = p.a + f - cur; break; } cur += p.b - p.a; }
      try {
        const ds = kiemDe(cfg);
        if (ds.length) console.debug("KIEMDE " + JSON.stringify({ b, f: lf, ds }));
      } catch (e) { console.debug("KIEMDE " + JSON.stringify({ b, f: lf, loi: String(e) })); }
      continueRender(h);
    });
    return () => { cancelAnimationFrame(id); continueRender(h); };
  }, [f]);
  return null;
};
