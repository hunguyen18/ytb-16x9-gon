#!/usr/bin/env python3
r"""phong_cach — THƯ VIỆN PHONG CÁCH minh họa (02/12, học từ "style first" của Motion Studio). Mỗi phong cách =
remotion/phong_cach/<tên>/ gồm phong_cach.json (màu theo vai trò, font, khi nào dùng) + README.md (chuyển động, nên / không nên).
Ảnh tham khảo để ở E:\YTB\_he_thong\phong_cach\<tên>\ (không để ảnh trong skill ở ổ C:).

  python phong_cach.py ds                              # danh sách phong cách
  python phong_cach.py bang                            # trang so sánh (ô màu + mô tả + ảnh mẫu) → _he_thong\phong_cach\bang.html
  python phong_cach.py trich <video> --ten <tên> [--so 12]   # ảnh tĩnh đều từ video tham khảo + 1 tấm ghép → đọc để viết phong cách
  python phong_cach.py tao <tên> --tu claude-toi       # chép phong cách gần nhất làm khung → sửa phong_cach.json + README.md
  python phong_cach.py kiem <tên>                      # kiểm JSON: đủ 8 màu vai trò, mã màu hợp lệ, font có trong assets/fonts

Dùng cho 1 video: dieu_phoi.py bat_dau … --phong-cach <tên> (mặc định claude-toi) → anim.py prep chép vào anim/phong_cach.json
(tokens.ts C đọc) + anim/phong_cach.md (agent minh họa đọc).
LẤY PHONG CÁCH TỪ VIDEO THAM KHẢO (phiên BẢO TRÌ, không phải phiên dựng): trich → xem tấm ghép + vài ảnh to → ghi như designer:
bảng màu (mã hex theo vai trò: nền, nền nổi, chữ, chữ phụ, nhấn), kiểu chữ (serif/sans, đậm, cỡ so với khung), bề mặt (phẳng /
bóng / viền), bố cục (giữa / lệch, khoảng trống), CHUYỂN ĐỘNG (vào bằng gì, nhanh chậm, chuyển cảnh) → tao → sửa → kiem → bang.
Chỉ lấy PHONG CÁCH (màu, nhịp, bố cục) — không chép logo, nhân vật, bố cục y nguyên của người khác.
"""
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SK = Path(__file__).resolve().parent.parent
LIB = SK / "remotion" / "phong_cach"
ANH = Path(r"E:\YTB\_he_thong\phong_cach")
VAI = ("nen", "nen_noi", "vien", "vien_sang", "chu", "chu_phu", "chu_mo", "nhan")
MAU_HOP_LE = re.compile(r"^(#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3}|rgba?\([\d\s.,]+\))$")


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def ds():
    out = []
    for d in sorted(LIB.iterdir()):
        f = d / "phong_cach.json"
        if f.exists():
            out.append((d.name, json.loads(f.read_text(encoding="utf-8"))))
    return out


def kiem(ten):
    f = LIB / ten / "phong_cach.json"
    if not f.exists():
        print(f"!! không có {f}"); return 1
    j = json.loads(f.read_text(encoding="utf-8"))
    loi = [f"thiếu màu vai trò `{k}`" for k in VAI if k not in j.get("mau", {})]
    loi += [f"màu `{k}` = {v} không hợp lệ (#rrggbb hoặc rgba(...))" for k, v in j.get("mau", {}).items() if not MAU_HOP_LE.match(str(v))]
    fonts = " ".join(p.name for p in (SK / "remotion" / "khuon" / "assets" / "fonts").glob("*.ttf"))
    for vai, ten_f in (j.get("font") or {}).items():
        if ten_f.replace(" ", "") not in fonts.replace(" ", ""):
            loi.append(f"font `{ten_f}` ({vai}) chưa có TTF trong remotion/khuon/assets/fonts — thêm TTF (OFL, đủ dấu tiếng Việt) + "
                       "FACES trong tokens.ts, hoặc chọn Be Vietnam Pro / Playfair Display")
    if not (LIB / ten / "README.md").exists():
        loi.append("thiếu README.md (chuyển động, nên / không nên)")
    for x in loi:
        print("!! " + x)
    print(f"{ten}: {'OK' if not loi else str(len(loi)) + ' lỗi'}")
    return 1 if loi else 0


