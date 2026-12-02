// ẢNH MẪU PHONG CÁCH (02/12) — scripts/phong_cach_mau.mjs chụp 1 khung / phong cách (+ biến thể nen_mau) cho trang so sánh
// phong cách. Dùng ĐÚNG mau() / chuPC() / nenPC() như cảnh thật → ảnh mẫu = thứ agent sẽ dựng ra.
import React from "react";
import { AbsoluteFill } from "remotion";
import { chuPC, mau, nenPC } from "../lib/phong_cach";

export const PcMau: React.FC<{ id: string; ten: string }> = ({ id, ten }) => {
  const C = mau(id);
  const T = chuPC(id);
  return (
    <AbsoluteFill style={{ background: nenPC(id, "#000"), color: C.text, fontFamily: T.sans }}>
      <div style={{ position: "absolute", left: 90, top: 70, fontFamily: T.mono, fontSize: 22, letterSpacing: "0.2em", color: C.textDim,
        display: "flex", alignItems: "center", gap: 14 }}>
        <span style={{ width: 12, height: 12, borderRadius: 6, background: C.clay, boxShadow: `0 0 14px ${C.clay}` }} />
        01 · {ten.toUpperCase()}
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 230, textAlign: "center" }}>
        <div style={{ fontSize: 120, fontWeight: T.dam, letterSpacing: "-0.02em", lineHeight: 1.05 }}>Claude đọc tài liệu</div>
        <div style={{ fontFamily: T.nghieng, fontStyle: "italic", fontSize: 46, color: C.clay, marginTop: 18 }}>chỉ trong vài giây.</div>
      </div>
      <div style={{ position: "absolute", left: 360, right: 360, top: 600 }}>
        {[["đọc file", 0.92, C.clay], ["tóm tắt", 0.64, C.nhan2], ["kiểm lỗi", 0.38, C.nhan3]].map(([n, p, m]) => (
          <div key={n as string} style={{ display: "flex", alignItems: "center", gap: 28, marginBottom: 26 }}>
            <div style={{ width: 170, fontFamily: T.mono, fontSize: 26, color: C.textDim }}>{n as string}</div>
            <div style={{ flex: 1, height: 18, borderRadius: 9, background: C.line }}>
              <div style={{ width: `${(p as number) * 100}%`, height: "100%", borderRadius: 9, background: m as string }} />
            </div>
            <div style={{ width: 110, textAlign: "right", fontFamily: T.mono, fontSize: 26 }}>{Math.round((p as number) * 100)}%</div>
          </div>
        ))}
      </div>
      <div style={{ position: "absolute", left: 90, right: 90, bottom: 60, height: 3, background: C.line }}>
        <div style={{ width: "38%", height: "100%", background: C.clay }} />
      </div>
    </AbsoluteFill>
  );
};
