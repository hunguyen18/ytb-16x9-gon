#!/usr/bin/env python3
r"""hang_doi — KHÓA HÀNG ĐỢI cho bước NẶNG (02/12): nhiều cảnh chạy song song (mỗi cảnh 1 phiên) nhưng máy chỉ chịu 1 bước nặng
một lúc (nhận giọng large-v3, render bản xem thử, chot4k, render Remotion nháp / 4K / storyboard). Bước nhẹ (agent đọc, viết
code cảnh, verify) vẫn chạy song song.

  from hang_doi import nang
  with nang("chot4k", O):          # chờ tới lượt (in 1 dòng khi phải chờ), giữ khóa tới hết khối
      ...

  python hang_doi.py xem           # ai đang giữ khóa, từ lúc nào
  python hang_doi.py go            # gỡ khóa kẹt (chỉ khi tiến trình giữ khóa đã chết — script tự gỡ, lệnh này để chắc)

Khóa = file E:\YTB\_he_thong\khoa_nang.json {pid, viec, canh, luc}. Tiến trình giữ khóa đã chết → tự gỡ. Cùng tiến trình gọi
lồng nhau (dieu_phoi → chang_c.py con) → con thấy biến môi trường YTB_GIU_KHOA = 1 thì không chờ lại.
"""
import contextlib
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

KHOA = Path(r"E:\YTB\_he_thong\khoa_nang.json")


def _song(pid):
    if not pid:
        return False
    if os.name == "nt":
        import subprocess
        r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True, errors="replace")
        return str(pid) in r.stdout
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def doc():
    try:
        return json.loads(KHOA.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _lay(viec, canh):
    """thử lấy khóa 1 lần (tạo file độc quyền) → True / False."""
    KHOA.parent.mkdir(parents=True, exist_ok=True)
    k = doc()
    if k and not _song(k.get("pid")):
        print(f"hàng đợi: gỡ khóa kẹt của {k.get('viec')} ({k.get('canh')}) — tiến trình {k.get('pid')} đã dừng", flush=True)
        with contextlib.suppress(OSError):
            KHOA.unlink()
    try:
        fd = os.open(KHOA, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    with os.fdopen(fd, "w", encoding="utf-8") as fp:
        json.dump({"pid": os.getpid(), "viec": viec, "canh": canh,
                   "luc": datetime.now().astimezone().isoformat(timespec="seconds")}, fp, ensure_ascii=False)
    return True


@contextlib.contextmanager
def nang(viec, O=None, toi_da=6 * 3600):
    if os.environ.get("YTB_GIU_KHOA") == "1":        # tiến trình cha đã giữ khóa
        yield
        return
    canh = str(O) if O else "?"
    t0, da_noi = time.time(), False
    while not _lay(viec, canh):
        if not da_noi:
            k = doc() or {}
            print(f"hàng đợi: chờ bước nặng khác xong — {k.get('viec')} của {k.get('canh')} (từ {k.get('luc')}) …", flush=True)
            da_noi = True
        if time.time() - t0 > toi_da:
            print("!! hàng đợi: chờ quá 6 giờ — báo chủ kênh (python hang_doi.py xem)", flush=True)
            sys.exit(1)
        time.sleep(10)
    if da_noi:
        print(f"hàng đợi: tới lượt {viec} sau {time.time() - t0:.0f}s", flush=True)
    cu = os.environ.get("YTB_GIU_KHOA")
    os.environ["YTB_GIU_KHOA"] = "1"
    try:
        yield
    finally:
        if cu is None:
            os.environ.pop("YTB_GIU_KHOA", None)
        else:
            os.environ["YTB_GIU_KHOA"] = cu
        k = doc()
        if k and k.get("pid") == os.getpid():
            with contextlib.suppress(OSError):
                KHOA.unlink()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    c = sys.argv[1] if len(sys.argv) > 1 else "xem"
    k = doc()
    if c == "xem":
        print("không ai giữ khóa" if not k else
              f"{k.get('viec')} · {k.get('canh')} · từ {k.get('luc')} · pid {k.get('pid')} ({'đang chạy' if _song(k.get('pid')) else 'ĐÃ DỪNG'})")
    elif c == "go":
        if k and _song(k.get("pid")):
            sys.exit(f"!! tiến trình {k.get('pid')} ({k.get('viec')}) còn chạy — không gỡ")
        with contextlib.suppress(OSError):
            KHOA.unlink()
        print("đã gỡ khóa")
    else:
        sys.exit(__doc__)
