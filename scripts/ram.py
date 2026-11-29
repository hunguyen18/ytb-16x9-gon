#!/usr/bin/env python3
"""ram — kiểm RAM trống trước bước nặng (máy 15,7 GB RAM; chủ kênh chốt 16/11).

  python ram.py cho [--gb 3] [--toi-da 600]    # RAM trống < 3 GB → chờ (5 s/lần, tối đa 10'), in 1 dòng; hết giờ → mã 1
  python ram.py xem                            # in RAM trống / tổng

Dùng trước: render 4K (cut_edit), nhận giọng large-v3, render_all, isolate. Không chạy 2 lần nhận giọng cùng lúc.
"""
import ctypes
import sys
import time


def free_gb():
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong), ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    m = MS(); m.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPhys / 2 ** 30, m.ullTotalPhys / 2 ** 30


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "xem"
    gb = float(sys.argv[sys.argv.index("--gb") + 1]) if "--gb" in sys.argv else 3.0
    lim = float(sys.argv[sys.argv.index("--toi-da") + 1]) if "--toi-da" in sys.argv else 600
    f, t = free_gb()
    if cmd == "xem":
        print(f"RAM trống {f:.1f} / {t:.1f} GB"); return
    t0 = time.time()
    while f < gb and time.time() - t0 < lim:
        time.sleep(5); f, _ = free_gb()
    w = time.time() - t0
    if f < gb:
        print(f"!! RAM trống {f:.1f} GB < {gb} GB sau {w:.0f}s chờ — báo phiên chính (có tiến trình nặng khác đang chạy?)")
        sys.exit(1)
    print(f"RAM trống {f:.1f} GB ≥ {gb} GB" + (f" (đã chờ {w:.0f}s)" if w > 1 else "") + " → chạy được")


if __name__ == "__main__":
    main()
