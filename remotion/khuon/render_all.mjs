// render_all — render mọi đoạn ANIM trong MỘT tiến trình (dựng bundle 1 lần, dùng lại cho mọi cảnh). Thay render.py.
// Bài học 15/11: mỗi lần gọi Remotion (still / render) là 1 lần "photo" face.mp4 (2,7 GB) vào thư mục tạm và KHÔNG tự
// dọn → 46 bản = 121 GB ở E:, ~40 GB ở C:\...\Temp. TEMP có dấu tiếng Việt → node thoát mã 127, không báo gì.
//
//   (Git Bash, trong thư mục project anim)
//   export TMP="E:\\Claude YTB\\<tuần>\\_tmp"; export TEMP="$TMP"      # thư mục tạm của TUẦN, KHÔNG dấu, KHÔNG ở ổ C:
//   node render_all.mjs --nhap        > ../render_nhap.log 2>&1        # NHÁP ĐIỂM 1080p mọi cảnh → qa/nhap_luoi_<k>.jpg
//   node render_all.mjs [b02,b05,...]  > ../render_all.log 2>&1        # 4K → out/<id>_slot.mp4
//   node render_all.mjs --kiem-de [b02,…]                               # KIỂM ĐÈ (SCREEN: chữ đè; MỌI cảnh: ô mặt) → qa/kiem_de.txt
//
// NHÁP ĐIỂM (chủ kênh chốt 16/11): mỗi cảnh 3 mẩu — ~1 s đầu · ~1 s ngay TRƯỚC lúc nội dung bắt đầu mờ / mặt phóng to
// (bố cục hoàn chỉnh nhất) · ~0,5 s cuối; cảnh < 3 s nháp trọn. Mọi mẩu ghép vào 1 composition "Nhap" (Root.tsx) → 1 lần
// render, 1 lần chép face.mp4. Ra lưới: mỗi hàng = 1 cảnh, 3 cột = cuối mẩu đầu · cuối mẩu "đủ bố cục" · giữa mẩu cuối.
// Xem lưới → sửa lỗi chung → render 4K 1 lần. Màn hình trống giữa cảnh: kiem_trong.py tự bắt trên clip 4K.
//
// • Chốt an toàn: TEMP phải = TMP, không ở ổ C:, đường dẫn chỉ ký tự ASCII → sai là DỪNG (mã 2) trước khi chép gì.
// • RAM trống < 3 GB trước mỗi cảnh → chờ (tối đa 10'), in 1 dòng. Máy 15,7 GB RAM.
// • Sau MỖI cảnh xóa bản photo (remotion-v*-assets*, profile Chrome) → lúc nào cũng ≤ 1 bản. Lỗi xóa (Chrome còn giữ) bỏ qua.
// • Ghi ra file .part rồi mới đổi tên → không bao giờ để clip dở dưới tên thật. Lỗi → thử lại tối đa 3 lần.
// • In gọn: 1 dòng mỗi cảnh (id, giây, OK/!!) + tổng thời gian. Lỗi in đầy đủ.
// • KHÔNG dùng `npx remotion still` từng cảnh để xem thử (mỗi lần 1 bản photo).
import { bundle } from "@remotion/bundler";
import { renderFrames, renderMedia, selectComposition } from "@remotion/renderer";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const P = process.cwd();
const TMP = process.env.TMP;
const T_ALL = Date.now();
{
  const T = os.tmpdir();
  const same = TMP && path.resolve(T).toLowerCase() === path.resolve(TMP).toLowerCase();
  const why = !same ? "TEMP ≠ TMP" : /^c:/i.test(path.resolve(T)) ? "đang ở ổ C:" : /[^\x20-\x7e]/.test(T) ? "đường dẫn có dấu" : "";
  if (why) {
    console.error(`!! DỪNG: thư mục tạm không an toàn (${why}). os.tmpdir()=${T} TMP=${TMP}.\n` +
      `   Đặt: export TMP="E:\\\\Claude YTB\\\\<tuần>\\\\_tmp"; export TEMP="$TMP"`);
    process.exit(2);
  }
  fs.mkdirSync(T, { recursive: true });
  console.log(`thư mục tạm: ${T}`);
}
// Agent minh họa làm GĐ1 SỚM (trước khi chủ kênh duyệt) nhưng KHÔNG được render 4K / nháp chặng C trước khi gói khóa.
// 02/12 NGOẠI LỆ: `--nhap --storyboard` (scripts/storyboard.py, chủ kênh duyệt storyboard CÙNG bản cắt) được chạy trên gói
// CHƯA khóa — chỉ là ảnh xem trước 1080p, không vào thành phẩm; không kiểm đè (kiểm đè chạy lại ở nháp sau khóa).
const SB = process.argv.includes("--storyboard") && process.argv.includes("--nhap");
if (!SB && !fs.existsSync(path.join("_cut", "da_khoa.txt"))) {
  console.error("!! DỪNG: gói bàn giao chưa khóa (thiếu _cut/da_khoa.txt) — chờ phiên chính khóa gói, chạy anim.py khoa <W> rồi mới render");
  process.exit(2);
}
const waitRam = async (tag) => {
  const t0 = Date.now();
  let said = false;
  while (os.freemem() < 3 * 2 ** 30 && Date.now() - t0 < 600e3) {
    if (!said) { console.log(`  … ${tag}: RAM trống ${(os.freemem() / 2 ** 30).toFixed(1)} GB < 3 GB → chờ`); said = true; }
    await new Promise((r) => setTimeout(r, 5000));
  }
  if (said) console.log(`  … ${tag}: chờ RAM ${((Date.now() - t0) / 1000).toFixed(0)}s, còn ${(os.freemem() / 2 ** 30).toFixed(1)} GB`);
};
// Chrome headless đã gán GPU NVIDIA trong Windows Graphics settings (render.py cũ ghi lý do) — dùng đúng file này.
const CHROME = "D:/Projects/Claude-Remotion-YouTube/tools/chrome/chrome-headless-shell-win64/chrome-headless-shell.exe";
const ALL = JSON.parse(fs.readFileSync("beats.json", "utf8"));
const beats = ALL.filter((b) => b.label === "ANIM");
const root = fs.readFileSync("src/Root.tsx", "utf8");
const comp = {};
for (const m of root.matchAll(/id:\s*"(\w+)",\s*beat:\s*"(\w+)"/g)) comp[m[2]] = m[1];   // khai báo SAU CÙNG thắng
for (const b of beats) if (b.kind === "news" && !comp[b.id]) comp[b.id] = `News-${b.id}`;
const NHAP = process.argv.includes("--nhap");
const arg = process.argv.slice(2).find((x) => !x.startsWith("--"));
const only = arg ? new Set(arg.split(",")) : null;
const clean = () => {
  for (const d of fs.readdirSync(TMP))
    if (/^remotion-v.*-assets/.test(d) || /^puppeteer_dev_chrome_profile/.test(d) || /^react-motion-render/.test(d))
      try { fs.rmSync(path.join(TMP, d), { recursive: true, force: true }); } catch (e) { console.log(`  (bỏ qua: không xóa được ${d}: ${e.code})`); }
};
const serveUrl = await bundle({ entryPoint: path.join(P, "src/index.ts"), outDir: path.join(TMP, "bundle_render") });
fs.mkdirSync("out", { recursive: true });
// 17/11: v3 nháp hỏng 2 lần (trình duyệt khởi động hết giờ; delayRender ảnh 28 s) → chờ tối đa 120 s cho mỗi delayRender
const opts = { browserExecutable: CHROME, chromiumOptions: { gl: "angle" }, timeoutInMilliseconds: 120000 };

