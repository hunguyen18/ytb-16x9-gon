r"""chup_bai — chụp ẢNH THẬT một bài báo / blog / tin tức + vị trí câu cần gạch chân, cho đoạn NEWS (remotion NewsCard).

    python chup_bai.py <url> "<câu trích ĐÚNG NGUYÊN VĂN trên trang>" <anim project> <beat id>
    → <project>/assets/news/<beat>.png  +  <beat>.json {url, date, img, w, h, rects}

- Câu phải có thật trên trang (khớp không phân biệt hoa thường / khoảng trắng). Không tìm thấy → DỪNG (mã 2): không bao giờ
  tự gõ lại hay sửa chữ của bài báo.
- Tự bấm từ chối cookie nếu thấy, ẩn thanh dính / quảng cáo nổi; chụp vùng quanh câu (600px trên, 900px dưới), độ nét ×2.
- `--gan "<lời nói>"` (17/11, dieu_phoi sau_edit): tự chọn câu trên trang gần lời nhất (con số + tên riêng trùng). Không
  chắc (điểm < 3) → mã 3 + file <beat>_ung_vien.json, agent minh họa tự chọn. Câu tự chọn vẫn PHẢI được agent minh họa /
  cổng 2 so với lời (chủ thể · sự kiện · con số).
- 25/11 — VÙNG `<< >>` (nhiều câu nói, 1 bài): nhiều câu gạch trong 1 chuỗi, ngăn bằng ` || ` (theo thứ tự câu nói):
    python chup_bai.py <url> "<câu gạch 1> || <câu gạch 2> || …" <project> <beat>
    → 1 ảnh phủ đủ mọi câu + `gach: [[dòng câu 1], [dòng câu 2], …]` (`rects` = câu 1, như cũ) + `quotes`.
  `--gan "<lời 1> || <lời 2> || …"`: chọn mỗi lời 1 câu trên trang (không trùng nhau); 1 lời không chắc → mã 3.
- Ngày đăng lấy từ thẻ meta / <time> của trang; không có → để trống (không bịa ngày).
"""
import json, re, sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

DPR, VW, VH = 2, 1440, 900
# Chrome headless dùng chung với repo Remotion (chủ kênh đã gán GPU NVIDIA) — Playwright không cần tải trình duyệt riêng
CHROME = Path("D:/Projects/Claude-Remotion-YouTube/tools/chrome/chrome-headless-shell-win64/chrome-headless-shell.exe")
REJECT = ["Reject all", "Reject All", "Decline", "Reject", "Only necessary", "Necessary only", "Từ chối", "Deny"]

JS_FIND = r"""(q) => {
  const norm = s => s.replace(/\s+/g, ' ').toLowerCase();
  const nodes = []; let text = '';
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (tw.nextNode()) { const n = tw.currentNode; if (!n.nodeValue.trim()) continue;
    const st = getComputedStyle(n.parentElement); if (st.display === 'none' || st.visibility === 'hidden') continue;
    nodes.push([n, text.length]); text += n.nodeValue + ' '; }
  // ánh xạ vị trí trong chuỗi đã chuẩn hóa về chuỗi gốc
  const map = []; let out = ''; let prevSpace = false;
  for (let i = 0; i < text.length; i++) { const c = text[i]; const sp = /\s/.test(c);
    if (sp && prevSpace) continue; out += sp ? ' ' : c.toLowerCase(); map.push(i); prevSpace = sp; }
  const k = out.indexOf(norm(q).trim()); if (k < 0) return null;
  const a = map[k], b = map[k + norm(q).trim().length - 1] + 1;
  const loc = pos => { let lo = nodes[0]; for (const nd of nodes) { if (nd[1] <= pos) lo = nd; else break; } return [lo[0], pos - lo[1]]; };
  const [na, oa] = loc(a), [nb, ob] = loc(b);
  const r = document.createRange(); r.setStart(na, Math.min(oa, na.nodeValue.length)); r.setEnd(nb, Math.min(ob, nb.nodeValue.length));
  const rs = [...r.getClientRects()].filter(x => x.width > 2 && x.height > 4);
  const lines = [];
  for (const x of rs) { const L = lines.find(l => Math.abs(l.top - x.top) < 6);
    if (L) { L.left = Math.min(L.left, x.left); L.right = Math.max(L.right, x.right); L.bottom = Math.max(L.bottom, x.bottom); }
    else lines.push({ left: x.left, right: x.right, top: x.top, bottom: x.bottom }); }
  return lines.map(l => [l.left + scrollX, l.top + scrollY, l.right - l.left, l.bottom - l.top]);
}"""

JS_DATE = r"""() => {
  const m = document.querySelector('meta[property="article:published_time"],meta[name="date"],meta[name="pubdate"],meta[itemprop="datePublished"]');
  if (m && m.content) return m.content;
  const t = document.querySelector('time[datetime]'); return t ? t.getAttribute('datetime') : '';
}"""

JS_TEXT = r"""() => { let text = ''; const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (tw.nextNode()) { const n = tw.currentNode; if (!n.nodeValue.trim()) continue;
    const st = getComputedStyle(n.parentElement); if (st.display === 'none' || st.visibility === 'hidden') continue;
    text += n.nodeValue + ' '; }
  return text.replace(/\s+/g, ' '); }"""


def _so(s):
    """con số dạng chuỗi chữ số, bỏ dấu ngăn cách (3.984 ↔ 3,984; 36,82 % ↔ 36.82%)."""
    return {re.sub(r"[.,]", "", m) for m in re.findall(r"\d+(?:[.,]\d+)*", s)}


