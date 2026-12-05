// Chốt chặn trước render: mọi mốc neo resolve được và nằm trong đoạn (luat/youtube_conventions.md).
// Cụm neo lấy từ beats.json `anchors` (một nguồn duy nhất — scene dùng at(ID, …) với ĐÚNG các cụm này).
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { at, BEATS, durationFrames, nextAnim, faceOut, TRANS } from "./lib/timing";
import { KHUNG_AN_TOAN } from "./lib/khung_an_toan";

const MIN_GAP = 15;      // 2 nhịp hình liền nhau cách < 15 frame (0,5s) → gộp thành 1 nhịp
const MIN_TAIL = 24;     // nhịp cuối phải còn ≥ 24 frame để thấy trước khi nội dung mờ / mặt phóng to
const MIN_NEWS = 75;     // NEWS: từ lúc gạch chân tới hết đoạn ≥ 2,5s để kịp đọc
// 17/11 — KỊCH BẢN CÓ KÝ HIỆU (_cut/doan_kich_ban.json): chủ kênh quyết đoạn nào FACE / 2D / SCREEN / 3D / NEWS →
// bỏ luật "mặt toàn khung chỉ ở hook ≤ 12%"; NEWS dài BẰNG câu nói về bài (ngắn hơn 4 s được, tối đa 6 s);
// vùng << >> (beat `vung`) = 1 bài suốt vùng, không giới hạn 6 s (25/11).
const KB = fs.existsSync("_cut/doan_kich_ban.json");
if (KB) console.log("kịch bản có ký hiệu: bỏ luật hook ≤ 12% / FACE sau hook; NEWS theo độ dài câu (≤ 6 s; vùng << >> giữ suốt vùng) — đúng ký hiệu: kich_ban.py soat");

