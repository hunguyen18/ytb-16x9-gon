#!/usr/bin/env python3
"""render — render mọi đoạn ANIM của 1 project (tuần tự mặc định), tự chạy lại khi lỗi.

  python render.py <project> [--jobs 1] [--only b06,b07] [--retries 2]

• Đọc beats.json (đoạn ANIM) + src/Root.tsx (SCENES: { id, beat }) — nhiều Composition cùng beat thì lấy cái khai báo SAU CÙNG
  (bản sửa mới nhất, scene_revision.md).
• Mỗi đoạn → out/<beat>_slot.mp4 (`--codec=h264 --crf=16 --muted --gl=angle`). Ghi ra file tạm rồi mới đổi tên → không bao giờ
  để lại clip dở dang dưới tên thật.
• Lỗi → chạy lại (mặc định 2 lần). Lỗi hay gặp: "No frame found … face.mp4" (face.mp4 phải có khung khóa mỗi 1s — frames.py lo) và ERR_NETWORK_CHANGED (mạng đổi), chạy lại là qua.
• `--jobs N`: N cảnh cùng lúc; mỗi render chia đều số luồng CPU (`--concurrency`). Đo 02/11 (video-test-2, 6 cảnh, RTX 4060
  laptop, 24 luồng CPU): 1 luồng 140s (1 lần chạy lại) · 2 luồng 115s nhưng 4/6 cảnh lỗi · 3 luồng 125s, 1 cảnh lỗi hẳn →
  song song làm lỗi đọc face.mp4 tăng vọt, lợi rất ít → MẶC ĐỊNH 1 luồng.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


# Chrome headless dùng chung (copy từ node_modules/.remotion của 1 project). Windows mặc định cho nó chạy GPU tiết kiệm điện
# (Intel UHD) — đo 02/11: render 3D mà NVIDIA 0%, 0 MiB. User đã gán "High performance (NVIDIA)" cho ĐÚNG file này trong
# Windows Graphics settings → NVIDIA dùng tới 52%, render 6 cảnh 119s → 94s. Đổi/cập nhật file này thì phải gán lại.
# ytb-16x9: dùng đúng file Chrome đã gán GPU NVIDIA trong repo Remotion gốc (không chép 270 MB sang skill)
CHROME = Path("D:/Projects/Claude-Remotion-YouTube/tools/chrome/chrome-headless-shell-win64/chrome-headless-shell.exe")


def scenes(P):
    root = (P / "src" / "Root.tsx").read_text(encoding="utf-8")
    m = {}
    for comp, beat in re.findall(r'id:\s*"(\w+)",\s*beat:\s*"(\w+)"', root):
        m[beat] = comp                      # cái khai báo sau cùng thắng
    for b in json.loads((P / "beats.json").read_text(encoding="utf-8")):
        if b.get("kind") == "news" and b["id"] not in m:
            m[b["id"]] = f"News-{b['id']}"  # NEWS tự đăng ký trong Root.tsx (components/NewsCard.tsx)
    return m


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project"); ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--only"); ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--concurrency", type=int, default=6, help="số tab Chrome dựng cùng lúc mỗi cảnh")
    ap.add_argument("--scale", type=float, default=1, help="ytb-16x9: 2 = clip 3840×2160 cho video quay mặt 4K (dựng 1920×1080 rồi nhân 2, nét)")
    a = ap.parse_args()
    P = Path(a.project).resolve()
    beats = [b for b in json.loads((P / "beats.json").read_text(encoding="utf-8")) if b["label"] == "ANIM"]
    if a.only:
        keep = set(a.only.split(","))
        beats = [b for b in beats if b["id"] in keep]
    comp = scenes(P)
    missing = [b["id"] for b in beats if b["id"] not in comp]
    if missing:
        sys.exit(f"!! Root.tsx chưa có Composition cho: {', '.join(missing)}")
    # Đo 02/11 (6 cảnh, RTX 4060 laptop, RAM 16 GB): concurrency 12 → 94s, RAM đỉnh 15,4 GB · 6 → 94s, 13,9 GB · 4 → 118s.
    # 6 = nhanh như 12 mà nhẹ RAM hơn ~1,5 GB.
    conc = max(1, a.concurrency // a.jobs)
    npx = "npx.cmd" if os.name == "nt" else "npx"
    (P / "out").mkdir(exist_ok=True)

    def one(b):
        name = "slot" if b.get("slot", True) else "full"
        out = P / "out" / f"{b['id']}_{name}.mp4"
        tmp = P / "out" / f".{b['id']}_{name}.part.mp4"
        cmd = [npx, "remotion", "render", "src/index.ts", comp[b["id"]], str(tmp), "--codec=h264", "--crf=16",
               "--muted", "--gl=angle", "--log=error", f"--concurrency={conc}", f"--scale={a.scale:g}"]
        if CHROME.exists():   # 1 file Chrome cố định cho mọi project → user chỉ cần gán GPU NVIDIA cho file này 1 lần
            cmd.append(f"--browser-executable={CHROME}")
        t0 = time.time()
        for attempt in range(1 + a.retries):
            r = subprocess.run(cmd, cwd=P, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode == 0 and tmp.exists():
                os.replace(tmp, out)
                return b["id"], comp[b["id"]], time.time() - t0, attempt, None
            err = [l for l in (r.stdout + r.stderr).splitlines() if l.strip() and not l.strip().startswith("at ")][:6]
            print(f"  ! {b['id']} lỗi lần {attempt + 1}: {' | '.join(err)[:300]}", flush=True)
        return b["id"], comp[b["id"]], time.time() - t0, a.retries, "lỗi"

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=a.jobs) as ex:
        res = list(ex.map(one, beats))
    for bid, c, dt, retry, err in res:
        print(f"  {bid:4s} {c:14s} {dt:5.1f}s" + (f"  (chạy lại {retry} lần)" if retry else "") + (f"  !! {err}" if err else ""))
    print(f"Tổng render {len(res)} cảnh, {a.jobs} luồng song song, concurrency {conc}/cảnh: {time.time() - t0:.1f}s")
    if any(r[4] for r in res):
        sys.exit(1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
