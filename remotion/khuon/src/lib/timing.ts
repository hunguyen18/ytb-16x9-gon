// Toán thuần (không import remotion) — dùng chung cho scene và verify.ts.
import beats from "../data/beats.json";
import words from "../data/words.json";

export type Beat = {
  id: string; start: number; end: number; f0: number; f1: number; label: string; text: string;
  slot?: boolean; idea?: string; anchors?: string[];
  trans_in?: TransKind; trans_out?: TransKind; trans_focus?: [number, number];
  kind?: "news";        // đoạn chèn bài báo / tin tức (NewsCard) — vẫn là label ANIM để có ô mặt + chuyển cảnh
  /** NEWS: frame (tính từ đầu đoạn) mà nội dung trên màn hình ĐỔI THẬT (bài khác, cuộn / phóng sang đoạn khác).
   *  Không ghi = cả đoạn 1 khung. Mỗi khung phải đứng 4–6 s (chủ kênh chốt 15/11; gạch chân KHÔNG tính khung mới). */
  khung?: number[];
  /** 25/11 — NEWS từ vùng << >> của kịch bản (_cut/doan_kich_ban.json `vung`): 1 bài giữ SUỐT vùng (không giới hạn 6 s /
   *  khung), anchors[0] = trang hiện, anchors[1 + i] = lúc gạch câu i (mỗi câu nói 1 câu gạch — news/<id>.json `gach`). */
  vung?: boolean;
  /** 17/11 — kịch bản có ký hiệu: kiểu dựng của đoạn ANIM. "2D" (mặc định, // \\), "SCREEN" (mô phỏng màn hình Claude,
   *  [[ ]] — kho giao diện src/kho_giao_dien), "3D" ((( ))). Phải khớp _cut/doan_kich_ban.json (kich_ban.py soat). */
  kieu?: "2D" | "SCREEN" | "3D";
  /** 02/12 — PHONG CÁCH riêng của đoạn (tên trong bộ phong cách của video — anim/phong_cach_bo.json); bỏ trống = phong cách
   *  đầu bộ. `nen_mau` = vai màu làm NỀN TOÀN KHUNG của đoạn (VD "nhan", "nhan_2", "giay" — phong cách mau-khoi-nhip). */
  phong_cach?: string;
  nen_mau?: string;
  /** nền đổi giữa đoạn — xem src/lib/phong_cach.ts */
  nen_doi?: { f: number; nen: string; kieu?: "lu" | "quet" | "cat"; x?: number; y?: number; dai?: number }[];
};
/** Kiểu chuyển cảnh FACE ↔ ANIM (components/Transition.tsx). */
export type TransKind = "slot" | "blur" | "zoom" | "sweep" | "grid";
export const TRANS_KINDS: TransKind[] = ["slot", "blur", "zoom", "sweep", "grid"];
type Word = { w: string; s: number; e: number };

export const FPS = 30;
/** frame chuyển cảnh mặt toàn khung ↔ ô mặt (khớp TRANS trong tools/assemble/assemble.py) */
export const TRANS = 24;   // 30/11 chủ kênh chốt kiểu B: 0,8 s (trước 15 = 0,5 s)
/** Hình bắt đầu hiện SỚM hơn chữ một chút (4 frame ≈ 0,13s) → lúc nghe chữ thì hình đã đang hiện, không bị trễ sau tiếng. */
export const LEAD = 4;
export const BEATS = beats as Beat[];
const WORDS = (words as { words: Word[] }).words;

const norm = (s: string) => s.toLowerCase().normalize("NFC").replace(/[^\p{L}\p{N}]+/gu, "");

export const beat = (id: string): Beat => {
  const b = BEATS.find((x) => x.id === id);
  if (!b) throw new Error(`không có beat ${id}`);
  return b;
};

/** Độ dài đoạn = f1 − f0 (frame nguyên trong beats.json — nguồn duy nhất, assemble dùng cùng số). */
export const durationFrames = (id: string) => beat(id).f1 - beat(id).f0;

