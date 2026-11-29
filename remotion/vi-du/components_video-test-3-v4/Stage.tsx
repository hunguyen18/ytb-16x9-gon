import React from "react";
import { AbsoluteFill, Easing, getRemotionEnvironment, interpolate, OffthreadVideo, random, staticFile, useCurrentFrame } from "remotion";
import crop from "../data/face_crop.json";
import slot from "../data/slot.json";
import { beat, durationFrames, faceIn, faceOut, nextAnim, TRANS, transIn, transOut } from "../lib/timing";
import { C, F, H, W } from "../lib/tokens";
import { BG, useXf, XfMix } from "./Transition";

// Hạt trôi mờ ở nền — vị trí từ seed cố định (xác định theo frame).
const DOTS = Array.from({ length: 42 }, (_, i) => ({
  x: random(`x${i}`) * W, y: random(`y${i}`) * H, r: 1 + random(`r${i}`) * 1.6,
  sp: 0.08 + random(`s${i}`) * 0.18, a: 0.05 + random(`a${i}`) * 0.12,
}));
const ease = Easing.inOut(Easing.cubic);
const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/**
 * Mặt user (face.mp4, đúng frame của đoạn) trong một khung bo góc.
 * p = 0: mặt toàn khung (khớp hệt đoạn FACE kề bên) · p = 1: khung đầu + vai (face_crop.json) nằm gọn trong ô slot.
 */
const FaceLayer: React.FC<{ id: string; p: number }> = ({ id, p }) => {
  // khung hiển thị (box) trên màn hình
  const bw = lerp(W, slot.w, p), bh = lerp(H, slot.h, p);
  const bx = lerp(0, slot.x, p), by = lerp(0, slot.y, p);
  // vùng nguồn đang thấy: tâm + bề rộng nội suy, chiều cao theo tỉ lệ box (không méo)
  const cw = lerp(W, crop.w, p);
  const ch = (cw * bh) / bw;
  const ccx = lerp(W / 2, crop.x + crop.w / 2, p), ccy = lerp(H / 2, crop.y + crop.h / 2, p);
  const s = bw / cw;
  return (
    <div style={{ position: "absolute", left: bx, top: by, width: bw, height: bh, overflow: "hidden",
      borderRadius: slot.radius * p, boxShadow: p > 0.98 ? `0 0 0 2px ${C.line}` : "none", background: "#000" }}>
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
  const kIn = faceIn(id) ? xf.kindIn ?? transIn(id) : undefined;
  const kOut = faceOut(id) || xf.forceOut ? xf.kindOut ?? transOut(id) : undefined;
  const tIn = kIn && f < TRANS ? f / TRANS : undefined;
  const tOut = kOut && f >= dur - TRANS ? (f - (dur - TRANS)) / TRANS : undefined;
  const contentOut = nextAnim(id) && !xf.forceOut ? interpolate(f, [dur - 10, dur], [1, 0], clamp) : 1;

  // kiểu "slot": mặt thu nhỏ vào ô (khung + vùng nguồn + bo góc cùng nội suy), nội dung mở ra từ đúng ô mặt
  const slotT = tIn !== undefined && kIn === "slot" ? tIn : tOut !== undefined && kOut === "slot" ? 1 - tOut : undefined;
  const pFace = slotT === undefined ? 1 : ease(slotT);
  const r = 1 - pFace;
  const mask = slotT === undefined ? undefined
    : `inset(${slot.y * r}px ${(W - slot.x - slot.w) * r}px ${(H - slot.y - slot.h) * r}px ${slot.x * r}px round ${slot.radius + 40 * pFace * r}px)`;
  const contentIn = slotT === undefined ? 1 : interpolate(slotT, [0.25, 0.9], [0, 1], clamp);

  const anim = (
    <AbsoluteFill style={{ background: BG, fontFamily: F.sans, color: C.text }}>
      <AbsoluteFill style={{ clipPath: mask }}>
        {!plain && <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
          {DOTS.map((d, i) => (
            <circle key={i} cx={d.x} cy={(d.y - f * d.sp + H) % H} r={d.r} fill={`rgba(255,255,255,${d.a})`} />
          ))}
        </svg>}
        <AbsoluteFill style={{ opacity: contentIn * contentOut }}>{children}</AbsoluteFill>
      </AbsoluteFill>
      <FaceLayer id={id} p={pFace} />
    </AbsoluteFill>
  );
  const mixT = tIn !== undefined && kIn !== "slot" ? { k: kIn!, t: tIn, dir: "in" as const }
    : tOut !== undefined && kOut !== "slot" ? { k: kOut!, t: tOut, dir: "out" as const } : undefined;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {mixT ? <XfMix kind={mixT.k} t={mixT.t} dir={mixT.dir} face={<FaceLayer id={id} p={0} />} anim={anim} focus={beat(id).trans_focus} /> : anim}
      {studio && (
        <div style={{ position: "absolute", left: slot.x, top: slot.y, width: slot.w, height: slot.h, borderRadius: slot.radius,
          outline: "2px dashed rgba(255,80,80,0.6)", pointerEvents: "none" }} />
      )}
    </AbsoluteFill>
  );
};
