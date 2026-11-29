import React from "react";
import { Composition, Sequence } from "remotion";
import { BEATS, durationFrames, FPS } from "./lib/timing";
import { NewsScene } from "./components/NewsCard";
import { KiemDe, type KiemDeCfg } from "./kho_giao_dien/kiem_de";

// Mỗi đoạn ANIM (kể cả NEWS) = một Composition, độ dài = f1 − f0. render.py lấy bản khai báo SAU CÙNG của mỗi beat.
// Agent edit thêm cảnh vào SCENES: { id: "B03Flow", beat: "b03", component: B03Flow }.
// Đoạn NEWS không cần viết scene: dùng sẵn NewsScene (đọc public/news/<beat>.json + .png) — xem remotion/README.md.
const SCENES: { id: string; beat: string; component: React.FC }[] = [
];

// NHÁP ĐIỂM (chủ kênh chốt 16/11): render_all.mjs --nhap ghép các mẩu [a, b) của mọi cảnh vào MỘT composition 1080p
// (1 tiến trình, 1 lần chép face.mp4) — inputProps.parts do render_all tính. Xem lưới → sửa lỗi chung → render 4K 1 lần.
type Part = { id: string; a: number; b: number };
const pick = (id: string): React.ReactElement | null => {
  const s = [...SCENES].reverse().find((x) => x.beat === id);          // khai báo SAU CÙNG thắng (như render_all)
  if (s) return <s.component />;
  return BEATS.some((b) => b.id === id && b.kind === "news") ? <NewsScene id={id} /> : null;
};
// kiemDe (render_all --kiem-de, 19/11): đo DOM mỗi khung cảnh SCREEN — chữ bị đè / nằm dưới sub / ô mặt (kho_giao_dien/kiem_de.tsx).
const Nhap: React.FC<{ parts: Part[]; kiemDe?: KiemDeCfg }> = ({ parts, kiemDe }) => {
  let cur = 0;
  return (
    <>
      {parts.map((p, i) => {
        const from = cur; cur += p.b - p.a;
        return (
          <Sequence key={i} from={from} durationInFrames={p.b - p.a}>
            <Sequence from={-p.a}>{pick(p.id)}</Sequence>
          </Sequence>
        );
      })}
      {kiemDe && <KiemDe parts={parts} cfg={kiemDe} />}
    </>
  );
};

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Nhap" component={Nhap} width={1920} height={1080} fps={FPS} durationInFrames={1}
      defaultProps={{ parts: [] as Part[], kiemDe: undefined as KiemDeCfg | undefined }}
      calculateMetadata={({ props }) => ({ durationInFrames: Math.max(1, props.parts.reduce((n, p) => n + p.b - p.a, 0)) })} />
    {SCENES.filter((s) => BEATS.some((b) => b.id === s.beat)).map((s) => (
      <Composition key={s.id} id={s.id} component={s.component} width={1920} height={1080} fps={FPS} durationInFrames={durationFrames(s.beat)} />
    ))}
    {BEATS.filter((b) => b.kind === "news").map((b) => (
      <Composition key={`News-${b.id}`} id={`News-${b.id}`} component={NewsScene} defaultProps={{ id: b.id }}
        width={1920} height={1080} fps={FPS} durationInFrames={durationFrames(b.id)} />
    ))}
  </>
);
