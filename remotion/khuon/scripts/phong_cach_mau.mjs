// phong_cach_mau — (02/12) ẢNH MẪU cho MỌI phong cách trong remotion/phong_cach/ (+ mỗi biến thể nền `tren`) bằng đúng
// mau() / chuPC() / nenPC() của khuôn → E:\YTB\_he_thong\phong_cach\<tên>\mau*.jpg (trang `phong_cach.py bang` tự hiện).
//   (phiên BẢO TRÌ, sau khi thêm / sửa phong cách)   node remotion/khuon/scripts/phong_cach_mau.mjs
// Bản chép tạm ở E:\YTB\_he_thong\tam\pc_mau (không đụng khuôn, không face.mp4), 1 bundle.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const K = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const LIB = path.resolve(K, "..", "phong_cach");
const HT = "E:\\YTB\\_he_thong";
const T = path.join(HT, "tam", "pc_mau");
process.env.TMP = process.env.TEMP = path.join(T, "_tmp");
const donTam = () => {
  const nm = path.join(T, "node_modules");
  if (fs.existsSync(nm)) execFileSync("cmd", ["/c", "rmdir", nm], { stdio: "ignore" });
  if (fs.existsSync(nm)) throw new Error(`không gỡ được liên kết ${nm} — DỪNG để không xóa nhầm node_modules của khuôn`);
  fs.rmSync(T, { recursive: true, force: true });
};
donTam();
fs.mkdirSync(process.env.TMP, { recursive: true });
for (const x of ["src", "assets", "package.json", "tsconfig.json", "remotion.config.ts", "chu.json", "phong_cach.json"])
  if (fs.existsSync(path.join(K, x))) fs.cpSync(path.join(K, x), path.join(T, x), { recursive: true });
execFileSync("cmd", ["/c", "mklink", "/J", path.join(T, "node_modules"), path.join(K, "node_modules")], { stdio: "ignore" });
for (const d of ["brand", "fonts"]) fs.cpSync(path.join(K, "assets", d), path.join(T, "public", d), { recursive: true });

const bo = {}, viec = [];
for (const ten of fs.readdirSync(LIB)) {
  const f = path.join(LIB, ten, "phong_cach.json");
  if (!fs.existsSync(f)) continue;
  bo[ten] = JSON.parse(fs.readFileSync(f, "utf8"));
  viec.push({ id: ten, ten, out: "mau.jpg" });
  for (const nm of Object.keys(bo[ten].tren ?? {})) viec.push({ id: `${ten}__${nm}`, ten, nen: nm, out: `mau_nen_${nm}.jpg` });
}
fs.writeFileSync(path.join(T, "phong_cach_bo.json"), JSON.stringify(bo));
const D = path.join(T, "src", "data");
fs.mkdirSync(D, { recursive: true });
fs.copyFileSync(path.join(K, "slot.json"), path.join(D, "slot.json"));
fs.writeFileSync(path.join(D, "words.json"), JSON.stringify({ words: [] }));
fs.writeFileSync(path.join(D, "face_crop.json"), "{}");
fs.writeFileSync(path.join(D, "beats.json"), JSON.stringify(viec.map((v, i) => ({ id: v.id, label: "ANIM", start: i, end: i + 1, f0: 0, f1: 30,
  text: "", phong_cach: v.ten, ...(v.nen ? { nen_mau: v.nen } : {}) }))));

const { bundle } = await import("@remotion/bundler");
const R = await import("@remotion/renderer");
const CHROME = "D:/Projects/Claude-Remotion-YouTube/tools/chrome/chrome-headless-shell-win64/chrome-headless-shell.exe";
const opts = fs.existsSync(CHROME) ? { browserExecutable: CHROME, chromiumOptions: { gl: "angle" } } : {};
const serveUrl = await bundle({ entryPoint: path.join(T, "src", "kho", "xem_index.ts"), outDir: path.join(T, "_bundle"), publicDir: path.join(T, "public") });
let bad = 0;
for (const v of viec) {
  const dir = path.join(HT, "phong_cach", v.ten);
  fs.mkdirSync(dir, { recursive: true });
  const inputProps = { id: v.id, ten: v.ten + (v.nen ? ` · nền ${v.nen}` : "") };
  try {
    const composition = await R.selectComposition({ serveUrl, id: "PcMau", inputProps, ...opts });
    await R.renderStill({ composition, serveUrl, inputProps, frame: 0, output: path.join(dir, v.out), imageFormat: "jpeg", jpegQuality: 85, scale: 0.5, ...opts });
    console.log(`  ${v.ten}${v.nen ? " / " + v.nen : ""} OK`);
  } catch (e) { bad++; console.log(`  !! ${v.id}: ${String(e.message ?? e).slice(0, 300)}`); }
}
try { donTam(); } catch (e) { console.log(`  (thư mục tạm còn bị giữ, dọn sau bằng don_tam: ${T})`); }
console.log(`→ ảnh mẫu ở ${path.join(HT, "phong_cach")}\\<tên>\\ · xem cả bộ: python scripts/phong_cach.py bang${bad ? ` · ${bad} lỗi` : ""}`);
process.exit(bad ? 1 : 0);