// ───────────── KIỂM ĐÈ cảnh SCREEN (19/11) ─────────────
// Chủ kênh 19/11 (lần E): component giao diện đè chồng nhau (thanh chat đè menu "+", viền cam đè chữ, bong bóng đè dòng trả
// lời) + cổng 2 bắt sub đè chữ Settings → tốn 1 vòng 4K. Dựng MỌI khung chẵn của cảnh kieu SCREEN trong composition "Nhap"
// với inputProps.kiemDe (src/kho_giao_dien/kiem_de.tsx đo DOM, KHÔNG chụp ảnh — imageFormat none, 1 lần chép face.mp4).
// Trả số dòng !! ; ghi qa/kiem_de.txt (+ .json). Sửa: đổi thứ tự lớp / vị trí / khung camera / lề VongNhan trong ĐÚNG cảnh.
const NL = String.fromCharCode(10);
// 26/11 (LUẬT CỨNG, video Memory: khung NEWS + hộp SCREEN bị mặt đè, kiểm đè chỉ chạy cảnh SCREEN nên không bắt): kiểm đè chạy
// MỌI cảnh ANIM — SCREEN mỗi 2 khung (chữ đè + ô mặt), 2D / 3D / NEWS mỗi 5 khung (ô mặt) — phần tử nội dung giao ô mặt + lề
// LE_DO px → !! MAT (không bao giờ là ?). Lề đo 24 < khe dựng 32 (tokens.ts LE_MAT) → bố cục đúng luôn còn dư.
const LE_DO = 24;
const kiemDe = async () => {
  const sb = beats.filter((b) => (!only || only.has(b.id)) && comp[b.id]);
  if (!sb.length) { console.log("kiểm đè: không có cảnh ANIM trong lượt này"); return 0; }
  const slot = JSON.parse(fs.readFileSync("slot.json", "utf8"));
  // 29/11: chế độ sub .srt (dieu_phoi.json "sub": "srt" — không in sub vào hình) → không có dải sub để kiểm đè
  let srt = false;
  try { srt = JSON.parse(fs.readFileSync(path.join("..", "dieu_phoi.json"), "utf8")).sub === "srt"; } catch { /* không có = in sub */ }
  const cfg = { sub: srt ? { x0: -1e6, x1: -1e6 + 1, y0: -1e6, y1: -1e6 + 1 } : { x0: 520, x1: 1400, y0: 880, y1: 1000 },   // sm_overlay SUB_Y 0,87 · 50 px · 2–3 chữ
    ...(slot.an ? {} : { mat: { x0: slot.x - LE_DO, x1: slot.x + slot.w + LE_DO, y0: slot.y - LE_DO, y1: slot.y + slot.h + LE_DO } }) };
  const t0 = Date.now();
  const gom = new Map(), loiJs = [];
  let nk = 0;
  const luot = [[sb.filter((b) => b.kieu === "SCREEN"), 2], [sb.filter((b) => b.kieu !== "SCREEN"), 5]].filter(([bs]) => bs.length);
  for (const [bs, nth] of luot) {
  const parts = bs.map((b) => ({ id: b.id, a: 0, b: b.f1 - b.f0 }));
  const props = { parts, kiemDe: cfg };
  let nl = 0;
  try {
    const composition = await selectComposition({ serveUrl, id: "Nhap", inputProps: props, ...opts });
    await renderFrames({ composition, serveUrl, inputProps: props, imageFormat: "none", outputDir: null, everyNthFrame: nth,
      concurrency: 4, onStart: () => {}, onFrameUpdate: (n) => { nl = n; }, ...opts, logLevel: "error",
      onBrowserLog: (l) => {
        const i = l.text.indexOf("KIEMDE ");
        if (i < 0) return;
        let d; try { d = JSON.parse(l.text.slice(i + 7)); } catch { return; }
        if (d.loi) { loiJs.push(`${d.b}@${d.f}: ${d.loi}`); return; }
        for (const x of d.ds) {
          const k = `${x.m}|${d.b}|${x.loai}|${x.chu}|${(x.boi ?? "").replace(/ @.*/, "")}`;
          const g = gom.get(k) ?? { ...x, b: d.b, f0: d.f, f1: d.f, n: 0 };
          g.f0 = Math.min(g.f0, d.f); g.f1 = Math.max(g.f1, d.f); g.n++; g.boi = x.boi; gom.set(k, g);
        }
      } });
  } catch (e) { console.log(`!! kiểm đè lỗi chạy: ${String(e.message ?? e).slice(0, 400)}`); clean(); return 1; }
  clean();
  nk += nl;
  }
  const f0 = Object.fromEntries(beats.map((b) => [b.id, b.f0]));
  const mmss = (f) => { const t = f / 30; return `${Math.floor(t / 60)}:${(t % 60).toFixed(1).padStart(4, "0")}`; };
  const MO = { DE: "bị phần tử khác PHỦ", TRAN: "chạy ĐÈ LÊN mép một khối khác", NOI: "bị lớp nổi (data-de=noi) phủ — xem có che chỗ đang nói", SUB: "nằm trong DẢI SUB (y 880–1000)",
    MAT: `giao Ô MẶT (slot + lề ${LE_DO} px) — LUẬT CỨNG 26/11: mặt KHÔNG được đè minh họa; KHÔNG sửa Stage / KHUNG_AN_TOAN, sửa cảnh vẽ ngoài lớp nội dung` };
  // lượt chỉ vài cảnh (--canh sau khi sửa) → GỘP với số đo cũ của các cảnh khác (cong2 đọc qa/kiem_de.json đủ cảnh)
  const kj = path.join("qa", "kiem_de.json");
  const lai = new Set(sb.map((b) => b.id));
  const cu = only && fs.existsSync(kj) ? JSON.parse(fs.readFileSync(kj, "utf8")) : { canh: [], loi: [] };
  const canhAll = [...new Set([...cu.canh.filter((x) => !lai.has(x)), ...lai])].sort();
  const ds = [...cu.loi.filter((g) => !lai.has(g.b)), ...gom.values()].sort((x, y) => (x.b < y.b ? -1 : x.b > y.b ? 1 : x.f0 - y.f0));
  const dong = ds.map((g) => `${g.m === "!!" ? "!!" : "? "} ${g.b} ${g.loai} khung ${g.f0}–${g.f1} (${mmss(f0[g.b] + g.f0)}–${mmss(f0[g.b] + g.f1)} cắt, ${g.n} lần đo): `
    + `chữ "${g.chu.slice(0, 40)}" ${MO[g.loai]}${g.boi ? ` ← ${g.boi}` : ""}`);
  fs.mkdirSync("qa", { recursive: true });
  fs.writeFileSync(path.join("qa", "kiem_de.txt"), (dong.join(NL) || "không có chữ bị đè") + NL + loiJs.map((x) => `!! lỗi đo ${x}`).join(NL));
  fs.writeFileSync(kj, JSON.stringify({ luc: new Date().toISOString(), canh: canhAll, loi: ds, loiJs }, null, 1));
  const bad = ds.filter((g) => g.m === "!!").length + loiJs.length;
  for (const b of canhAll.map((id) => ({ id }))) {
    const cua = dong.filter((x) => x.slice(3).startsWith(b.id + " "));
    cua.filter((x) => x.startsWith("!!")).slice(0, 8).forEach((x) => console.log(x));
    const them = cua.filter((x) => x.startsWith("!!")).length - 8;
    if (them > 0) console.log(`!! ${b.id}: còn ${them} dòng — xem qa/kiem_de.txt`);
  }
  loiJs.slice(0, 3).forEach((x) => console.log(`!! lỗi đo ${x}`));
  const nhe = ds.length - ds.filter((g) => g.m === "!!").length;
  console.log(`kiểm đè ${sb.length} cảnh (${sb.filter((b) => b.kieu === "SCREEN").length} SCREEN), ${nk} khung, ${((Date.now() - t0) / 1000).toFixed(0)}s: ${bad ? `${bad} lỗi !!` : "OK"}`
    + `${nhe ? ` · ${nhe} dòng ? (lớp nổi phủ chữ — xem qa/kiem_de.txt)` : ""} → ${path.resolve("qa", "kiem_de.txt")}`);
  return bad;
};
if (process.argv.includes("--kiem-de")) {
  await waitRam("kiểm đè");
  const bad = await kiemDe();
  console.log(`tổng thời gian: ${((Date.now() - T_ALL) / 1000).toFixed(0)}s`);
  process.exit(bad ? 1 : 0);
}

