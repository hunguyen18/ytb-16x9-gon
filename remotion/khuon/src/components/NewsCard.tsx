// NEWS — chèn bài báo / tin tức / bài blog uy tín làm bằng chứng cho luận điểm (kiểu Nick Saraev, chủ kênh gửi mẫu 15/11):
// cửa sổ trình duyệt tối bo góc, thanh trên có 3 chấm + ô "tên miền/đường dẫn · ngày đăng"; trong khung là ẢNH CHỤP THẬT của bài
// (scripts/chup_bai.py — không gõ lại chữ, không sửa nội dung); khi nói tới luận điểm → camera trượt + phóng nhẹ tới đúng câu,
// gạch chân màu cam chạy từ trái sang phải dưới TỪNG dòng của câu đó. Mặt chủ kênh ở ô bên phải (Stage) như mọi đoạn ANIM.
//
// Dữ liệu: public/news/<beat>.json (do chup_bai.py ghi) + public/news/<beat>.png.
// Nhịp: beats.json anchors[0] = lúc trang hiện, anchors[1] = lúc gạch chân (cụm lời nói ĐÚNG luận điểm bài báo chứng minh).
// 25/11 — VÙNG << >> (beat `vung: true`, nhiều câu nói, 1 bài): news/<beat>.json có `gach: [[dòng câu 1], [dòng câu 2], …]`
// (chup_bai "q1 || q2 || …") → anchors[1 + i] = lúc gạch câu i; camera trượt từ câu gạch này sang câu kế, gạch cũ mờ đi.
import React from "react";
import { delayRender, continueRender, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Stage } from "./Stage";
import { at, beat, durationFrames } from "../lib/timing";
import { C } from "../lib/tokens";

type Rect = [number, number, number, number];
type NewsData = { url: string; date: string; img: string; w: number; h: number; rects: Rect[]; gach?: Rect[][]; loai?: string };

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.inOut(Easing.cubic);
const ORANGE = "#F26B1D";
// khung trình duyệt: giữa khung ảo, trên dải sub. Ô mặt: Stage co cả lớp nội dung vào KHUNG_AN_TOAN phía kia ô mặt (26/11 —
// trước đó WIN x 400–1840 cố định chừa ô TRÁI, ô chuyển sang PHẢI thì mặt đè khung NEWS, video Memory) → KHÔNG tự né ô mặt ở đây.
const WIN = { x: 240, y: 70, w: 1440, h: 790, bar: 56, r: 18 };

const useNews = (id: string): NewsData | null => {
  const [d, setD] = React.useState<NewsData | null>(null);
  const [h] = React.useState(() => delayRender(`news ${id}`));
  React.useEffect(() => {
    fetch(staticFile(`news/${id}.json`)).then((r) => r.json()).then((j) => { setD(j); continueRender(h); });
  }, [h, id]);
  return d;
};

