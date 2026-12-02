// phong_cach_reel — (02/12) REEL MẪU 15 s / phong cách (src/kho/xem_reel.tsx) → E:/YTB/_he_thong/phong_cach/<tên>/reel.mp4 + reel_luoi.jpg
//   (1 khung / giây). Chạy: node remotion/khuon/scripts/phong_cach_reel.mjs [dem-cam,mau-khoi-nhip,so-tay-ho-phach]
// Bản chép tạm ở E:\YTB\_he_thong	am\pc_reel (không đụng khuôn, không face.mp4), 1 bundle.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const K = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const LIB = path.resolve(K, "..", "phong_cach");
const HT = "E:\\YTB\\_he_thong";
const T = path.join(HT, "tam", "pc_reel");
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

const BEAT = {
  "dem-cam": { id: "dc", nen_doi: [{ f: 326, nen: "giay", kieu: "cat" }, { f: 340, nen: "", kieu: "cat" }, { f: 354, nen: "nhan", kieu: "cat" }, { f: 368, nen: "", kieu: "cat" }, { f: 384, nen: "giay", kieu: "lu", dai: 16 }] },
  "mau-khoi-nhip": { id: "mk", nen_doi: [{ f: 58, nen: "nhan", kieu: "lu", x: 709, y: 413, dai: 16 }, { f: 118, nen: "giay", kieu: "quet", dai: 10 }, { f: 190, nen: "", kieu: "cat" },
    { f: 264, nen: "nhan_3", kieu: "lu", dai: 14 }, { f: 334, nen: "nhan_2", kieu: "quet", dai: 10 }, { f: 400, nen: "", kieu: "cat" }, { f: 412, nen: "nhan", kieu: "cat" }, { f: 424, nen: "", kieu: "cat" }, { f: 436, nen: "nhan", kieu: "cat" }] },
  "so-tay-ho-phach": { id: "st", nen_doi: [] },
};
const chon = (process.argv[2] ?? Object.keys(BEAT).join(",")).split(",");
const bo = {};
for (const ten of Object.keys(BEAT)) bo[ten] = JSON.parse(fs.readFileSync(path.join(LIB, ten, "phong_cach.json"), "utf8"));
fs.writeFileSync(path.join(T, "phong_cach_bo.json"), JSON.stringify(bo));
const D = path.join(T, "src", "data");
fs.mkdirSync(D, { recursive: true });
fs.copyFileSync(path.join(K, "slot.json"), path.join(D, "slot.json"));
fs.writeFileSync(path.join(D, "words.json"), JSON.stringify({ words: [] }));
fs.writeFileSync(path.join(D, "face_crop.json"), "{}");
fs.writeFileSync(path.join(D, "beats.json"), JSON.stringify(Object.entries(BEAT).map(([ten, b], i) => ({ id: b.id, label: "ANIM", start: 0, end: 15, f0: 0, f1: 460, text: "", phong_cach: ten, nen_doi: b.nen_doi }))));

const { bundle } = await import("@remotion/bundler");
const R = await import("@remotion/renderer");
const CHROME = "D:/Projects/Claude-Remotion-YouTube/tools/chrome/chrome-headless-shell-win64/chrome-headless-shell.exe";
const opts = fs.existsSync(CHROME) ? { browserExecutable: CHROME, chromiumOptions: { gl: "angle" } } : {};
const serveUrl = await bundle({ entryPoint: path.join(T, "src", "kho", "xem_index.ts"), outDir: path.join(T, "_bundle"), publicDir: path.join(T, "public") });
let bad = 0;
for (const ten of chon) {
  const dir = path.join(HT, "phong_cach", ten);
  fs.mkdirSync(dir, { recursive: true });
  const out = path.join(dir, "reel.mp4"), t0 = Date.now();
  try {
    const composition = await R.selectComposition({ serveUrl, id: "PcReel", inputProps: { ten }, ...opts });
    await R.renderMedia({ composition, serveUrl, inputProps: { ten }, codec: "h264", crf: 20, muted: true, concurrency: 6, outputLocation: out, ...opts, logLevel: "error" });
    execFileSync("ffmpeg", ["-v", "error", "-y", "-i", out, "-vf", "fps=1,scale=480:-1,tile=4x4:padding=4:color=gray", "-frames:v", "1", path.join(dir, "reel_luoi.jpg")]);
    console.log(`  ${ten} OK ${((Date.now() - t0) / 1000).toFixed(0)}s → ${out}`);
  } catch (e) { bad++; console.log(`  !! ${ten}: ${String(e.message ?? e).slice(0, 600)}`); }
}
try { donTam(); } catch (e) { console.log(`  (thư mục tạm còn bị giữ: ${T})`); }
process.exit(bad ? 1 : 0);