def _tu(s):
    return {w for w in re.findall(r"[A-Za-z][A-Za-z0-9-]{3,}", s.lower())}


def chon_cau(text, loi, bo=()):
    """17/11 (--gan): chọn câu trên trang GẦN lời nói nhất — con số trùng (nặng) + chữ Latin trùng (tên riêng). Trả
    (câu, điểm, 3 câu ứng viên). Điểm thấp → để agent minh họa tự chọn câu (không bao giờ tự gõ lại chữ của bài).
    `bo` = câu đã chọn cho lời khác trong cùng vùng << >> (không gạch 1 câu 2 lần)."""
    cau = [c.strip() for c in re.split(r"(?<=[.!?])\s+", text) if 25 <= len(c.strip()) <= 400 and c.strip() not in bo]
    so, tu = _so(loi), _tu(loi)
    xs = sorted(((3 * len(so & _so(c)) + len(tu & _tu(c)), c) for c in cau), key=lambda x: -x[0])
    return (xs[0][1] if xs else None), (xs[0][0] if xs else 0), [c for _, c in xs[:3]]


JS_CLEAN = r"""() => { for (const el of document.querySelectorAll('body *')) { const p = getComputedStyle(el).position;
  if ((p === 'fixed' || p === 'sticky') && el.offsetHeight < innerHeight * 0.9) el.style.setProperty('display', 'none', 'important'); } }"""


def main():
    gan = "--gan" in sys.argv                     # 17/11: chup_bai.py <url> --gan "<lời nói>" <project> <beat id>
    av = [x for x in sys.argv if x != "--gan"]
    if len(av) != 5:
        sys.exit(__doc__)
    url, quote, proj, bid = av[1], av[2], Path(av[3]), av[4]
    out = proj / "assets" / "news"; out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=str(CHROME)) if CHROME.exists() else p.chromium.launch()
        pg = br.new_page(viewport={"width": VW, "height": VH}, device_scale_factor=DPR, locale="en-US")
        pg.goto(url, wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_timeout(2500)
        for t in REJECT:
            try:
                pg.get_by_role("button", name=t, exact=True).first.click(timeout=800); pg.wait_for_timeout(600); break
            except Exception:
                pass
        pg.evaluate(JS_CLEAN)
        diem, ung = None, []
        quotes = [q.strip() for q in quote.split("||") if q.strip()]
        if gan:
            text, chon, diem, ung = pg.evaluate(JS_TEXT), [], [], []
            for loi in quotes:
                q, d, u = chon_cau(text, loi, bo=chon)
                chon.append(q); diem.append(d); ung.append({"loi": loi, "ung_vien": u})
            if not all(chon) or min(diem) < 3:
                br.close()
                (out / f"{bid}_ung_vien.json").write_text(json.dumps({"url": url, "loi": " || ".join(quotes), "ung_vien": ung[0]["ung_vien"],
                                                                     "tung_cau": ung}, ensure_ascii=False, indent=1), encoding="utf-8")
                print(f"? KHÔNG chắc câu nào khớp lời (điểm {diem}) → agent minh họa tự chọn câu nguyên văn rồi chạy lại "
                      f"không --gan · ứng viên: {out / (bid + '_ung_vien.json')}"); sys.exit(3)
            quotes = chon
            diem = diem[0] if len(diem) == 1 else diem
            ung = ung[0]["ung_vien"] if len(ung) == 1 else ung
        gach = []
        for q in quotes:
            r = pg.evaluate(JS_FIND, q)
            if not r:
                br.close(); print(f"!! KHÔNG thấy câu trên trang → không dùng nguồn này: {q!r}"); sys.exit(2)
            gach.append(r)
        rects = gach[0]
        allr = [x for g in gach for x in g]
        top = max(0, min(x[1] for x in allr) - 600)
        full_h = pg.evaluate("document.documentElement.scrollHeight")
        bottom = min(full_h, max(x[1] + x[3] for x in allr) + 900)
        clip = {"x": 0, "y": top, "width": VW, "height": bottom - top}
        img = out / f"{bid}.png"
        pg.screenshot(path=str(img), clip=clip, full_page=True)
        raw_date = pg.evaluate(JS_DATE) or ""
        br.close()
    date = ""
    if raw_date:
        try:
            date = datetime.fromisoformat(raw_date.replace("Z", "+00:00")[:25]).strftime("%b %d, %Y").replace(" 0", " ")
        except ValueError:
            m = re.match(r"\d{4}-\d{2}-\d{2}", raw_date)
            date = datetime.strptime(m.group(0), "%Y-%m-%d").strftime("%b %d, %Y").replace(" 0", " ") if m else ""
    u = urlparse(url)
    show = (u.netloc.removeprefix("www.") + u.path.rstrip("/"))
    show = show if len(show) <= 46 else show[:45] + "…"
    px = lambda rs: [[round(x * DPR), round((y - top) * DPR), round(w * DPR), round(h * DPR)] for x, y, w, h in rs]
    data = {"url": show, "date": date, "img": f"news/{bid}.png", "w": VW * DPR, "h": int((bottom - top) * DPR),
            "rects": px(rects), "source": url, "quote": " || ".join(quotes),
            **({"gach": [px(g) for g in gach], "quotes": quotes} if len(gach) > 1 else {}),
            **({"chon_tu_dong": True, "diem": diem, "ung_vien": ung} if gan else {})}
    (out / f"{bid}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK {img} · {len(gach)} câu gạch ({sum(map(len, gach))} dòng) · ngày '{date or '(trang không ghi)'}' · {show}")


if __name__ == "__main__":
    main()
