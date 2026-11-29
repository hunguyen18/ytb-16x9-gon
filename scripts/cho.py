#!/usr/bin/env python3
r"""cho — CHỜ một việc chạy nền, tối đa ~4 phút mỗi lần gọi (chốt 17/11). Thay cho Monitor / vòng chờ agent tự viết.

  python cho.py <file kết quả | log | PID> [--toi-da 230] [--xong-khi "<chuỗi>"] [--log <file log>] [--pid-win]

Trả `XONG` (mã 0) / `CHƯA` (mã 3) / `DỪNG` (mã 4: tiến trình đã tắt mà chưa thấy dấu xong) + tối đa 4 dòng
(dòng cuối log, % tiến độ). CHƯA → gọi lại đúng lệnh này cho tới khi XONG.

VÌ SAO ≤ 230 s: agent con dùng đệm 5 phút — chờ một lệnh > 5' là phải GHI LẠI cả ngữ cảnh (agent 150k chờ 10' ≈ 187k quy đổi).
Mỗi lần gọi cho.py nằm lại trong ngữ cảnh → in thật ngắn.

Cách chạy việc nền để chờ được (Git Bash):
  ( <lệnh dài> ) > "$TMP/viec.log" 2>&1; echo "XONG_MA=$?" >> "$TMP/viec.log"   ← chạy bằng run_in_background hoặc thêm " &"
  python cho.py "$TMP/viec.log" --xong-khi XONG_MA=
Dấu xong:
  --xong-khi S  : file (log) có chuỗi S → XONG
  file kết quả  : (không --xong-khi) file có mặt và không đổi cỡ ≥ 15 s → XONG
  PID           : số nguyên → chờ tiến trình tắt. Mặc định PID Git Bash ($!); --pid-win = PID Windows (tasklist).
Việc dài BIẾT TRƯỚC (render 4K, đo cả bài, nhận giọng cả bài) KHÔNG chạy trong agent — phiên chính chạy (dieu_phoi.py).
"""
import re
import subprocess
import sys
import time
from pathlib import Path

NHIP = 5
MAX_TOI_DA = 240          # không bao giờ chờ quá 4' trong 1 lần gọi (đệm 5' của agent con)


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def con_song(pid, win):
    if win:
        r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True, errors="replace")
        return str(pid) in r.stdout
    r = subprocess.run(["bash", "-c", f"kill -0 {pid} 2>/dev/null"], capture_output=True)
    return r.returncode == 0


def duoi(f, n=3):
    try:
        raw = Path(f).read_bytes()[-8000:].decode("utf-8", errors="replace")
    except OSError:
        return [], None
    raw = raw.replace("\r", "\n")
    lines = [x.strip() for x in raw.splitlines() if x.strip()]
    pct = None
    for x in reversed(lines):
        m = re.search(r"(\d{1,3}(?:[.,]\d+)?)\s?%", x)
        if m:
            pct = m[1]
            break
    return [x[:160] for x in lines[-n:]], pct


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2 or sys.argv[1].startswith("--"):
        sys.exit(__doc__)
    muc = sys.argv[1]
    toi_da = min(float(arg("--toi-da", 230)), MAX_TOI_DA)
    dau = arg("--xong-khi")
    log = arg("--log")
    pid = int(muc) if re.fullmatch(r"\d+", muc) and not Path(muc).exists() else None
    f = None if pid else Path(muc)
    log = Path(log) if log else (f if f and f.suffix.lower() in (".log", ".txt", ".out") else None)
    t0 = time.time()
    co, moc = -1, t0
    trang = "CHƯA"
    while True:
        if pid is not None:
            if not con_song(pid, "--pid-win" in sys.argv):
                trang = "XONG"
        elif dau is not None:
            try:
                if dau in Path(f).read_bytes()[-20000:].decode("utf-8", errors="replace"):
                    trang = "XONG"
            except OSError:
                pass
        elif f.exists():
            c = f.stat().st_size
            if c != co:
                co, moc = c, time.time()
            elif time.time() - moc >= 15:
                trang = "XONG"
        if trang == "XONG" or time.time() - t0 + NHIP > toi_da:
            break
        time.sleep(NHIP)
    out = [f"{trang} · {muc} · chờ {time.time() - t0:.0f}s"]
    if log:
        lines, pct = duoi(log)
        if pct:
            out[0] += f" · tiến độ {pct}%"
        if dau and trang == "XONG":
            m = re.search(re.escape(dau) + r"\s*(\S+)", Path(log).read_text(encoding="utf-8", errors="replace"))
            if m:
                out[0] += f" · {dau}{m[1]}"
        out += [f"  {x}" for x in lines]
    print("\n".join(out[:5]))
    sys.exit(0 if trang == "XONG" else 3)


if __name__ == "__main__":
    main()
