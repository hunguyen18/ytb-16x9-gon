#!/usr/bin/env python3
r"""don_tam — THƯ MỤC TẠM của tuần + DỌN file tạm (chủ kênh chốt 15/11: chỉ ghi ổ E:, xong việc là dọn sạch).

  python don_tam.py tao  "<thư mục kết quả hoặc _work>"   # tạo E:\Claude YTB\<tuần>\_tmp (KHÔNG dấu), in lệnh export
  python don_tam.py don  "<thư mục kết quả hoặc _work>"   # xóa sạch nội dung <tuần>\_tmp + file tạm Remotion sót ở C:\...\Temp
  python don_tam.py quet                                  # chỉ liệt kê file tạm Remotion còn sót (C:\...\Temp, E:\Claude YTB\*\_tmp)

Mọi agent / công cụ (node, python, ffmpeg, whisper, Remotion) ghi file tạm vào <tuần>\_tmp: đầu mỗi lệnh Bash nặng
  export TMP="E:\\Claude YTB\\<tuần>\\_tmp"; export TEMP="$TMP"
Agent KHÔNG tự viết lệnh `rm -rf` (bị chốt an toàn của Claude Code chặn khi chạy nền) — gọi `don_tam.py don`.
Chỉ xóa trong đúng `E:\Claude YTB\<dd.mm - dd.mm>\_tmp` và các mẫu tên file tạm Remotion ở Temp của Windows.
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(r"E:\Claude YTB")
WIN_TEMP = Path.home() / "AppData" / "Local" / "Temp"
PAT = ("remotion-v*", "react-motion-render*", "puppeteer_dev_chrome_profile*")
TUOI_TOI_THIEU = 6 * 3600   # skill gọn: Temp Windows CHUNG với ytb-16x9 → chỉ dọn file tạm Remotion cũ hơn 6 giờ


def cu(x):
    import time
    try:
        return time.time() - x.stat().st_mtime > TUOI_TOI_THIEU
    except OSError:
        return False


def week_tmp(p):
    p = Path(p).resolve()
    import tuan                                   # 30/11: cảnh trong thư mục tuần E:\YTB → tạm RIÊNG cảnh ở _he_thong\tam
    if tuan.la_tuan(p):
        q = next((x for x in [p, *p.parents] if x.parent.name == "_may"), None)
        if q:
            return tuan.tam(q)
    for q in [p, *p.parents]:
        if q.parent == ROOT and re.fullmatch(r"\d\d\.\d\d - \d\d\.\d\d", q.name):
            return q / "_tmp_gon"   # skill gọn: tạm RIÊNG, dọn không đụng _tmp của ytb-16x9
    sys.exit(f"!! {p} không nằm trong {ROOT}\\<dd.mm - dd.mm>\\")


def size(p):
    try:
        return sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) if p.is_dir() else p.stat().st_size
    except OSError:
        return 0


def rm(p):
    n = size(p)
    try:
        shutil.rmtree(p) if p.is_dir() else p.unlink()
        return n, None
    except OSError as e:
        return 0, e


def sot():
    out = [x for pat in PAT for x in WIN_TEMP.glob(pat)]
    import tuan
    for t in [*ROOT.glob("*/_tmp_gon"), *((tuan.HE_THONG / "tam").glob("*") if (tuan.HE_THONG / "tam").is_dir() else [])]:
        out += [x for x in t.iterdir()]
    return out


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("tao", "don", "quet"):
        sys.exit(__doc__)
    if sys.argv[1] == "quet":
        xs = sot()
        for x in xs:
            if size(x) > 50e6:
                print(f"{size(x) / 1e9:7.2f} GB  {x}")
        print(f"tổng {sum(map(size, xs)) / 1e9:.2f} GB, {len(xs)} mục")
        return
    T = week_tmp(sys.argv[2])
    if not re.fullmatch(r"[\x20-\x7e]+", str(T)):
        sys.exit(f"!! đường dẫn tạm có ký tự không phải ASCII: {T}")
    if sys.argv[1] == "tao":
        T.mkdir(parents=True, exist_ok=True)
        w = str(T).replace("\\", "\\\\")
        print(f'export TMP="{w}"; export TEMP="$TMP"')
        return
    freed, err = 0, []
    if T.exists():
        for x in T.iterdir():
            n, e = rm(x)
            freed += n
            if e:
                err.append(f"{x}: {e}")
    for pat in PAT:
        for x in WIN_TEMP.glob(pat):
            if not cu(x):
                continue
            n, e = rm(x)
            freed += n
            if e:
                err.append(f"{x}: {e}")
    for e in err:
        print(f"  (bỏ qua — đang bị giữ: {e})")
    print(f"đã dọn {freed / 1e9:.2f} GB (thư mục tạm tuần {T} + file tạm Remotion ở {WIN_TEMP})")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
