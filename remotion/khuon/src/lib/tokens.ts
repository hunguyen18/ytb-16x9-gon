import { continueRender, delayRender, staticFile } from "remotion";
import slot from "../data/slot.json";

// Be Vietnam Pro + Playfair Display: đủ dấu tiếng Việt. 17/11 (chủ kênh cho tải): FONT CỤC BỘ trong assets/fonts (bản TTF
// chính thức google/fonts, OFL) → `npm run sync` chép vào public/fonts. v3: render 4K lỗi mạng khi tải fonts.gstatic.
const FACES: [string, string, string][] = [
  ["Be Vietnam Pro", "BeVietnamPro-Regular.ttf", "400"], ["Be Vietnam Pro", "BeVietnamPro-Medium.ttf", "500"],
  ["Be Vietnam Pro", "BeVietnamPro-SemiBold.ttf", "600"], ["Be Vietnam Pro", "BeVietnamPro-Bold.ttf", "700"],
  ["Playfair Display", "PlayfairDisplay.ttf", "400 900"],
];
if (typeof document !== "undefined" && typeof FontFace !== "undefined") {
  // 19/11 (lần E): lượt render > 118 s (nháp cả 18 cảnh, kiểm đè) chết vì handle này hết giờ ở một trang KHÔNG dựng khung
  // (lượt ≤ 118 s và 4K từng cảnh không sao). Chờ tới 9,5 phút: trang có dựng khung vẫn CHỜ font thật (không chữ thay thế).
  const h = delayRender("font cục bộ", { timeoutInMilliseconds: 570000 });
  Promise.all(FACES.map(([fam, file, weight]) =>
    new FontFace(fam, `url(${staticFile(`fonts/${file}`)}) format("truetype")`, { weight }).load().then((ff) => document.fonts.add(ff))))
    .then(() => continueRender(h))
    .catch((e) => { console.error("!! không nạp được font cục bộ (chạy npm run sync?)", e); continueRender(h); });
}
export const F = { sans: "'Be Vietnam Pro', sans-serif", serif: "'Playfair Display', serif" };

// Màu thương hiệu CHÍNH THỨC (nguồn: NOTES.md) — Slate / Ivory / Mid Gray / Clay.
// Màu nhấn duy nhất của video = Clay #D97757 (màu logo Claude), vì user yêu cầu nhấn mạnh logo đúng màu chuẩn.
export const C = {
  bg: "#141413",          // Slate (nền tối, chữ logo bản Slate)
  bgLift: "#1C1C1A",
  line: "rgba(250,249,245,0.10)",
  lineLive: "rgba(250,249,245,0.42)",
  text: "#FAF9F5",        // Ivory
  textDim: "#B0AEA5",     // Mid Gray
  textFaint: "#6B6A64",
  clay: "#D97757",        // Clay (spark Claude)
};

export const FPS = 30;
export const W = 1920;
export const H = 1080;
// Vùng nội dung (17/11) TRONG KHUNG ẢO của cảnh: x 80–1840, y ≤ 860 (chừa dải sub ~87% chiều cao). Ô mặt: Stage tự né (26/11,
// KHUNG_AN_TOAN dưới đây) — cảnh KHÔNG cần tự né ô mặt nữa.
// 20/11: FACE_ZONE TÍNH TỪ slot.json — video có ô riêng (vd góc dưới PHẢI, `dieu_phoi.py o_mat`) tự đúng; khuôn (26/11) = góc dưới PHẢI 250×256 → vùng cấm ~1602–1920 × 764–1080.
export const CONTENT = { x0: 80, x1: 1840, y0: 80, y1: 860, cx: 960 };
const oTrai = slot.x + slot.w / 2 < W / 2, oDuoi = slot.y + slot.h / 2 > H / 2;
export const FACE_ZONE = {
  x0: oTrai ? 0 : slot.x - 32, x1: oTrai ? slot.x + slot.w + 32 : W,
  y0: oDuoi ? slot.y - 28 : 0, y1: oDuoi ? H : slot.y + slot.h + 28,
};

// ── 26/11 LUẬT CỨNG "mặt không bao giờ đè minh họa": KHUNG_AN_TOAN / raKhung / LE_MAT ở khung_an_toan.ts (verify.ts dùng chung).
export { KHUNG_AN_TOAN, LE_MAT, raKhung } from "./khung_an_toan";