def trich(video, ten, so=12):
    out = ANH / "_tham_khao" / ten
    out.mkdir(parents=True, exist_ok=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                             capture_output=True, text=True).stdout.strip() or 0)
    if d <= 0:
        sys.exit(f"!! không đọc được độ dài {video}")
    for i in range(so):
        t = d * (i + 0.5) / so
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf", "scale=1280:-2",
                        str(out / f"anh_{i + 1:02d}.jpg")], capture_output=True)
    cot = 4
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "anh_%02d.jpg"), "-vf",
                    f"scale=480:-2,tile={cot}x{(so + cot - 1) // cot}:padding=6:color=white", "-frames:v", "1",
                    str(out / "tam_ghep.jpg")], capture_output=True)
    print(f"{so} ảnh + tấm ghép → {out}\n  xem {out / 'tam_ghep.jpg'} trước, rồi 2–3 ảnh to → viết phong cách (docstring: \"LẤY PHONG "
          f"CÁCH TỪ VIDEO THAM KHẢO\") → python phong_cach.py tao {ten} --tu <phong cách gần nhất>")


def tao(ten, tu):
    if not (LIB / tu).is_dir():
        sys.exit(f"!! không có phong cách {tu}")
    if (LIB / ten).exists():
        sys.exit(f"!! đã có {LIB / ten}")
    shutil.copytree(LIB / tu, LIB / ten)
    f = LIB / ten / "phong_cach.json"
    j = json.loads(f.read_text(encoding="utf-8"))
    j.update(ten=ten, nguon=f"khung từ {tu} — SỬA mọi màu / mô tả theo tham khảo")
    f.write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding="utf-8")
    (ANH / ten).mkdir(parents=True, exist_ok=True)
    print(f"đã tạo {LIB / ten} — sửa phong_cach.json + README.md; ảnh tham khảo chọn lọc chép vào {ANH / ten} → kiem {ten} → bang")


def bang():
    E = html.escape
    the = []
    for ten, j in ds():
        m = j.get("mau", {})
        o = "".join(f'<i title="{E(k)} {E(v)}" style="background:{E(v)}"></i>' for k, v in m.items())
        anh = sorted((ANH / ten).glob("*.jp*g")) + sorted((ANH / ten).glob("*.png")) if (ANH / ten).is_dir() else []
        a = "".join(f'<img src="{p.as_uri()}">' for p in anh[:3])
        mau_thu = (f'<div class="thu" style="background:{E(m.get("nen", "#111"))};color:{E(m.get("chu", "#eee"))}">'
                   f'<b>Tiêu đề mẫu</b> <span style="color:{E(m.get("chu_phu", "#999"))}">chữ phụ</span> '
                   f'<u style="text-decoration-color:{E(m.get("nhan", "#f80"))};text-decoration-thickness:4px">điểm nhấn</u></div>')
        the.append(f'<article><h2>{E(ten)}</h2>{mau_thu}<div class="o">{o}</div><p>{E(j.get("mo_ta", ""))}</p>'
                   f'<p class="k"><b>Khi nào:</b> {E(j.get("khi_nao", ""))}</p><div class="a">{a}</div>'
                   f'<code>bat_dau … --phong-cach {E(ten)}</code></article>')
    ANH.mkdir(parents=True, exist_ok=True)
    f = ANH / "bang.html"
    f.write_text(f"""<!doctype html><html lang="vi"><meta charset="utf-8"><title>Phong cách minh họa</title><style>
body{{margin:0;background:#f3f1ec;color:#17181c;font:15px/1.5 system-ui,"Segoe UI",sans-serif;padding:28px 36px}}
h1{{margin:0 0 16px}} main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:18px}}
article{{background:#fff;border:1px solid #e3e0d8;border-radius:14px;padding:16px}} h2{{margin:0 0 8px;font-size:18px}}
.thu{{border-radius:10px;padding:26px 20px;font-size:22px}} .o{{display:flex;gap:4px;margin:10px 0}}
.o i{{width:28px;height:28px;border-radius:6px;border:1px solid #0002;display:inline-block}} .k{{color:#555}}
.a{{display:flex;gap:4px}} .a img{{width:33%;border-radius:6px}} code{{font-size:12px;color:#666}}
</style><h1>Phong cách minh họa ({len(the)})</h1><main>{''.join(the)}</main></html>""", encoding="utf-8")
    print(f"trang phong cách → {f}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    if c == "ds":
        for ten, j in ds():
            print(f"{ten:<18} {j.get('mo_ta', '')}")
    elif c == "bang":
        bang()
    elif c == "trich" and len(sys.argv) > 2 and arg("--ten"):
        trich(sys.argv[2], arg("--ten"), int(arg("--so", 12)))
    elif c == "tao" and len(sys.argv) > 2:
        tao(sys.argv[2], arg("--tu", "claude-toi"))
    elif c == "kiem" and len(sys.argv) > 2:
        sys.exit(kiem(sys.argv[2]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
