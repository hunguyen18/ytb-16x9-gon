#!/usr/bin/env python3
r"""khung_mau — lấy KHUNG MẪU từ ảnh chụp + VIDEO QUAY MÀN HÌNH của chủ kênh cho cảnh SCREEN ([[ ]] trong kịch bản; 17/11).

  python khung_mau.py "<thư mục video gốc>\anh_man_hinh" "<W>" [--toi-da 40]

Thư mục `anh_man_hinh\` trộn ảnh (.png/.jpg) và video quay màn hình (.mp4/.mov/.mkv/.webm), đánh số theo thứ tự thao tác
(`01_chat.png`, `02_menu_cong.png`, `03_upload_skill.mp4`…). Video quay: không cần tiếng, thao tác chậm, dừng ~1 s ở mỗi
trạng thái, có con trỏ.

Với mỗi VIDEO: giải mã 5 khung/giây (ảnh xám nhỏ) → tìm các QUÃNG ĐỨNG YÊN ≥ 0,6 s (màn hình không đổi, con trỏ nhích ít)
→ mỗi quãng = 1 TRẠNG THÁI màn hình; bỏ trạng thái trùng trạng thái trước → lưu khung GỐC (đủ độ phân giải) ở giữa quãng.
Ghi thêm mốc các lần màn hình ĐỔI (thường là lúc bấm) để biết thứ tự thao tác.
Đầu ra <W>/khung_mau/:
  <tên video>_k01_12.4s.png …   khung trạng thái (đọc chi tiết khi dựng)
  luoi_<tên video>.jpg          lưới mọi trạng thái (số thứ tự + giây) — XEM CÁI NÀY TRƯỚC, chỉ mở PNG khi cần chi tiết
  khung_mau.json                [{nguon, loai: anh|video, t, png, doi_truoc: [mốc màn hình đổi]}]
Ảnh chụp được chép nguyên vào danh sách (không đổi). Video KHÔNG đưa vào thành phẩm: chỉ là MẪU để dựng lại bằng code
(nét 4K, dữ liệu mô phỏng — video quay có dữ liệu thật của chủ kênh).
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

VID = {".mp4", ".mov", ".mkv", ".webm", ".avi"}
IMG = {".png", ".jpg", ".jpeg", ".webp"}
FPS, GW, GH = 5, 192, 108


def gray_seq(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-an", "-vf", f"fps={FPS},scale={GW}:{GH},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, GH, GW).astype(np.float32)


def trang_thai(a, dung=0.8, khac=1.6, min_s=0.6):
    """→ [(t giữa quãng đứng yên, [mốc màn hình đổi trước nó])]."""
    if len(a) < 2:
        return [(0.0, [])]
    d = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))          # thay đổi giữa 2 khung liên tiếp
    yen = np.concatenate([[True], d < dung])
    out, k, kept, doi = [], 0, None, []
    while k < len(a):
        if not yen[k]:
            doi.append(round(k / FPS, 2)); k += 1; continue
        j = k
        while j < len(a) and yen[j]:
            j += 1
        if (j - k) / FPS >= min_s or (k == 0 and j == len(a)):
            m = (k + j - 1) // 2
            if kept is None or np.abs(a[m] - a[kept]).mean() > khac:
                out.append((m / FPS, doi)); kept, doi = m, []
        k = j
    return out or [(0.0, [])]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    src, W = Path(sys.argv[1]), Path(sys.argv[2])
    if (W / "_work").is_dir() and not (W / "cut.json").exists():
        W = W / "_work"
    toi_da = int(sys.argv[sys.argv.index("--toi-da") + 1]) if "--toi-da" in sys.argv else 40
    out = W / "khung_mau"
    out.mkdir(parents=True, exist_ok=True)
    from PIL import Image, ImageDraw
    rows = []
    for f in sorted(src.iterdir()):
        ext = f.suffix.lower()
        if ext in IMG:
            if ext == ".webp":                    # 19/11 (lần E): công cụ xem ảnh không mở .webp → đổi sang .png khi chép
                dst = out / (f.stem + ".png")
                Image.open(f).convert("RGB").save(dst)
            else:
                dst = out / f.name
                shutil.copy2(f, dst)
            rows.append({"nguon": f.name, "loai": "anh", "t": None, "png": dst.name, "doi_truoc": []})
        elif ext in VID:
            tt = trang_thai(gray_seq(f))
            if len(tt) > toi_da:
                idx = np.linspace(0, len(tt) - 1, toi_da).round().astype(int)
                tt = [tt[i] for i in idx]
            pngs = []
            for i, (t, doi) in enumerate(tt, 1):
                p = out / f"{f.stem}_k{i:02d}_{t:.1f}s.png"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(f), "-frames:v", "1", str(p)],
                               capture_output=True)
                if p.exists():
                    pngs.append((p, t))
                    rows.append({"nguon": f.name, "loai": "video", "t": round(t, 2), "png": p.name, "doi_truoc": doi})
            if pngs:   # lưới 4 cột, đánh số + giây
                cw = 480
                ims = [Image.open(p).convert("RGB") for p, _ in pngs]
                ims = [im.resize((cw, int(cw * im.height / im.width))) for im in ims]
                ch = max(im.height for im in ims)
                cols = 4
                sheet = Image.new("RGB", (cols * (cw + 6), ((len(ims) + cols - 1) // cols) * (ch + 6)), "white")
                dr = ImageDraw.Draw(sheet)
                for i, (im, (_, t)) in enumerate(zip(ims, pngs)):
                    x, y = (i % cols) * (cw + 6), (i // cols) * (ch + 6)
                    sheet.paste(im, (x, y))
                    dr.rectangle((x, y, x + 120, y + 26), fill="black")
                    dr.text((x + 6, y + 6), f"{i + 1:02d}  {t:.1f}s", fill="yellow")
                sheet.save(out / f"luoi_{f.stem}.jpg", quality=85)
            print(f"{f.name}: {len(pngs)} trạng thái màn hình → {out / ('luoi_' + f.stem + '.jpg')}")
    (out / "khung_mau.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    na = sum(r["loai"] == "anh" for r in rows)
    print(f"khung_mau: {na} ảnh chụp + {len(rows) - na} khung từ video → {out / 'khung_mau.json'}  (xem lưới trước, "
          "mở PNG khi cần chi tiết; video chỉ là MẪU, không đưa vào thành phẩm)")


if __name__ == "__main__":
    main()
