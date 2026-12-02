// kiem_chu — (02/12) gom CHỮ TRÊN HÌNH của mọi cảnh (src/scenes/**/*.tsx) → chu_mac_dinh.json, và báo chữ viết thẳng.
//   node scripts/kiem_chu.mjs          (npm run verify tự gọi; chạy trong thư mục anim)
// Đọc bằng trình phân tích TypeScript (không đoán bằng regex):
//   • chu(ID | "bXX", "khoa", "mặc định") → chu_mac_dinh.json { beat: { khoa: mặc định } } (storyboard + sua_chu đọc file này)
//   • !! CHU  chữ JSX viết thẳng (<div>Kiến thức</div>) hoặc thuộc tính chữ viết thẳng (label="…", title="…", text="…") —
//            phải là {chu(ID, "khoa", "…")} để chủ kênh sửa được không tốn agent
//   • !! CHU  lời gọi chu() sai dạng (đối số không phải chuỗi viết thẳng / trùng khóa khác mặc định)
//   • ?  CHU  chuỗi có dấu tiếng Việt nằm ngoài chu() / at() / span() (có thể là chữ hiện trên hình, VD mảng nhãn) — tự xem
// Video CŨ (thư mục anim KHÔNG có chu.json): chỉ gom, không báo lỗi.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(path.resolve("package.json"));
const ts = require("typescript");
const BAT_BUOC = fs.existsSync("chu.json");
const THUOC_TINH = new Set(["label", "title", "text", "tieuDe", "moTa", "nhan", "ten", "caption", "tab", "name", "noiDung", "chu"]);
const NEO = new Set(["at", "atN", "span", "chu", "require", "Error", "delayRender", "staticFile"]);
const CO_DAU = /[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]/i;

const walk = (d) => !fs.existsSync(d) ? [] : fs.readdirSync(d, { withFileTypes: true })
  .flatMap((e) => e.isDirectory() ? walk(path.join(d, e.name)) : /\.tsx$/.test(e.name) ? [path.join(d, e.name)] : []);

const macDinh = {};
const loi = [], hoi = [];
let nGoi = 0;
for (const f of walk("src/scenes")) {
  const src = fs.readFileSync(f, "utf8");
  const sf = ts.createSourceFile(f, src, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
  const dong = (n) => sf.getLineAndCharacterOfPosition(n.getStart()).line + 1;
  const hang = {};
  sf.forEachChild((n) => {
    if (ts.isVariableStatement(n))
      for (const d of n.declarationList.declarations)
        if (ts.isIdentifier(d.name) && d.initializer && ts.isStringLiteral(d.initializer)) hang[d.name.text] = d.initializer.text;
  });
  const chuoi = (a) => a && (ts.isStringLiteral(a) || ts.isNoSubstitutionTemplateLiteral(a)) ? a.text
    : a && ts.isIdentifier(a) && hang[a.text] !== undefined ? hang[a.text] : null;
  const trongGoi = (n) => {
    for (let p = n.parent; p; p = p.parent)
      if (ts.isCallExpression(p) && ts.isIdentifier(p.expression) && NEO.has(p.expression.text)) return true;
    return false;
  };
  const tham = (n) => {
    if (ts.isCallExpression(n) && ts.isIdentifier(n.expression) && n.expression.text === "chu") {
      nGoi++;
      const [b, k, m] = n.arguments.map(chuoi);
      if (b === null || k === null || m === null || n.arguments.length !== 3) {
        loi.push(`!! CHU ${f}:${dong(n)} chu(…) phải có 3 chuỗi viết thẳng (beat hoặc hằng ID, khóa, mặc định)`);
      } else {
        macDinh[b] ??= {};
        if (macDinh[b][k] !== undefined && macDinh[b][k] !== m)
          loi.push(`!! CHU ${f}:${dong(n)} khóa ${b}.${k} dùng 2 lần với 2 chữ khác nhau — đặt khóa khác`);
        macDinh[b][k] = m;
      }
    } else if (ts.isJsxText(n)) {
      const t = n.text.replace(/\s+/g, " ").trim();
      if (/\p{L}{2,}/u.test(t)) loi.push(`!! CHU ${f}:${dong(n)} chữ viết thẳng "${t.slice(0, 50)}" — dùng {chu(ID, "<khoa>", "${t.slice(0, 30)}")}`);
    } else if (ts.isJsxAttribute(n) && n.initializer && ts.isStringLiteral(n.initializer) && THUOC_TINH.has(n.name.getText())) {
      const t = n.initializer.text;
      if (/\p{L}{2,}/u.test(t)) loi.push(`!! CHU ${f}:${dong(n)} ${n.name.getText()}="${t.slice(0, 40)}" viết thẳng — dùng ${n.name.getText()}={chu(ID, "<khoa>", "${t.slice(0, 30)}")}`);
    } else if ((ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) && CO_DAU.test(n.text)
      && !ts.isImportDeclaration(n.parent) && !(ts.isJsxAttribute(n.parent)) && !trongGoi(n)) {
      hoi.push(`?  CHU ${f}:${dong(n)} chuỗi "${n.text.slice(0, 40)}" ngoài chu() — nếu hiện trên hình thì đưa qua chu()`);
    }
    ts.forEachChild(n, tham);
  };
  tham(sf);
}
fs.writeFileSync("chu_mac_dinh.json", JSON.stringify(macDinh, null, 1));
const nKhoa = Object.values(macDinh).reduce((s, o) => s + Object.keys(o).length, 0);
if (BAT_BUOC) {
  const da = JSON.parse(fs.readFileSync("chu.json", "utf8") || "{}");
  for (const [b, o] of Object.entries(da))
    for (const k of Object.keys(o)) if (macDinh[b]?.[k] === undefined) hoi.push(`?  CHU chu.json có ${b}.${k} nhưng cảnh không còn dùng khóa này`);
}
for (const x of (BAT_BUOC ? loi : []).slice(0, 25)) console.log(x);
if (BAT_BUOC && loi.length > 25) console.log(`!! CHU còn ${loi.length - 25} dòng nữa`);
for (const x of hoi.slice(0, 10)) console.log(x);
console.log(`chữ trên hình: ${nGoi} lời gọi chu(), ${nKhoa} khóa → chu_mac_dinh.json`
  + (BAT_BUOC ? (loi.length ? ` · ${loi.length} lỗi CHU` : " · OK") : " · video cũ (không có chu.json) — không bắt buộc"));
process.exit(BAT_BUOC && loi.length ? 1 : 0);
