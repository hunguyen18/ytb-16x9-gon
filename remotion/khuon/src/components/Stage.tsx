import React from "react";
import { AbsoluteFill, Easing, getRemotionEnvironment, interpolate, OffthreadVideo, random, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import crop from "../data/face_crop.json";
import slot from "../data/slot.json";
import { beat, durationFrames, faceIn, faceOut, nextAnim, TRANS, transIn, transOut } from "../lib/timing";
import { C, H, W } from "../lib/tokens";
import { KHUNG_AN_TOAN, raKhung } from "../lib/khung_an_toan";   // 26/11: KHÔNG qua tokens (lõi khuôn, chang_c đồng bộ)
import { BG, useXf, XfMix } from "./Transition";
import { chuPC, lopNen, mau, nenChuyen } from "../lib/phong_cach";   // 02/12: nền / chữ theo phong cách của beat (bộ phong cách)

// Hạt trôi mờ ở nền — vị trí từ seed cố định (xác định theo frame).
const DOTS = Array.from({ length: 42 }, (_, i) => ({
  x: random(`x${i}`) * W, y: random(`y${i}`) * H, r: 1 + random(`r${i}`) * 1.6,
  sp: 0.08 + random(`s${i}`) * 0.18, a: 0.05 + random(`a${i}`) * 0.12,
}));
// 30/11 kiểu B (chủ kênh chốt): nhịp in-out bậc 4 cho chuyển cảnh mặt ↔ ô — vào / ra êm hơn bậc 3
const easeB = Easing.inOut(Easing.poly(4));
const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/**
 * Mặt user (face.mp4, đúng frame của đoạn) trong một khung bo góc.
 * p = 0: mặt toàn khung (khớp hệt đoạn FACE kề bên) · p = 1: khung đầu + vai (face_crop.json) nằm gọn trong ô slot.
 */
const FaceLayer: React.FC<{ id: string; p: number }> = ({ id, p }) => {
  // 17/11 — CHỈ CÓ VOICE (không quay mặt): slot.json `an: true` → không có ô mặt, minh họa toàn khung
  if ((slot as { an?: boolean }).an) return null;
  // 26/11 — `hien_tu` (giây, timeline bản cắt; `dieu_phoi.py o_mat --hien-tu`): ô mặt CHƯA hiện trước mốc này, rồi hiện mềm
  // ~0,6 s (mờ → rõ, thu từ 0,94 → 1, nhòe 6 px → 0, ease-out) — chủ kênh không muốn lộ mặt đoạn đầu.
  const fNow = beat(id).f0 + useCurrentFrame();
  const { fps } = useVideoConfig();
  const hien = (slot as { hien_tu?: number }).hien_tu;
  const vao = hien === undefined ? 1 : Easing.out(Easing.cubic)(interpolate(fNow, [hien * fps, hien * fps + 0.6 * fps], [0, 1], clamp));
  if (vao <= 0 && p > 0.98) return null;
  const hienSt: React.CSSProperties = vao >= 1 || p <= 0.98 ? {} : {
    opacity: vao, filter: `blur(${6 * (1 - vao)}px)`, transform: `scale(${0.94 + 0.06 * vao})`,
    transformOrigin: `${slot.x < W / 2 ? "0%" : "100%"} 100%`,
  };
  // khung hiển thị (box) trên màn hình
  const bw = lerp(W, slot.w, p), bh = lerp(H, slot.h, p);
  const bx = lerp(0, slot.x, p), by = lerp(0, slot.y, p);
  // vùng nguồn đang thấy: tâm + bề rộng nội suy, chiều cao theo tỉ lệ box (không méo)
  const cw = lerp(W, crop.w, p);
  const ch = (cw * bh) / bw;
  const ccx = lerp(W / 2, crop.x + crop.w / 2, p), ccy = lerp(H / 2, crop.y + crop.h / 2, p);
  const s = bw / cw;
  return (
    <div data-de="mat" style={{ position: "absolute", left: bx, top: by, width: bw, height: bh, overflow: "hidden",
      borderRadius: slot.radius * p,
      // kiểu B: viền ô hiện dần ở 40 % cuối (không bật đột ngột)
      boxShadow: p > 0.6 ? `0 0 0 2px color-mix(in srgb, ${C.line} ${Math.round(Math.min(1, (p - 0.6) / 0.4) * 100)}%, transparent)` : "none", background: "#000", ...hienSt }}>
      <OffthreadVideo src={staticFile("face.mp4")} trimBefore={beat(id).f0} muted
        style={{ position: "absolute", width: W * s, height: H * s, left: -(ccx - cw / 2) * s, top: -(ccy - ch / 2) * s, maxWidth: "none" }} />
    </div>
  );
};

/**
 * Nền tối + hạt + nội dung + lớp mặt. Kề đoạn FACE → chuyển cảnh TRANS frame ở đầu (vào) / cuối (ra), kiểu theo transIn/transOut
 * (Transition.tsx). Đoạn sau cũng là ANIM → nội dung chỉ mờ dần ở cuối, mặt giữ trong ô.
 */
export const Stage: React.FC<{ id: string; children: React.ReactNode; plain?: boolean }> = ({ id, children, plain = false }) => {
  const f = useCurrentFrame();
  const xf = useXf();
  const dur = durationFrames(id);
  const studio = getRemotionEnvironment().isStudio;
  // 01/12: beat `slot: false` = đoạn KHÔNG có hình mặt (phần chỉ có voice của cảnh ghép nhiều phần) → minh họa toàn
  // khung, không ô mặt, không chuyển cảnh thu mặt (nối thẳng).
  const noMat = beat(id).slot === false;
  // 02/12 (chủ kênh, W49): MẶC ĐỊNH minh họa TOÀN KHUNG (khung co 82 % "xem không đã"), ô mặt được đè lên NỀN — nhưng KHÔNG
  // được che hình chuyển động / chữ người xem cần xem (kiem_de: nội dung chính dưới ô mặt = !! MAT, phần tử khác = ?).
  // Beat `day_khung: false` = kiểu cũ (co vào KHUNG_AN_TOAN né ô mặt).
  const dayKhung = (beat(id) as { day_khung?: boolean }).day_khung !== false;
  const kh = noMat || dayKhung ? { x: 0, y: 0, w: W, h: H, s: 1 } : KHUNG_AN_TOAN;
  const kIn = !noMat && faceIn(id) ? xf.kindIn ?? transIn(id) : undefined;
  const kOut = !noMat && (faceOut(id) || xf.forceOut) ? xf.kindOut ?? transOut(id) : undefined;
  const tIn = kIn && f < TRANS ? f / TRANS : undefined;
  const tOut = kOut && f >= dur - TRANS ? (f - (dur - TRANS)) / TRANS : undefined;
  const contentOut = nextAnim(id) && !xf.forceOut ? interpolate(f, [dur - 10, dur], [1, 0], clamp) : 1;

  // kiểu "slot" = KIỂU B (30/11): mặt thu nhỏ vào ô (khung + vùng nguồn + bo góc cùng nội suy) và CÙNG NHỊP minh họa phóng to
  // từ đúng ô mặt ra toàn khung (scale 0,3 → 1 quanh tâm ô, trong khung mở rộng từ ô). Ngược lại khi về mặt toàn khung.
  const slotT = tIn !== undefined && kIn === "slot" ? tIn : tOut !== undefined && kOut === "slot" ? 1 - tOut : undefined;
  const pFace = slotT === undefined ? 1 : easeB(slotT);
  const r = 1 - pFace;
  const mask = slotT === undefined ? undefined
    : `inset(${slot.y * r}px ${(W - slot.x - slot.w) * r}px ${(H - slot.y - slot.h) * r}px ${slot.x * r}px round ${slot.radius + 40 * pFace * r}px)`;
  const contentIn = slotT === undefined ? 1 : interpolate(slotT, [0, 0.35], [0, 1], clamp);
  const zoom = slotT === undefined ? 1 : lerp(0.3, 1, pFace);
  const zoomOrigin = `${slot.x + slot.w / 2}px ${slot.y + slot.h / 2}px`;
  const nen = lopNen(id, f, BG);           // 02/12: nền theo phong cách + đổi nền giữa đoạn (nen_doi) — toàn khung

  const anim = (
    <AbsoluteFill style={{ background: nen.duoi, fontFamily: chuPC(id).sans, color: mau(id, f).text }}>
      {nen.tren && <AbsoluteFill style={nenChuyen(nen as Required<typeof nen>)} />}
      <AbsoluteFill style={{ clipPath: mask }}>
       <AbsoluteFill style={{ transform: zoom === 1 ? undefined : `scale(${zoom})`, transformOrigin: zoomOrigin }}>
        {!plain && <svg data-kiem-bo="" width={W} height={H} style={{ position: "absolute", inset: 0 }}>
          {DOTS.map((d, i) => (
            <circle key={i} cx={d.x} cy={(d.y - f * d.sp + H) % H} r={d.r} fill={`rgba(255,255,255,${d.a})`} />
          ))}
        </svg>}
        {/* 26/11 LUẬT CỨNG — ô mặt KHÔNG BAO GIỜ đè minh họa: nội dung (khung ảo 1920×1080) co vào KHUNG_AN_TOAN phía kia ô
            mặt + cắt mép. KHÔNG bỏ / sửa lớp này trong cảnh; kiem_de đo mọi phần tử trong data-noi-dung (giao ô mặt → !! MAT). */}
        {/* 02/12 (chủ kênh, W49): beat `slot: false` (chỉ có voice) → KHÔNG ô mặt → nội dung TOÀN KHUNG, không co né ô */}
        <div data-noi-dung="" style={{ position: "absolute", left: kh.x, top: kh.y, width: kh.w,
          height: kh.h, overflow: "hidden", opacity: contentIn * contentOut }}>
          <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transformOrigin: "0 0",
            transform: kh.s === 1 ? undefined : `scale(${kh.s})` }}>{children}</div>
        </div>
       </AbsoluteFill>
      </AbsoluteFill>
      {!noMat && <FaceLayer id={id} p={pFace} />}
    </AbsoluteFill>
  );
  const mixT = tIn !== undefined && kIn !== "slot" ? { k: kIn!, t: tIn, dir: "in" as const }
    : tOut !== undefined && kOut !== "slot" ? { k: kOut!, t: tOut, dir: "out" as const } : undefined;
  return (
    <AbsoluteFill data-khung-hinh="" data-khong-mat={noMat ? "" : undefined} data-day-khung={dayKhung && !noMat ? "" : undefined} style={{ background: "#000" }}>
      {mixT ? <XfMix kind={mixT.k} t={mixT.t} dir={mixT.dir} face={<FaceLayer id={id} p={0} />} anim={anim} focus={beat(id).trans_focus && raKhung(...beat(id).trans_focus!)} /> : anim}
      {studio && !(slot as { an?: boolean }).an && (
        <div data-kiem-bo="" style={{ position: "absolute", left: slot.x, top: slot.y, width: slot.w, height: slot.h, borderRadius: slot.radius,
          outline: "2px dashed rgba(255,80,80,0.6)", pointerEvents: "none" }} />
      )}
    </AbsoluteFill>
  );
};