// ───────────── NHÁP ĐIỂM 1080p ─────────────
if (NHAP) {
  const TRANS = 24;
  const idx = (id) => ALL.findIndex((b) => b.id === id);
  const parts = [], rows = [];
  let cur = 0, miss = 0;
  for (const b of beats) {
    if (only && !only.has(b.id)) continue;
    if (!comp[b.id]) { console.log(`!! ${b.id}: không có Composition trong src/Root.tsx`); miss++; continue; }
    const dur = b.f1 - b.f0, i = idx(b.id);
    const nxt = ALL[i + 1];
    const tailEnd = dur - (nxt && nxt.label !== "ANIM" ? TRANS : nxt ? 10 : 0);   // = verify.ts: lúc nội dung bắt đầu mờ
    let segs = dur < 90 ? [[0, dur]] : [[0, 30], [Math.max(30, tailEnd - 30), tailEnd], [dur - 15, dur]];
    segs = segs.filter(([a, c]) => c > a).reduce((o, s) => (o.length && s[0] <= o[o.length - 1][1]
      ? (o[o.length - 1][1] = Math.max(o[o.length - 1][1], s[1]), o) : [...o, s]), []);
    const pos = [];
    for (const [a, c] of segs) { parts.push({ id: b.id, a, b: c }); pos.push([cur, cur + c - a]); cur += c - a; }
    // 3 khung xem: cuối mẩu đầu · cuối mẩu "đủ bố cục" · giữa mẩu cuối (cảnh ngắn: 30% · 70% · 97%)
    const pick = segs.length === 1
      ? [0.3, 0.7, 0.97].map((r) => pos[0][0] + Math.floor((pos[0][1] - pos[0][0]) * r))
      : segs.length === 2 ? [pos[0][1] - 1, pos[1][1] - 8, pos[1][1] - 1]
        : [pos[0][1] - 1, pos[1][1] - 1, Math.floor((pos[2][0] + pos[2][1]) / 2)];
    rows.push({ id: b.id, frames: pick });
  }
  await waitRam("nháp");
  const t0 = Date.now();
  const out = path.join("out", "nhap.mp4"), tmp = path.join("out", ".nhap.part.mp4");
  try {
    const composition = await selectComposition({ serveUrl, id: "Nhap", inputProps: { parts }, ...opts });
    await renderMedia({ composition, serveUrl, inputProps: { parts }, codec: "h264", crf: 20, muted: true, scale: 1, concurrency: 8,
      outputLocation: tmp, ...opts, logLevel: "error" });
    fs.renameSync(tmp, out);
  } catch (e) { console.log(`!! nháp lỗi: ${String(e.message ?? e).slice(0, 600)}`); clean(); process.exit(1); }
  clean();
  fs.mkdirSync("qa", { recursive: true });
  for (const f of fs.readdirSync("qa")) if (/^nhap_luoi_\d+\.jpg$/.test(f)) fs.unlinkSync(path.join("qa", f));
  const map = [];
  for (let k = 0; k * 4 < rows.length; k++) {
    const rs = rows.slice(k * 4, k * 4 + 4);
    const sel = rs.flatMap((r) => r.frames).map((n) => `eq(n\\,${n})`).join("+");
    const jpg = path.join("qa", `nhap_luoi_${k + 1}.jpg`);
    execFileSync("ffmpeg", ["-v", "error", "-y", "-i", out, "-vf", `select='${sel}',scale=640:-1,tile=3x${rs.length}:padding=6:color=white`,
      "-fps_mode", "passthrough", "-frames:v", "1", jpg]);
    map.push(`${path.resolve(jpg)}  hàng: ${rs.map((r) => r.id).join(" · ")}`);
  }
  fs.writeFileSync(path.join("qa", "nhap_luoi.txt"), map.join(NL) + NL);
  // 02/12: ẢNH RIÊNG từng cảnh (qa/canh/<id>_<1..3>.jpg, 640 px) — storyboard.py nhúng vào trang duyệt của chủ kênh.
  // Lượt chỉ vài cảnh (--canh) chỉ thay ảnh của các cảnh đó.
  const CD = path.join("qa", "canh");
  fs.mkdirSync(CD, { recursive: true });
  for (const r of rows) {
    r.frames.forEach((n, k) => {
      try {
        execFileSync("ffmpeg", ["-v", "error", "-y", "-i", out, "-vf", `select='eq(n\\,${n})',scale=640:-1`, "-fps_mode", "passthrough",
          "-frames:v", "1", path.join(CD, `${r.id}_${k + 1}.jpg`)]);
      } catch (e) { console.log(`  ? ${r.id}: không tách được ảnh ${k + 1}`); }
    });
  }
  console.log(`nháp ${rows.length} cảnh, ${parts.length} mẩu, ${(cur / 30).toFixed(1)}s video · render ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  console.log(map.join(NL));
  if (SB) {
    console.log(`storyboard: ảnh từng cảnh → ${path.resolve(CD)} (không kiểm đè ở lượt này)`);
    console.log(`tổng thời gian: ${((Date.now() - T_ALL) / 1000).toFixed(0)}s`);
    process.exit(miss ? 1 : 0);
  }
  console.log("→ xem từng lưới (mỗi hàng 1 cảnh: đầu · đủ bố cục · cuối) → sửa lỗi CHUNG → ghi số cảnh có lỗi vào log_buoc → render 4K 1 lần");
  await waitRam("kiểm đè");
  const de = await kiemDe();                    // 19/11: chữ giao diện bị đè / dưới sub / ô mặt → !! (mã 1, lưới vẫn có)
  console.log(`tổng thời gian: ${((Date.now() - T_ALL) / 1000).toFixed(0)}s`);
  process.exit(miss || de ? 1 : 0);
}

// ───────────── RENDER 4K ─────────────
let bad = 0, n = 0;
for (const b of beats) {
  if (only && !only.has(b.id)) continue;
  if (!comp[b.id]) { console.log(`!! ${b.id}: không có Composition trong src/Root.tsx`); bad++; continue; }
  const out = path.join("out", `${b.id}_slot.mp4`), tmp = path.join("out", `.${b.id}_slot.part.mp4`);
  await waitRam(b.id);
  const t0 = Date.now();
  let ok = false;
  for (let k = 0; k < 3 && !ok; k++) {
    try {
      const composition = await selectComposition({ serveUrl, id: comp[b.id], ...opts });
      await renderMedia({ composition, serveUrl, codec: "h264", crf: 16, muted: true, scale: 2, concurrency: 6, outputLocation: tmp,
        ...opts, logLevel: "error" });
      fs.renameSync(tmp, out); ok = true;
    } catch (e) { console.log(`  ! ${b.id} lỗi lần ${k + 1}: ${String(e.message ?? e).slice(0, 300)}`); }
    clean();
  }
  if (!ok) bad++;
  n++;
  console.log(`${b.id} ${comp[b.id]} ${((Date.now() - t0) / 1000).toFixed(0)}s ${ok ? "OK" : "!! LỖI"}`);
}
clean();
const tong = (Date.now() - T_ALL) / 1000;
console.log(`tổng thời gian: ${tong.toFixed(0)}s (${(tong / 60).toFixed(1)} phút) cho ${n} cảnh`);
console.log(bad ? `${bad} cảnh lỗi` : "render_all: OK");
process.exit(bad ? 1 : 0);
