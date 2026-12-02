// kho_mau — (02/12) CHỤP ẢNH MẪU mọi khối trong kho (src/kho/mau.tsx) → E:\YTB\_he_thong\kho_khoi\<tên>.jpg + tam_ghep.jpg,
// rồi viết src/kho/DANH_MUC.md (tên · việc · props chính · ảnh) để agent minh họa đọc THAY mã nguồn khoi.tsx.
//   (phiên BẢO TRÌ, sau khi thêm khối vào kho + thêm mẫu)   node remotion/khuon/scripts/kho_mau.mjs
// Chạy trên BẢN CHÉP tạm ở E:\YTB\_he_thong\tam\kho_mau (không đụng khuôn, không face.mp4), 1 bundle, 1 trình duyệt.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const K = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const HT = "E:\\YTB\\_he_thong";
const T = path.join(HT, "tam", "kho_mau");
const OUT = path.join(HT, "kho_khoi");
process.env.TMP = process.env.TEMP = path.join(T, "_tmp");
// node_modules của bản chép là JUNCTION tới khuôn → gỡ liên kết bằng `rmdir` (chỉ xóa liên kết) TRƯỚC khi xóa thư mục tạm
const donTam = () => {
  const nm = path.join(T, "node_modules");
  if (fs.existsSync(nm)) execFileSync("cmd", ["/c", "rmdir", nm], { stdio: "ignore" });
  if (fs.existsSync(nm)) throw new Error(`không gỡ được liên kết ${nm} — DỪNG để không xóa nhầm node_modules của khuôn`);
  fs.rmSync(T, { recursive: true, force: true });
};
const donTamEm = () => { try { donTam(); } catch { console.log(`  (thư mục tạm còn bị giữ: ${T})`); } };
donTam();
fs.mkdirSync(process.env.TMP, { recursive: true });
fs.mkdirSync(OUT, { recursive: true });
for (const x of ["src", "assets", "package.json", "tsconfig.json", "remotion.config.ts", "chu.json", "phong_cach.json", "phong_cach_bo.json"])
  if (fs.existsSync(path.join(K, x))) fs.cpSync(path.join(K, x), path.join(T, x), { recursive: true });
execFileSync("cmd", ["/c", "mklink", "/J", path.join(T, "node_modules"), path.join(K, "node_modules")], { stdio: "ignore" });
fs.mkdirSync(path.join(T, "src", "data"), { recursive: true });
fs.copyFileSync(path.join(K, "slot.json"), path.join(T, "src", "data", "slot.json"));
fs.writeFileSync(path.join(T, "src", "data", "beats.json"), "[]");          // phong_cach.ts (xem_pc) đọc timing
fs.writeFileSync(path.join(T, "src", "data", "words.json"), JSON.stringify({ words: [] }));
for (const d of ["brand", "fonts"]) fs.cpSync(path.join(K, "assets", d), path.join(T, "public", d), { recursive: true });

const src = fs.readFileSync(path.join(K, "src", "kho", "mau.tsx"), "utf8");
const S = String.raw`"((?:[^"\\]|\\.)*)"`;
const MAU = [...src.matchAll(new RegExp(String.raw`ten:\s*${S},\s*viec:\s*${S},\s*props:\s*${S}`, "g"))]
  .map((m) => ({ ten: m[1], viec: JSON.parse(`"${m[2]}"`), props: JSON.parse(`"${m[3]}"`) }));
console.log(`kho: ${MAU.length} mẫu`);

const { bundle } = await import("@remotion/bundler");
const R = await import("@remotion/renderer");
const CHROME = "D:/Projects/Claude-Remotion-YouTube/tools/chrome/chrome-headless-shell-win64/chrome-headless-shell.exe";
const opts = fs.existsSync(CHROME) ? { browserExecutable: CHROME, chromiumOptions: { gl: "angle" } } : {};
const serveUrl = await bundle({ entryPoint: path.join(T, "src", "kho", "xem_index.ts"), outDir: path.join(T, "_bundle"), publicDir: path.join(T, "public") });
let bad = 0;
for (let i = 0; i < MAU.length; i++) {
  const out = path.join(OUT, `${MAU[i].ten}.jpg`);
  try {
    const composition = await R.selectComposition({ serveUrl, id: "KhoMau", inputProps: { i }, ...opts });
    await R.renderStill({ composition, serveUrl, inputProps: { i }, frame: 15, output: out, imageFormat: "jpeg", jpegQuality: 85, scale: 0.5, ...opts });
    console.log(`  ${MAU[i].ten} OK`);
  } catch (e) { bad++; console.log(`  !! ${MAU[i].ten}: ${String(e.message ?? e).slice(0, 300)}`); }
}
try {
  const ds = MAU.map((m) => path.join(OUT, `${m.ten}.jpg`)).filter((f) => fs.existsSync(f));
  const lst = path.join(T, "ds.txt");
  fs.writeFileSync(lst, ds.map((f) => `file '${f.replace(/\\/g, "/")}'`).join("\n"));
  execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf",
    `scale=480:-2,tile=4x${Math.ceil(ds.length / 4)}:padding=6:color=white`, "-frames:v", "1", path.join(OUT, "tam_ghep.jpg")]);
} catch (e) { console.log(`  ? không ghép được tấm tổng: ${String(e.message ?? e).slice(0, 200)}`); }
const md = [
  "# DANH MỤC KHO KHỐI (máy viết — `node remotion/khuon/scripts/kho_mau.mjs`, đừng sửa tay)",
  "",
  "Đọc file NÀY thay cho mã nguồn `khoi.tsx`. Nghĩ cách kể TRƯỚC rồi mới xem kho. Khối kho ≤ 50 % tổng số khối (verify đếm).",
  `Ảnh mẫu: ${OUT} (tấm tổng: tam_ghep.jpg). Import: \`import { Tên } from "../kho";\``,
  "",
  "| Khối | Việc | Props chính | Ảnh |",
  "|---|---|---|---|",
  ...MAU.map((m) => `| \`${m.ten}\` | ${m.viec} | ${m.props} | ${path.join(OUT, m.ten + ".jpg")} |`),
  "",
  "Tiện ích (không tính khối kho): `Lines`, `Eyebrow`, `Title`, `PAPER`, `INK`, `pulse`, `lerp` — `src/kho/tienich.tsx`.",
  "",
].join("\n");
fs.writeFileSync(path.join(K, "src", "kho", "DANH_MUC.md"), md);
donTamEm();
console.log(`→ ${path.join(K, "src", "kho", "DANH_MUC.md")} · ảnh ở ${OUT}${bad ? ` · ${bad} lỗi` : ""}`);
process.exit(bad ? 1 : 0);