export const NewsScene: React.FC<{ id: string }> = ({ id }) => {
  const f = useCurrentFrame();
  const d = useNews(id);
  const b = beat(id);
  const [a0, a1] = [b.anchors?.[0], b.anchors?.[1]];
  const tShow = a0 ? at(id, a0) : 0;
  const tLine = a1 ? at(id, a1) : Math.round(durationFrames(id) * 0.35);
  if (!d) return <Stage id={id}>{null}</Stage>;
  if (d.loai === "kenh") return <ChannelCard id={id} d={d} tShow={tShow} tLine={tLine} />;

  const viewW = WIN.w, viewH = WIN.h - WIN.bar;
  const base = viewW / d.w;                                   // ảnh vừa bề ngang cửa sổ
  const G: Rect[][] = d.gach?.length ? d.gach : [d.rects];   // các câu gạch (vùng << >>: mỗi câu nói 1 câu)
  const dur = durationFrames(id);
  const tL = G.map((_, i) => {                                // lúc gạch câu i
    const a = b.anchors?.[1 + i];
    return a ? at(id, a) : i === 0 ? tLine : Math.round(dur * (0.35 + (0.6 * i) / G.length));
  });
  // phóng tới khi câu chiếm ~90% bề ngang (tối đa 2,2×) → chữ bài báo to, đọc được trên điện thoại như mẫu Nick Saraev
  const khung = G.map((rs) => {
    const r0 = rs[0], rN = rs[rs.length - 1];
    const hx0 = Math.min(...rs.map((r) => r[0])), hx1 = Math.max(...rs.map((r) => r[0] + r[2]));
    return { hx0, hx1, hy: (r0[1] + rN[1] + rN[3]) / 2, zoom: Math.min(2.2, Math.max(1, (viewW * 0.9) / ((hx1 - hx0) * base))) };
  });
  // 5.3 (16/11): trang hiện NGAY từ khung đầu đoạn (mờ vào 8 khung), không để màn hình đen chờ tới anchors[0].
  const pIn = interpolate(f, [0, 8], [0.35, 1], { ...clamp, easing: ease });
  const pCam = interpolate(f, [tL[0] - 18, tL[0] + 6], [0, 1], { ...clamp, easing: ease });
  // câu gạch đang xem: trượt từ câu i−1 sang câu i trong 24 khung trước lúc gạch câu i
  let k = 0, pMove = 1;
  for (let i = 1; i < G.length; i++) if (f >= tL[i] - 18) { k = i; pMove = interpolate(f, [tL[i] - 18, tL[i] + 6], [0, 1], { ...clamp, easing: ease }); }
  const A = khung[Math.max(0, k - 1)], B = khung[k];
  const mix = (x: number, y: number) => (k === 0 ? y : x + (y - x) * pMove);
  const zoom = mix(A.zoom, B.zoom), hy = mix(A.hy, B.hy), hcx = mix((A.hx0 + A.hx1) / 2, (B.hx0 + B.hx1) / 2);
  const s = base * (1 + (zoom - 1) * pCam);
  const startY = Math.max(0, Math.min(d.h * base - viewH, khung[0].hy * base - viewH * 0.55)) / base; // trang mở gần chỗ câu
  const lim = (v: number, hi: number) => Math.max(0, Math.min(hi, v));     // không trượt ra ngoài mép ảnh
  const camY = lim(interpolate(pCam, [0, 1], [startY * s, hy * s - viewH * 0.42]), d.h * s - viewH);
  const camX = lim(interpolate(pCam, [0, 1], [0, hcx * s - viewW / 2]), d.w * s - viewW);
  const drift = interpolate(f, [tShow, dur], [0, 6], clamp);   // trôi rất nhẹ cho khỏi đứng hình

  return (
    <Stage id={id}>
      <div style={{ position: "absolute", left: WIN.x, top: WIN.y + (1 - pIn) * 24, width: WIN.w, height: WIN.h, opacity: pIn,
        borderRadius: WIN.r, overflow: "hidden", background: "#FFFFFF", boxShadow: "0 40px 120px rgba(0,0,0,0.55), 0 0 0 1px rgba(250,249,245,0.08)" }}>
        {/* thanh trình duyệt */}
        <div style={{ position: "absolute", left: 0, top: 0, width: "100%", height: WIN.bar, background: "#1E1E1C", zIndex: 2,
          display: "flex", alignItems: "center", justifyContent: "center" }}>
          <div style={{ position: "absolute", left: 22, display: "flex", gap: 9 }}>
            {[0, 1, 2].map((i) => <div key={i} style={{ width: 12, height: 12, borderRadius: 6, background: "rgba(250,249,245,0.22)" }} />)}
          </div>
          <div style={{ padding: "8px 22px", borderRadius: 10, background: "rgba(250,249,245,0.06)", fontFamily: "Consolas, monospace",
            fontSize: 20, color: C.textDim, letterSpacing: "0.02em" }}>
            {d.url}{d.date ? `  ·  ${d.date}` : ""}
          </div>
        </div>
        {/* trang (ảnh chụp thật) + gạch chân */}
        <div style={{ position: "absolute", left: 0, top: WIN.bar, width: viewW, height: viewH, overflow: "hidden" }}>
          <div style={{ position: "absolute", left: -camX, top: -camY - drift, width: d.w * s, height: d.h * s }}>
            <Img src={staticFile(d.img)} style={{ width: "100%", height: "100%" }} />
            {G.map((rs, g) => {
              const op = g < G.length - 1 ? interpolate(f, [tL[g + 1] - 18, tL[g + 1]], [1, 0.25], clamp) : 1;   // gạch cũ mờ đi
              return rs.map(([x, y, w, h], i) => {
                const p = interpolate(f, [tL[g] + i * 8, tL[g] + i * 8 + 14], [0, 1], { ...clamp, easing: ease });
                return <div key={`${g}-${i}`} style={{ position: "absolute", left: x * s, top: (y + h) * s + 2, height: Math.max(3, 4 * s / base),
                  width: w * s * p, borderRadius: 3, background: ORANGE, opacity: op }} />;
              });
            })}
          </div>
        </div>
      </div>
    </Stage>
  );
};

