r"""chup_kenh — chụp ẢNH THẬT phần đầu trang KÊNH YOUTUBE (ảnh đại diện, tên, @handle, số người đăng ký, số video, mô tả, nút
đăng ký) — giao diện TỐI, tiếng Việt, như ảnh mẫu chủ kênh gửi 15/11. Dùng khi lời nói nhắc tới một người ở bậc 2 chỉ có
kênh YouTube (hoặc nhắc tới chính kênh của họ).

    python chup_kenh.py <@handle hoặc url kênh> <anim project> <beat id> [--gach "chữ cần gạch chân"]
    → <project>/assets/news/<beat>.png + <beat>.json (cùng định dạng chup_bai → NewsScene chiếu trong khung trình duyệt)

--gach mặc định = tên kênh. Gạch số người đăng ký thì truyền đúng chữ hiện trên trang (VD "627 N người đăng ký").
Không thấy chữ trên trang → DỪNG (mã 2), không bịa.
"""
import json, sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chup_bai import CHROME, DPR, JS_FIND  # dùng chung cách tìm câu + Chrome NVIDIA

VW, VH = 1440, 900
HEAD_SEL = "yt-page-header-renderer, #page-header, ytd-c4-tabbed-header-renderer"
# tìm chữ CHỈ trong phần đầu kênh (tên kênh còn xuất hiện ở tiêu đề tab, menu… → bắt nhầm chỗ)
JS_FIND_HEAD = JS_FIND.replace("document.body", f"(document.querySelector('{HEAD_SEL}') || document.body)")
# khối thông tin kênh (ảnh đại diện → nút Đăng ký), KHÔNG lấy ảnh bìa và hàng tab — thử từ khối nhỏ nhất
JS_HEAD = r"""() => { const h = ['yt-page-header-view-model', 'yt-page-header-renderer', '#page-header',
    'ytd-c4-tabbed-header-renderer'].map(s => document.querySelector(s)).find(e => e && e.getBoundingClientRect().height > 60);
  if (!h) return null;
  // vùng bao SÁT các thành phần thật (ảnh đại diện, tên, dòng @handle·đăng ký·video, mô tả, liên kết, nút) — bỏ ảnh bìa, hàng
  // tab và khoảng trống bên phải → giống ảnh mẫu, phóng vừa khung được to nhất
  const SKIP = 'yt-image-banner-view-model, yt-page-header-banner, #tabsContainer, yt-tab-group-shape, tp-yt-app-toolbar';
  let L = 1e9, T = 1e9, R = -1e9, B = -1e9;
  for (const e of h.querySelectorAll('img, h1, span, a, button, yt-avatar-shape')) {
    if (e.closest(SKIP)) continue;
    const r = e.getBoundingClientRect(); const st = getComputedStyle(e);
    if (r.width < 2 || r.height < 2 || st.visibility === 'hidden' || st.display === 'none') continue;
    if (e.tagName === 'SPAN' && !e.innerText.trim()) continue;
    L = Math.min(L, r.left); T = Math.min(T, r.top); R = Math.max(R, r.right); B = Math.max(B, r.bottom);
  }
  if (R < L) { const r = h.getBoundingClientRect(); L = r.left; T = r.top; R = r.right; B = r.bottom; }
  return [L + scrollX, T + scrollY, R - L, B - T, h.innerText || '']; }"""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) < 3:
        sys.exit(__doc__)
    who, proj, bid = args[0], Path(args[1]), args[2]
    url = who if who.startswith("http") else f"https://www.youtube.com/{who if who.startswith('@') else '@' + who}"
    out = proj / "assets" / "news"; out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=str(CHROME)) if CHROME.exists() else p.chromium.launch()
        ctx = br.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=DPR, locale="vi-VN",
                             color_scheme="dark", extra_http_headers={"Accept-Language": "vi-VN,vi;q=0.9"})
        # giao diện TỐI + tiếng Việt như ảnh mẫu: YouTube đọc cookie PREF (f6=400 = dark), không theo color_scheme
        ctx.add_cookies([{"name": "PREF", "value": "f6=400&hl=vi", "domain": ".youtube.com", "path": "/"}])
        pg = ctx.new_page()
        pg.goto(url, wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_timeout(3500)
        # KHÔNG gọi JS_CLEAN: phần đầu kênh của YouTube là phần tử dính → bị ẩn mất
        head = pg.evaluate(JS_HEAD)
        if not head:
            br.close(); print("!! không thấy phần đầu trang kênh (sai handle?)"); sys.exit(2)
        x, y, w, h, text = head
        # tên kênh = dòng đầu của phần đầu kênh (đứng trước @handle)
        name = next((t.strip() for t in text.splitlines() if t.strip()), "").split("@")[0].strip()
        gach = sys.argv[sys.argv.index("--gach") + 1] if "--gach" in sys.argv else name
        rects = pg.evaluate(JS_FIND_HEAD, gach) or []
        rects = [r for r in rects if y - 5 <= r[1] <= y + h]
        if not rects:
            br.close(); print(f"!! không thấy chữ '{gach}' trong phần đầu kênh"); sys.exit(2)
        pad = 8   # lề cắt nhỏ: không dính ảnh bìa / hàng tab (khung trong video tự có lề)
        clip = {"x": max(0, x - pad), "y": max(0, y - pad), "width": min(VW, w + 2 * pad), "height": h + 2 * pad}
        img = out / f"{bid}.png"
        pg.screenshot(path=str(img), clip=clip, full_page=True)
        br.close()
    data = {"url": url.replace("https://www.", ""), "date": "", "img": f"news/{bid}.png",
            "w": round(clip["width"] * DPR), "h": round(clip["height"] * DPR),
            "rects": [[round((rx - clip["x"]) * DPR), round((ry - clip["y"]) * DPR), round(rw * DPR), round(rh * DPR)]
                      for rx, ry, rw, rh in rects], "source": url, "quote": gach, "loai": "kenh"}
    (out / f"{bid}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK {img} · kênh '{name}' · gạch '{gach}'")


if __name__ == "__main__":
    main()
