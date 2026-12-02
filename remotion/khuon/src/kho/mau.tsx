// MẪU KHO KHỐI (02/12) — mỗi khối export trong khoi.tsx có 1 mẫu ở đây để scripts/kho_mau.mjs chụp ảnh → DANH_MUC.md có ảnh.
// Agent minh họa đọc src/kho/DANH_MUC.md (tên · việc · props chính · ảnh) THAY cho đọc mã nguồn khoi.tsx (đỡ ngữ cảnh).
// Thêm khối mới vào kho → thêm 1 mục ở đây (verify báo `?` nếu thiếu) → chạy lại kho_mau.mjs (phiên bảo trì).
import React from "react";
import { FileText, FolderOpen } from "lucide-react";
import { useCurrentFrame } from "remotion";
import { C } from "../lib/tokens";
import { Bubble, ClaudeNode, ClaudeRow, Cursor, FileCard, LockBadge, ModelMenu, Paper, Spin, Stick, Tray, Win } from "./khoi";

export type Mau = { ten: string; viec: string; props: string; el: React.FC };

const Khung: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div style={{ position: "absolute", inset: 0, background: C.bg, fontFamily: "'Be Vietnam Pro', sans-serif", color: C.text }}>{children}</div>
);

export const MAU: Mau[] = [
  { ten: "Paper", viec: "tờ hồ sơ giấy ngà, có tab nhãn; không children thì vẽ dòng kẻ", props: "x y w h · tab TabIcon · accent · lines · dim · rot",
    el: () => <Khung><Paper x={700} y={260} w={520} h={600} tab="Hồ sơ" TabIcon={FileText} rot={-2} /></Khung> },
  { ten: "ClaudeNode", viec: "Claude dạng vòng tròn có spark (+ chữ Claude); (x, y) = tâm", props: "x y · size · label · glow 0→1",
    el: () => <Khung><ClaudeNode x={960} y={500} size={220} glow={0.6} /></Khung> },
  { ten: "Bubble", viec: "bong bóng chat; me = tin của bạn; hl = viền cam đang nhắc", props: "x y w · me · size · hl · children",
    el: () => <Khung><Bubble x={460} y={300} w={760} me>Tóm tắt giúp mình tài liệu này nhé</Bubble>
      <Bubble x={460} y={500} w={900} hl={1}>Đây là 3 ý chính của tài liệu…</Bubble></Khung> },
  { ten: "ClaudeRow", viec: "dòng trả lời của Claude: avatar spark + nội dung", props: "x y · children",
    el: () => <Khung><ClaudeRow x={560} y={480}><div style={{ fontSize: 34 }}>Mình đã đọc xong, đây là bản tóm tắt.</div></ClaudeRow></Khung> },
  { ten: "Win", viec: "cửa sổ ứng dụng tối (3 chấm + tiêu đề), chứa nội dung bên trong", props: "x y w h · title · live · dim · children",
    el: () => <Khung><Win x={360} y={160} w={1200} h={720} title="Claude" live={0.5} /></Khung> },
  { ten: "Cursor", viec: "con trỏ chuột; press 0→1 = đang bấm", props: "x y · press",
    el: () => <Khung><Cursor x={930} y={480} /></Khung> },
  { ten: "Stick", viec: "người que nét mảnh (SVG, đặt trong <svg>); girl, giơ tay, nghiêng, quay mặt", props: "x y (chân) · s · girl · armR armL · face · lean · flip",
    el: () => <Khung><svg width={1920} height={1080}><Stick x={820} y={820} s={1.6} armR={70} face="smile" />
      <Stick x={1100} y={820} s={1.6} girl flip face="flat" /></svg></Khung> },
  { ten: "Tray", viec: "khay viền đứt (accent = liền, cam) có tiêu đề — gom các mục vào nhóm", props: "x y w h · title · icon · accent · live",
    el: () => <Khung><Tray x={460} y={260} w={1000} h={520} title="Tài liệu dự án" icon={<FolderOpen size={34} color={C.text} />} /></Khung> },
  { ten: "Spin", viec: "vòng xoay \"đang làm\"", props: "f · size · color",
    el: () => { const f = useCurrentFrame(); return <Khung><div style={{ position: "absolute", left: 900, top: 480 }}><Spin f={f + 4} size={110} /></div></Khung>; } },
  { ten: "FileCard", viec: "thẻ tệp đang tạo: icon + tên + thanh tiến độ (prog 1 = xong, tích cam)", props: "x y · Icon · name · prog · f",
    el: () => <Khung><FileCard x={730} y={340} Icon={FileText} name="bao-cao.docx" prog={0.65} f={8} /></Khung> },
  { ten: "ModelMenu", viec: "menu chọn model kiểu Claude, thả xuống (open), mục pick có tích", props: "x y w · open 0→1 · models · pick",
    el: () => <Khung><ModelMenu x={660} y={260} open={1} pick={1} /></Khung> },
  { ten: "LockBadge", viec: "ổ khóa trên huy hiệu tròn (shut 1 = khóa, cam); (x, y) = tâm", props: "x y · size · shut 0→1",
    el: () => <Khung><LockBadge x={960} y={520} size={220} /></Khung> },
];