const atN = (id: string, p: string) => { const [ph, n] = p.split("#"); return at(id, ph, n ? Number(n) : 1); };
let bad = 0;
for (const b of BEATS.filter((x) => x.label === "ANIM")) {
  const dur = durationFrames(b.id);
  const need = b.anchors ?? [];
  if (!need.length) { bad++; console.log(`!! ${b.id}: chưa có anchors trong beats.json`); continue; }
  const fr: number[] = [];
  const marks = need.map((p) => {
    try {
      const x = atN(b.id, p); fr.push(x);
      if (x >= dur - 15) { bad++; return `!! ${p}@${x} sát cuối đoạn (${dur})`; }
      return `${p}@${x}`;
    } catch (e) { bad++; return `!! ${(e as Error).message}`; }
  });
  console.log(`${b.id}${b.kind === "news" ? " [NEWS]" : ""} (${dur} frame): ${marks.join(" · ")}`);
  for (let i = 1; i < fr.length; i++) {
    if (fr[i] - fr[i - 1] < MIN_GAP) { bad++; console.log(`  !! ${b.id}: "${need[i - 1]}" → "${need[i]}" chỉ cách ${fr[i] - fr[i - 1]} frame — gộp thành 1 nhịp`); }
  }
  const tailEnd = dur - (faceOut(b.id) ? TRANS : nextAnim(b.id) ? 10 : 0);
  const last = fr[fr.length - 1];
  // NEWS ngắn theo kịch bản: gạch chân hiện ngay đầu đoạn, chỉ cần thấy tới hết câu
  const minTail = b.kind === "news" ? (KB ? Math.min(MIN_NEWS, Math.max(MIN_TAIL, dur - 20)) : MIN_NEWS) : MIN_TAIL;
  if (last !== undefined && tailEnd - last < minTail) { bad++; console.log(`  !! ${b.id}: nhịp cuối "${need[fr.length - 1]}"@${last} chỉ còn ${tailEnd - last} frame để thấy (cần ≥ ${minTail})`); }
}
// Chủ kênh chốt 15/11: mặt toàn khung CHỈ ở HOOK đầu video, ≤ 12% thời lượng; sau hook toàn bộ là minh họa.
const total = BEATS[BEATS.length - 1].f1;
const faces = BEATS.map((b, i) => ({ b, i })).filter(({ b }) => b.label !== "ANIM");
for (const { b, i } of faces) {
  if (i > 0 && !KB) { bad++; console.log(`!! ${b.id}: đoạn mặt toàn khung SAU hook — phải dựng minh họa (chỉ HOOK đầu video được để mặt)`); }
}
if (faces.length && faces[0].i === 0 && !KB) {
  const pct = (100 * (BEATS[0].f1 - BEATS[0].f0)) / total;
  console.log(`hook ${BEATS[0].id}: ${pct.toFixed(1)}% thời lượng (tối đa 12%)`);
  if (pct > 12) { bad++; console.log(`!! hook dài ${pct.toFixed(1)}% > 12% — rút mép hook về chỗ hết câu sớm hơn, phần sau dựng minh họa`); }
}
// Chủ kênh chốt 15/11: mỗi khung bài báo / blog / tài liệu đứng trên màn hình 4–6 s (< 4 s không kịp đọc, > 6 s nhàm).
// "Khung mới" = nội dung đổi thật (bài khác, cuộn / phóng sang đoạn khác) — ghi frame đổi vào beats.json `khung`.
const NEWS_MIN = 4 * 30, NEWS_MAX = 6 * 30;
// 25/11 — vùng << >> của kịch bản (beat `vung: true`): bài giữ SUỐT vùng, KHÔNG áp 4–6 s / khung; vùng > 6 s thì gạch chân
// đổi theo từng câu nói → mỗi câu gạch (news/<id>.json `gach`) có 1 anchor riêng; câu gạch khớp lời: kich_ban.py soat + TC-18.
for (const b of BEATS.filter((x) => x.kind === "news" && x.vung)) {
  const dur = durationFrames(b.id);
  const fj = `public/news/${b.id}.json`;
  const ng = fs.existsSync(fj) ? (JSON.parse(fs.readFileSync(fj, "utf8")).gach?.length ?? 1) : 1;
  const na = (b.anchors ?? []).length - 1;
  const tag = `${b.id} [NEWS << >>] ${(dur / 30).toFixed(1)}s, ${ng} câu gạch, ${na} anchor gạch`;
  if (dur > NEWS_MAX && ng < 2) { bad++; console.log(`!! ${tag} — vùng > 6 s mà chỉ 1 câu gạch: mỗi câu nói 1 câu gạch (chup_bai "q1 || q2 || …")`); }
  else if (na < ng) { bad++; console.log(`!! ${tag} — thiếu anchor: anchors[1 + i] = lúc gạch câu i`); }
  else console.log(`${tag} OK`);
}
for (const b of BEATS.filter((x) => x.kind === "news" && !x.vung)) {
  const dur = durationFrames(b.id);
  const cuts = [0, ...(b.khung ?? []).filter((f) => f > 0 && f < dur).sort((x, y) => x - y), dur];
  for (let i = 1; i < cuts.length; i++) {
    const len = cuts[i] - cuts[i - 1];
    const tag = `${b.id} [NEWS] khung ${i}/${cuts.length - 1}: ${(len / 30).toFixed(1)}s`;
    if (len < NEWS_MIN && KB && cuts.length === 2) console.log(`${tag} — ngắn theo câu nói (kịch bản): gạch chân phải hiện NGAY`);
    else if (len < NEWS_MIN) { bad++; console.log(`!! ${tag} < 4s — gộp với khung kề hoặc kéo dài cho kịp đọc`); }
    else if (len > NEWS_MAX) { bad++; console.log(`!! ${tag} > 6s — thêm khung: cuộn / phóng sang đoạn khác của bài, hoặc bài khác (đúng bậc nguồn + câu gạch KHỚP lời); không có nguồn chuẩn → phần còn lại làm ANIM`); }
    else console.log(`${tag} OK`);
  }
}
// Chủ kênh chốt 16/11 — KHO KHỐI HÌNH: khối lấy từ kho (src/kho/khoi.tsx) ≤ 50% tổng số khối hình dùng trong video;
// ≥ 50% còn lại phải TỰ SÁNG TẠO MỚI. Khối mới = component tên viết hoa tự định nghĩa trong src/scenes/** hoặc file mới trong
// src/components/ (không tính component cảnh đăng ký trong SCENES của Root.tsx, không tính khuôn sẵn: kit, Stage, NewsCard…).
{
  const read = (f: string) => fs.readFileSync(f, "utf8");
  const walk = (d: string): string[] => !fs.existsSync(d) ? [] : fs.readdirSync(d, { withFileTypes: true })
    .flatMap((e) => e.isDirectory() ? walk(path.join(d, e.name)) : /\.tsx?$/.test(e.name) ? [path.join(d, e.name)] : []);
  const KHUON = new Set(["NewsCard.tsx", "Stage.tsx", "Transition.tsx", "brand.tsx", "depth.tsx", "kit.tsx", "three.tsx"]);
  const kho = new Set([...read("src/kho/khoi.tsx").matchAll(/export const ([A-Z]\w*)/g)].map((m) => m[1]));
  const scenesReg = new Set([...read("src/Root.tsx").matchAll(/component:\s*([A-Z]\w*)/g)].map((m) => m[1]));
  const files = [...walk("src/scenes"), ...walk("src/components").filter((f) => !KHUON.has(path.basename(f)))];
  const moi = new Set<string>(), dung = new Set<string>();
  for (const f of files) {
    const s = read(f);
    // khối kho = tên import từ đường dẫn có "kho" VÀ được dùng làm thẻ <Tên …>; khối mới = component tự định nghĩa
    const fromKho = new Set([...s.matchAll(/import\s*\{([^}]*)\}\s*from\s*"[^"]*\bkho\b[^"]*"/g)]
      .flatMap((m) => m[1].split(",").map((x) => x.trim().split(/\s+as\s+/).pop()!).filter(Boolean)));
    for (const m of s.matchAll(/^\s*(?:export\s+)?(?:const|function)\s+([A-Z]\w*)\s*(?::\s*React\.FC[^=]*)?=?\s*(?:\(|<)/gm))
      if (!scenesReg.has(m[1]) && !fromKho.has(m[1])) moi.add(m[1]);
    for (const k of fromKho) if (kho.has(k) && new RegExp(`<${k}[\\s/>]`).test(s)) dung.add(k);
  }
  const tong = moi.size + dung.size;
  const pct = tong ? (100 * dung.size) / tong : 0;
  console.log(`kho khối hình: ${dung.size} khối kho [${[...dung].join(", ")}] · ${moi.size} khối tự tạo mới → kho ${pct.toFixed(0)}% (tối đa 50%)`);
  if (pct > 50) { bad++; console.log(`!! khối từ kho chiếm ${pct.toFixed(0)}% > 50% — tự sáng tạo thêm khối mới (≥ 50% phải là khối mới)`); }
}
// 26/11 LUẬT CỨNG — ô mặt KHÔNG BAO GIỜ đè minh họa (video Memory: ô mặt chuyển góc dưới PHẢI, khung NEWS x 416–1917 + hộp
// SCREEN vẫn trải tới mép phải, không phép đo nào bắt). Trước render: (1) KHUNG_AN_TOAN (Stage co nội dung vào đó) cách ô mặt
// ≥ 24 px; (2) Stage còn lớp data-noi-dung co + cắt mép; (3) cảnh không dùng createPortal / không đụng data-khung-hinh, data-noi-dung (vẽ ngoài lớp
// nội dung do kiem_de bắt lúc chạy: !! MAT "ngoài lớp nội dung").
// Sau render nháp: render_all --kiem-de đo DOM mọi khung (phần tử nội dung giao ô mặt + lề → !! MAT).
{
  const slot = JSON.parse(fs.readFileSync("src/data/slot.json", "utf8"));
  if (!slot.an) {
    const K = KHUNG_AN_TOAN, LE = 24;
    const ok = K.x + K.w <= slot.x - LE || K.x >= slot.x + slot.w + LE || K.y + K.h <= slot.y - LE || K.y >= slot.y + slot.h + LE;
    console.log(`ô mặt ${slot.x},${slot.y} ${slot.w}×${slot.h} → khung nội dung an toàn x ${K.x.toFixed(0)}–${(K.x + K.w).toFixed(0)} `
      + `y ${K.y.toFixed(0)}–${(K.y + K.h).toFixed(0)} (co ${(K.s * 100).toFixed(1)}%)`);
    if (!ok) { bad++; console.log("!! MAT: khung nội dung an toàn GIAO ô mặt + lề 24 px — mặt sẽ đè minh họa (luật cứng 26/11)"); }
  }
  const stage = fs.readFileSync("src/components/Stage.tsx", "utf8");
  if (!/data-noi-dung/.test(stage) || !/KHUNG_AN_TOAN/.test(stage)) {
    bad++; console.log("!! MAT: Stage.tsx mất lớp data-noi-dung / KHUNG_AN_TOAN (co nội dung né ô mặt) — chép lại từ khuôn");
  }
  const sc = !fs.existsSync("src/scenes") ? [] : fs.readdirSync("src/scenes").filter((f) => f.endsWith(".tsx"));
  for (const f of sc) {
    const s = fs.readFileSync(path.join("src/scenes", f), "utf8");
    if (/createPortal|data-khung-hinh|data-noi-dung/.test(s)) { bad++; console.log(`!! MAT: ${f} vẽ ra ngoài / đụng lớp nội dung của Stage (createPortal, data-khung-hinh, data-noi-dung) — cấm`); }
  }
}
// 02/12 — CHỮ TRÊN HÌNH SỬA ĐƯỢC: scripts/kiem_chu.mjs gom chu(…) → chu_mac_dinh.json; chữ viết thẳng trong cảnh = !! CHU
// (chỉ bắt buộc khi thư mục anim có chu.json — video tạo từ 02/12). 02/12 — kho khối: mọi khối export trong kho/khoi.tsx phải có
// mẫu trong kho/mau.tsx (danh mục có ảnh — scripts/kho_mau.mjs) → thiếu = ? (phiên bảo trì thêm mẫu).
if (fs.existsSync("scripts/kiem_chu.mjs")) {
  const r = spawnSync(process.execPath, ["scripts/kiem_chu.mjs"], { encoding: "utf8" });
  process.stdout.write((r.stdout ?? "") + (r.stderr ?? ""));
  if (r.status !== 0) bad++;
}
// 02/12 — BỘ PHONG CÁCH (phong_cach_bo.json ≥ 2 phong cách): beat ANIM ghi `phong_cach` đúng tên trong bộ; xen kẽ THẬT (≥ 6 đoạn
// ANIM mà chỉ 1 phong cách = lỗi); cụm > 3 đoạn liền cùng phong cách = ?; cảnh của beat KHÁC phong cách đầu bộ mà không gọi mau(ID)
// (vẫn lấy C của tokens = màu phong cách đầu bộ → chữ có thể chìm trên nền khác) = lỗi.
if (fs.existsSync("phong_cach_bo.json")) {
  const bo = Object.keys(JSON.parse(fs.readFileSync("phong_cach_bo.json", "utf8") || "{}"));
  if (bo.length >= 2) {
    const an = BEATS.filter((b) => b.label === "ANIM" && b.kind !== "news" && b.kieu !== "SCREEN");
    const ten = (b: (typeof BEATS)[number]) => b.phong_cach || bo[0];
    for (const b of BEATS) if (b.phong_cach && !bo.includes(b.phong_cach)) { bad++; console.log(`!! PC ${b.id}: phong_cach "${b.phong_cach}" không có trong bộ [${bo.join(", ")}]`); }
    const dung = new Set(an.map(ten));
    console.log(`bộ phong cách [${bo.join(", ")}]: ${an.length} đoạn ANIM (trừ SCREEN / NEWS) · dùng ${[...dung].join(", ") || "—"}`);
    if (an.length >= 6 && dung.size < 2) { bad++; console.log(`!! PC: ${an.length} đoạn ANIM mà chỉ 1 phong cách — xen kẽ theo cụm ý (ghi phong_cach từng beat)`); }
    let chuoi = 1;
    for (let i = 1; i < an.length; i++) {
      chuoi = ten(an[i]) === ten(an[i - 1]) ? chuoi + 1 : 1;
      if (chuoi === 4) console.log(`?  PC: từ ${an[i - 3].id} tới ${an[i].id} ≥ 4 đoạn liền cùng "${ten(an[i])}" — cân nhắc đổi phong cách ở chỗ chuyển ý`);
    }
    const sc = !fs.existsSync("src/scenes") ? [] : fs.readdirSync("src/scenes").filter((f) => f.endsWith(".tsx"));
    for (const f of sc) {
      const s = fs.readFileSync(path.join("src/scenes", f), "utf8");
      const id = s.match(/const\s+ID\s*=\s*"(\w+)"/)?.[1];
      const b = id ? BEATS.find((x) => x.id === id) : undefined;
      if (b && ten(b) !== bo[0] && !/\bmau\(\s*ID\b/.test(s)) { bad++; console.log(`!! PC ${f} (${id}, phong cách "${ten(b)}"): chưa gọi const C = mau(ID, f) — đang lấy màu phong cách đầu bộ`); }
      // 02/12 (chủ kênh: phong cách = TOÀN BỘ hình khối + chuyển động, không chỉ màu): cảnh phải dùng bộ component của phong cách
      const KIT: Record<string, string> = { "so-tay-ho-phach": "so_tay", "mau-khoi-nhip": "mau_khoi", "dem-cam": "dem_cam" };
      const kit = b && b.kieu !== "SCREEN" && b.kind !== "news" ? KIT[ten(b)] : undefined;
      if (kit && !new RegExp(`from\\s+"\\.\\./phong_cach/${kit}"`).test(s)) {
        bad++; console.log(`!! PC ${f} (${id}, "${ten(b!)}"): chưa dùng component nào của src/phong_cach/${kit}.tsx — dựng bằng bộ của phong cách (xem anim/phong_cach.md)`);
      }
    }
  }
}
if (fs.existsSync("src/kho/mau.tsx")) {
  const kho = [...fs.readFileSync("src/kho/khoi.tsx", "utf8").matchAll(/export const ([A-Z]\w*)/g)].map((m) => m[1]);
  const mau = fs.readFileSync("src/kho/mau.tsx", "utf8");
  const thieu = kho.filter((k) => !new RegExp(`ten:\\s*"${k}"`).test(mau));
  if (thieu.length) console.log(`?  kho khối: ${thieu.join(", ")} chưa có mẫu trong src/kho/mau.tsx (danh mục có ảnh)`);
}
if (bad) { console.error(`${bad} lỗi`); process.exit(1); }
console.log("verify: OK");
