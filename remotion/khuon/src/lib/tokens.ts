import { continueRender, delayRender, staticFile } from "remotion";
import slot from "../data/slot.json";

// Be Vietnam Pro + Playfair Display: đủ dấu tiếng Việt. 17/11 (chủ kênh cho tải): FONT CỤC BỘ trong assets/fonts (bản TTF
// chính thức google/fonts, OFL) → `npm run sync` chép vào public/fonts. v3: render 4K lỗi mạng khi tải fonts.gstatic.
// 02/12 (chủ kênh cho tải, đã kiểm đủ dấu): Be Vietnam Pro 800 / 900 (chữ rất đậm), Playfair Display NGHIÊNG thật (không nghiêng
// giả), JetBrains Mono 100–800 (nhãn kiểu máy đánh chữ) — cho bộ phong cách so-tay-ho-phach / mau-khoi-nhip / dem-cam.
const FACES: [string, string, string, string?][] = [
  ["Be Vietnam Pro", "BeVietnamPro-Regular.ttf", "400"], ["Be Vietnam Pro", "BeVietnamPro-Medium.ttf", "500"],
  ["Be Vietnam Pro", "BeVietnamPro-SemiBold.ttf", "600"], ["Be Vietnam Pro", "BeVietnamPro-Bold.ttf", "700"],
  ["Be Vietnam Pro", "BeVietnamPro-ExtraBold.ttf", "800"], ["Be Vietnam Pro", "BeVietnamPro-Black.ttf", "900"],
  ["Playfair Display", "PlayfairDisplay.ttf", "400 900"], ["Playfair Display", "PlayfairDisplay-Italic.ttf", "400 900", "italic"],
  ["JetBrains Mono", "JetBrainsMono.ttf", "100 800"],
];
if (typeof document !== "undefined" && typeof FontFace !== "undefined") {
  // 19/11 (lần E): lượt render > 118 s (nháp cả 18 cảnh, kiểm đè) chết vì handle này hết giờ ở một trang KHÔNG dựng khung
  // (lượt ≤ 118 s và 4K từng cảnh không sao). Chờ tới 9,5 phút: trang có dựng khung vẫn CHỜ font thật (không chữ thay thế).
  const h = delayRender("font cục bộ", { timeoutInMilliseconds: 570000 });
  Promise.all(FACES.map(([fam, file, weight, style]) =>
    new FontFace(fam, `url(${staticFile(`fonts/${file}`)}) format("truetype")`, { weight, style: style ?? "normal" }).load()
      .then((ff) => document.fonts.add(ff))))
    .then(() => continueRender(h))
    .catch((e) => { console.error("!! không nạp được font cục bộ (chạy npm run sync?)", e); continueRender(h); });
}
export const F = { sans: "'Be Vietnam Pro', sans-serif", serif: "'Playfair Display', serif", mono: "'JetBrains Mono', Consolas, monospace" };

// 02/12 — PHONG CÁCH: màu lấy từ phong_cach.json (gốc thư mục anim; anim.py prep chép từ remotion/phong_cach/<tên>/ theo
// `bat_dau --phong-cach`). Mặc định claude-toi = bộ màu CHÍNH THỨC Slate / Ivory / Mid Gray / Clay (nhấn duy nhất Clay #D97757).
// Cảnh LUÔN dùng C.* (không gõ mã màu tay) để đổi phong cách là đổi cả video. `clay` = MÀU NHẤN của phong cách (giữ tên cũ).
import PC from "../../phong_cach.json";
const M: Record<string, string | undefined> = (PC as { mau?: Record<string, string> }).mau ?? {};
export const C = {
  bg: M.nen ?? "#141413",              // Slate (nền tối, chữ logo bản Slate)
  bgLift: M.nen_noi ?? "#1C1C1A",
  line: M.vien ?? "rgba(250,249,245,0.10)",
  lineLive: M.vien_sang ?? "rgba(250,249,245,0.42)",
  text: M.chu ?? "#FAF9F5",            // Ivory
  textDim: M.chu_phu ?? "#B0AEA5",     // Mid Gray
  textFaint: M.chu_mo ?? "#6B6A64",
  clay: M.nhan ?? "#D97757",           // Clay (spark Claude) = màu nhấn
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
