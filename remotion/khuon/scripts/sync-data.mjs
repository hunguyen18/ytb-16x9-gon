// Chép dữ liệu nguồn vào src/data (để Remotion import) + face.mp4, brand, news vào public/.
import { copyFileSync, existsSync, linkSync, mkdirSync, readdirSync, rmSync } from "node:fs";
mkdirSync("src/data", { recursive: true });
mkdirSync("public", { recursive: true });
copyFileSync("beats.json", "src/data/beats.json");
copyFileSync("slot.json", "src/data/slot.json");
copyFileSync("face_crop.json", "src/data/face_crop.json");
copyFileSync("_cut/words_face.json", "src/data/words.json");   // mốc chữ theo face.mp4
if (existsSync("public/face.mp4")) rmSync("public/face.mp4");
try { linkSync("face.mp4", "public/face.mp4"); } catch { copyFileSync("face.mp4", "public/face.mp4"); }
for (const dir of ["brand", "news", "fonts"]) {   // fonts: font CỤC BỘ (17/11, không tải fonts.gstatic lúc render)
  if (!existsSync(`assets/${dir}`)) continue;
  mkdirSync(`public/${dir}`, { recursive: true });
  for (const f of readdirSync(`assets/${dir}`)) copyFileSync(`assets/${dir}/${f}`, `public/${dir}/${f}`);
}
console.log("sync xong → src/data/ + public/ (face.mp4, brand, news)");