// Giao diện KÊNH YOUTUBE (chup_kenh.py, loai "kenh") — chủ kênh chốt 15/11: KHÔNG phóng / trượt camera; hiện TRỌN khối thông tin
// kênh như ảnh mẫu (ảnh đại diện, tên, @handle, số đăng ký, số video, mô tả, liên kết, nút đăng ký), vừa vặn trong khung.
// Cửa sổ co theo chiều cao nội dung, nằm giữa vùng hình; nền tối như YouTube; tên kênh vẫn gạch chân cam đúng lúc nói tên.
const ChannelCard: React.FC<{ id: string; d: NewsData; tShow: number; tLine: number }> = ({ id, d, tShow, tLine }) => {
  const f = useCurrentFrame();
  const PAD = 36;
  const s = Math.min((WIN.w - 2 * PAD) / d.w, (WIN.h - WIN.bar - 2 * PAD) / d.h);
  const iw = d.w * s, ih = d.h * s;
  const winH = WIN.bar + ih + 2 * PAD;
  const top = WIN.y + (WIN.h - winH) / 2;
  // 5.3 (16/11): trang hiện NGAY từ khung đầu đoạn (mờ vào 8 khung), không để màn hình đen chờ tới anchors[0].
  const pIn = interpolate(f, [0, 8], [0.35, 1], { ...clamp, easing: ease });
  return (
    <Stage id={id}>
      <div style={{ position: "absolute", left: WIN.x, top: top + (1 - pIn) * 24, width: WIN.w, height: winH, opacity: pIn,
        borderRadius: WIN.r, overflow: "hidden", background: "#0F0F0F", boxShadow: "0 40px 120px rgba(0,0,0,0.55), 0 0 0 1px rgba(250,249,245,0.10)" }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: "100%", height: WIN.bar, background: "#1E1E1C",
          display: "flex", alignItems: "center", justifyContent: "center" }}>
          <div style={{ position: "absolute", left: 22, display: "flex", gap: 9 }}>
            {[0, 1, 2].map((i) => <div key={i} style={{ width: 12, height: 12, borderRadius: 6, background: "rgba(250,249,245,0.22)" }} />)}
          </div>
          <div style={{ padding: "8px 22px", borderRadius: 10, background: "rgba(250,249,245,0.06)", fontFamily: "Consolas, monospace",
            fontSize: 20, color: C.textDim, letterSpacing: "0.02em" }}>{d.url}</div>
        </div>
        <div style={{ position: "absolute", left: (WIN.w - iw) / 2, top: WIN.bar + PAD, width: iw, height: ih }}>
          <Img src={staticFile(d.img)} style={{ width: "100%", height: "100%" }} />
          {d.rects.map(([x, y, w, h], i) => {
            const p = interpolate(f, [tLine + i * 8, tLine + i * 8 + 14], [0, 1], { ...clamp, easing: ease });
            return <div key={i} style={{ position: "absolute", left: x * s, top: (y + h) * s + 2, height: Math.max(3, 5 * s),
              width: w * s * p, borderRadius: 3, background: ORANGE }} />;
          })}
        </div>
      </div>
    </Stage>
  );
};