/** Đoạn trước / sau là mặt toàn khung → cần chuyển cảnh mặt ở đầu / cuối đoạn này. */
export const faceIn = (id: string) => { const i = BEATS.findIndex((b) => b.id === id); return i > 0 && BEATS[i - 1].label !== "ANIM"; };
export const faceOut = (id: string) => { const i = BEATS.findIndex((b) => b.id === id); return i < BEATS.length - 1 && BEATS[i + 1].label !== "ANIM"; };
/** Đoạn sau cũng là ANIM → mặt giữ trong ô, chỉ nội dung đổi. */
export const nextAnim = (id: string) => { const i = BEATS.findIndex((b) => b.id === id); return i < BEATS.length - 1 && BEATS[i + 1].label === "ANIM"; };

/**
 * Kiểu chuyển cảnh ở mối FACE ↔ ANIM: beats.json `trans_in` / `trans_out` (beat sheet chọn theo nghĩa), không ghi → xoay vòng
 * theo thứ tự mối nối trong video để các kiểu đan xen, không trùng 2 mối liền nhau; "grid" chỉ 1 lần mỗi 6 mối.
 */
const ROTATION: TransKind[] = ["slot", "blur", "sweep", "zoom", "blur", "grid"];
const joints = () => {
  const out: { id: string; side: "in" | "out" }[] = [];
  BEATS.forEach((b) => { if (b.label === "ANIM") { if (faceIn(b.id)) out.push({ id: b.id, side: "in" }); if (faceOut(b.id)) out.push({ id: b.id, side: "out" }); } });
  return out;
};
const rot = (id: string, side: "in" | "out") => ROTATION[Math.max(0, joints().findIndex((j) => j.id === id && j.side === side)) % ROTATION.length];
// 30/11 (chủ kênh chốt kiểu B): MỌI mối FACE ↔ ANIM dùng "slot" — mặt thu vào ô + minh họa phóng to từ ô, cùng nhịp.
// trans_in / trans_out trong beats.json bị bỏ qua; ROTATION / rot giữ lại chỉ để tra cứu.
void rot;
export const transIn = (_id: string): TransKind => "slot";
export const transOut = (_id: string): TransKind => "slot";

/** Frame (tính từ đầu đoạn) để hình bắt đầu hiện cho cụm `phrase` (lần thứ `nth`): LEAD frame trước lúc nói. Không thấy → ném lỗi. */
export const at = (id: string, phrase: string, nth = 1): number => {
  const b = beat(id);
  const ws = WORDS.filter((w) => w.s * FPS >= b.f0 - 2 && w.s * FPS < b.f1);
  const target = phrase.split(/\s+/).map(norm).filter(Boolean);
  let hit = 0;
  for (let i = 0; i + target.length <= ws.length; i++) {
    if (target.every((t, k) => norm(ws[i + k].w) === t)) {
      hit++;
      if (hit === nth) return Math.max(0, Math.round(ws[i].s * FPS - b.f0) - LEAD);
    }
  }
  throw new Error(`đoạn ${id}: không tìm thấy cụm "${phrase}" (lần ${nth})`);
};

export type SpanWord = { w: string; s: number; e: number };
/** Các chữ từ đầu cụm `from` (lần `nth`) tới hết cụm `to` (lần đầu sau đó) — mốc frame tính từ đầu đoạn, đã trừ LEAD (để gõ chữ theo lời). */
export const span = (id: string, from: string, to: string, nth = 1): SpanWord[] => {
  const b = beat(id);
  const ws = WORDS.filter((w) => w.s * FPS >= b.f0 - 2 && w.s * FPS < b.f1);
  const find = (phrase: string, n: number, startAt: number) => {
    const t = phrase.split(/\s+/).map(norm).filter(Boolean);
    let hit = 0;
    for (let i = startAt; i + t.length <= ws.length; i++) {
      if (t.every((x, k) => norm(ws[i + k].w) === x)) { hit++; if (hit === n) return [i, i + t.length - 1]; }
    }
    throw new Error(`đoạn ${id}: không tìm thấy cụm "${phrase}"`);
  };
  const [i0] = find(from, nth, 0);
  const [, i1] = find(to, 1, i0);
  return ws.slice(i0, i1 + 1).map((w) => ({ w: w.w, s: w.s * FPS - b.f0 - LEAD, e: w.e * FPS - b.f0 - LEAD }));
};
export const normWord = norm;
