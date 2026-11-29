import { Easing, interpolate, spring } from "remotion";

const ease = Easing.inOut(Easing.cubic);

/** 0 → 1 trong `dur` frame bắt đầu ở `start`, easing mượt. */
export const ramp = (frame: number, start: number, dur = 14) =>
  interpolate(frame, [start, start + dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });

/** UI dựng vào: spring không nảy (damping 200). */
export const pop = (frame: number, start: number, fps: number) =>
  spring({ frame: frame - start, fps, config: { damping: 200 }, durationInFrames: 18 });

/** Vào cảnh: mờ → rõ + dịch lên nhẹ. */
export const enter = (frame: number, start: number, dist = 24) => {
  const p = ramp(frame, start, 14);
  return { opacity: p, transform: `translateY(${(1 - p) * dist}px)` };
};
