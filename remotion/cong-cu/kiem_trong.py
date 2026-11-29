#!/usr/bin/env python3
"""kiem_trong — tự bắt MÀN HÌNH TRỐNG trong clip ANIM đã render (chủ kênh chốt 15/11).

  python kiem_trong.py <project> [--only b06,b14]

Video 15/11 có 4 chỗ 2,5–3,4s chỉ còn ô mặt + sub (hình cũ tắt sớm, hình mới hiện muộn) và 1 chỗ ~4s chỉ còn dòng tiêu đề.
Đo trên VÙNG NỘI DUNG CHÍNH (bỏ ô mặt góc dưới trái — 17/11, dải sub dưới đáy, 15 frame chuyển cảnh ở mép đoạn):
  • TRỐNG       : vùng nội dung gần như không có gì > 1,5s            → LỖI (mã thoát 1)
  • CHỈ TIÊU ĐỀ : chỉ còn chữ ở dải trên cùng (≤ 22% chiều cao) > 3s   → CẢNH BÁO (agent tự xem và quyết)
  • MỐI TỐI     : mối giữa 2 cảnh ANIM liền nhau tối (cuối cảnh trước + đầu cảnh sau trống) > 0,4s → CẢNH BÁO (16/11)
In gọn: chỉ dòng !! / ? + 1 dòng tổng kết.
Đọc out/<id>_slot.mp4 theo beats.json; lấy mẫu 10 khung/giây ở 480×270.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

FPS = 30
W, H = 480, 270
STEP = 3                  # 10 khung/giây
EMPTY_S, TITLE_S = 1.5, 3.0
EDGE = 15                 # frame chuyển cảnh ở mỗi mép đoạn (timing.ts TRANS)


def frames(clip):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(clip), "-vf", f"select='not(mod(n\\,{STEP}))',scale={W}:{H}",
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)


SLOT = (0, 700, 380, 380)  # x, y, w, h (khung 1920×1080) — mặc định ô mặt góc dưới trái; main() đọc slot.json của project


def doc_slot(P):
    """17/11: vùng ô mặt lấy từ slot.json (±24 px), không gắn cứng — bài thử v1 ô mặt bên PHẢI, video mới góc dưới TRÁI."""
    global SLOT
    f = next((q for q in (Path(P) / "slot.json", Path(P).parent / "slot.json") if q.exists()), Path(P) / "slot.json")
    try:
        s = json.loads(f.read_text(encoding="utf-8"))
        if not s.get("an"):
            SLOT = (s["x"] - 24, s["y"] - 24, s["w"] + 48, 1080)
    except (OSError, ValueError, KeyError):
        pass


def content(f):
    """tỉ lệ điểm ảnh 'có nội dung' (khác nền tối, có cạnh) trong vùng chính, tách dải trên (tiêu đề) / phần còn lại."""
    x0, x1 = int(W * 80 / 1920), int(W * 1840 / 1920)       # vùng nội dung chính (17/11: ô mặt về góc dưới TRÁI)
    y1 = int(H * 0.86)                                        # bỏ dải sub
    r = f[:y1, x0:x1]
    bg = np.median(r)
    gx = np.abs(np.diff(r, axis=1))[:-1, :]
    gy = np.abs(np.diff(r, axis=0))[:, :-1]
    ink = ((np.abs(r[:-1, :-1] - bg) > 28) | (gx + gy > 40))
    sx, sy, sw, sh = SLOT                                       # bỏ ô mặt (slot.json) — mặt không tính là nội dung
    ink[max(0, int(H * sy / 1080)):, max(0, int(W * sx / 1920) - x0):max(0, int(W * (sx + sw) / 1920) - x0)] = False
    yt = int(H * 0.22)
    return ink[:yt].mean(), ink[yt:].mean()


def runs(mask, min_len):
    out, k = [], 0
    while k < len(mask):
        if mask[k]:
            j = k
            while j < len(mask) and mask[j]:
                j += 1
            if (j - k) * STEP / FPS >= min_len:
                out.append((k, j))
            k = j
        else:
            k += 1
    return out


def mmss(f):
    m, s = divmod(f / FPS, 60)
    return f"{int(m)}:{s:05.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project"); ap.add_argument("--only")
    ap.add_argument("--luoi", action="store_true",
                    help="xuất thêm qa/<id>_luoi.jpg (6 khung đều nhau của clip) để XEM THỬ cảnh — thay npx remotion still")
    a = ap.parse_args()
    P = Path(a.project)
    doc_slot(P)
    beats = json.loads((P / "beats.json").read_text(encoding="utf-8"))
    only = set(a.only.split(",")) if a.only else None
    bad = warn = 0
    dark = {}                      # id → (số khung trống ở ĐẦU clip, ở CUỐI clip) — kể cả vùng chuyển cảnh
    for b in beats:
        if b.get("label") != "ANIM" or (only and b["id"] not in only):
            continue
        clip = P / "out" / f"{b['id']}_slot.mp4"
        if not clip.exists():
            print(f"!! {b['id']}: chưa có {clip.name}"); bad += 1; continue
        if a.luoi:
            (P / "qa").mkdir(exist_ok=True)
            n = int(round((b["f1"] - b["f0"]))) if "f1" in b else 300
            step = max(1, n // 6)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-vf",
                            f"select='not(mod(n\\,{step}))',scale=640:-1,tile=3x2:padding=4:color=white",
                            "-frames:v", "1", str(P / "qa" / f"{b['id']}_luoi.jpg")], check=True)
        F = frames(clip)
        top, rest = np.array([content(f) for f in F]).T
        edge = np.zeros(len(F), bool)
        e = EDGE // STEP + 1
        edge[:e] = edge[-e:] = True
        empty = (top < 0.002) & (rest < 0.002) & ~edge
        title = (top >= 0.002) & (rest < 0.002) & ~edge
        f0 = b.get("f0", 0)
        e_all = (top < 0.002) & (rest < 0.002)
        head = int(np.argmin(e_all)) if not e_all.all() else len(e_all)
        tail = int(np.argmin(e_all[::-1])) if not e_all.all() else len(e_all)
        dark[b["id"]] = (head * STEP, tail * STEP)
        for s, t in runs(empty, EMPTY_S):
            bad += 1
            print(f"!! {b['id']} TRỐNG {(t - s) * STEP / FPS:.1f}s  {mmss(f0 + s * STEP)}–{mmss(f0 + t * STEP)} "
                  f"(frame {s * STEP}–{t * STEP} trong clip) → cho hình kế tiếp hiện sớm hơn / giữ hình trước lâu hơn")
        for s, t in runs(title, TITLE_S):
            warn += 1
            print(f"?  {b['id']} CHỈ TIÊU ĐỀ {(t - s) * STEP / FPS:.1f}s  {mmss(f0 + s * STEP)}–{mmss(f0 + t * STEP)} "
                  f"→ tự xem: thêm hình minh họa cho phần này hay để vậy (ghi lý do vào beats_bang.md)")
    for p, q in zip(beats, beats[1:]):
        if p["id"] in dark and q["id"] in dark and p.get("f1") == q.get("f0"):
            d = (dark[p["id"]][1] + dark[q["id"]][0]) / FPS
            if d > 0.4:
                warn += 1
                print(f"?  mối {p['id']}→{q['id']} TỐI {d:.1f}s quanh {mmss(q['f0'])} (cuối {p['id']} {dark[p['id']][1] / FPS:.1f}s + đầu "
                      f"{q['id']} {dark[q['id']][0] / FPS:.1f}s) → cho hình sau hiện sớm / hình trước mờ muộn hơn")
    print(f"kiem_trong: {bad} lỗi trống, {warn} cảnh báo (chỉ tiêu đề / mối tối)" + ("" if bad else " — OK"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
